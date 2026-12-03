#!/usr/bin/env bash
# build.sh MD OUTPDF : render spike Markdown with bob's note profile preamble + spike additions.
set -euo pipefail
R=/tmp/cld_album_research; MD=$1; OUT=$2; B=$(mktemp -d /tmp/cld_album_research/build.XXXX)
cp -r $R/wd/fonts $R/wd/glyphs.lua $B/; cp $R/spike/note.lua $B/
sed -n '1,/^\\begin{document}/p' $R/wd/note.tex | sed '$d' > $B/pre.tex
sed -i 's/^\\title{.*}/\\title{'"$(grep -m1 '^title:' $MD | sed 's/^title: //')"'}/' $B/pre.tex
cat $R/spike/highlight-macros.tex $R/spike/album-profile.tex >> $B/pre.tex
cp $MD $B/in.md
(cd $B && pandoc in.md -f commonmark_x-tex_math_dollars-emoji+autolink_bare_uris+attributes+raw_attribute+fenced_divs+bracketed_spans -t latex --lua-filter note.lua -o body.tex)
(cd $B && { cat pre.tex; echo '\begin{document}'; cat body.tex; echo '\end{document}'; } > doc.tex && xelatex -interaction=nonstopmode doc.tex >/dev/null 2>&1; xelatex -interaction=nonstopmode doc.tex > xe.log 2>&1 || true)
cp $B/doc.pdf $OUT; grep -E "Overfull \\\\vbox|^! " $B/doc.log | head -5 || true; echo "build dir $B"
