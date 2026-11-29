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
# G83b loe ngoài tay chéo sau ghép (compat có thể nới loe Regular → Bold không lớn dần): dựng lại Bold = Regular × ARM_D, M / SB nội suy
kV = GD.ARM_D['Bold']/GD.ARM_D['Regular']; nf = []
for ch in 'Vvwyýỳỷỹỵÿ':
    if f'{ch}-Regular' not in O: continue
    b_ = GD.v_outer(O[f'{ch}-Regular'], O[f'{ch}-Bold'], kV, 700.0 if ch == 'V' else 535.0)
    if b_ and GD.horn_compat(O[f'{ch}-Regular'], b_):
        O[f'{ch}-Bold'] = b_
        for w, t in GD.TW.items(): O[f'{ch}-{w}'] = GD.lerp_d(O[f'{ch}-Regular'], b_, t)
        nf.append(ch)
print('G83b loe ngoài sau ghép:', ''.join(nf))
# G84 loe ngoài X Y x + đầu nét giữa w + loe trái w = v (tham số đo trên V / v đã xong)
n84 = []
for w in ('Regular', 'Bold'):
    pass
PC = {w: GD.flare_params(O[f'V-{w}'], 700.0) for w in ('Regular', 'Bold')}
PL = {w: GD.flare_params(O[f'v-{w}'], 535.0) for w in ('Regular', 'Bold')}
for ch in 'XYÝỲỶỸỴŸx':
    if f'{ch}-Regular' not in O: continue
    P_, tops = (PL, (0.0, 535.0)) if ch == 'x' else (PC, (0.0, 700.0) if ch == 'X' else (700.0,))
    rr = {w: GD.add_outer(O[f'{ch}-{w}'], P_[w], tops) for w in ('Regular', 'Bold')}
    if all(v[1] for v in rr.values()) and GD.horn_compat(rr['Regular'][0], rr['Bold'][0]):
        for w in ('Regular', 'Bold'): O[f'{ch}-{w}'] = rr[w][0]
        for w, t in GD.TW.items(): O[f'{ch}-{w}'] = GD.lerp_d(rr['Regular'][0], rr['Bold'][0], t)
        n84.append(ch)
if 'w-Regular' in O:
    q = GD.inner_params(O['v-Regular'], 535.0); rr = {}
    for w, H in (('Regular', q['H']), ('Bold', q['H']*168/154)):
        d_, nm = GD.w_mid(O[f'w-{w}'], dict(q, H=H))
        d2 = GD.v_outer(O[f'v-{w}'], d_, 1.0, 535.0) or d_
        rr[w] = d2 if nm else None
    if all(rr.values()) and GD.horn_compat(rr['Regular'], rr['Bold']):
        for w in ('Regular', 'Bold'): O[f'w-{w}'] = rr[w]
        for w, t in GD.TW.items(): O[f'w-{w}'] = GD.lerp_d(rr['Regular'], rr['Bold'], t)
        n84.append('w')
print('G84 loe ngoài / w:', ''.join(n84))
json.dump(O, open(p, 'w'))
print('G78 guide overshoot sau ghép:', n, 'glyph·weight')
