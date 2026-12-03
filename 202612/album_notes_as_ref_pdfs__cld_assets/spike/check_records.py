"""check_records.py VAULT STEM PDF: every record title must appear in the PDF text layer."""
import re, subprocess, sys, unicodedata
from pathlib import Path
import yaml
vault, stem, pdf = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
text = subprocess.run(["mutool", "draw", "-F", "txt", "-o", "-", pdf], capture_output=True, text=True).stdout
norm = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s).replace("\u2019", "'").replace("\u2018", "'")).strip().lower()
flat = norm(text)
missing = []
for p in sorted((vault / stem).glob("*.md")):
    m = re.match(r"^---\n(.*?)\n---", p.read_text(), re.S)
    title = str((yaml.safe_load(m.group(1)) or {}).get("title") or p.stem)
    if norm(title) not in flat:
        missing.append(title)
print(f"{stem}: {len(list((vault/stem).glob('*.md')))} records, {len(missing)} missing from text layer", missing[:5])
