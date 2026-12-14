#!/bin/bash
# AnNam Condensed (chữ hoa, 70 %) — dựng từ AnNam Golden đã build (out/golden). Rule book docs/18-annam-condensed.md
#   bash tools/construct/condensed/run.sh
set -e
cd "$(dirname "$0")/.."
R=../..
export DIZAI_OUT=$R/out/condensed DIZAI_OUTI=$R/out/condensed_italic DIZAI_FONTS=$R/fonts/condensed
export DIZAI_FAMILY="AnNam Condensed" DIZAI_PS=AnNamCondensed DIZAI_XH=535 DIZAI_NO_ITALIC=1 DIZAI_ALLCAPS=1
python3 condensed/condensed.py
cp $R/out/golden/ref_ratios.json $DIZAI_OUT/
DIZAI_TREF=../../out/construct/outlines.json python3 spacing.py | tail -3
python3 condensed/post_spacing.py
echo "== QA"
for q in qa_outline qa_kern; do echo "## $q"; python3 $q.py 2>&1 | grep -v Warn | tail -4; done
python3 export_font.py > $DIZAI_OUT/export.log 2>&1; tail -3 $DIZAI_OUT/export.log
python3 qa_dirs.py $DIZAI_OUT/outlines.json
echo DONE
