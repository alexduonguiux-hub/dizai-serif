"""G78 guide overshoot sau ghép cấu trúc (designer 29/11 "sửa nốt luôn"): compat_masters / post_compat có thể đẩy cực trị lệch guide
(b þ đỉnh 545.2; s š Medium/SemiBold đáy −10.1…; @ § đáy) — chạy lại G76 (co giãn đáy) + G77 (nút cực trị) cho TỪNG weight."""
import json, os, sys
sys.path[:0] = [os.path.dirname(__file__)]
import golden as GD
OUT = os.environ.get('DIZAI_OUT', '../../out/golden')
p = os.path.join(OUT, 'outlines.json'); O = json.load(open(p)); n = 0
for k, d in list(O.items()):
    ch, w = k.rsplit('-', 1)
    d2 = d
    if ch in '@§sš': d2 = GD.ov_align(d2)[0]
    d2 = GD.ov_curve(GD.ov_nodes(d2, ch)[0], ch)[0]
    if d2 != d: O[k] = d2; n += 1
json.dump(O, open(p, 'w'))
print('G78 guide overshoot sau ghép:', n, 'glyph·weight')
