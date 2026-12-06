#!/usr/bin/env bash
# Render every figures/*.mmd to SVG and PNG with the research PDF's Mermaid config
# (the mermaid_diagrams skill recipe): neutral theme, DejaVu Sans, strict security.
# Usage: bash data/render_diagrams.sh   (from the report directory)
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
scratch=$(mktemp -d /tmp/mmd.XXXXXX)
export TMPDIR="$scratch"
cat >"$scratch/pdf.json" <<'JSON'
{
  "securityLevel": "strict",
  "theme": "neutral",
  "fontFamily": "DejaVu Sans",
  "themeVariables": {
    "fontFamily": "DejaVu Sans",
    "noteBkgColor": "#f8f9fa",
    "noteTextColor": "#24292e",
    "noteBorderColor": "#9ca3af",
    "dropShadow": "none"
  },
  "themeCSS": "* { filter: none !important; }",
  "secure": [
    "secure", "securityLevel", "startOnLoad", "maxTextSize",
    "suppressErrorRendering", "maxEdges", "theme", "themeCSS",
    "themeVariables", "fontFamily"
  ],
  "flowchart": { "useMaxWidth": false },
  "sequence": { "useMaxWidth": false },
  "state": { "useMaxWidth": false },
  "class": { "useMaxWidth": false },
  "er": { "useMaxWidth": false },
  "gitGraph": { "useMaxWidth": false },
  "quadrantChart": { "useMaxWidth": false }
}
JSON
printf 'flowchart TD\n  PROBE["ok"]\n' >"$scratch/probe.mmd"
printf '{"args":["--no-sandbox"]}\n' >"$scratch/puppeteer.json"

try_cli() {
  local candidate=("$@")
  rm -f "$scratch/probe.svg"
  if "${candidate[@]}" -c "$scratch/pdf.json" -i "$scratch/probe.mmd" -o "$scratch/probe.svg" \
      >/dev/null 2>&1 && test -s "$scratch/probe.svg"; then
    MMDC=("${candidate[@]}"); return 0
  fi
  rm -f "$scratch/probe.svg"
  if "${candidate[@]}" -p "$scratch/puppeteer.json" -c "$scratch/pdf.json" \
      -i "$scratch/probe.mmd" -o "$scratch/probe.svg" >/dev/null 2>&1 \
      && test -s "$scratch/probe.svg"; then
    MMDC=("${candidate[@]}" -p "$scratch/puppeteer.json"); return 0
  fi
  return 1
}

if ! try_cli npx -y -p @mermaid-js/mermaid-cli@12.0.0 mmdc; then
  if ! try_cli mmdc; then
    echo "No Mermaid CLI produced a smoke-test SVG; render unavailable on this host." >&2
    exit 2
  fi
fi
echo "mermaid-cli: $("${MMDC[@]}" --version)"
for src in "$here"/figures/*.mmd; do
  stem="${src%.mmd}"
  "${MMDC[@]}" -c "$scratch/pdf.json" -i "$src" -o "$stem.svg" >/dev/null
  timeout 90s "${MMDC[@]}" -c "$scratch/pdf.json" -i "$src" -o "$stem.png" -s 2 -b white \
    >/dev/null
  python3 - "$stem.svg" <<'PY'
import re, sys
from xml.etree import ElementTree as ET
svg = ET.parse(sys.argv[1]).getroot()
def num(v):
    m = re.fullmatch(r"\s*([0-9.]+)\s*(?:px)?\s*", v or "")
    return float(m.group(1)) if m else None
w, h = num(svg.get("width")), num(svg.get("height"))
vb = (svg.get("viewBox") or "").split()
if len(vb) == 4:
    w = w or float(vb[2]); h = h or float(vb[3])
scale = min(1.0, 652.8 / w, 892.8 / h)
status = "ok" if scale >= 0.75 else "FAIL (below 75%)"
print(f"{sys.argv[1].rsplit('/', 1)[-1]}: {w:g}x{h:g} px, fit {scale * 100:.1f}% {status}")
PY
done
