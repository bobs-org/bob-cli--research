"""Spike: project an album + its records into the proposed 'album edition' Markdown.

Usage: python3 -I gen_album.py VAULT STEM OUT_MD [--date YYYY-MM-DD]
Reads walk order / field kinds from `bob albums list -f json`, record frontmatter
and bodies from VAULT. Emits pandoc Markdown for bob's note profile (note.lua),
with raw-LaTeX hooks standing in for the note.lua album handlers a real
implementation would add.
"""
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

vault, stem, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
today = dt.date(2026, 12, 3)

report = json.loads(subprocess.run(
    ["bob", "albums", "list", "-f", "json", "-b", str(vault)],
    capture_output=True, text=True, check=True,
    env={"BOB_DIR": str(vault), "PATH": "/home/bryan/.cargo/bin:/usr/bin:/bin"}).stdout)
album = next(a for a in report["albums"] if a["stem"] == stem)
fields = album["fields"]
walk = album["walk"]
group_field = album.get("index_group_by") or album.get("group_field")
by_key = {f["key"]: f for f in fields}


def split_front(text):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    return (yaml.safe_load(m.group(1)) or {}, m.group(2)) if m else ({}, text)


def emoji_wrap(s):
    out = []
    for ch in s.replace("\ufe0f", ""):
        out.append("{\\BobFallbackFont " + ch + "}" if ord(ch) >= 0x2190 and ch not in "·›‹–—’“”…" else ch)
    return "".join(out)


def tex_escape(s):
    return emoji_wrap(s.replace("\\", "\\textbackslash{}").replace("&", "\\&").replace("%", "\\%")
             .replace("$", "\\$").replace("#", "\\#").replace("_", "\\_")
             .replace("{", "\\{").replace("}", "\\}"))


album_text = (vault / f"{stem}.md").read_text()
album_front, album_body = split_front(album_text)
album_body = re.split(r"^## Records\s*$", album_body, flags=re.M)[0].strip()

records = {}
for path in sorted((vault / stem).glob("*.md")):
    front, body = split_front(path.read_text())
    records[path.stem] = (front, body)

WIKILINK = re.compile(r"\[\[([^\]|#]+)(#[^\]|]*)?(?:\|([^\]]+))?\]\]")


def rewrite_links(text):
    def sub(m):
        target, frag, label = m.group(1), m.group(2), m.group(3)
        label = label or target.split("/")[-1]
        if target.startswith(stem + "/") and target.split("/", 1)[1] in records and not frag:
            return f"[{label}](#r-{target.split('/', 1)[1]})"   # same-album -> in-PDF jump
        return f"[{label}](obsidian://open?vault=bob&file={target})"
    return WIKILINK.sub(sub, text)


def fmt_date(value):
    if isinstance(value, (dt.date, dt.datetime)):
        d = value if isinstance(value, dt.date) else value.date()
    else:
        try:
            d = dt.date.fromisoformat(str(value)[:10])
        except ValueError:
            return str(value)
    return d.strftime("%b %-d, %Y")


def body_blocks(body):
    lines = body.splitlines()
    # Drop the bob-owned walk line (first body line linking ‹ prev · ↑ album · next ›).
    out_lines, dropped = [], False
    for line in lines:
        if not dropped and f"[[{stem}|↑" in line:
            dropped = True
            continue
        out_lines.append(line)
    text = "\n".join(out_lines).strip()
    if not text:
        return ""
    import os
    for name in filter(None, os.environ.get("SPIKE_OMIT", "").split(",")):
        text = re.sub(r"^## " + re.escape(name) + r"\n.*?(?=^## |\Z)", "", text, flags=re.M | re.S).strip()
    text = re.sub(r"^## (.+)$", lambda m: f"#### {m.group(1).upper()}", text, flags=re.M)
    # dated_notes: first-level `- YYYY-MM-DD: ` becomes a muted date lead.
    if album_front.get("record", {}).get("dated_notes"):
        text = re.sub(r"^- (\d{4}-\d{2}-\d{2}):\s*",
                      lambda m: f"- [{dt.date.fromisoformat(m.group(1)).strftime('%b %-d')}]{{.muted}} ",
                      text, flags=re.M)
    return rewrite_links(text)


noun_pl = album["plural"]
groups = [{"value": c["value"], "label": c["label"], "count": c["count"]}
          for c in by_key[group_field]["choices"] if c["count"]]
title_order = sorted(records, key=lambda s: (str(records[s][0].get("title") or s).lower(), s))
tally = " · ".join(f"{c['label'].split(' ',1)[0]} {c['count']} {c['label'].split(' ',1)[1].lower()}" for c in by_key[album["group_field"]]["choices"] if c["count"])
meta = [f"{album['breadcrumb'][0].replace('_', ' ').title()} › {album['title']}",
        f"{walk['total']} {noun_pl}", f"by {by_key[group_field]['label'].lower()}"]
