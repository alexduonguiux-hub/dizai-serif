#!/bin/bash
# An Nam Golden — dựng từ AnNam Serif (chạy SAU pipeline AnNam Serif: out/construct đã có outlines / spacing / ref_ratios)
#   bash tools/construct/golden/run.sh
set -e
cd "$(dirname "$0")/.."
R=../..
export DIZAI_OUT=$R/out/golden DIZAI_OUTI=$R/out/golden_italic DIZAI_FONTS=$R/fonts/golden
export DIZAI_FAMILY="AnNam Golden" DIZAI_PS=AnNamGolden DIZAI_XH=535
python3 golden/golden.py
DIZAI_RTOL=1.5 DIZAI_CTOL=0.3 python3 compat_masters.py | grep '^compat'   # ghép cấu trúc R / B + liền tiếp tuyến khi nội suy (S18, S25…)
python3 golden/post_compat.py
python3 golden/ov_final.py
cp $R/out/construct/ref_ratios.json $DIZAI_OUT/
DIZAI_TREF=../../out/construct/outlines.json python3 spacing.py | tail -3
echo "== QA"
for q in qa_outline qa_stroke qa_weight qa_kern; do echo "## $q"; python3 $q.py 2>&1 | grep -v Warn | tail -4; done
mkdir -p $DIZAI_OUTI && cp $DIZAI_OUT/{outlines,spacing,kerning,ref_ratios}.json $DIZAI_OUTI/
python3 export_font.py > $DIZAI_OUT/export.log 2>&1; tail -3 $DIZAI_OUT/export.log
# trục HAIR — nét mảnh (designer 26/11): master nét mảnh 16 cùng hệ luật → font [HAIR,wght]
HO=$R/out/golden_hair; mkdir -p $HO
GOLDEN_OUT=$HO DIZAI_HAIR=16 python3 golden/golden.py | grep '^HAIR'
DIZAI_OUT=$HO DIZAI_RTOL=1.5 DIZAI_CTOL=0.3 python3 compat_masters.py | grep '^compat' | cut -c1-120
DIZAI_OUT=$HO python3 golden/post_compat.py > /dev/null
DIZAI_OUT=$HO python3 golden/ov_final.py
DIZAI_HAIR_OUT=$HO DIZAI_HAIR=16 python3 hair_export.py
PV_OUT=$DIZAI_OUT PV_OUTI=$DIZAI_OUTI PV_FONTS=$DIZAI_FONTS PV_PS=AnNamGolden PV_NAME="AnNam Golden" PV_HTML=annam-golden.html PV_XH=535 PV_GUIDES=0 python3 preview_html.py | cut -c1-120
python3 qa_dirs.py $DIZAI_OUT/outlines.json
echo DONE
(cd "$(git rev-parse --show-toplevel)" && python3 tools/construct/qa_lines.py tools/construct/qa_ref/AnNamSerif-v0918-%s.otf fonts/golden/otf/AnNamGolden-%s.otf --xh=535 | grep -v "^    ")
(cd "$(git rev-parse --show-toplevel)" && python3 tools/construct/qa_bars.py fonts/golden/otf/AnNamGolden-%s.otf 27.2 27.2 AEFHLTZeftz && python3 tools/construct/qa_thin.py out/golden/outlines.json 34 34 0.80)
(cd "$(git rev-parse --show-toplevel)" && python3 tools/construct/qa_arms.py fonts/golden/otf/AnNamGolden-%s.otf)
if [ -n "$DIZAI_XHGT" ]; then (cd "$(git rev-parse --show-toplevel)" && python3 tools/construct/xhgt_var.py | tail -2); fi   # 26/11: Serif dừng phát triển — chỉ chạy khi DIZAI_XHGT=1   # S63: AnNam Serif variable gộp Golden (trục XHGT) — cần cả hai họ đã build
