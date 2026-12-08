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
# G84 (loe ngoài X Y x, w) gỡ — designer 29/11 "giữ móc Y, X, x cũ"
# G85 w: loe ngoài + móc trong theo v
if 'w-Regular' in O and 'v-Regular' in O:
    rr = {}
    for w in ('Regular', 'Bold'):
        d_ = GD.v_outer(O[f'v-{w}'], O[f'w-{w}'], 1.0, 535.0, force=True) or O[f'w-{w}']
        rr[w] = GD.w_fold(GD.set_inner_sides(d_, GD.side_inner_params(O[f'v-{w}'], 535.0), 535.0)[0])[0]
    if GD.horn_compat(rr['Regular'], rr['Bold']):
        for w in ('Regular', 'Bold'): O[f'w-{w}'] = rr[w]
        for w, t in GD.TW.items(): O[f'w-{w}'] = GD.lerp_d(rr['Regular'], rr['Bold'], t)
        print('G85 w = v (loe ngoài + móc trong)')
# G88 o e c b d p q x v y w k K r (designer 29/11, bản xem trước duyệt) + chữ có dấu
import g88
done, bad, miss = g88.apply(O, GD.TW, {'Regular': GD.RING_T['Regular'], 'Bold': GD.RING_T['Bold']})
print('G88:', ''.join(done), '| lệch R/B:', ''.join(bad) or '—', '| chữ có dấu chưa khớp:', ''.join(miss) or '—')
# G100 W dựng từ w (1 thanh giữa), móc đầu nét kiểu X
print('G102 ø ð œ æ ¢ þ theo o e c p:', g88.apply_g102(O, GD.TW))
print('G102b ¢ = c ∪ gạch ngay trục vòng c:', g88.apply_g102b(O, GD.TW))
print('G104 móc đuôi ç Ç ̧ = dấu hỏi lật:', g88.apply_g104(O, GD.TW))
print('G100 W từ w:', g88.apply_g100(O, GD.TW))
# G89b chân loe dựng từ bản vẽ (a æ 1 4 7 ₫ ™): cao thêm FL_UP như FLARE_KY
print('G89b chân loe bản vẽ +20 %:', g88.apply_g89b(O, GD.FL_UP), 'glyph·weight')
print('G101 A V chân móc kiểu X:', g88.apply_g101(O, GD.TW))
print('G103 Æ theo A (+ nghiêng AE_SLANT):', g88.apply_g103(O, GD.TW))
print('G105 Œ = D lật + E:', g88.apply_g105(O, GD.TW))
# G90 chân loe nét mảnh chữ hoa (A M N V W + có dấu) = móc K X Y (154 / 168 × FL_UP)
print('G90 chân loe nét mảnh hoa:', g88.apply_g90(O, GD.TW, 154.0*GD.FL_UP, 168.0*GD.FL_UP), 'cung loe')
# G92 tổng bề ngang chân nét mảnh chữ hoa (A K M N V W Y + có dấu) = chân nét mảnh X (150.6 / 172.8) — designer: "độ rộng tính bằng tổng bề ngang"
print('G92 tổng bề ngang chân nét mảnh hoa:', g88.apply_g92(O, GD.TW, 150.6, 172.8), 'chân')
print('G103b chân nét mảnh A Æ = X:', g88.apply_g103b(O, GD.TW))
print('G106 V = A bề ngang:', g88.apply_g106(O, GD.TW))
# G91 R chân chéo: loe ngoài thẳng, móc trong = móc nét dày X
print('G91 R chân chéo móc trong theo X:', g88.apply_g91(O, GD.TW), 'weight')
print('G96 L móc trong đỉnh thân = I:', g88.apply_g96(O), 'weight')
# G98 R dựng trên B — gỡ (designer 29/11 "đưa chữ R về lại size cũ")
print('G107 s š bỏ gợn Bold:', g88.apply_g107(O, GD.TW))
print('G110 2 S s điểm neo ở cực trị (tay nắm ngang / đứng):', g88.apply_g110(O, GD.TW))
print('G111 gạch nối = dấu trừ, ′ ″ dày:', g88.apply_g111(O, GD.TW))
print('G113 a điểm neo ở cực trị (như s):', g88.apply_g113(O, GD.TW))
print('G95 số 7 thanh trên về 700:', g88.apply_g95(O))
# G108 làm thẳng hàng tay nắm tại nút trơn ở mọi weight (designer 29/11 "đỉnh chỗ vòm cong của S" — gãy 0.5–1.5° do nội suy R / B)
n108 = 0
for k, d in list(O.items()):
    d2 = GD.smooth_nodes_a(d)
    if d2 != d: O[k] = d2; n108 += 1
print('G108 làm trơn nút sau nội suy:', n108, 'glyph·weight')
json.dump(O, open(p, 'w'))
print('G78 guide overshoot sau ghép:', n, 'glyph·weight')