md = []
md.append("---")
md.append(yaml.safe_dump({
    "title": f"{album['title']} · {today.isoformat()}",
    "bob-snapshot": True,
    "bob-kicker": "ALBUM",
    "bob-display-title": f"{album_front.get('emoji', '')} {album['title']}".strip(),
    "bob-dek": album["summary"],
    "bob-meta": meta,
    "bob-stats": [],
    "bob-nav": False,
    "bob-snapshot-line": f"Snapshot of {album['title']} · {stem} · {today.strftime('%b %-d, %Y')}",
    "bob-glyph-table": "glyphs.lua",
}, allow_unicode=True, sort_keys=False).strip())
md.append("---\n")
md.append("```{=latex}\n\\BobAlbumTally{" + tex_escape(tally) + "}\n```\n")
if album_body:
    md.append(rewrite_links(album_body) + "\n")

# Contents: group -> records, two columns, page refs (note.lua would emit this after
# return-links so the list stays an untagged nav list).
toc = ["```{=latex}", "\\BobContentsBegin"]
for g in groups:
    toc.append(f"\\BobContentsGroup{{g-{g['value']}}}{{{tex_escape(g['label'])}}}{{{g['count']}}}")
    members = [s for s in title_order if records[s][0].get(group_field) == g["value"]]
    for s in members:
        title = records[s][0].get("title") or s
        toc.append(f"\\BobContentsEntry{{r-{s}}}{{{tex_escape(str(title))}}}")
toc += ["\\BobContentsEnd", "```\n"]
md.append("\n".join(toc))

choice_fields = [f for f in fields if f["kind"] == "choices" and f["key"] != group_field]
prose_fields = [f for f in fields if f["kind"] == "text" and not f["suggest"] and not f["list"]]
meta_fields = [f for f in fields if f not in choice_fields and f not in prose_fields and f["key"] != group_field]

for gi, g in enumerate(groups, 1):
    md.append(f"```{{=latex}}\n\\BobGroupKicker{{{gi}}}{{{len(groups)}}}{{{g['count']} {noun_pl if g['count'] != 1 else album['singular']}}}\n```\n")
    md.append(f"# {g['label']} {{#g-{g['value']}}}\n")
    members = [s for s in title_order if records[s][0].get(group_field) == g["value"]]
    for ri, s in enumerate(members):
        front, body = records[s]
        has_prose = any(front.get(f["key"]) not in (None, "") for f in prose_fields)
        if not has_prose and not body_blocks(body):
            chips_c = [next((c["label"] for c in f["choices"] if c["value"] == front.get(f["key"])), None) for f in choice_fields]
            metas_c = []
            for f in meta_fields:
                v = front.get(f["key"])
                if v in (None, ""):
                    continue
                v = WIKILINK.sub(lambda m: m.group(3) or m.group(1).split("/")[-1], str(v))
                if f["kind"] == "url":
                    v = re.sub(r"^https?://(www\\.)?", "", v).split("/")[0] + " ↗"
                metas_c.append(f"{f['label']} {v}")
            chip_tex = " ".join("\\BobChip{" + tex_escape(c) + "}" for c in chips_c if c)
            title = str(front.get("title") or s)
            md.append("```{=latex}\n\\BobRecordRow{r-" + s + "}{" + tex_escape(title) + "}{" + chip_tex + "}{" + tex_escape(" · ".join(metas_c)) + "}\n```\n")
            continue
        md.append("```{=latex}\n\\BobRecordBegin{" + ("first" if ri == 0 else "next") + "}\n```\n")
        md.append(f"## {front.get('title') or s} {{#r-{s}}}\n")
        chips = []
        for f in choice_fields:
            v = front.get(f["key"])
            label = next((c["label"] for c in f["choices"] if c["value"] == v), None)
            if label:
                chips.append(f"[{label}]{{.chip}}")
        metas = []
        for f in meta_fields:
            v = front.get(f["key"])
            if v in (None, ""):
                continue
            v = WIKILINK.sub(lambda m: m.group(3) or m.group(1).split("/")[-1], str(v))
            if f["kind"] == "url":
                v = re.sub(r"^https?://(www\\.)?", "", v).split("/")[0] + " ↗"
            metas.append(f"{f['label']} {v}")
        if front.get("created"):
            metas.append(f"Added {fmt_date(front['created'])}")
        line = " ".join(chips)
        if metas:
            line += ("  " if line else "") + f"[{' · '.join(metas)}]{{.muted}}"
        md.append("```{=latex}\n\\BobRecordMetaBegin\n```\n" + line + "\n\n```{=latex}\n\\BobRecordMetaEnd\n```\n")
        for f in prose_fields:
            v = front.get(f["key"])
            md.append("```{=latex}\n\\BobFieldBegin{" + tex_escape(f["label"]) + "}\n```\n")
            if v in (None, "", "..."):
                md.append(f"[{f['label']} not written yet]{{.missing}}\n")
            else:
                md.append(rewrite_links(str(v)) + "\n")
            md.append("```{=latex}\n\\BobFieldEnd\n```\n")
        b = body_blocks(body)
        if b:
            md.append(b + "\n")
        md.append("```{=latex}\n\\BobRecordEnd\n```\n")

out.write_text("\n".join(md))
print(f"wrote {out} ({walk['total']} records, {len(groups)} groups)")
