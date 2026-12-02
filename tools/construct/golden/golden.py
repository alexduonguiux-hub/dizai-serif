#!/usr/bin/env python3
"""An Nam Golden — họ chữ phát triển từ AnNam Serif (designer 19–20/11).
    python3 tools/construct/golden/golden.py      (sau build.py + compat_masters của AnNam Serif) → out/golden/outlines.json

Luật (đánh số G*), áp lên outline Regular + Bold đã ghép cấu trúc của AnNam Serif; Medium / SemiBold = nội suy ĐÚNG (1/3, 2/3)
như bản gốc (cùng cấu trúc điểm → master variable tương thích):
  G1  x-height 495 → 535 (designer 20/11: "nâng x-height lên, giữ nguyên bề ngang chữ"), chỉ chữ thường (+ chữ ghép, dấu tổ hợp):
      - vùng chữ x (0 … 503.4, gồm đường vượt) giãn đứng × 535/495; dưới 0 (phần xuống, vượt đáy) giữ; bề ngang giữ nguyên;
      - chữ có phần vươn (b d h k l þ): đầu thân giữ 699 — chỉ đoạn thân thẳng 503.4 → 628.9 co lại, loe đầu thân giữ hình;
        đ: thanh ngang giữ dày, dời theo tâm; f: móc giữ hình, cao thêm 20; ß: phần trên co đều;
      - chữ x (a c e … t, ơ ư, ð): phần trên x-height (đầu t, sừng, …) dời lên nguyên khối Δ = 40.7;
      - contour nằm trọn trên x-height (dấu thanh, dấu mũ, chấm i j) dời lên Δ — khoảng dấu – chữ giữ nguyên.
  G3  chân loe rộng hơn 30 %, thấp hơn (× 0.85) — vuốt nhọn: loe = đoạn cong nối thân (đoạn thẳng dài) với mặt chân / đỉnh
      (đoạn ngang). Gốc C = giao đường thân × đường chân: điểm nối thân + tay nắm của nó co × 0.85 về C (trượt trên đường thân,
      tiếp tuyến giữ — liền mạch); phía chân: rộng × 1.3 theo đường chân, cao × 0.85; áp cho mọi loe (chân, đỉnh thân, chéo).
  G4  v x y (+ ý ỳ ỷ ỹ ỵ ÿ) rộng thêm × 1.08 (= 535/495, góc chéo như AnNam Serif) quanh tâm; mọi nét thu lại × 1/1.08 theo
      luật G2 (dời mép theo pháp tuyến) → nét giữ bề dày; dấu giữ hình.
  G2  nét mảnh còn 80 % (thanh ngang, chéo mảnh, vòng mảnh, khớp mảnh — chữ hoa và thường): mỗi mép dời vào
      δ = 0.1·w (w = bề dày nét đo vuông góc tại đó, chỉ khi mép đối diện song song ngược chiều ±50° — là một NÉT, không phải mũi
      nhọn); w ≤ 1.4 × nét mảnh chuẩn: đủ 0.1·w, giảm tuyến tính về 0 ở 0.7 × thân; thân dày giữ nguyên. Điểm neo dời theo hai
      pháp tuyến của hai đoạn kề (góc: giải hai ràng buộc, trơn: theo pháp tuyến chung); tay nắm đi cùng điểm neo. Dấu, chấm giữ.
"""
import json, os, re, sys, unicodedata, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
SRC = os.path.join(ROOT, 'out', 'construct'); OUT = os.environ.get('GOLDEN_OUT') or os.path.join(ROOT, 'out', 'golden')
TW = {'Medium': 1/3, 'SemiBold': 2/3}

XH0, XH1 = 495.0, 535.0
S = XH1/XH0; OVT = 503.4; D = OVT*(S - 1)          # đỉnh vùng x (gồm vượt) và độ dời phía trên
ASC_LET = set('bdhklþ'); TOP_FLARE = 628.9

# ---------- đường: chuỗi 'M x yL…C…Z' ↔ danh sách contour [[lệnh, [điểm…]]…] ----------
TOK = re.compile(r'[MLCZ]|-?\d+(?:\.\d+)?(?:e-?\d+)?')
def parse(d):
    t = TOK.findall(d); i = 0; out = []; cur = None
    while i < len(t):
        c = t[i]; i += 1
        n = {'M': 1, 'L': 1, 'C': 3, 'Z': 0}[c]
        pts = [[float(t[i + 2*k]), float(t[i + 2*k + 1])] for k in range(n)]; i += 2*n
        if c == 'M': cur = [['M', pts]]; out.append(cur)
        elif c == 'Z':
            last = cur[-1][1][-1] if len(cur) > 1 else None
            if last is not None and last == cur[0][1][0]: cur[-1][1][-1] = cur[0][1][0]   # điểm cuối trùng điểm đầu: CÙNG một
            cur.append(['Z', []])                                                          # đối tượng — mọi luật dời cả hai
        else: cur.append([c, pts])
    return out
def fmt(cs):
    s = ''
    for c in cs:
        for cmd, pts in c: s += cmd + ' '.join(f'{x:.2f} {y:.2f}' for x, y in pts)
    return s
def pts_of(c):
    out, seen = [], set()
    for _, ps in c:
        for p in ps:
            if id(p) not in seen: seen.add(id(p)); out.append(p)
    return out

# ---------- G1 ----------
def pwl(knots):
    def f(y):
        if y <= OVT: return y*S if y > 0 else y
        for (a0, b0), (a1, b1) in zip(knots, knots[1:]):
            if y <= a1: return b0 + (y - a0)*(b1 - b0)/(a1 - a0)
        a, b = knots[-1]; return y + (b - a)
    return f
MAP_X = pwl([(OVT, OVT + D)])                                   # dời lên nguyên khối Δ
MAP_ASC = pwl([(OVT, OVT + D), (TOP_FLARE, TOP_FLARE)])
MAP = {'x': MAP_X, 'asc': MAP_ASC,
       'đ': pwl([(OVT, OVT + D), (580, 593.7), (620, 633.7), (649, 649)]),
       'f': pwl([(OVT, OVT + D), (543, 563)]),
       'ß': pwl([(OVT, OVT + D), (712, 712)])}
LIG = {'ﬀ': 'ff', '': 'ft', '': 'tf', '': 'tt'}
def kind(ch):
    b = unicodedata.normalize('NFD', ch)[0]
    if b in ASC_LET: return 'asc'
    if ch in MAP: return ch
    return 'x'
def lower_set(chars):
    return [c for c in chars if unicodedata.category(c) in ('Ll', 'Mn') or c in LIG]

def g1(d, ch):
    cs = parse(d)
    if ch in LIG:                                                # chữ ghép: tách hai phần theo khe lớn nhất của điểm phía trên 560
        xs = sorted(x for c in cs for x, y in pts_of(c) if y > 560)
        gap = max(range(len(xs) - 1), key=lambda i: xs[i + 1] - xs[i]); split = (xs[gap] + xs[gap + 1])/2
        fa, fb = (MAP[kind(LIG[ch][0])] if kind(LIG[ch][0]) in MAP else MAP_X), (MAP[kind(LIG[ch][1])] if kind(LIG[ch][1]) in MAP else MAP_X)
        m = lambda x, y: fa(y) if x < split else fb(y)
    else:
        f = MAP[kind(ch)]; m = lambda x, y: f(y)
    for c in cs:
        P = pts_of(c)
        if min(y for _, y in P) > OVT + 3:                      # dấu / chấm: dời nguyên khối
            for p in P: p[1] += D
        else:
            for p in P: p[1] = m(p[0], p[1])
    return fmt(cs)

# ---------- hình học chung ----------
import math
def bz(p0, p1, p2, p3, t):
    u = 1 - t; return [u**3*p0[i] + 3*u*u*t*p1[i] + 3*u*t*t*p2[i] + t**3*p3[i] for i in (0, 1)]
def segs(c):
    """contour → danh sách đoạn [(loại, [P0, …, Pn])] (điểm là list tham chiếu: sửa tại chỗ)"""
    out = []; cur = c[0][1][0]; start = cur
    for cmd, ps in c[1:]:
        if cmd == 'L': out.append(('L', [cur, ps[0]])); cur = ps[0]
        elif cmd == 'C': out.append(('C', [cur, ps[0], ps[1], ps[2]])); cur = ps[2]
        elif cmd == 'Z':
            if math.dist(cur, start) > 1e-6: out.append(('Z', [cur, start]))
    return out
def polys(cs):
    P = []
    for c in cs:
        pl = []
        for k, q in segs(c):
            if k == 'C': pl += [bz(*q, i/16) for i in range(16)]
            else: pl.append(q[0])
        P.append(pl)
    return P
def inside(pt, P):
    x, y = pt; r = False
    for pl in P:
        n = len(pl)
        for i in range(n):
            (x1, y1), (x2, y2) = pl[i - 1], pl[i]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1)*(x2 - x1)/(y2 - y1): r = not r
    return r
def ray(pt, d, P, tmin=0.8):
    """khoảng cách tới mép đầu tiên theo hướng d + pháp tuyến (chưa định hướng) của mép đó"""
    best = None
    for pl in P:
        n = len(pl)
        for i in range(n):
            (x1, y1), (x2, y2) = pl[i - 1], pl[i]; ex, ey = x2 - x1, y2 - y1
            den = d[0]*ey - d[1]*ex
            if abs(den) < 1e-12: continue
            t = ((x1 - pt[0])*ey - (y1 - pt[1])*ex)/den; s_ = ((x1 - pt[0])*d[1] - (y1 - pt[1])*d[0])/den
            if t > tmin and 0 <= s_ <= 1 and (best is None or t < best[0]):
                L = math.hypot(ex, ey) or 1; best = (t, (ey/L, -ex/L))
    return best
def unit(v):
    L = math.hypot(*v); return (v[0]/L, v[1]/L) if L > 1e-9 else None
def tan_end(k, q, at_start):
    """tiếp tuyến đơn vị theo chiều đi của đoạn, tại đầu / cuối"""
    if k != 'C': return unit((q[1][0] - q[0][0], q[1][1] - q[0][1]))
    if at_start:
        for h in (q[1], q[2], q[3]):
            u = unit((h[0] - q[0][0], h[1] - q[0][1]))
            if u: return u
    else:
        for h in (q[2], q[1], q[0]):
            u = unit((q[3][0] - h[0], q[3][1] - h[1]))
            if u: return u
    return None

# ---------- G3 chân loe ----------
CAPS_AS_SERIF = False           # S72 (designer 22/11 "làm mỏng các nét mỏng của golden đồng loạt" — cả hoa lẫn thường): bỏ luật 20/11 "Golden hoa nên có độ dày y chang Serif"
FLARE_KX_CAP = 1.45            # designer 20/11: giữ size loe như cũ (thử ×2.9 bỏ)            # designer 20/11 "các chữ hoa Golden đuôi chân loe dài thêm ra thêm xíu" (chữ thường giữ 1.3)
FLK = [1.3]                    # bề rộng loe đang dùng (g23 đặt theo chữ hoa / thường)
FL_UP = 1.2                    # G89 designer 29/11 "nâng chân loe cao 20% cho tất cả, kể cả chân loe thân đứng"
FLARE_KX, FLARE_KY = 1.3, 0.85*FL_UP   # G89 designer 29/11 "nâng chân loe cao 20% … cho tất cả, kể cả chân loe thân đứng" · designer 20/11: loe rộng hơn 30 %; "giảm chiều cao của loe để cảm giác vuốt nhọn hơn" → cao × 0.85
FLSEG = set()                   # (id điểm đầu, id điểm cuối) của các cung loe — luật nét mảnh không bẻ hình loe
def g3(cs):
    n_fl = 0
    for c in cs:
        S_ = segs(c); n = len(S_)
        for i in range(n):
            k, q = S_[i]
            if k != 'C': continue
            for rev in (False, True):                          # loe có thể đi thân → chân hoặc chân → thân
                stem = S_[(i - 1) % n] if not rev else S_[(i + 1) % n]
                nx1 = S_[(i + 1) % n] if not rev else S_[(i - 1) % n]
                nx2 = S_[(i + 2) % n] if not rev else S_[(i - 2) % n]
                if stem[0] == 'C' or nx1[0] == 'C': continue
                end = q[3] if not rev else q[0]                   # đầu loe phía chân
                hor = lambda sg: abs(sg[1][0][1] - sg[1][1][1]) < 0.5 and math.dist(*sg[1]) >= 40
                if hor(nx1): extra = []                           # loe chạm thẳng mặt chân
                elif nx2[0] != 'C' and math.dist(*nx1[1]) <= 30 and hor(nx2):
                    extra = [nx1[1][1] if not rev else nx1[1][0]] # đoạn ngắn rồi mới tới mặt chân
                else: continue
                sa, sb = stem[1]
                if math.dist(sa, sb) < 60: continue
                K = extra[0] if extra else end; Z = K[1]
                Sp = q[0] if not rev else q[3]
                if abs(Sp[1] - Z) > 140 or abs(Sp[1] - Z) < 20: continue
                td = unit((sb[0] - sa[0], sb[1] - sa[1]))
                tc = tan_end(k, q, not rev)
                if not td or not tc or abs(td[0]*tc[1] - td[1]*tc[0]) > 0.03: continue   # loe liền tiếp tuyến với thân
                if abs(td[1]) < 0.5: continue                       # thân phải đứng / chéo, không nằm ngang
                cx = Sp[0] + (Z - Sp[1])*td[0]/td[1]; C0 = (cx, Z)    # giao đường thân × đường chân
                sside = [q[0], q[1]] if not rev else [q[3], q[2]]      # điểm nối thân + tay nắm của nó: trượt trên đường thân
                fside = [q[2], q[3]] if not rev else [q[1], q[0]]
                for p in sside:
                    p[0] = C0[0] + (p[0] - C0[0])*FLARE_KY; p[1] = C0[1] + (p[1] - C0[1])*FLARE_KY
                for p in fside + extra:                                 # phía chân: rộng × KX, cao × KY — theo hệ trục (dọc chân, dọc THÂN):
                    bb = (p[1] - C0[1])/td[1]; aa = (p[0] - C0[0]) - bb*td[0]  # thân chéo (K R X): cùng một phép phóng với phía thân
                    p[0] = C0[0] + FLK[0]*aa + FLARE_KY*bb*td[0]; p[1] = C0[1] + FLARE_KY*bb*td[1]   # (trước: trục x–y → cung loe gãy khúc)
                FLSEG.add((id(q[0]), id(q[3]))); n_fl += 1
    return n_fl

# ---------- G2b lòng vòm n m h / lòng đáy u: dịch nguyên khối (designer 20/11: "đường cong bụng trong chữ u, m, n không tự nhiên") ----------
ARCH = set()                   # (cũ: 'nmhuµ' dịch nguyên khối) — nay vòm / đáy u dùng G10 (dốc tuyến tính, vai cạnh thân gần đứng yên)
DIGIT_G8 = set('47')            # S72 (designer 22/11 "có, làm luôn số 4 7"): số theo bản vẽ riêng; chỉ 4 7 vào G8
SER_T = {'Regular': 34.0, 'Bold': 34.0}        # S78: Serif nay 34 mọi weight · S72: chuẩn nét mảnh AnNam Serif — chỉ dùng NHẬN DIỆN nét mảnh (ngưỡng), đích là RING_T / ARCH_T
ARCH_T = {'Regular': 28.0, 'Bold': 28.0*1.3}   # G87 designer 29/11 "tăng độ dày nét mỏng khi bold lên thêm 30% cho tất cả" · S79 nét mảnh CONG 28 · = RING_T (G8): bề dày đỉnh vòm sau khi dịch
def arch_thin(cs, w):
    """chuỗi đoạn cong giữa hai đoạn thân THẲNG ĐỨNG, phía mực nằm ngoài cung (lòng vòm / lòng đáy u): dời đứng cả chuỗi
    δ = (1 − THIN_R)·bề dày đỉnh — dáng cung giữ nguyên, điểm nối trượt trên thân. Trả về id các điểm đã dời (G2 bỏ qua)."""
    P = polys(cs); done = set()
    for c in cs:
        S_ = segs(c); n = len(S_)
        vert = lambda sg: sg[0] != 'C' and abs(sg[1][0][0] - sg[1][1][0]) < 0.5 and abs(sg[1][0][1] - sg[1][1][1]) > 30
        i = 0
        while i < n:
            if vert(S_[i]) and S_[(i + 1) % n][0] == 'C':
                j = i + 1; chain = []
                while S_[j % n][0] == 'C' and len(chain) < n: chain.append(S_[j % n]); j += 1
                if vert(S_[j % n]) and chain:
                    pts = []
                    for _, q in chain:
                        for p_ in q:
                            if all(p_ is not r for r in pts): pts.append(p_)
                    cv = [bz(*q, t_/24) for _, q in chain for t_ in range(25)]                # điểm TRÊN cung (không lấy tay nắm)
                    ys = [p_[1] for p_ in cv]; top, bot = max(ys), min(ys)
                    ends = (chain[0][1][0][1], chain[-1][1][3][1])
                    if top > max(ends) + 20:   pk = max(cv, key=lambda p_: p_[1]); sg = 1      # vòm: đỉnh cao hơn hai đầu
                    elif bot < min(ends) - 20: pk = min(cv, key=lambda p_: p_[1]); sg = -1    # đáy u
                    else: i = j; continue
                    if inside((pk[0], pk[1] + sg*2), P):                                       # mực ở phía ngoài cung → là lòng
                        h = ray(pk, (0, sg), P)
                        if h:
                            # δ: dịch đứng cả chuỗi sao cho CHỖ MẢNH NHẤT dọc cung (đo theo pháp tuyến, gồm vai cạnh thân) = chuẩn:
                            # bề dày pháp tuyến giảm δ·|n_y| → δ = min (dày − chuẩn)/|n_y|
                            ds = []
                            for _, q in chain:
                                for t_ in range(1, 24):
                                    a_ = bz(*q, t_/24); b_ = bz(*q, t_/24 + 0.005); u_ = unit((b_[0] - a_[0], b_[1] - a_[1]))
                                    if not u_: continue
                                    nv = (-u_[1], u_[0])
                                    if not inside((a_[0] + 2*nv[0], a_[1] + 2*nv[1]), P): nv = (-nv[0], -nv[1])
                                    if not inside((a_[0] + 2*nv[0], a_[1] + 2*nv[1]), P) or abs(nv[1]) < 0.3: continue
                                    hh = ray(a_, nv, P)
                                    if hh and hh[0] < 2.2*max(ARCH_T[w], SER_T[w]): ds.append((hh[0] - ARCH_T[w])/abs(nv[1]))
                            dlt = min(ds) if ds else h[0] - ARCH_T[w]
                            for p_ in pts: p_[1] += sg*dlt
                            done |= {id(p_) for p_ in pts}
                i = j
            else: i += 1
    return done

# ---------- G3b loe đứng đầu tay ngang dài hơn (designer 20/11: "các chân loe đứng dài hơn, ví dụ loe hai bên chữ T dài xuống hơn") ----------
# Mẫu: mép cắt đầu tay THẲNG ĐỨNG (30–220 u) → chuỗi cung tới điểm có tiếp tuyến NẰM NGANG (mép thanh, y = Y0). Chuỗi cung (gồm đầu
# mút loe) giãn đứng × ARM_K quanh Y0: đầu loe dài thêm 40 % theo chiều đứng, hướng tiếp tuyến ngang ở Y0 giữ (liền mạch với thanh).
ARM_K = 1.4
def g3b(cs):
    n_ = 0
    for c in cs:
        S_ = segs(c); n = len(S_)
        for i in range(n):
            k, q = S_[i]
            if k == 'C' or abs(q[0][0] - q[1][0]) > 0.5 or not (30 <= abs(q[0][1] - q[1][1]) <= 220): continue
            for fwd in (True, False):
                j = (i + 1) % n if fwd else (i - 1) % n; chain = []
                while S_[j][0] == 'C' and len(chain) < 4:
                    chain.append(S_[j])
                    t = tan_end(*S_[j], not fwd)                     # tiếp tuyến tại đầu xa của cung (theo chiều đi)
                    if t and abs(t[1]) < 0.06: break
                    j = (j + 1) % n if fwd else (j - 1) % n
                else: continue
                if not chain: continue
                endp = chain[-1][1][3] if fwd else chain[-1][1][0]
                t = tan_end(*chain[-1], not fwd)
                if not t or abs(t[1]) >= 0.06: continue
                tip = q[1] if fwd else q[0]; Y0 = endp[1]
                root = q[0] if fwd else q[1]                              # gốc mép cắt phải nằm trên đường kẻ (đầu tay chữ, không phải lòng)
                if not any(abs(root[1] - g) < 0.8 for g in GUIDES): continue
                if abs(tip[1] - Y0) < 20: continue
                mv = []
                for _, cq in chain:
                    for p_ in cq:
                        if p_ is endp or any(p_ is m for m in mv): continue
                        mv.append(p_)
                hfar = chain[-1][1][2] if fwd else chain[-1][1][1]          # tay nắm ở đầu ngang: giữ trên đường Y0
                for p_ in mv:
                    if p_ is hfar: continue
                    p_[1] = Y0 + (p_[1] - Y0)*ARM_K
                n_ += 1
    return n_

# ---------- G2 nét mảnh ----------
GUIDES = (0.0, 700.0, 535.0, 495.0)   # đường chân, cao chữ hoa, x-height Golden / AnNam Serif: mép thẳng nằm trên đó không dời
THIN_R = {'Regular': 1.0, 'Bold': 1.0}   # S59: nét mảnh Golden = AnNam Serif → không làm mảnh theo tỉ lệ (trước 0.8 / 0.65)   # designer 20/11: "giảm nét mảnh của các weight medium, semibold, bold" — Bold 0.65 (M / SB nội suy)
PAR = 50                       # mép đối diện lệch ≤ PAR° (vòng có lòng nghiêng: mép lòng đối diện lệch tới ~45°)
HAIR = {'Regular': 42.0, 'Bold': 62.0}; STEM = {'Regular': 104.0, 'Bold': 140.0}
def g2(cs, w, skip, ratio=None, fixed=frozenset(), thin=None, abs_t=None):
    """ratio: thu MỌI nét (không chỉ nét mảnh) về × ratio — dùng sau khi giãn ngang (G4)
    abs_t: mỗi đoạn thẳng nét mảnh (dày 0.5–1.6 × abs_t, đo riêng tại giữa đoạn) đưa về ĐÚNG abs_t (G8 tuyệt đối)"""
    P = polys(cs); wl, wh = 1.4*HAIR[w], 0.7*STEM[w]
    if ratio is not None: wl, wh = 1e9, 2e9
    R_ = (THIN_R[w] if thin is None else thin) if ratio is None else ratio
    def shrink(pt, nout, par=PAR):
        h = ray(pt, (-nout[0], -nout[1]), P)
        if not h: return 0.0
        t, nn = h
        if abs(nn[0]*nout[0] + nn[1]*nout[1]) < math.cos(math.radians(par)): return 0.0   # mép đối diện không song song
        hy = pt[1] - nout[1]*t
        pin = 2.0 if abs(nn[0]) < 0.05 and any(abs(hy - g) < 2.5 for g in GUIDES) else 1.0   # mép đối diện nằm trên đường kẻ: mép này nhận gấp đôi
        if ratio is not None and t > 2.2*STEM[w]: return 0.0       # tia đi xuyên lòng / khoảng trắng: không phải một nét
        if abs_t is not None:
            at_ = abs_t*BAR_K if abs(nout[1]) > 0.97 else abs_t      # nét NGANG: hiệu chỉnh quang học (trông dày hơn nét đứng / cong)
            if 0.26 < abs(nout[1]) < 0.97: at_ = abs_t*DIAG_K          # nét CHÉO (15–75°): trông mảnh hơn → dày thêm DIAG_K
            return (t - at_)/2*pin if 0.5*abs_t <= t <= 1.6*max(abs_t, SER_T[w]) else 0.0   # S72: nhận diện nét mảnh theo chuẩn Serif (chuẩn Golden 34 làm ngưỡng 1.6× bỏ sót bụng B D P R)
        f = 1.0 if t <= wl else max(0.0, (wh - t)/(wh - wl))
        return (1 - R_)/2*t*f*pin
    moves = []
    for ci, c in enumerate(cs):
        if ci in skip: continue
        S_ = segs(c); n = len(S_)
        for i in range(n):
            a, b = S_[i - 1], S_[i]                               # nút = điểm cuối a = điểm đầu b
            node = b[1][0]
            if id(node) in fixed: continue
            if ratio is None and a[0] == 'C' and b[0] == 'C': continue          # nét cong: không dời từng nút (làm mảnh bằng biến đổi lòng)
            ta, tb = tan_end(*a, False), tan_end(*b, True)
            if not ta or not tb: continue
            if any(abs(node[1] - g) < 0.8 for g in GUIDES) and (abs(ta[1]) < 0.05 or abs(tb[1]) < 0.05) and not (a[0] != 'C' and b[0] != 'C'): continue   # nút trên đường kẻ, tiếp tuyến ngang (góc thẳng–thẳng: được trượt dọc đường kẻ — chéo M W Y K dời song song)
            outs = []
            for tv, sg, seg_ in ((ta, -3, a), (tb, 3, b)):             # hướng ra ngoài: thử ở điểm lùi 3 u vào trong đoạn (góc chữ T);
                nv = (tv[1], -tv[0]); bp = (node[0] + sg*tv[0], node[1] + sg*tv[1])   # đoạn THẲNG: thử ở giữa đoạn (góc hẹp —
                if seg_[0] != 'C':                                             # đỉnh trong A của Æ — điểm sát góc lọt vào nét kề)
                    bp = ((seg_[1][0][0] + seg_[1][-1][0])/2, (seg_[1][0][1] + seg_[1][-1][1])/2)
                if inside((bp[0] + 1.5*nv[0], bp[1] + 1.5*nv[1]), P): nv = (-nv[0], -nv[1])
                outs.append(nv)
            # đoạn cong: đo tại nút (lệch vào 2 u); đoạn THẲNG: đo ở giữa đoạn, cả đoạn dời đều (thanh ngang không vát đầu)
            def at(sg, tv, out, end):
                if sg[0] != 'C':
                    q = sg[1]
                    ix_ = next((m for m in range(n) if S_[m][1] is q), None)          # đoạn gần thẳng hàng (≤ 6°) với đoạn kề DÀI HƠN:
                    u0_ = unit((q[1][0] - q[0][0], q[1][1] - q[0][1]))                 # cùng một mép nét (bị chia bởi mẩu nối / khớp)
                    for nb in ((S_[ix_ - 1], S_[(ix_ + 1) % n]) if ix_ is not None and u0_ else ()):
                        if nb[0] == 'C' or math.dist(*nb[1]) < max(60, math.dist(q[0], q[1])): continue
                        u1 = unit((nb[1][1][0] - nb[1][0][0], nb[1][1][1] - nb[1][0][1]))
                        if abs(u0_[0]*u1[0] + u0_[1]*u1[1]) < math.cos(math.radians(6)): continue
                        mid1 = ((nb[1][0][0] + nb[1][1][0])/2, (nb[1][0][1] + nb[1][1][1])/2); o1 = (u1[1], -u1[0])
                        if inside((mid1[0] + 1.5*o1[0], mid1[1] + 1.5*o1[1]), P): o1 = (-o1[0], -o1[1])
                        v1 = shrink(mid1, o1, 20)
                        if v1: return v1
                    if math.dist(q[0], q[1]) < 30:                     # đoạn ngắn nối tiếp một đoạn thẳng dài gần thẳng hàng (≤ 20°):
                        ix = next((m for m in range(n) if S_[m][1] is q), None)   # là phần của cùng nét — dời cùng nét đó, góc nối giữ nguyên
                        u0 = unit((q[1][0] - q[0][0], q[1][1] - q[0][1]))
                        for nb in ((S_[ix - 1], S_[(ix + 1) % n]) if ix is not None and u0 else ()):
                            if nb[0] == 'C' or math.dist(*nb[1]) < 60: continue
                            u1 = unit((nb[1][1][0] - nb[1][0][0], nb[1][1][1] - nb[1][0][1]))
                            if abs(u0[0]*u1[0] + u0[1]*u1[1]) < math.cos(math.radians(20)): continue
                            mid1 = ((nb[1][0][0] + nb[1][1][0])/2, (nb[1][0][1] + nb[1][1][1])/2); o1 = (u1[1], -u1[0])
                            if inside((mid1[0] + 1.5*o1[0], mid1[1] + 1.5*o1[1]), P): o1 = (-o1[0], -o1[1])
                            return shrink(mid1, o1, 20)
                    mid = ((q[0][0] + q[1][0])/2, (q[0][1] + q[1][1])/2)
                    if any(abs(q[0][1] - g) < 2.5 and abs(q[1][1] - g) < 2.5 for g in GUIDES): return 0.0   # mép trên đường kẻ (≤ 2.5 u — Œ: nối điểm vượt O): đứng yên
                    h = ray(mid, (-out[0], -out[1]), P)
                    if h and math.dist(q[0], q[1]) < 1.2*h[0]: return 0.0      # đoạn ngắn hơn bề dày = mặt cắt đầu nét: giữ
                    own = shrink(mid, out, 20)                          # đoạn thẳng: mép đối diện song song ±20° (thanh, thân, chéo)
                    if own == 0.0 and abs_t is not None:                # S72 (designer 22/11 "đồng bộ hết … nét mỏng"): điểm giữa sát đỉnh
                        for tt in (0.7, 0.85, 0.3, 0.15):               # (V Bold: mép ngoài tách đôi ở y 344, tia giữa đoạn trúng nét kia)
                            p_ = (q[0][0] + (q[1][0] - q[0][0])*tt, q[0][1] + (q[1][1] - q[0][1])*tt)   # → thử dọc đoạn
                            own = shrink(p_, out, 20)
                            if own: break
                    if own == 0.0:                                      # không đo được (vd. đoạn hội tụ về đỉnh V của W) nhưng thẳng hàng
                        ix = next((m for m in range(n) if S_[m][1] is q), None)   # (≤ 6°) với đoạn kề dài: dời cùng nét đó (không xoay)
                        u0 = unit((q[1][0] - q[0][0], q[1][1] - q[0][1]))
                        for nb in ((S_[ix - 1], S_[(ix + 1) % n]) if ix is not None and u0 else ()):
                            if nb[0] == 'C' or math.dist(*nb[1]) < 60: continue
                            u1 = unit((nb[1][1][0] - nb[1][0][0], nb[1][1][1] - nb[1][0][1]))
                            if abs(u0[0]*u1[0] + u0[1]*u1[1]) < math.cos(math.radians(6)): continue
                            mid1 = ((nb[1][0][0] + nb[1][1][0])/2, (nb[1][0][1] + nb[1][1][1])/2); o1 = (u1[1], -u1[0])
                            if inside((mid1[0] + 1.5*o1[0], mid1[1] + 1.5*o1[1]), P): o1 = (-o1[0], -o1[1])
                            v1 = shrink(mid1, o1, 20)
                            if v1: return v1
                    return own
                sgn = -1 if end else 1
                return shrink((node[0] + sgn*2*tv[0], node[1] + sgn*2*tv[1]), out)
            da, db = at(a, ta, outs[0], True), at(b, tb, outs[1], False)
            if ratio is None and (a[0] == 'C') != (b[0] == 'C'):       # góc cung–thẳng: chỉ phía đoạn thẳng quyết định (cung không bị
                if a[0] == 'C': da = 0.0                                # kéo theo góc → đáy lòng G không gợn)
                else: db = 0.0
            if a[0] == 'C' and b[0] == 'C' and ratio is None:           # nút giữa hai cung: chỉ mép LÒNG (lõm) dời, gấp đôi; mép lồi
                q1, q2 = bz(*a[1], 0.5), bz(*b[1], 0.5)                  # (bóng ngoài, đường vượt) giữ nguyên
                mx, my = (q1[0] + q2[0])/2 - node[0], (q1[1] + q2[1])/2 - node[1]
                nv = outs[0]; cv = (mx*nv[0] + my*nv[1])/max(1e-6, math.dist(q1, q2))
                fct = 0.0 if cv < -0.01 else (2.0 if cv > 0.01 else 1.0)
                da, db = da*fct, db*fct
            if da == 0 and db == 0: continue
            n1, n2 = outs; cosang = n1[0]*n2[0] + n1[1]*n2[1]
            if cosang > 0.985:                                    # nút trơn
                m = unit((n1[0] + n2[0], n1[1] + n2[1]))
                d = (da + db) if (ratio is None and (a[0] == 'C') != (b[0] == 'C')) else (da + db)/2   # cung–thẳng liền tiếp tuyến: theo đoạn thẳng
                D = (-m[0]*d, -m[1]*d)
            else:                                                 # góc: D·n1 = −da, D·n2 = −db
                det = n1[0]*n2[1] - n1[1]*n2[0]
                if abs(det) < 0.15:                                # hai mép gần thẳng hàng (≤ 8.6°): dời vuông góc theo phía có độ dời
                    if cosang < 0.95: continue
                    m = unit((n1[0] + n2[0], n1[1] + n2[1])); d = max(da, db); D = (-m[0]*d, -m[1]*d)
                elif ratio is None and (a[0] == 'C') != (b[0] == 'C'):    # góc cung–thẳng: điểm nối dời theo pháp tuyến đoạn thẳng
                    nl, dl = (n2, db) if a[0] == 'C' else (n1, da)               # (cả đoạn dời song song — mép trong thanh Z không dốc)
                    D = (-nl[0]*dl, -nl[1]*dl)
                else: D = ((-da*n2[1] + db*n1[1])/det, (-db*n1[0] + da*n2[0])/det)
                if math.hypot(*D) > 3*max(abs(da), abs(db)): continue      # (giá trị tuyệt đối: làm DÀY có da / db âm)
            hs = []
            if a[0] == 'C': hs.append(a[1][2])
            if b[0] == 'C': hs.append(b[1][1])
            moves.append((node, hs, D))
            if os.environ.get('G2DBG') and float(os.environ.get('G2Y0', 600)) < node[1] < float(os.environ.get('G2Y1', 700)): print('g2', [round(v,1) for v in node], a[0], b[0], round(da,2), round(db,2), [round(v,2) for v in D])
    mv = {id(nd): D for nd, _, D in moves}
    if ratio is None:                                             # loe đi theo nét thẳng: đầu xa của cung kề nút đã dời (góc chân)
        extra = []                                                # trượt theo đường chân của nó cùng độ dời chiếu lên đường đó
        for c in cs:
            S_ = segs(c); n = len(S_)
            for i in range(n):
                k_, q = S_[i]
                if k_ != 'C': continue
                for near, far, farh, nxt in ((q[0], q[3], q[2], S_[(i + 1) % n]), (q[3], q[0], q[1], S_[i - 1])):
                    Dn = mv.get(id(near))
                    if not Dn or id(far) in mv or nxt[0] == 'C': continue
                    a_, b_ = nxt[1][0], nxt[1][-1]; u = unit((b_[0] - a_[0], b_[1] - a_[1]))
                    if not u: continue
                    pr = Dn[0]*u[0] + Dn[1]*u[1]; Df = (pr*u[0], pr*u[1])
                    if abs(pr) > 0.05: extra.append((far, [farh], Df)); mv[id(far)] = Df
        moves += extra
    moves = [m for m in moves if id(m[0]) not in FLMID]
    for c in cs:                                                  # điểm giữa cung loe: dời theo trung bình hai đầu (giữ hình loe)
        for cmd, ps in c:
            for p in ps:
                if id(p) in FLMID:
                    a_, b_, h1, h2 = FLMID[id(p)]; Da, Db = mv.get(id(a_), (0.0, 0.0)), mv.get(id(b_), (0.0, 0.0))
                    D = ((Da[0] + Db[0])/2, (Da[1] + Db[1])/2)
                    if D != (0.0, 0.0): moves.append((p, [h1, h2], D))
    # dời: điểm neo theo D; tay nắm theo pha trộn D hai đầu cung (1/3, 2/3) rồi chiếu về hướng tiếp tuyến CŨ tại điểm neo
    # (giữ liền tiếp tuyến, cung đổi đều như một đường offset — không xoắn cạnh nút)
    DD = {id(nd): D for nd, _, D in moves}
    # làm mượt độ dời dọc contour qua các nút trơn (2 lượt, ½ – ¼ – ¼): bề dày đổi dần, không khấc / gợn giữa hai nút kề
    HS = {id(nd): hs for nd, hs, _ in moves}
    for c in cs:
        S_ = segs(c); n = len(S_)
        nodes = [sg[1][0] for sg in S_]
        smooth = []
        for i in range(n):
            a, b = S_[i - 1], S_[i]
            ta, tb = tan_end(*a, False), tan_end(*b, True)
            smooth.append(bool(ta and tb and a[0] == 'C' and b[0] == 'C' and ta[0]*tb[0] + ta[1]*tb[1] > 0.995))
        for _ in range(2):
            cur = [DD.get(id(p_), (0.0, 0.0)) for p_ in nodes]; new = list(cur)
            for i in range(n):
                if not smooth[i] or id(nodes[i]) in fixed: continue
                l, r = cur[i - 1], cur[(i + 1) % n]
                new[i] = (0.5*cur[i][0] + 0.25*(l[0] + r[0]), 0.5*cur[i][1] + 0.25*(l[1] + r[1]))
            for i in range(n):
                if new[i] != (0.0, 0.0) or id(nodes[i]) in DD:
                    if id(nodes[i]) not in HS:
                        a, b = S_[i - 1], S_[i]
                        HS[id(nodes[i])] = ([a[1][2]] if a[0] == 'C' else []) + ([b[1][1]] if b[0] == 'C' else [])
                    DD[id(nodes[i])] = new[i]
    allnodes = {id(p_): p_ for c in cs for sg in segs(c) for p_ in sg[1][:1]}
    moves = [(allnodes[k], HS.get(k, []), D) for k, D in DD.items() if k in allnodes and D != (0.0, 0.0)]
    # S58 (designer "sửa luôn gợn của W"): chuỗi cung nằm giữa hai góc (mọi nút trong chuỗi trơn cung–cung, vd. cung loe đầu chéo W):
    # độ dời mọi điểm (nút trong + tay nắm) nội suy TUYẾN TÍNH theo độ dài đa giác điều khiển giữa độ dời hai góc đầu → cung dời đều,
    # không gợn (lối cũ: chỉ lan một phần qua bước làm trơn + chiếu tay nắm → cung gần thẳng gợn ~1 u).
    FIX = {}
    if ratio is None:
        for c in cs:
            S_ = segs(c); n = len(S_)
            if n < 2: continue
            sm = []
            for i in range(n):
                a, b = S_[i - 1], S_[i]
                ta, tb = tan_end(*a, False), tan_end(*b, True)
                sm.append(bool(ta and tb and a[0] == 'C' and b[0] == 'C' and ta[0]*tb[0] + ta[1]*tb[1] > 0.995))
            if all(sm): continue
            st = next(i for i in range(n) if not sm[i])
            i = st
            for _ in range(n):
                if S_[i][0] == 'C' and not sm[i]:
                    j = i; run = []
                    while S_[j % n][0] == 'C' and len(run) < n:
                        run.append(S_[j % n]); j += 1
                        if not sm[j % n]: break
                    if run and not sm[j % n] and len(run) >= 2:
                        A_, B_ = run[0][1][0], run[-1][1][3]
                        DA, DB = DD.get(id(A_), (0.0, 0.0)), DD.get(id(B_), (0.0, 0.0))
                        prv, nxt_ = S_[(i - 1) % n], S_[j % n]
                        endsA = endsB = None
                        def proj(Dv, sg_):                                 # đầu còn lại trượt dọc đoạn thẳng của nó: chiếu độ dời
                            u_ = unit((sg_[1][1][0] - sg_[1][0][0], sg_[1][1][1] - sg_[1][0][1]))
                            if not u_: return (0.0, 0.0)
                            pr_ = Dv[0]*u_[0] + Dv[1]*u_[1]; return (pr_*u_[0], pr_*u_[1])
                        if DA == (0.0, 0.0) and DB != (0.0, 0.0) and prv[0] != 'C' and id(A_) not in fixed:
                            DA = proj(DB, prv); endsA = A_                     # (loe đi theo nét — cả chuỗi cung tịnh tiến gần như nguyên khối)
                        elif DB == (0.0, 0.0) and DA != (0.0, 0.0) and nxt_[0] != 'C' and id(B_) not in fixed:
                            DB = proj(DA, nxt_); endsB = B_
                        if endsA is not None and DA != (0.0, 0.0): FIX[id(endsA)] = (endsA, DA)
                        if endsB is not None and DB != (0.0, 0.0): FIX[id(endsB)] = (endsB, DB)
                        if DA != (0.0, 0.0) or DB != (0.0, 0.0):
                            pts = [run[0][1][0]]
                            for _k, q_ in run: pts += [q_[1], q_[2], q_[3]]
                            Ls = [0.0]
                            for u_, v_ in zip(pts, pts[1:]): Ls.append(Ls[-1] + math.dist(u_, v_))
                            tot = Ls[-1] or 1.0
                            for ix_, (pp, ll) in enumerate(zip(pts[1:-1], Ls[1:-1]), 1):
                                if ix_ == 1: FIX[id(pp)] = (pp, DA); continue          # tay nắm kề góc đầu: đi cùng góc (giữ tiếp tuyến)
                                if ix_ == len(pts) - 2: FIX[id(pp)] = (pp, DB); continue
                                f = ll/tot; FIX[id(pp)] = (pp, (DA[0] + (DB[0] - DA[0])*f, DA[1] + (DB[1] - DA[1])*f))
                i = (i + 1) % n
    plan = []
    for c in cs:
        for k_, q in segs(c):
            if k_ != 'C': continue
            p0, h1, h2, p3 = q; D0, D3 = DD.get(id(p0), (0.0, 0.0)), DD.get(id(p3), (0.0, 0.0))
            if D0 == (0.0, 0.0) and D3 == (0.0, 0.0): continue
            def tgt(h, p, Dh, Dp):
                u = unit((h[0] - p[0], h[1] - p[1]))
                if not u: return None
                hx, hy = h[0] + Dh[0], h[1] + Dh[1]; px, py = p[0] + Dp[0], p[1] + Dp[1]
                L = max(0.25*math.dist(h, p), (hx - px)*u[0] + (hy - py)*u[1])
                return (px + u[0]*L, py + u[1]*L)
            D1 = ((2*D0[0] + D3[0])/3, (2*D0[1] + D3[1])/3); D2 = ((D0[0] + 2*D3[0])/3, (D0[1] + 2*D3[1])/3)
            plan.append((h1, tgt(h1, p0, D1, D0))); plan.append((h2, tgt(h2, p3, D2, D3)))
    moved = set()
    for k, (pp, Df) in FIX.items():                                # chuỗi cung giữa hai góc: dời tuyến tính
        pp[0] += Df[0]; pp[1] += Df[1]; moved.add(k)
    for h, t_ in plan:
        if t_ is not None and id(h) not in moved: h[0], h[1] = t_; moved.add(id(h))
    for node, hs, D in moves:
        if id(node) in FIX: continue
        node[0] += D[0]; node[1] += D[1]
        for h in hs:
            if id(h) not in moved: h[0] += D[0]; h[1] += D[1]; moved.add(id(h))
    return len(moves)

NOSPLIT = [False]               # a: lòng dựng theo elip của bản vẽ — chia cung làm lòng gợn ở weight đậm → chỉ dời điểm neo gốc
FLMID = {}                      # id điểm giữa cung loe (sau khi chia đôi) → hai điểm đầu cung
def split_curves(cs, mask=None, minlen=60):
    """chia đôi (t = ½, đúng hình) mọi cubic dài ≥ minlen — thêm điểm neo ở giữa cung để luật nét mảnh đặt được tại chỗ
    mảnh nhất nằm giữa hai điểm neo (vòng có lòng nghiêng). Cùng một phép chia cho Regular và Bold (độ dài lấy theo Regular
    — truyền danh sách vào) để hai master giữ cùng cấu trúc."""
    out = []; mk = []; j = 0
    for c in cs:
        nc = [c[0]]; cur = c[0][1][0]
        for cmd, ps in c[1:]:
            def straight(p0, p1, p2, p3):                         # "cong" mà thẳng (tay nắm nằm trên dây cung): không chia
                L = math.dist(p0, p3) or 1; ux, uy = (p3[0] - p0[0])/L, (p3[1] - p0[1])/L
                return max(abs((q[0] - p0[0])*uy - (q[1] - p0[1])*ux) for q in (p1, p2)) < 1.5
            sp = (mask[j] if mask is not None else (cmd == 'C' and math.dist(cur, ps[2]) >= minlen and NOSPLIT[0] is False
                                                    and not straight(cur, *ps))); mk.append(sp); j += 1
            if sp:
                p0, p1, p2, p3 = cur, ps[0], ps[1], ps[2]
                m = lambda a, b: [(a[0] + b[0])/2, (a[1] + b[1])/2]
                a1, b1, c1 = m(p0, p1), m(p1, p2), m(p2, p3); a2, b2 = m(a1, b1), m(b1, c1); mid = m(a2, b2)
                nc.append(['C', [a1, a2, mid]]); nc.append(['C', [b2, c1, p3]])
                if (id(cur), id(p3)) in FLSEG: FLMID[id(mid)] = (cur, p3, a2, b2)
            else: nc.append([cmd, ps])
            if cmd in 'LC': cur = ps[-1]
        out.append(nc)
    return out, mk

def g23(d, ch, w, low, mask=None):
    cs = parse(d)
    FLK[0] = FLARE_KX_CAP if unicodedata.normalize('NFD', ch)[0].isupper() else FLARE_KX
    nf = g3(cs) if unicodedata.category(ch)[0] == 'L' or ch in LIG else 0
    if unicodedata.normalize('NFD', ch)[0].isupper(): nf += g3b(cs)   # loe đầu tay chỉ cho chữ HOA (m n: đầu cờ x-height không phải tay)
    nt = 0
    if unicodedata.category(ch)[0] == 'L' or ch in LIG:
        NOSPLIT[0] = unicodedata.normalize('NFD', ch)[0] in 'aªnmhurµsS$eæœ'   # e: chia cung làm gợn đuôi e (designer 20/11)      # a; vòm n m h u r: chia cung làm lòng vòm nhọn, lệch (designer 20/11)
        NOSPLIT[0] = True                                         # luật mới: không chia cung (nét cong làm mảnh bằng biến đổi lòng)
        cs, mask = split_curves(cs, mask)
        top = (OVT + D if ch in low else 712.0) + 3
        skip = {i for i, c in enumerate(cs) if min(y for _, y in pts_of(c)) > top or max(y for _, y in pts_of(c)) < -150}
        fixed = arch_thin(cs, w) if unicodedata.normalize('NFD', ch)[0] in ARCH else frozenset()
        if unicodedata.normalize('NFD', ch)[0] == 'Q':                  # Q: lòng góc dưới-phải (đuôi ăn vào) giữ nguyên — không khấc
            c_ = _counter(cs)
            if c_ is not None:
                P_ = polys([c_])[0]; cx_ = sum(p[0] for p in P_)/len(P_); cy_ = sum(p[1] for p in P_)/len(P_)
                fixed = set(fixed) | {id(p) for p in pts_of(c_) if p[0] > cx_ and p[1] < cy_ + 40}
        nt = g2(cs, w, skip, fixed=fixed)
    return fmt(cs), nf, nt, mask

# ---------- G5 đầu t vát (designer 20/11, hình phác: "đầu chữ t đổi thành kiểu này cho golden") ----------
# Đầu t = tam giác vuông: mép phải thân đi thẳng lên đỉnh; cạnh vát từ đỉnh xuống mặt trên thanh ngang, chạm thanh tại điểm cách
# mép trái thân 0.625 × phần thanh thò trái (hình phác: 45 / 120 px tính từ đầu thanh); đỉnh cao hơn mặt thanh 1.03 × bề ngang
# thân (185 / 180 px). Áp cho t và chữ ghép có t (ft tf tt) — sửa trực tiếp contour (giữ cấu trúc chung Regular / Bold).
T_TOP_K, T_FOOT_K = 1.03, 0.625
def t_head(cs, overhang):
    n_ = 0
    for ci, c in enumerate(cs):
        S_ = segs(c); n = len(S_)
        if n < 6: continue
        bt = None
        for i in range(n):
            k, q = S_[i]
            if k == 'C' or abs(q[0][1] - q[1][1]) > 0.5 or math.dist(q[0], q[1]) < 50 or q[0][1] < OVT + D + 40: continue
            if q[0][0] < q[1][0]: continue                                  # mặt đỉnh đi ngược chiều (phải → trái) như contour gốc
            # lùi tới đoạn bắt đầu ở mặt thanh (phía thân phải), tiến tới đoạn kết thúc ở mặt thanh (phía thân trái)
            ir = i
            while S_[ir % n][1][0][1] > OVT + D + 2: ir -= 1
            il = i
            while S_[il % n][1][-1][1] > OVT + D + 2: il += 1
            Pr, Pl = S_[ir % n][1][0], S_[il % n][1][-1]
            bt = (Pr[1] + Pl[1])/2; sr, sl = Pr[0], Pl[0]
            top = bt + T_TOP_K*(sr - sl); xs = sl - T_FOOT_K*overhang
            nxt = S_[(il + 1) % n]
            new = [('L', [[sr, bt], [sr, top]]), ('L', [[sr, top], [xs, bt]])]
            rest = [S_[(il + 1 + j) % n] for j in range(n - (il - ir) - 1)]
            rest[0] = (rest[0][0], [[xs, bt]] + rest[0][1][1:])
            seq = new + rest                                                # bắt đầu ở (sr, bt)
            seq[-1] = (seq[-1][0], seq[-1][1][:-1] + [[sr, bt]])
            nc = [['M', [[sr, bt]]]] + [[('C' if k_ == 'C' else 'L'), q_[1:]] for k_, q_ in seq if not (k_ == 'Z')] + [['Z', []]]
            cs[ci] = nc; n_ += 1
            break
    return n_
OVH = {'Regular': 67.9, 'Bold': 67.9}     # phần thanh t thò trái thân (AnNam Serif, cả hai weight) — chữ ghép dùng chung
TCH = {'t', '\ue000', '\ue001', '\ue002'}

# ---------- G4 v x y rộng hơn ----------
WIDE = {'v': 1.08, 'x': 1.08, 'y': 1.08}     # designer 20/11: "tăng bề ngang các chữ v, y, x" — × 535/495 (giữ góc chéo như AnNam Serif)
def g4(d, ch, w):
    b = unicodedata.normalize('NFD', ch)[0]
    if b not in WIDE: return d
    k = WIDE[b]; cs = parse(d)
    body = [c for c in cs if min(y for _, y in pts_of(c)) <= OVT + D + 3]      # dấu giữ nguyên hình, chỉ dời theo tâm
    xs = [x for c in body for x, _ in pts_of(c)]; cx = (min(xs) + max(xs))/2
    for c in cs:
        if c in body:
            for p in pts_of(c): p[0] = cx + (p[0] - cx)*k
    g2(cs, w, {i for i, c in enumerate(cs) if c not in body}, ratio=1/k)     # nét giữ bề dày như trước khi giãn
    return fmt(cs)

# ---------- G6 vòng o O mảnh hơn (designer 20/11: "làm vòng o O mảnh hơn nữa") ----------
# Lòng (contour trong lớn nhất) giãn theo TRỤC DÀI của chính nó quanh tâm: chỗ mảnh của vòng nằm ở hai đầu trục dài lòng nghiêng
# → mảnh đúng chỗ; góc nghiêng, nét nhấn, bóng ngoài giữ. Hệ số giải theo o / O (nét mảnh = THIN_R × AnNam Serif), áp cùng hệ số
# cho chữ cùng gốc (ó ò ỏ õ ọ ô … ơ Ơ).
RING = {'o': 'o', 'O': 'O', 'ơ': 'o', 'Ơ': 'O', 'Q': 'Q'}   # Q: lòng có đuôi ăn vào — vùng đuôi giữ nguyên (ring_scale tail)
RINGK = {}
LINE_T = {'Regular': 34.0, 'Bold': 34.0*1.3}    # G87 · S79 (designer 23/11 "ok 28"): nét mảnh THẲNG (G8 đoạn thẳng, thanh, nối) giữ 34
RING_T = {'Regular': 28.0, 'Bold': 28.0*1.3}   # G87 · S78 designer 23/11 "mảnh hơn đồng loạt … bold không tăng" (trước 34 / 42) · S72 (designer 22/11 "làm mỏng các nét mỏng của golden đồng loạt … khi bold lên thì nét mỏng tăng ít thôi", chọn 34 → 42; trước 42 / 56.5 = Serif) · designer 20/11 "các nét mỏng của Golden đưa về bằng với nét mỏng của Serif" (trước 32 / 44)   # designer 20/11 "tại sao nó không bằng nhau": MỘT nét mảnh tuyệt đối cho mọi vòng (o O ơ Ơ …)
                                           # — không theo tỉ lệ AnNam Serif (o 42 / O 34 ở bản gốc vốn lệch). M / SB nội suy.
def _counter(cs):
    ar = lambda c: 0.5*sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(polys([c])[0], polys([c])[0][1:] + polys([c])[0][:1]))
    A0 = ar(cs[0]); inn = [c for c in cs[1:] if ar(c)*A0 < 0 and sum(1 for k, _ in c if k == 'C') >= 4]
    return max(inn, key=lambda c: abs(ar(c))) if inn else None
def ring_scale(d, k, tail=False):
    """tail (Q): điểm lòng ở góc dưới-phải (đuôi ăn vào) giữ nguyên, độ giãn tăng dần theo khoảng cách tới vùng đó (120 u)"""
    cs = parse(d); c = _counter(cs)
    if c is None or abs(k - 1) < 1e-6: return d
    P = polys([c])[0]; n = len(P); cx = sum(p[0] for p in P)/n; cy = sum(p[1] for p in P)/n
    sxx = sum((p[0] - cx)**2 for p in P); syy = sum((p[1] - cy)**2 for p in P); sxy = sum((p[0] - cx)*(p[1] - cy) for p in P)
    th = 0.5*math.atan2(2*sxy, sxx - syy); u = (math.cos(th), math.sin(th))          # trục dài
    pts = pts_of(c)
    prot = [p for p in pts if p[0] > cx and p[1] < cy + 40] if tail is True else []
    if tail == 'stem':                                          # b d p q: mép thân thẳng của lòng giữ nguyên
        S_ = segs(c); prot = [q_ for k_, sg in S_ if k_ != 'C' for q_ in sg]
    for p in pts:
        wgt = 1.0
        if prot: wgt = 0.0 if any(p is q for q in prot) else min(1.0, min(math.dist(p, q) for q in prot)/120)
        t = (p[0] - cx)*u[0] + (p[1] - cy)*u[1]; p[0] += wgt*(k - 1)*t*u[0]; p[1] += wgt*(k - 1)*t*u[1]
    return fmt(cs)
BOWL = set('bdpq')                 # lòng có mép thân thẳng: ring_scale(tail='stem')
def solve_ring(d0, d, w, tail=False):
    k = 1.0
    for _ in range(3):                                         # lặp: đo lại sau khi giãn (chỗ mảnh dịch theo trục)
        k *= _solve_ring1(d0, ring_scale(d, k, tail), w)
    return k
def _solve_ring1(d0, d, w):
    """k = 1 + Δ / a: Δ = nét mảnh hiện tại − RING_T (âm → lòng ngắn lại, nét dày lên), a = bán trục dài lòng"""
    sys.path.insert(0, os.path.join(HERE, '..')); import stroke_balance as SB
    tgt = RING_T[w]; cur = SB.measure([d])[0]
    c = _counter(parse(d)); P = polys([c])[0]; n = len(P); cx = sum(p[0] for p in P)/n; cy = sum(p[1] for p in P)/n
    sxx = sum((p[0] - cx)**2 for p in P); syy = sum((p[1] - cy)**2 for p in P); sxy = sum((p[0] - cx)*(p[1] - cy) for p in P)
    th = 0.5*math.atan2(2*sxy, sxx - syy); u = (math.cos(th), math.sin(th))
    a_ = max(abs((p[0] - cx)*u[0] + (p[1] - cy)*u[1]) for p in P)
    return 1 + (cur - tgt)/a_

# ---------- G7 s S nét mảnh theo chuẩn vòng (designer 20/11: "kiểm tra lại nét mỏng nhất của s") ----------
SFAM = set('sS')
# G7 s S (luật mới): mép lòng trên / dưới là chuỗi điểm neo lõm nối từ đầu nét về sống. Mỗi lòng kéo dãn theo chiều đứng, tuyến tính
# theo độ cao tính từ điểm neo chân chuỗi (đứng yên): y' = y ± δ·(y − y_chân)/(y_đỉnh − y_chân) — phép affine nên mép lòng giữ trơn,
# không có điểm neo bị đẩy riêng (lối cũ dời từng điểm neo → lòng gãy góc). δ = bề dày đỉnh lòng − chuẩn, lặp 4 lượt.
def _s_chains(cs, pr):
    import stroke_balance as SB
    sm = {(gi, i) for gi, i, _ in SB.nodes(cs)}; side = {(p[1], p[2]): p for p in pr}; out = []
    for gi, g in enumerate(cs):
        n = len(g)
        for k in range(n):
            if (gi, k) in sm: continue                                            # góc đầu nét; chuỗi lõm đi lùi hoặc tiến
            for st in (-1, 1):
                ch = []; m = (k + st) % n
                while (gi, m) in sm and (gi, m) in side and side[(gi, m)][5] >= 0.5 and len(ch) < n:
                    ch.append(m); m = (m + st) % n
                if len(ch) >= 2 and (gi, m) in sm: out.append((gi, k, ch, m))   # (contour, góc đầu nét, chuỗi lõm, nút chân)
    return out
def s_thin(d, w):
    sys.path.insert(0, os.path.join(HERE, '..')); import stroke_balance as SB
    tgt = RING_T[w]
    for _ in range(4):
        cs = SB.contours(d); pr = SB.probe([d]); P = {(p[1], p[2]): p for p in pr}; done = True
        for gi, k, ch, m0 in _s_chains(cs, pr):
            g = cs[gi]; n = len(g); ys = g[m0][-1][1]
            ext = max(ch, key=lambda m: abs(g[m][-1][1] - ys)); yt = g[ext][-1][1]
            if abs(yt - ys) < 40: continue
            dlt = P[(gi, ext)][4] - tgt
            if abs(dlt) < 0.5: continue
            done = False; sg = 1 if yt > ys else -1
            f = lambda y: y + sg*dlt*max(0.0, (y - ys)*sg)/abs(yt - ys)
            pts = []
            for m in ch:                                     # nút + hai tay của nó
                A, B = g[m], g[(m + 1) % n]
                pts += ([A[3], A[4]] if A[0] == 'C' else [A[2]]) + ([B[1], B[2]] if B[0] == 'C' else [B[1]])
            for q in {id(q): q for q in pts}.values(): q[1] = f(q[1])
        d = SB.to_d(cs)
        if done: break
    return d

# ---------- G10 nét mảnh cong của mọi lòng còn lại (B D P R b d p q a g C G c U J …): kéo dãn chuỗi cung lõm theo chiều đứng ----------
# Luật mới (designer 20/11 "đồng bộ tất cả"): nét cong chỉ làm mảnh bằng biến đổi lòng. Mỗi chuỗi điểm neo TRƠN liên tiếp trên mép lòng
# (nằm giữa hai góc, hoặc trọn một lòng kín toàn cung) có điểm cao nhất T / thấp nhất B. Nếu bề dày tại đó là nét mảnh (≤ 1.7 × chuẩn),
# nửa trên chuỗi kéo lên δT tuyến tính theo độ cao từ y_giữa (affine → mép trơn), nửa dưới kéo xuống δB. Góc đầu chuỗi nằm trên đoạn
# thẳng đứng thì trượt theo đoạn đó; góc khác (thanh ngang, đầu nét) đứng yên và làm mốc cho độ dốc. Lặp 3 lượt (đo lại).
G10_SKIP = set('oOQsSeæœijlfrtITı\u0237')
def _g10_chains(cs):
    import stroke_balance as SB
    sm = {(gi, i) for gi, i, _ in SB.nodes(cs)}; out = []
    for gi, g in enumerate(cs):
        n = len(g); cor = [m for m in range(n) if (gi, m) not in sm]
        if not cor:
            out.append((gi, list(range(n)), None, None)); continue
        for a_, b_ in zip(cor, cor[1:] + [cor[0] + n]):
            ch = [m % n for m in range(a_ + 1, b_)]
            if len(ch) >= 1: out.append((gi, ch, a_ % n, b_ % n))
    return out
def g10(d, w, tgt=None):
    sys.path.insert(0, os.path.join(HERE, '..')); import stroke_balance as SB
    tgt = RING_T[w] if tgt is None else tgt
    for _ in range(3):
        cs = SB.contours(d); pr = SB.probe([d]); P = {(p[1], p[2]): p for p in pr}; moved = False
        polys_ = SB.mask_paths([d])[2]
        G_bz = lambda sg, t: bz(sg[1], sg[2], sg[3], sg[4], t)
        def _area(g):
            pl = [sg[-1] for sg in g]; return 0.5*sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(pl, pl[1:] + pl[:1]))
        ars = [_area(g) for g in cs]; big = max(range(len(cs)), key=lambda i: abs(ars[i])) if cs else 0
        hole = [ars[i]*ars[big] < 0 for i in range(len(cs))]     # contour lỗ = lòng kín
        for gi, ch, e0, e1 in _g10_chains(cs):
            g = cs[gi]; n = len(g); Y = lambda m: g[m][-1][1]
            def slide(e):                                         # góc trượt được khi đoạn thẳng kề nó gần đứng
                if e is None: return True
                for sg in (g[e], g[(e + 1) % n]):
                    if sg[0] == 'L':
                        dx, dy = sg[2][0] - sg[1][0], sg[2][1] - sg[1][1]
                        if abs(dy) > 1 and abs(dx/dy) < 0.2: return True
                return False
            sd = [P[(gi, m)][5] for m in ch if (gi, m) in P]
            if not sd or sum(sd)/len(sd) < 0.5: continue          # chỉ mép LÒNG (lõm); mép ngoài lồi giữ nguyên
            segs_ch = sorted({m for m in ch} | {(m + 1) % n for m in ch} | ({(e0 + 1) % n} if e0 is not None else set()))
            yall = [Y(m) for m in ch] + [Y(e) for e in (e0, e1) if e is not None]
            ym_ = (max(yall) + min(yall))/2
            top, bot = [], []                                     # lấy mẫu dày dọc các cung của chuỗi, chỗ tiếp tuyến gần ngang
            for j in segs_ch:
                sg = g[j]
                if sg[0] != 'C': continue
                for k in range(1, 20):
                    t_ = k/20; q = G_bz(sg, t_); q2 = G_bz(sg, t_ + 0.01)
                    L_ = math.hypot(q2[0] - q[0], q2[1] - q[1])
                    if L_ < 1e-9: continue
                    nv = (-(q2[1] - q[1])/L_, (q2[0] - q[0])/L_)          # pháp tuyến về phía mực
                    if not SB.inside((q[0] + 3*nv[0], q[1] + 3*nv[1]), polys_): nv = (-nv[0], -nv[1])
                    if not SB.inside((q[0] + 3*nv[0], q[1] + 3*nv[1]), polys_) or abs(nv[1]) < 0.3: continue
                    h = SB.ray(q, nv, polys_)
                    if not h or h > 400: continue
                    (top if q[1] > ym_ else bot).append((h/abs(nv[1]), 1 if nv[1] > 0 else -1, q[1], abs(nv[1]), q[0]))   # bề dày quy về độ dời đứng
            if not top and not bot: continue
            ym = ym_; yT = max([max(yall)] + [x[2] for x in top]); yB = min([min(yall)] + [x[2] for x in bot])
            fixed_e = [tuple(g[e][-1][:2]) for e in (e0, e1) if e is not None and not slide(e)]
            fixed_y = [Y(e) for e in (e0, e1) if e is not None and not slide(e)]
            lo_t = max([ym] + [y for y in fixed_y if ym <= y < yT]); hi_b = min([ym] + [y for y in fixed_y if yB < y <= ym])
            rT = lambda y: max(0.0, (y - lo_t)/max(1.0, yT - lo_t))      # không cắt ở 1: tay nắm vượt đỉnh / đáy cùng một phép affine
            rB = lambda y: max(0.0, (hi_b - y)/max(1.0, hi_b - yB))
            # δ lớn nhất sao cho mọi mẫu sau khi kéo (dày − δ·dốc) vẫn ≥ chuẩn; mẫu giới hạn chạm đúng chuẩn
            def delta(smp, r):
                amin = 0.3 if hole[gi] else 0.937                 # lòng hở: chỉ mẫu tiếp tuyến gần ngang (≤ 20°) — vai / đầu nét mảnh chủ ý không giới hạn
                ds = [(h - tgt/an)/r(y) for h, _, y, an, x in smp if r(y) > 0.15 and an >= amin and 0.5*tgt <= h*an <= 1.8*max(tgt, SER_T[w])
                      and all(math.dist((x, y), fe) > 90 for fe in fixed_e)]   # < ½ chuẩn: mũi; gần đầu nét cắt (90 u): độ thuôn chủ ý
                return max(-0.4*tgt, min(ds)) if ds else 0.0                     # âm: nét đang mảnh hơn chuẩn → lòng co lại (dày lên)
            dT, dB = delta(top, rT), delta(bot, rB)
            if not hole[gi]: dT, dB = max(0.0, dT), max(0.0, dB)  # lòng hở (C c n u J…): chỉ kéo mảnh — đầu nét / vai mảnh là chủ ý
            sT = top[0][1] if top else 1; sB = bot[0][1] if bot else -1
            if abs(dT) < 0.5 and abs(dB) < 0.5: continue
            def f(y):
                if y > lo_t: return y + sT*dT*rT(y)
                if y < hi_b: return y + sB*dB*rB(y)
                return y
            pts = []
            for m in ch:
                A, Bs = g[m], g[(m + 1) % n]
                pts += ([A[3], A[4]] if A[0] == 'C' else [A[2]]) + ([Bs[1], Bs[2]] if Bs[0] == 'C' else [Bs[1]])
            for e in (e0, e1):
                if e is not None and slide(e):                    # góc trượt: dời cả tay nắm kề nó (cung không bị uốn ngược)
                    A, Bs = g[e], g[(e + 1) % n]; pts += [A[-1], Bs[1]] + ([A[3]] if A[0] == 'C' else []) + ([Bs[2]] if Bs[0] == 'C' else [])
            for q in {id(q): q for q in pts}.values(): q[1] = f(q[1])
            moved = True
        d = SB.to_d(cs)
        if not moved: break
    return d

# ---------- G11 thanh T: mép dưới thanh là cung loe chạy vào thân (không có đoạn thẳng) — designer 20/11 "thanh ngang của T sao lại
# dày hơn của các chữ khác". Điểm nối cung–thân (tiếp tuyến ngang, thân đứng) dời đứng δ = bề dày thanh (tia đứng tới mép trên) − chuẩn
# nét mảnh; tay nắm kề nó dời cùng (giữ ngang → cung trơn); đầu nhọn loe đứng yên.
TBAR = set()                   # S83: T nay có thanh thẳng (G26 móc = móc E) → G8 lo bề dày thanh; G11 không còn dùng
DIAG_K = 1.0                   # chuẩn nét CHÉO = DIAG_K × chuẩn nét mảnh (hiệu chỉnh quang học; designer "nét xéo của golden mỏng quá")
BAR_K = 0.80                   # designer 20/11 chọn k 0.88, giữ (quyết định cuối: "giữ nét ngang 0.88 như cũ") ("nét ngang F L T E Z dầy hơn nét còn lại") — chuẩn nét NGANG = BAR_K × chuẩn nét mảnh (hiệu chỉnh quang học) · 26/11: "nét ngang mỏng của Z E vẫn đậm hơn nét mỏng A N" → 0.80 (29.9 → 27.2)
def bar_thin(d, w, tgt=None):
    tgt = (LINE_T.get(w, RING_T[w]) if tgt is None else tgt)*BAR_K        # thanh = đoạn THẲNG (S79)
    cs = parse(d); P = polys(cs); n_ = 0
    for c in cs:
        S_ = segs(c); n = len(S_)
        for i in range(n):
            a, b = S_[i - 1], S_[i]
            node = b[1][0]
            if node[1] < 500: continue
            for cv, ln, hd in ((a, b, a[1][2] if a[0] == 'C' else None), (b, a, b[1][1] if b[0] == 'C' else None)):
                if cv[0] != 'C' or ln[0] == 'C' or hd is None: continue
                q = ln[1]
                if abs(q[0][0] - q[1][0]) > 0.5 or abs(hd[1] - node[1]) > 0.5: continue      # thân đứng + tiếp tuyến ngang tại điểm nối
                h = ray((node[0] + (3 if hd[0] < node[0] else -3)*-1, node[1]), (0, 1), P)
                if not h or h[0] > 2*tgt + 40: continue
                dl = h[0] - tgt
                if abs(dl) < 0.5: continue
                node[1] += dl; hd[1] += dl; n_ += 1
    return fmt(cs), n_

# ---------- G13 tay loe đầu thanh dài bằng nhau (designer 20/11 "phần loe của T và E đang không bằng nhau. Lẽ ra nó phải bằng nhau") ----------
# Mép cắt đứng ở đầu tay (gốc trên đường kẻ 0 / 700, dài 20–250) — độ sâu loe — đặt đúng ARM_D[w] cho MỌI tay (E F L T Z, phần E của Æ Œ):
# đầu mũi dời tới đường kẻ ∓ ARM_D; chuỗi cung loe (từ mũi tới tiếp tuyến ngang ở mép thanh, y = Y0) giãn đứng affine quanh Y0.
ARMD = set('EFLTZÆŒ')
ARM_D = {'Regular': 114.0, 'Bold': 148.0}          # Golden: theo T (tay thuần, nhận đủ G3b ×1.4); AnNam Serif đặt lại 94 / 122 (bản vẽ gốc)
def arm_depth(d, w):
    cs = parse(d); Dd = ARM_D[w]; n_ = 0
    for c in cs:
        S_ = segs(c); n = len(S_)
        for i in range(n):
            k, q = S_[i]
            if k == 'C' or abs(q[0][0] - q[1][0]) > 0.5: continue
            for g_ in (700.0, 0.0):
                ends = [p for p in q if abs(p[1] - g_) < 2.5]
                if len(ends) != 1: continue
                root = ends[0]; tip = q[1] if root is q[0] else q[0]
                old = abs(tip[1] - g_)
                if not (20 <= old <= 250) or abs(old - Dd) < 0.5: continue
                fwd = tip is q[1]                                   # chuỗi cung nối tiếp từ mũi
                j = (i + 1) % n if fwd else (i - 1) % n; chain = []
                while S_[j][0] == 'C' and len(chain) < 4:
                    chain.append(S_[j]); t = tan_end(*S_[j], not fwd)
                    if t and abs(t[1]) < 0.06: break
                    j = (j + 1) % n if fwd else (j - 1) % n
                else: continue
                if not chain: continue
                endp = chain[-1][1][3] if fwd else chain[-1][1][0]; Y0 = endp[1]
                sgn = -1 if g_ > 300 else 1                          # mũi nằm dưới đường 700 / trên đường 0
                dold = abs(tip[1] - Y0); dnew = abs((g_ + sgn*Dd) - Y0)
                if dold < 5: continue
                kf = dnew/dold; mv = []
                for _, cq in chain:
                    for p_ in cq:
                        if p_ is endp or any(p_ is m for m in mv): continue
                        mv.append(p_)
                hfar = chain[-1][1][2] if fwd else chain[-1][1][1]
                for p_ in mv:
                    if p_ is hfar: continue
                    p_[1] = Y0 + (p_[1] - Y0)*kf
                tip[1] = g_ + sgn*Dd; n_ += 1
    return fmt(cs), n_

# ---------- G14 chân l = chân t (designer 20/11 "dùng chân chữ t cho chân chữ l" — chỉ Golden) ----------
# Hai thân cùng bề dày → ghép: phần trên l (loe đỉnh + mép trái tới y = đầu cung móc t) + thân dưới & móc chân của t dời ngang cho trùng
# mép trái thân l + mép phải đi thẳng lên loe đỉnh l. Cấu trúc như nhau ở Regular / Bold → nội suy được.
def l_from_t(dl, dt):
    L = SB_contours(dl)[0]; T = SB_contours(dt)[0]
    if len(L) != 8: return dl                                    # l đã mang chân t (AnNam Serif đã ghép) — giữ nguyên
    vert = lambda sg: sg[0] == 'L' and abs(sg[1][0] - sg[2][0]) < 0.5
    r = next(i for i, sg in enumerate(L) if vert(sg) and sg[1][1] < 250 and sg[2][1] > 500)      # mép phải thân l (đi lên)
    k = next(i for i, sg in enumerate(L) if vert(sg) and sg[1][1] > 500 and sg[2][1] < 250)      # mép trái thân l (đi xuống)
    i0 = next(i for i, sg in enumerate(T) if vert(sg) and sg[1][1] > 300 and sg[2][1] < 250)     # mép trái thân t xuống tới móc
    j = i0 + 1
    while T[j][-1][1] < 300: j += 1                                # móc chân + mép phải thân t lên tới mặt dưới thanh
    xl = L[k][1][0]; dx = xl - T[i0][1][0]; y0 = T[i0][2][1]
    sh = lambda p: [p[0] + dx, p[1]]
    out = [list(map(lambda v: v if isinstance(v, str) else list(v), sg)) for sg in L[r + 1:k]]
    out.append(['L', list(L[k][1]), [xl, y0]])
    for sg in T[i0 + 1:j + 1]: out.append([sg[0]] + [sh(p) for p in sg[1:]])
    out.append(['L', list(out[-1][-1]), list(L[r + 1][1])])
    return SB_to_d([out])
def SB_contours(d):
    sys.path.insert(0, os.path.join(HERE, '..')); import stroke_balance as SB; return SB.contours(d)
def SB_to_d(cs):
    sys.path.insert(0, os.path.join(HERE, '..')); import stroke_balance as SB; return SB.to_d(cs)

# ---------- G15 thanh t hai bên thân mảnh đều (designer 20/11 "t thường gạch ngang 2 bên không mỏng đều nhau" — Golden) ----------
# Đầu t Golden: mép trên phần thanh bên trái là nét chéo của đầu t (không có mép song song) → G8 không làm mảnh được. Mép dưới mọi đoạn
# thanh (đoạn ngang 430–530, dài > 20) đặt về CÙNG độ cao = mép dưới cao nhất (phần thanh bên phải, đã đúng chuẩn); góc trượt trên mép đứng.
def tbar_eq(d):
    cs = parse(d); ls = []
    for c in cs:
        for k_, q in segs(c):
            if k_ == 'L' and abs(q[0][1] - q[1][1]) < 0.5 and 430 < q[0][1] < 530 and abs(q[0][0] - q[1][0]) > 20: ls.append(q)
    if len(ls) < 2: return d
    y = max(q[0][1] for q in ls)
    for q in ls:
        for p_ in q: p_[1] = y
    return fmt(cs)

# ---------- G8 đồng bộ nét mảnh mọi chữ (designer 20/11: "kiểm tra đồng bộ hết độ dày các nét mỏng") ----------
# Sau các luật trên, nét mảnh từng chữ gốc (Regular, Bold) đo lại; nét mảnh (≤ 1.4 × chuẩn) nhân thêm hệ số r = chuẩn / đo (lặp 3
# lượt, giới hạn 0.7–1.4) theo đúng luật G2 (mép lòng của cung, hai mép của đoạn thẳng). Chuẩn = RING_T (32 / 45). Chữ có dấu dùng r
# của chữ gốc. Bỏ qua chữ không có nét mảnh (i j l f r t I) — đo của chúng là thân.
NOHAIR = set('ijlfrtITı\u0237')
G8R = {}
def g8_apply(d, ch, w, r, low, xtop=None, abs_t=None):
    cs = parse(d)
    top = ((OVT + D if xtop is None else xtop) if ch in low else 712.0) + 3
    skip = {i for i, c in enumerate(cs) if min(y for _, y in pts_of(c)) > top or max(y for _, y in pts_of(c)) < -150}
    fixed = frozenset()
    if unicodedata.normalize('NFD', ch)[0] == 'Q':
        c_ = _counter(cs)
        if c_ is not None:
            P_ = polys([c_])[0]; cx_ = sum(p[0] for p in P_)/len(P_); cy_ = sum(p[1] for p in P_)/len(P_)
            fixed = {id(p) for p in pts_of(c_) if p[0] > cx_ and p[1] < cy_ + 40}
    old = NOSPLIT[0]; NOSPLIT[0] = True
    g2(cs, w, skip, fixed=fixed, thin=r, abs_t=abs_t)
    NOSPLIT[0] = old
    return fmt(cs)
def g8_solve(d, ch, w, low, xtop=None):
    """G8 tuyệt đối (S52, designer "thanh ngang của T sao lại dày hơn"): mỗi đoạn thẳng nét mảnh tự về đúng chuẩn RING_T — không còn
    một hệ số chung cho cả chữ (hệ số chung làm thanh P mảnh quá khi cung của nó mảnh hơn). 2 lượt (đo lại sau khi dời)."""
    cur = d
    for _ in range(2): cur = g8_apply(cur, ch, w, 1.0, low, xtop, abs_t=LINE_T.get(w, RING_T[w]))
    return cur, 1.0

# ---------- G19 thanh số 4: G8 làm mảnh phần thanh bên trái thân (đáy 167 → 183 Regular) nhưng phần bên phải thân (dưới cung loe)
# giữ / dời khác → đáy hai bên lệch nhau (Regular 10 u, Bold 14 u) và phần phải dày 36 / 54. Luật: đáy phần phải = đáy phần trái; mép trên
# phần phải (cung loe, cả điểm đầu cung ở thân) hạ xuống bằng mép trên phần trái (= đáy lòng tam giác) → thanh một khối, dày chuẩn hai bên.
def bar4(d):
    cs = parse(d)
    if len(cs) < 2: return d
    c0 = cs[0]; P = pts_of(c0)
    hs = []                                                       # đoạn ngang thấp (đáy thanh)
    prev = None
    for k, ps in c0:
        if k == 'L' and prev is not None and abs(ps[0][1] - prev[1]) < 0.01 and 100 < ps[0][1] < 320 and abs(ps[0][0] - prev[0]) > 40: hs.append((prev, ps[0]))
        if ps: prev = ps[-1]
    if len(hs) != 2: return d
    (a1, b1), (a2, b2) = sorted(hs, key=lambda h: -max(h[0][0], h[1][0]))   # phải, trái
    yl = a2[1]; ytop = min(p[1] for p in pts_of(cs[1]))
    xs = min(a1[0], b1[0])                                        # mép phải thân
    for p in (a1, b1): p[1] = yl
    top = [p for p in P if p[0] >= xs - 0.01 and p[1] > ytop + 0.5 and p[1] < 320 and p[0] <= max(a1[0], b1[0]) + 0.01 and p not in (a1, b1)]
    if not top: return fmt(cs)
    y0 = min(p[1] for p in top if abs(p[0] - xs) < 0.01) if any(abs(p[0] - xs) < 0.01 for p in top) else None
    if y0 is None: return fmt(cs)
    dl = y0 - ytop; done = set()
    for p in top:
        if id(p) in done: continue
        done.add(id(p)); p[1] -= dl
    return fmt(cs)

# ---------- G20 nét mảnh bụng D P B R (designer 23/11 "chữ D và P nét mỏng vẫn chưa đủ mỏng như O"): tại chỗ giao thân nét mảnh đúng
# chuẩn nhưng mép lòng rời tiếp tuyến ngang ngay → nét dày nhanh (Serif D: 42 → 46 ở 80 u, 57 ở 140 u). Luật: kéo dài tay nắm ngang của lòng
# tại mép trong thân (cùng hệ số s cho mọi tay trong chữ) tới khi nét mảnh đo trục giữa (stroke_balance, bỏ khớp) = chuẩn như O.
STEMBOWL = set('DPBRÞ')
def _stem_handles(cs):
    hs = []
    for c in _holes(cs):
        P = pts_of(c); xm = min(p[0] for p in P)
        prev = None
        for k, ps in c:
            if k == 'C':
                a, b, e = ps
                if prev is not None and abs(prev[0] - xm) < 0.6 and abs(a[1] - prev[1]) < 0.6 + 0.05*abs(a[0] - prev[0]) and a[0] > prev[0] + 1: hs.append((prev, a, b))   # tay ra khỏi nút ở thân
                if abs(e[0] - xm) < 0.6 and abs(b[1] - e[1]) < 0.6 + 0.05*abs(b[0] - e[0]) and b[0] > e[0] + 1: hs.append((e, b, a))                              # tay vào nút ở thân
            if ps: prev = ps[-1]
    return hs
def _vthick(cs, x, ytop):
    ys = []
    for P in polys(cs):
        for i in range(len(P)):
            (x1, y1), (x2, y2) = P[i - 1], P[i]
            if (x1 <= x) != (x2 <= x): ys.append(y1 + (x - x1)*(y2 - y1)/(x2 - x1))
    ys = sorted(y for y in ys if y > ytop - 200)
    return ys[-1] - ys[-2] if len(ys) >= 2 else None
def stem_bowl(d, tgt, k=1.15):
    """nét mảnh trên của bụng, đo đứng tại cuối đoạn phẳng mép ngoài (nơi bụng bắt đầu cong) ≤ k × chuẩn (O tăng ~15 % ở cùng độ xa vùng mảnh)"""
    cs = parse(d); hs = _stem_handles(cs)
    if not hs: return d, 1.0
    outer = cs[0]; P0 = [ps[-1] for k_, ps in outer if ps]; ymax = max(p[1] for p in P0)      # nút trên đường (bỏ tay nắm)
    xf = max(p[0] for p in P0 if abs(p[1] - ymax) < 0.5)
    base = [(n, h, o, h[0] - n[0]) for n, h, o in hs]
    def at(s_):
        for n, h, o, L in base: h[0] = n[0] + L*s_
    smax = min(2.2, min((o[0] - n[0] - 2)/L for n, h, o, L in base if L > 0))
    f = lambda s_: (at(s_), _vthick(cs, xf, ymax))[1]
    if f(1.0) is None or f(1.0) <= k*tgt: at(1.0); return fmt(cs), 1.0
    lo, hi = 1.0, max(1.0, smax)
    if f(hi) > k*tgt: return fmt(cs), hi
    for _ in range(25):
        m = (lo + hi)/2
        if f(m) > k*tgt: lo = m
        else: hi = m
    at(hi); return fmt(cs), hi

JOINT_K = 0.80                 # G20 (designer 23/11): phần nối bụng–thân D P B R = 0.65 × nét mảnh Regular, MỌI weight bằng nhau ("khi bold lên không tăng độ dày nét mỏng") · 26/11 "nét mỏng của D lại thấy mỏng hơn nét mảnh N A" → 0.80 = nét ngang (22 → 27.2)
def joint_thin(d, tgt):
    """G20: nút lòng chạm thân (tay nắm ngang) dời về phía mép ngoài / lòng kia (cùng tay nắm) → khe tại chỗ nối = tgt; cung lòng giữ nguyên
    phía xa → nét mảnh mỏng ở chỗ nối rồi cong lài ra."""
    cs = parse(d); hs = _stem_handles(cs); done = set()
    for n, h, o in hs:
        if id(n) in done: continue
        done.add(id(n))
        hole = [c for c in _holes(cs) if any(p is n for p in pts_of(c))]
        if not hole: continue
        hole = hole[0]; ys_h = [p[1] for p in polys([hole])[0]]; up = n[1] > (min(ys_h) + max(ys_h))/2
        x = n[0] + 1.0; ys = []
        for P in polys([c for c in cs if c is not hole]):
            for i in range(len(P)):
                (x1, y1), (x2, y2) = P[i - 1], P[i]
                if (x1 <= x) != (x2 <= x): ys.append(y1 + (x - x1)*(y2 - y1)/(x2 - x1))
        ys = [y for y in ys if (y > n[1] if up else y < n[1])]
        if not ys: continue
        yo = min(ys) if up else max(ys); dl = abs(yo - n[1]) - tgt
        if abs(dl) < 0.3: continue
        sg = 1 if up else -1; n[1] += sg*dl; h[1] += sg*dl
    return fmt(cs)

def seven_bar(d, tgt):
    """số 7: thanh trên dày = tgt, GIỮ mặt trên ở chiều cao hoa (G8 tự chọn mép có thể hạ mặt trên). Mép dưới thanh + vạt loe trái dời lên;
    góc trong thanh–chéo trượt dọc mép trong nét chéo."""
    cs = parse(d); c0 = cs[0]; P = pts_of(c0)
    top = max(p[1] for p in P)
    hz = [p for p in P if abs(p[1] - top) > 0.5 and p[1] > top - 160]
    ys = sorted({round(p[1], 1) for p in hz})
    if not ys: return d
    yb = max(ys, key=lambda y: sum(1 for p in hz if abs(p[1] - y) < 0.6))     # mép dưới thanh (nhiều nút nhất)
    dl = (top - yb) - tgt
    if abs(dl) < 0.3: return d
    corner = max((p for p in hz if abs(p[1] - yb) < 0.6), key=lambda p: p[0])   # góc trong thanh–chéo
    i = P.index(corner); prev = P[i - 1]                                       # nút trước = chân mép trong chéo
    done = set()
    for p in P:
        if id(p) in done or p is corner: continue
        if p[1] < top - 0.5 and p[1] > yb - 90 and p[0] < corner[0] - 1: done.add(id(p)); p[1] += dl
    y2 = corner[1] + dl
    if abs(corner[1] - prev[1]) > 1: corner[0] = prev[0] + (corner[0] - prev[0])*(y2 - prev[1])/(corner[1] - prev[1])
    corner[1] = y2
    return fmt(cs)

# ---------- G22 nét chéo mảnh trong W Bold (designer 23/11 "làm mảnh luôn nét chéo trong W Bold"): bản vẽ W Bold có nét "/" mảnh thứ nhất
# (từ đỉnh dưới trái lên giữa) phần dưới chỗ cắt nét đậm giữa dày 68 u, phần trên 33 u. Luật: hai mép nét về đúng đường của phần trên —
# mép trái = đường mép trái phần trên; mép phải = đường qua đỉnh phải trên (549, 700) và chân phải còn mặt phẳng 8 u ở đỉnh dưới.
# Góc nách (giao với mép nét đậm kề) trượt dọc mép nét đậm (giao đường). Chỉ Bold; Medium / SemiBold nội suy.
def _lx(a, b, c, d):
    """giao hai đường (a, b) và (c, d)"""
    x1, y1 = a; x2, y2 = b; x3, y3 = c; x4, y4 = d
    den = (x1 - x2)*(y3 - y4) - (y1 - y2)*(x3 - x4)
    if abs(den) < 1e-9: return None
    t = ((x1 - x3)*(y3 - y4) - (y1 - y3)*(x3 - x4))/den
    return [x1 + t*(x2 - x1), y1 + t*(y2 - y1)]
def w_thin(d, flat=8.0, t=None):
    if t is None: t = LINE_T['Bold']
    cs = parse(d); c = cs[0]
    P = [ps[-1] for k, ps in c if ps]
    near = lambda q: min(P, key=lambda p: (p[0] - q[0])**2 + (p[1] - q[1])**2)
    def at(q, tol=4):
        p = near(q); return p if (p[0] - q[0])**2 + (p[1] - q[1])**2 <= tol*tol else None
    keys = {'tl': (447, 539), 'tl2': (512, 700), 'tr': (549, 700), 'cr_up': (464, 492), 'mid_r': (555, 243), 'cr_lo': (393, 275),
            'mr_lo': (490, -11), 'r_mid': (342, 151), 'bot': (283, -11), 'botL': (260, -11), 'cl_lo': (317, 269), 'lt_in': (186, 628),
            'cl_up': (359, 371), 'mt_l': (238, 700)}
    K = {k: at(v) for k, v in keys.items()}
    if any(v is None for v in K.values()): return d
    bot = [K['botL'][0] + flat, K['bot'][1]]
    R = (bot, K['tr'][:])                                          # mép phải đích
    # S87: mép trái đích SONG SONG mép phải, cách đúng chuẩn thẳng t (trước: lấy mép trái phần trên → lệch góc, nách dày 39)
    ux, uy = K['tr'][0] - bot[0], K['tr'][1] - bot[1]; ul = math.hypot(ux, uy); ux, uy = ux/ul, uy/ul
    B = ([bot[0] - uy*t, bot[1] + ux*t], [K['tr'][0] - uy*t, K['tr'][1] + ux*t])
    i_tl = next(i for i, q in enumerate(P) if q is K['tl']); pre = P[i_tl - 1]
    K['tl'][0], K['tl'][1] = _lx(pre, K['tl'], *B)                  # nách trên: trượt theo mép phải nét đậm giữa
    K['tl2'][0], K['tl2'][1] = _lx(B[0], B[1], [0, K['tl2'][1]], [1, K['tl2'][1]])   # đầu trên: trượt theo đường cap
    new = {
        'cl_lo': _lx(K['lt_in'], K['cl_lo'], *B),                  # nách nét đậm trái
        'cl_up': _lx(K['mt_l'], K['cl_up'], *B),                   # nách nét đậm giữa (mép trái)
        'cr_lo': _lx(K['mr_lo'], K['cr_lo'], *R),                  # nách nét đậm giữa (mép dưới phải)
        'cr_up': _lx(K['mid_r'], K['cr_up'], *R),
        'r_mid': _lx(R[0], R[1], [0, K['r_mid'][1]], [1, K['r_mid'][1]]),
        'bot': bot,
    }
    if any(v is None for v in new.values()): return d
    for k, v in new.items(): K[k][0], K[k][1] = v[0], v[1]
    return fmt(cs)

# ---------- G23 số 2 (designer 23/11 "làm mảnh luôn số 2"): đế ngang (mép trên đế + loe phải) hạ xuống cho dày = chuẩn THẲNG;
# mép ngoài nét chéo kéo dài theo tiếp tuyến tới mép đế mới. Cung trên: lòng (chuỗi cung trong, trên mép phải lòng) kéo dãn đứng
# affine tới khi đỉnh cung dày = chuẩn CONG (đầu nét trái trượt theo).
def bar5_t(d5):
    """bề dày thanh trên số 5 (đo đứng ở x 300 — giữa thanh)"""
    ys = []
    for pl in polys(parse(d5)):
        for i in range(len(pl)):
            (x0, y0), (x1, y1) = pl[i], pl[(i + 1) % len(pl)]
            if (x0 - 300)*(x1 - 300) < 0: ys.append(y0 + (300 - x0)*(y1 - y0)/(x1 - x0))
    ys.sort(); return ys[-1] - ys[-2]
JT_M = 0.45
JT_S = 1.0                   # G51b trọng số độ trơn (độ cong biến thiên đều + liền độ cong ở P0)
JT_P = 1.0                   # G51b số mũ lài bề dày từ mối nối (s^JT_P)
def two_joint(d, t):
    """G51b mối nối nét chéo số 2 với đế (designer 26/11 "mối nối với thanh ngang sẽ mỏng lại bằng nét mỏng", "nó uốn theo đường
    cong mép trên"): đoạn cuối mép trong nét chéo = đường SONG SONG mép ngoài (2 cung sau góc chân trái) cách đúng t, uốn theo cung
    mép ngoài xuống tới mép trên đế; nút góc trong đặt tại giao điểm đường song song với mép trên đế, tay nắm cuối theo tiếp tuyến
    của đường song song ở đó (cung trong liền hướng với dải mảnh)"""
    cs = parse(d); c = cs[0]
    st = [None]*len(c); cur = None
    for j, (k, ps) in enumerate(c):
        st[j] = cur
        if ps: cur = ps[-1]
    i0 = next((j for j, (k, ps) in enumerate(c) if k == 'C' and j + 1 < len(c) and c[j + 1][0] == 'L'
               and abs(c[j + 1][1][0][1] - ps[-1][1]) < 0.5 and ps[-1][0] < 250 and 40 < ps[-1][1] < 250), None)
    jc = next((j for j, (k, ps) in enumerate(c) if k == 'C' and st[j] is not None and abs(st[j][0]) < 1 and abs(st[j][1]) < 1
               and ps[-1][1] > 50), None)
    if i0 is None or jc is None: return d
    def bz(p0, ps, u): return [(1-u)**3*p0[i] + 3*(1-u)**2*u*ps[0][i] + 3*(1-u)*u*u*ps[1][i] + u**3*ps[2][i] for i in (0, 1)]
    samp = [bz(st[jc], c[jc][1], u/400) for u in range(401)] + [bz(st[jc + 1], c[jc + 1][1], u/400) for u in range(1, 401)]
    N = c[i0][1][2]; yb = N[1]
    off = []                                                         # đường song song: pháp tuyến về phía mực (phải-dưới của mép ngoài đi lên)
    for a_, b_ in zip(samp, samp[1:]):
        tx, ty = b_[0] - a_[0], b_[1] - a_[1]; L = math.hypot(tx, ty)
        if L < 1e-6: continue
        tx, ty = tx/L, ty/L; off.append(((a_[0] + ty*t, a_[1] - tx*t), (tx, ty)))
    hit = None
    for (p1, u1), (p2, _) in zip(off, off[1:]):
        if (p1[1] - yb)*(p2[1] - yb) <= 0 and p2[1] != p1[1]:
            f = (yb - p1[1])/(p2[1] - p1[1]); hit = ([p1[0] + f*(p2[0] - p1[0]), yb], u1); break
    if hit is None or hit[0][0] >= N[0]: return d
    (hx, hy), (ux, uy) = hit
    P0 = st[i0]; h1 = c[i0][1][0]
    # MỘT cung liền từ P0 (giữ hướng cung cũ) tới điểm chạm đế: bám đường mép trong MỤC TIÊU = mép ngoài + pháp tuyến × w(s),
    # w lài dần từ t (ở đế) lên bề dày cũ ở P0 theo s^JT_P (designer 26/11 "độ dày từ mối nối lài ra chứ không tăng đột ngột");
    # tay nắm (hướng cố định ở hai đầu) chọn để cung sát mục tiêu nhất, phạt điểm uốn
    a0 = math.atan2(h1[1] - P0[1], h1[0] - P0[0]); ch = math.dist(P0, (hx, hy))
    iq0 = min(range(len(samp)), key=lambda i: math.dist(samp[i], P0)); W0 = math.dist(samp[iq0], P0)
    ih = min(range(len(off)), key=lambda i: math.dist(off[i][0], (hx, hy)))
    lo_, hi_ = sorted((ih, iq0)); tg = []
    for i in range(lo_, hi_ + 1):
        if i >= len(off): break
        s_ = (i - ih)/((iq0 - ih) or 1); s_ = min(max(s_, 0.0), 1.0)
        w_ = t + (W0 - t)*s_**JT_P
        (ox, oy), (tx, ty) = off[i]; qx, qy = ox - ty*t, oy + tx*t       # điểm mép ngoài
        tg.append((qx + ty*w_, qy - tx*w_))
    def curv(q):
        ks = []
        for n in range(1, 60):
            u = n/60
            d1 = [3*(1-u)**2*(q[1][i]-q[0][i]) + 6*(1-u)*u*(q[2][i]-q[1][i]) + 3*u*u*(q[3][i]-q[2][i]) for i in (0, 1)]
            d2 = [6*(1-u)*(q[2][i]-2*q[1][i]+q[0][i]) + 6*u*(q[3][i]-2*q[2][i]+q[1][i]) for i in (0, 1)]
            ks.append((d1[0]*d2[1] - d1[1]*d2[0])/max(math.hypot(*d1)**3, 1e-9))
        return ks
    pq = [st[i0 - 1]] + c[i0 - 1][1]                                 # cung liền trước (kết thúc ở P0): độ cong ở P0 → nối G2
    def k_at(q, u):
        d1 = [3*(1-u)**2*(q[1][i]-q[0][i]) + 6*(1-u)*u*(q[2][i]-q[1][i]) + 3*u*u*(q[3][i]-q[2][i]) for i in (0, 1)]
        d2 = [6*(1-u)*(q[2][i]-2*q[1][i]+q[0][i]) + 6*u*(q[3][i]-2*q[2][i]+q[1][i]) for i in (0, 1)]
        return (d1[0]*d2[1] - d1[1]*d2[0])/max(math.hypot(*d1)**3, 1e-9)
    k_prev = k_at(pq, 1.0) if c[i0 - 1][0] == 'C' else None
    best = None
    for la in [n/40 for n in range(2, 41)]:
        for lb in [n/40 for n in range(2, 41)]:
            q = [P0, [P0[0] + math.cos(a0)*la*ch, P0[1] + math.sin(a0)*la*ch], [hx + ux*lb*ch, hy + uy*lb*ch], [hx, hy]]
            cp = [bz(q[0], q[1:], u/80) for u in range(81)]
            sc = sum(min(math.dist(g, r) for r in cp)**2 for g in tg[::3])/max(len(tg[::3]), 1)
            ks = curv(q); sg = 1 if sum(ks) > 0 else -1
            sc += 1e5*sum(k_*k_ for k_ in ks if k_*sg < 0)
            sc += JT_S*sum((ks[i + 1] - ks[i])**2 for i in range(len(ks) - 1))*1e6    # (designer 26/11 "canh lại nét cong cho mượt hơn")
            if k_prev is not None: sc += JT_S*1e6*(k_at(q, 0.0) - k_prev)**2*20
            if best is None or sc < best[0]: best = (sc, q)
    if best is None: return d
    q = best[1]; c[i0][1] = [q[1], q[2], q[3]]
    return fmt(cs)
def digit2(d, t_line, t_curve):
    cs = parse(d); c = cs[0]
    segs_ = [[k, ps] for k, ps in c]
    P = pts_of(c)
    # đế: nút L có y = mép trên đế (y nhỏ > 30, xuất hiện ở ≥ 2 điểm ngang)
    ys = sorted({round(p[1], 1) for p in P if 30 < p[1] < 200})
    yb = None
    for y in ys:
        same = [p for p in P if abs(p[1] - y) < 0.6]
        if len(same) >= 2 and max(q[0] for q in same) - min(q[0] for q in same) > 150: yb = y; break
    if yb is not None and abs(yb - t_line) > 0.5:                   # (G51: đế có thể nâng lên — dl âm)
        dl = yb - t_line
        i0 = None
        for i, (k, ps) in enumerate(segs_):
            if k == 'C' and abs(ps[-1][1] - yb) < 0.6 and ps[-1][0] < 200: i0 = i; break
        if i0 is not None:                                          # cung mép ngoài chéo: kéo dài tiếp tuyến cuối
            ps = segs_[i0][1]; e, c2 = ps[2], ps[1]
            dx, dy = e[0] - c2[0], e[1] - c2[1]
            k_ = abs(dx/dy) if abs(dy) > 3 else 1e9
            k_ = min(k_, 0.3)                                       # chân chéo xuống gần đứng (giữ bề dày nét chéo, không vát nhọn)
            e[0] -= k_*dl; e[1] -= dl
            c2[0], c2[1] = e[0] + k_*45, e[1] + 45                  # tay nắm cuối theo cùng hướng → cung trơn
        done = {id(segs_[i0][1][2])} if i0 is not None else set()
        for p in P:                                                 # mép trên đế + loe phải (dưới 200, x > đầu đế)
            if id(p) in done: continue
            if p[1] > 1 and p[1] < yb + 60 and p[0] > 150: done.add(id(p)); p[1] -= dl
    # cung trên: chuỗi cung LÒNG = các đoạn C sau đoạn kết thúc ở đầu trên mép trong nét chéo (y 250–360, x 150–300) tới đầu nét trái (x < 60)
    jd = None
    for i, (k, ps) in enumerate(segs_):
        if k == 'C' and 250 < ps[-1][1] < 360 and 150 < ps[-1][0] < 300 and i > 3: jd = i; break
    if jd is not None:
        chain = []
        for k, ps in segs_[jd + 1:]:
            if k != 'C': break
            chain.append(ps)
            if ps[-1][0] < 60: break
        def bz_(p0, ps, t): return [(1-t)**3*p0[i] + 3*(1-t)**2*t*ps[0][i] + 3*(1-t)*t*t*ps[1][i] + t**3*ps[2][i] for i in (0, 1)]
        samp = []; p0 = segs_[jd][1][-1]
        for ps in chain:
            samp += [bz_(p0, ps, n/30) for n in range(31)]; p0 = ps[-1]
        if samp:
            pk = max(samp, key=lambda q: q[1]); x = pk[0]; hits = []
            for pl in polys([c]):
                for i in range(len(pl)):
                    (x1, y1), (x2, y2) = pl[i - 1], pl[i]
                    if (x1 <= x) != (x2 <= x): hits.append(y1 + (x - x1)*(y2 - y1)/(x2 - x1))
            yo = max(hits) if hits else None
            if yo is not None:
                dl = (yo - pk[1]) - t_curve
                if dl > 0.5:
                    ylo = segs_[jd][1][-1][1] + 60; yhi = pk[1]
                    done = set()
                    for ps in chain:
                        for q in ps:
                            if id(q) in done: continue
                            done.add(id(q))
                            if q[1] > ylo: q[1] += dl*min(1.0, (q[1] - ylo)/max(1.0, yhi - ylo))
    return fmt(cs)

# ---------- G24 nối cung → đoạn thẳng gần tiếp tuyến (gãy 5–25°, vd. góc lòng số 5 chạm thân: 14° Regular → nghiêng 10.6°):
# xoay tay nắm cuối của cung về đúng hướng đoạn thẳng (giữ độ dài tay nắm) → liền tiếp tuyến G1.
def smooth_cl(d, lo=4.0, hi=25.0):
    cs = parse(d)
    for c in cs:
        n = len(c)
        for i in range(1, n - 1):
            k, ps = c[i]; k2, ps2 = c[i + 1]
            if k != 'C' or k2 != 'L': continue
            e, c2 = ps[2], ps[1]; q = ps2[0]
            v1 = (e[0] - c2[0], e[1] - c2[1]); v2 = (q[0] - e[0], q[1] - e[1])
            l1 = math.hypot(*v1); l2 = math.hypot(*v2)
            if l1 < 1e-6 or l2 < 1e-6: continue
            a = math.degrees(math.acos(max(-1, min(1, (v1[0]*v2[0] + v1[1]*v2[1])/(l1*l2)))))
            if lo < a < hi:
                c2[0] = e[0] - v2[0]/l2*l1; c2[1] = e[1] - v2[1]/l2*l1
            elif a >= hi and l2 > 10:                              # S87 cung cụt (dây < 8) gặp đường thẳng thành góc: dựng góc lượn
                s0 = c[i - 1][1][-1]; ch = math.hypot(e[0] - s0[0], e[1] - s0[1])   # liền tiếp tuyến như Regular (5 SemiBold gãy 3.8°)
                if ch >= 8: continue
                dx, dy = v2[0]/l2, v2[1]/l2; m = min(6.0, 0.4*l2)
                e[0] += dx*m; e[1] += dy*m
                tx, ty = ps[0][0] - s0[0], ps[0][1] - s0[1]; tl_ = math.hypot(tx, ty) or 1.0
                r = 0.45*math.hypot(e[0] - s0[0], e[1] - s0[1])
                ps[0][0], ps[0][1] = s0[0] + tx/tl_*r, s0[1] + ty/tl_*r
                c2[0], c2[1] = e[0] - dx*r, e[1] - dy*r
    return fmt(cs)

# ---------- G25 nét mảnh ở đáy / đỉnh của cung mở (số 3 đáy bụng, 6 móc trên, 9 đuôi dưới — designer 23/11): đo bề dày đứng của dải mực
# thấp nhất (đáy) / cao nhất (đỉnh) trên khoảng ngang [x0, x1] của bề rộng chữ; chỗ mỏng nhất phải = chuẩn. Mép TRONG của dải đó (các điểm
# trong vùng cao H trên / dưới mép trong) dời đứng theo trọng số tuyến tính 1 → 0 (giữ dáng cung). Hai chiều: mỏng quá → dày lên.
def run_thin(d, side, tgt, xr=(0.25, 0.8), H=170.0, it=3):
    for _ in range(it):
        cs = parse(d); PL = polys(cs)
        xs = [p[0] for pl in PL for p in pl]; X0, X1 = min(xs), max(xs)
        best = None
        for k in range(41):
            x = X0 + (X1 - X0)*(xr[0] + (xr[1] - xr[0])*k/40); hits = []
            for pl in PL:
                for i in range(len(pl)):
                    (x1, y1), (x2, y2) = pl[i - 1], pl[i]
                    if (x1 <= x) != (x2 <= x): hits.append(y1 + (x - x1)*(y2 - y1)/(x2 - x1))
            hits.sort()
            if len(hits) < 4: continue                              # cần ≥ 2 dải (dải mảnh + phần khác) để có mép trong
            a, b = (hits[0], hits[1]) if side == 'bottom' else (hits[-2], hits[-1])
            if best is None or b - a < best[0]: best = (b - a, x, b if side == 'bottom' else a)
        if best is None: return d
        t, xm, yin = best; dl = t - tgt
        if abs(dl) < 0.6: return d
        # đoạn chứa mép trong tại (xm, yin) → lan dọc contour qua các cung C (dừng ở đoạn thẳng = nhát cắt / góc, hoặc ra khỏi dải H)
        bestc = None
        for ci, c in enumerate(cs):
            cur = None
            for si, (k, ps) in enumerate(c):
                if k == 'M': cur = ps[0]; continue
                if k == 'C':
                    for n_ in range(21):
                        t_ = n_/20; u = 1 - t_
                        q = [u**3*cur[i] + 3*u*u*t_*ps[0][i] + 3*u*t_*t_*ps[1][i] + t_**3*ps[2][i] for i in (0, 1)]
                        dd = (q[0] - xm)**2 + (q[1] - yin)**2
                        if bestc is None or dd < bestc[0]: bestc = (dd, ci, si)
                if ps: cur = ps[-1]
        if bestc is None or bestc[0] > 25: return d
        _, ci, si = bestc; c = cs[ci]; n = len(c)
        inband = lambda y: (y - yin < H) if side == 'bottom' else (yin - y < H)
        sel = {si}
        for step in (1, -1):
            j = si
            while True:
                j2 = j + step
                if j2 < 1 or j2 >= n or c[j2][0] != 'C' or not inband(c[j2][1][-1][1]): break
                sel.add(j2); j = j2
        # nút + hai tay nắm kề nó dời CÙNG lượng (theo độ cao của nút) → cung giữ liền tiếp tuyến
        disp = lambda y: (-dl*max(0.0, 1 - max(0.0, y - yin)/H)) if side == 'bottom' else (dl*max(0.0, 1 - max(0.0, yin - y)/H))
        nodes = set()
        for j in sel: nodes.add(j); nodes.add(j - 1)                # nút cuối đoạn j và nút đầu (cuối đoạn j-1)
        moved = set()
        for j in sorted(nodes):
            if j < 0 or not c[j][1]: continue
            node = c[j][1][-1]; dy = disp(node[1])
            grp = [node] + ([c[j][1][1]] if c[j][0] == 'C' else []) + ([c[j + 1][1][0]] if j + 1 < n and c[j + 1][0] == 'C' else [])
            for q in grp:
                if id(q) in moved: continue
                moved.add(id(q)); q[1] += dy
        d = fmt(cs)
    return d

# ---------- G26 móc T = móc E (designer 23/11 "2 móc chữ T không đồng bộ với móc của các nét ngang chữ E"): mép dưới thanh T trước là
# MỘT cung từ thân ra mũi loe (dài 148–153 u) → nay = thanh thẳng + cung loe CÙNG hình móc trên E (cùng bề ngang, cùng tay nắm tương đối),
# hai bên đối xứng. Mũi loe (điểm, chiều sâu) giữ nguyên.
T_GAP = 8.0
def t_flare(dT, dE):
    E = parse(dE)[0]
    ef = None                                                       # móc trên E: C (mũi → đầu cung trên thanh), mũi ở mép phải
    cur = None
    for k, ps in E:
        if k == 'M': cur = ps[0]; continue
        if k == 'C' and cur is not None and abs(ps[2][1] - ps[1][1]) < 0.6 and ps[2][1] > 500 and cur[1] < ps[2][1]:
            ef = (cur, ps); break
        if ps: cur = ps[-1]
    if ef is None: return dT
    tip, (c1, c2, st) = ef
    W = tip[0] - st[0]; h1 = (c1[0] - tip[0], c1[1] - tip[1]); h2 = (c2[0] - st[0], c2[1] - st[1])
    cs = parse(dT); c = cs[0]; out = []; i = 0; cur = None
    yT = None                                                       # S88 đáy thanh T = đáy thanh E cùng weight (T Bold còn 34 của Serif)
    for k, ps in c:
        if k == 'C' and abs(ps[2][1] - ps[1][1]) < 0.6 and ps[2][1] > 500: yT = ps[2][1]; break
    if yT is not None and abs(yT - st[1]) > 0.3:
        for k, ps in c:
            for q in ps:
                if abs(q[1] - yT) < 0.6: q[1] = st[1]
    for k, ps in c:
        if k == 'M': cur = ps[0]; out.append([k, ps]); continue
        if k == 'C' and abs(ps[2][1] - ps[1][1]) < 0.6 and ps[2][1] > 500 and cur[1] < ps[2][1] and cur[0] > ps[2][0]:   # mũi phải → thân
            t_ = cur; f_ = min(1.0, (abs(t_[0] - ps[2][0]) - T_GAP)/W)   # S88 móc không lấn vào thân (T Medium / Bold: tay ngắn hơn móc E)
            s_ = [t_[0] - W*f_, ps[2][1]]
            out.append(['C', [[t_[0] + h1[0]*f_, t_[1] + h1[1]], [s_[0] + h2[0]*f_, s_[1] + h2[1]], s_]]); out.append(['L', [ps[2]]])
        elif k == 'C' and abs(ps[0][1] - cur[1]) < 0.6 and cur[1] > 500 and ps[2][1] < cur[1] and ps[2][0] < cur[0]:   # thân → mũi trái
            t_ = ps[2]; f_ = min(1.0, (abs(cur[0] - t_[0]) - T_GAP)/W)
            s_ = [t_[0] + W*f_, cur[1]]
            out.append(['L', [s_]]); out.append(['C', [[s_[0] - h2[0]*f_, s_[1] + h2[1]], [t_[0] - h1[0]*f_, t_[1] + h1[1]], t_]])
        else: out.append([k, ps])
        if ps: cur = ps[-1]
    cs[0] = out
    return fmt(cs)

# ---------- G27 móc nét ngang lài đồng bộ (designer 23/11 "khi bold lên làm cho phần móc nét ngang lài đồng bộ hết đi để k bị nhọn quá"):
# móc (cung loe ở đầu tay E F L T Z Æ Œ) ở mọi weight = ĐỒNG DẠNG móc Regular: bề ngang W tỉ lệ theo chiều sâu D (W = W_R · D / D_R), tay nắm
# tương đối giữ nguyên → độ dốc / độ lài như Regular, mũi không nhọn khi Bold. Mũi loe (điểm cắt) và chiều sâu giữ nguyên; nút trên mép
# thanh trượt dọc thanh.
def _flares(c):
    """[(i, tip_is_start)] các cung C: một đầu tiếp tuyến ngang (nút trên thanh), đầu kia là mũi nằm trên đoạn thẳng đứng (nhát cắt) — vòng quanh contour"""
    idx = [i for i, (k, ps) in enumerate(c) if k in 'LC']
    m = len(idx); out = []
    st = {}
    for a in range(m):
        i = idx[a]; st[i] = c[idx[a - 1]][1][-1] if a > 0 else c[0][1][0]
    vert = lambda a_, b_: abs(a_[0] - b_[0]) < 0.6 and abs(a_[1] - b_[1]) > 20
    for a in range(m):
        i = idx[a]; k, ps = c[i]
        if k != 'C': continue
        p0 = st[i]; c1, c2, p3 = ps
        ip, inx = idx[a - 1], idx[(a + 1) % m]
        if abs(p3[0] - p0[0]) < 20: continue
        if abs(c2[1] - p3[1]) < 0.6 and c[ip][0] == 'L' and vert(st[ip], p0): out.append((i, True, st))
        elif abs(c1[1] - p0[1]) < 0.6 and c[inx][0] == 'L' and vert(p3, c[inx][1][0]): out.append((i, False, st))
    return out
def flare_like(dR, dX):
    R, X = parse(dR), parse(dX)
    if [[k for k, _ in c] for c in R] != [[k for k, _ in c] for c in X]: return dX
    for cr, cx in zip(R, X):
        FX = {i: stx for i, _, stx in _flares(cx)}
        for (i, ts, str_) in _flares(cr):
            if i not in FX: continue
            pr0 = str_[i]; c1r, c2r, p3r = cr[i][1]
            px0 = FX[i][i]; c1x, c2x, p3x = cx[i][1]
            if ts: TR, NR, hTR, hNR, TX, NX, hTX, hNX = pr0, p3r, c1r, c2r, px0, p3x, c1x, c2x
            else:  TR, NR, hTR, hNR, TX, NX, hTX, hNX = p3r, pr0, c2r, c1r, p3x, px0, c2x, c1x
            WR, DR = NR[0] - TR[0], NR[1] - TR[1]; DX = NX[1] - TX[1]
            if abs(WR) < 1 or abs(DR) < 1 or abs(DX) < 1: continue
            k_ = DX/DR; WX = WR*abs(k_)
            NXn = [TX[0] + WX, NX[1]]
            sx, sy = WX/WR, DX/DR
            hT = [TX[0] + (hTR[0] - TR[0])*sx, TX[1] + (hTR[1] - TR[1])*sy]
            hN = [NXn[0] + (hNR[0] - NR[0])*sx, NXn[1] + (hNR[1] - NR[1])*sy]
            NX[0], NX[1] = NXn; hTX[0], hTX[1] = hT; hNX[0], hNX[1] = hN
    return fmt(X)

# ---------- G28 dáng móc nét ngang (designer 23/11 "kiểu như này" — mẫu F Bold): cung loe DÀI, lài: bề ngang cung W = FLARE_K × chiều sâu D
# (mẫu: 180 / 120 ≈ 1.5), tiếp tuyến ngang ở nút trên thanh (tay nắm 0.5 W), vào mũi dốc (tay nắm (−0.15 W, 0.55 D)); giới hạn W ≤ 0.8 × chiều
# dài tay (mũi → đầu đoạn thanh). Mọi weight, mọi móc E F L Z Æ Œ (T theo E — G26).
FLARE_K = 1.5
FLARE_TIP = (0.153, 0.33)      # tay nắm ở mũi (tỉ lệ W, D): tiếp tuyến vào mũi dốc 55° (không nhọn, cung lồi một chiều)
def digit_arm(d, w):
    """G47 móc số 2 / 4 / 7 dài bằng móc E cùng weight (designer 26/11 "đuôi móc ở đáy số 2, 4 và móc trên của số 7 chưa đồng bộ với E và T"):
    mũi loe trượt dọc nhát cắt đứng tới khi cách gốc nhát cắt (mép ngoài thanh) đúng ARM_D[w]"""
    cs = parse(d)
    for c in cs:
        idx = [j for j, (kk, ps) in enumerate(c) if kk in 'LC']
        for (i, ts, st) in _flares(c):
            a = idx.index(i)
            if ts: T_ = st[i]; root = st[idx[a - 1]]
            else: T_ = c[i][1][2]; root = c[idx[(a + 1) % len(idx)]][1][0]
            sg = 1 if T_[1] > root[1] else -1
            T_[1] = root[1] + sg*ARM_D[w]
    return fmt(cs)
def flare_set(d, k=None):
    k = FLARE_K if k is None else k
    cs = parse(d)
    for c in cs:
        for (i, ts, st) in _flares(c):
            p0 = st[i]; c1, c2, p3 = c[i][1]
            if ts: T_, N_, hT, hN = p0, p3, c1, c2
            else:  T_, N_, hT, hN = p3, p0, c2, c1
            sgx = 1 if N_[0] > T_[0] else -1
            D = N_[1] - T_[1]
            # đầu kia của đoạn thanh (nút trên thanh nối tiếp bằng L)
            idx = [j for j, (kk, ps) in enumerate(c) if kk in 'LC']; a = idx.index(i)
            jn = idx[(a + 1) % len(idx)] if ts else idx[a - 1]
            far = c[jn][1][-1] if ts else st[jn]
            Lmax = abs(far[0] - T_[0])
            if abs(far[1] - N_[1]) > 0.6:                           # S89 nút là góc nối thân đứng (số 4): không dời nút, chỉ nắn cung
                W = abs(N_[0] - T_[0])
            else:
                W = min(k*abs(D), 0.8*Lmax)
                N_[0] = T_[0] + sgx*W
            hN[0], hN[1] = N_[0] - sgx*0.4*W, N_[1]
            hT[0], hT[1] = T_[0] + sgx*FLARE_TIP[0]*W, T_[1] + FLARE_TIP[1]*D      # vào mũi mở (designer "lài cho cả regular để k bị cảm giác nhọn")
    return fmt(cs)

# ---------- G29 Đ = D đã đồng bộ + thanh (designer 23/11 "Đ Bold bị lỗi, Đ regular cũng lỗi"): thanh Đ dính liền thân → rebase không
# khớp contour, Đ giữ bản vẽ cũ (bụng dày, không có nối mảnh G20). Thanh = phần Đ nguồn nằm ngoài D nguồn (boolean), hợp với D mới.
def _bar_thin(bar, r):
    """trục HAIR: gạch ngang (Đ đ) mảnh theo tỉ lệ r quanh trục giữa gạch"""
    if abs(r - 1) < 1e-6 or not list(bar.segments): return bar
    cs = parse(_pd(bar)); ys = [p[1] for c in cs for _, ps in c for p in ps]; ym = (min(ys) + max(ys))/2
    return _pp(fmt([[[k, [[x, ym + (y - ym)*r] for x, y in ps]] for k, ps in c] for c in cs]))
HAIR_R = [1.0]
def bar_compose(src_c, src_b, new_b, tgt=None):
    SC, SB_ = parse(src_c), parse(src_b)
    dx, dy = horn_align(SC, SB_)
    mv = lambda d: fmt([[[k, [[x + dx, y + dy] for x, y in ps]] for k, ps in c] for c in parse(d)])
    srcC = _pp(src_c); srcB = _pp(mv(src_b)); newB = _pp(mv(new_b))
    bar = _op(srcC, srcB, pathops.PathOp.DIFFERENCE)
    PC = polys(parse(src_c)); xb = min(p[0] for c in parse(mv(src_b)) for p in pts_of(c))
    ys = [p[1] for pl in PC for p in pl if p[0] < xb - 3]          # dải thanh: phần Đ nhô trái thân D
    if not ys: return None
    y0, y1 = min(ys) - 0.5, max(ys) + 0.5
    xs_ = [p[0] for c in parse(mv(src_b)) for p in pts_of(c)]; xm = (min(xs_) + max(xs_))/2    # thanh chỉ ở nửa trái (không lấy dải chênh mép phải bụng)
    band = pathops.Path(); band.moveTo(-3000, y0); band.lineTo(xm, y0); band.lineTo(xm, y1); band.lineTo(-3000, y1); band.close()
    bar = _op(bar, band, pathops.PathOp.INTERSECTION)               # bỏ dải chênh bụng (bản vẽ Đ cũ khác D)
    if tgt:                                                         # G49 thanh Đ = chuẩn nét ngang (thanh E) (designer 26/11 "thanh ngang Đ nên đồng bộ độ dày với thanh E")
        bar = _bar_thin(bar, tgt/(y1 - y0 - 1.0))                   # (tgt đã theo trục HAIR)
    else: bar = _bar_thin(bar, HAIR_R[0])
    out = _op(newB, bar, pathops.PathOp.UNION); out.convertConicsToQuads()
    return _pd(out)

# ---------- G38 đ = d đã đồng bộ + thanh (designer 26/11 "độ dày bụng chữ d và đ không đồng bộ"): thanh = phần đ nguồn nằm ngoài d nguồn,
# CHỈ lấy các mảnh cao hơn đỉnh bụng (bỏ dải chênh bụng của bản vẽ đ cũ) rồi hợp với d mới.
def bar_add(src_c, src_b, new_b, gap=15.0, tgt=None):
    PB = polys(parse(src_b)); xs = [p[0] for pl in PB for p in pl]; xm = (min(xs) + max(xs))/2
    btop = max(p[1] for pl in PB for p in pl if p[0] < xm - 20)     # đỉnh bụng (bên trái thân)
    diff = _op(_pp(src_c), _pp(src_b), pathops.PathOp.DIFFERENCE)
    bar = pathops.Path()
    for cont in diff.contours:
        q = pathops.Path(); q.addPath(cont)
        P = polys(parse(_pd(q)))
        if P and min(p[1] for pl in P for p in pl) > btop + gap and max(p[0] for pl in P for p in pl) - min(p[0] for pl in P for p in pl) > 20:
            bar = _op(bar, q, pathops.PathOp.UNION)                      # (bỏ mảnh chênh ở loe đỉnh thân: hẹp < 20)
    if not list(bar.segments): return None
    if tgt:                                                         # G49 thanh đ = thanh t (designer 26/11 "đ cũng đồng bộ với thanh t luôn")
        P_ = [p for pl in polys(parse(_pd(bar))) for p in pl]; x0_ = min(p[0] for p in P_)
        ys_ = [p[1] for p in P_ if p[0] < x0_ + 5]                  # đầu trái thanh (mặt cắt đứng): tâm thanh
        ym_ = (max(ys_) + min(ys_))/2
        xr_ = max(x for _, x in _hspans(src_c, ym_))                # mép phải thanh như bản đ nguồn (thanh xuyên thân)
        bar = pathops.Path(); bar.moveTo(x0_, ym_ - tgt/2); bar.lineTo(xr_, ym_ - tgt/2); bar.lineTo(xr_, ym_ + tgt/2); bar.lineTo(x0_, ym_ + tgt/2); bar.close()
    else: bar = _bar_thin(bar, HAIR_R[0])
    out = _op(_pp(new_b), bar, pathops.PathOp.UNION); out.convertConicsToQuads()
    return _pd(out)
# ---------- G30 duỗi cung gần thẳng (ẞ: mép trên chỗ thắt là 2 cung lệch < 3 u → nội suy weight giữa gãy 4–8°): cung C có tay nắm
# cách dây cung < tol → đoạn thẳng L. Áp cùng lúc mọi master (cấu trúc giữ giống nhau).
def flatten_near(d, tol=3.0):
    cs = parse(d)
    for c in cs:
        cur = None
        for j, (k, ps) in enumerate(c):
            if k == 'M': cur = ps[0]; continue
            if k == 'C':
                a, b = cur, ps[2]; L_ = math.hypot(b[0] - a[0], b[1] - a[1])
                if L_ > 5:
                    dist = lambda q: abs((b[0] - a[0])*(a[1] - q[1]) - (a[0] - q[0])*(b[1] - a[1]))/L_
                    if max(dist(ps[0]), dist(ps[1])) < tol: c[j] = ['L', [ps[2]]]
            if ps: cur = c[j][1][-1]
        j = 2
        while j < len(c) - 1:                                       # hai đoạn L gần thẳng hàng (< 8°) → bỏ nút giữa
            if c[j][0] == 'L' and c[j - 1][0] == 'L' and j - 2 >= 0 and c[j - 2][1]:
                a, b, q = c[j - 2][1][-1], c[j - 1][1][0], c[j][1][0]
                v1 = (b[0] - a[0], b[1] - a[1]); v2 = (q[0] - b[0], q[1] - b[1])
                n1, n2 = math.hypot(*v1), math.hypot(*v2)
                if n1 > 1 and n2 > 1 and abs(math.degrees(math.atan2(v1[0]*v2[1] - v1[1]*v2[0], v1[0]*v2[0] + v1[1]*v2[1]))) < 8:
                    del c[j - 1]; continue
            j += 1
    return fmt(cs)

# ---------- G31 đuôi y (designer 24/11 "thử xử lý đuôi y thành như này"): mép phải nét chéo đi thẳng xuống đáy; đáy phẳng rộng
# YT_FLAT × h (h = bề ngang nét chéo); bên trái nhát cắt đứng cao YT_CUT × h; từ đầu nhát cắt một cung LÕM (đáy lõm thấp hơn đầu cắt
# YT_DIP × h) vòng lên nối tiếp tuyến vào mép trái nét chéo ở độ cao YT_JOIN × h trên đáy. Tỉ lệ đo theo mẫu designer.
YT_FLAT, YT_CUT, YT_DIP, YT_JOIN = 3.05, 4.0, 1.8, 2.43
YT_R, YT_W, YT_B = 2.2, 3.35, 0.5    # S86 đo mẫu 2 (h = 47 px): cong bắt đầu 103 px trên đáy, mũi cách mép phải 157 px, phẳng 24 px, cắt 188 px
YT_JK = 0.6                    # S87 tay nắm tại J (designer 26/11 "đuôi y … zoom gần có lỗi gãy nét")
YT_EXT = 0.0                   # (designer 24/11: không kéo dài xuống — chỉ móc loe dài hơn)
def y_tail(d):
    """S86 (mẫu designer 24/11 "chỉnh đuôi y lại y vầy"): mép phải nét chéo thẳng xuống tới YT_R × h trên đáy rồi cong LỒI vòng sang
    trái thành mép dưới (tiếp tuyến ngang ở đáy, còn YT_B × h phẳng sát nhát cắt); nhát cắt trái đứng cao YT_CUT × h (mũi nhọn);
    mép trên từ mũi đổ xuống ~40° rồi lõm nhẹ nối tiếp tuyến vào mép trái nét chéo ở cùng độ cao YT_R × h. Mũi trái cách mép phải
    nét chéo (ở đáy) YT_W × h. h = bề ngang nét chéo."""
    cs = parse(d); c = cs[0]
    ys = [ps[-1][1] for k, ps in c if ps]; yb = min(ys)
    n = len(c)
    if not (c[0][0] == 'M' and abs(c[0][1][0][1] - yb) < 0.6 and c[1][0] == 'L' and abs(c[1][1][0][1] - yb) < 0.6): return d
    if c[2][0] != 'C' or c[3][0] != 'L': return d
    if c[-2][0] != 'C' or c[-3][0] != 'L' or c[-4][0] != 'L': return d
    Pr = c[2][1][2]; Pn = c[3][1][0]; A = c[-4][1][0]; Bp = c[-3][1][0]
    yb = yb - YT_EXT
    kx_r = (Pn[0] - Pr[0])/(Pn[1] - Pr[1]); kx_l = (Bp[0] - A[0])/(Bp[1] - A[1])
    xr = lambda y: Pr[0] + (y - Pr[1])*kx_r; xl = lambda y: A[0] + (y - A[1])*kx_l
    h = xr(Bp[1]) - xl(Bp[1])
    yR = yb + YT_R*h
    R1 = [xr(yR), yR]; J = [xl(yR), yR]
    BL = [xr(yb) - YT_W*h, yb]; B2 = [BL[0] + YT_B*h, yb]; T = [BL[0], yb + YT_CUT*h]
    uu = (kx_r, 1.0); nu = math.hypot(*uu); uu = (uu[0]/nu, uu[1]/nu)             # hướng LÊN dọc mép chéo
    span = R1[0] - B2[0]
    c1 = [B2[0] + 0.55*span, yb]; c2 = [R1[0] - uu[0]*0.55*(yR - yb), R1[1] - uu[1]*0.55*(yR - yb)]
    ul = (kx_l, 1.0); nl = math.hypot(*ul); ul = (ul[0]/nl, ul[1]/nl)
    cJ = [J[0] - ul[0]*YT_JK*h, J[1] - ul[1]*YT_JK*h]               # rời J xuống dọc mép trái (YT_JK: tay nắm dài → hết móc gãy ở J)
    L_ = math.hypot(J[0] - T[0], J[1] - T[1])
    cT = [T[0] + math.cos(math.radians(40))*0.45*L_, T[1] - math.sin(math.radians(40))*0.45*L_]   # vào mũi dốc 40°
    rest = c[3:-4]
    cs[0] = [['M', [BL]], ['L', [B2]], ['C', [c1, c2, R1]]] + [[k, ps] for k, ps in rest] + [['L', [A]], ['L', [J]], ['C', [cJ, cT, T]], ['Z', []]]
    return fmt(cs)

# ---------- G32 móc z = móc Z (designer 24/11 "chữ z thường nên đồng bộ đuôi loe với Z"): móc z (2 cung, nông dần khi Bold) → MỘT cung
# đúng dáng G28, chiều sâu = chiều sâu móc Z cùng weight (mũi trượt dọc nhát cắt đứng).
def z_from_Z(dz, dZ):
    FZ = parse(dZ)[0]; fz = _flares(FZ)
    if not fz: return dz
    i, ts, st = fz[0]; p0 = st[i]; p3 = FZ[i][1][2]
    T_, N_ = (p0, p3) if ts else (p3, p0); DZ = abs(N_[1] - T_[1])
    cs = parse(dz); c = cs[0]; out = []; j = 0
    def is_vert(a, b): return abs(a[0] - b[0]) < 0.6 and abs(a[1] - b[1]) > 20
    cur = None
    while j < len(c):
        k, ps = c[j]
        if k == 'M': cur = ps[0]; out.append([k, ps]); j += 1; continue
        if k == 'C' and j + 1 < len(c) and c[j + 1][0] == 'C':          # hai cung liền → một cung (đầu / cuối giữ)
            a = cur; e = c[j + 1][1][2]
            out.append(['C', [list(ps[0]), list(c[j + 1][1][1]), e]]); cur = e; j += 2; continue
        out.append([k, ps]); cur = ps[-1] if ps else cur; j += 1
    cs[0] = out
    # chỉnh mũi: chiều sâu = DZ
    c = cs[0]
    for (i, ts, st) in _flares(c):
        p0 = st[i]; c1, c2, p3 = c[i][1]
        T_, N_ = (p0, p3) if ts else (p3, p0)
        sg = 1 if N_[1] > T_[1] else -1
        T_[1] = N_[1] - sg*DZ
    return flare_set(fmt(cs))

# ---------- G9 đỉnh cung trên e = nét mảnh (designer 20/11: "phần trên này của e là nét mỏng") ----------
# Lòng mắt e (contour trong cao nhất, đáy là mép trên thanh) kéo lên theo chiều đứng, độ kéo tăng tuyến tính theo độ cao:
# y' = y + δ·(y − y_thanh)/(y_đỉnh − y_thanh) → mép thanh đứng yên, đỉnh lòng lên đúng δ = bề dày đỉnh − chuẩn.
EFAM = set('eæœ')
def _top_thick(cs, c_eye):
    Pe = polys([c_eye])[0]; pk = max(Pe, key=lambda p: p[1]); best = None
    P = polys([c for c in cs if min(q[1] for q in polys([c])[0]) < pk[1]])   # chỉ thân chữ — bỏ contour dấu phía trên
    for dx in range(-60, 61, 6):
        x = pk[0] + dx; hits = []
        for pl in P:
            for i in range(len(pl)):
                (x1, y1), (x2, y2) = pl[i - 1], pl[i]
                if (x1 <= x) != (x2 <= x): hits.append(y1 + (x - x1)*(y2 - y1)/(x2 - x1))
        up = sorted(h for h in hits if h >= pk[1] - 40)
        ins = [h for h in up]
        if len(ins) >= 2:
            ins.sort(); t = ins[-1] - ins[-2]
            if best is None or t < best: best = t
    return best
def e_top(d, tgt):
    cs = parse(d)
    ar = lambda c: 0.5*sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(polys([c])[0], polys([c])[0][1:] + polys([c])[0][:1]))
    A0 = ar(cs[0]); inn = [c for c in cs[1:] if ar(c)*A0 < 0]
    if not inn: return d
    eye = max(inn, key=lambda c: sum(p[1] for p in polys([c])[0])/len(polys([c])[0]))
    t = _top_thick(cs, eye)
    if t is None or abs(t - tgt) < 0.5: return d
    ys = [p[1] for p in polys([eye])[0]]; yb, yt = min(ys), max(ys); dl = t - tgt
    for p in pts_of(eye): p[1] += dl*max(0.0, (p[1] - yb)/(yt - yb))
    return fmt(cs)

# ---------- đồng nhất chữ có dấu với chữ gốc ----------
def rebase(src_c, src_b, new_b, new_c):
    """contour thân của chữ có dấu (khớp hình với contour chữ gốc ở bản NGUỒN, sai khác chỉ là tịnh tiến) → lấy đúng contour chữ gốc
    đã xử lý (+ cùng tịnh tiến); dấu giữ của chính nó. Chữ có dấu luôn trùng hình thân với chữ gốc."""
    SC, SB_, NB, NC = parse(src_c), parse(src_b), parse(new_b), parse(new_c)
    if len(SC) != len(NC): return new_c
    sig = lambda c: [k for k, _ in c]
    out = []
    for ci, (sc, nc) in enumerate(zip(SC, NC)):
        rep = nc
        for bi, sb in enumerate(SB_):
            if sig(sb) != sig(sc) or bi >= len(NB) or sig(NB[bi]) != sig(nc): continue
            P, Q = pts_of(sc), pts_of(sb)
            if len(P) != len(Q): continue
            dx, dy = P[0][0] - Q[0][0], P[0][1] - Q[0][1]
            if max(abs(p[0] - q[0] - dx) + abs(p[1] - q[1] - dy) for p, q in zip(P, Q)) < 0.5:
                rep = [[k, [[x + dx, y + dy] for x, y in ps]] for k, ps in NB[bi]]; break
        out.append(rep)
    return fmt(out)

# ---------- ghép chữ có dấu = chữ gốc + dấu (designer 20/11: "nên dùng e rồi gắn dấu vào thôi") ----------
NOCOMP = {'\u031b', '\u0327'}           # sừng ơ ư, móc ç: dính liền thân — giữ glyph riêng
def compose(base_d, acc_d):
    """thân = đúng contour chữ gốc (canh theo tâm ngang phần thân của chữ có dấu); dấu = contour của chữ có dấu nằm ngoài thân"""
    B, A = parse(base_d), parse(acc_d)
    PB = [polys([c])[0] for c in B]
    sa = lambda pl: 0.5*sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(pl, pl[1:] + pl[:1]))
    outer = [pl for pl in PB if sa(pl)*sa(PB[0]) > 0]
    ylo = min(p[1] for pl in PB for p in pl); yhi = max(p[1] for pl in PB for p in pl)
    bx0 = min(p[0] for pl in PB for p in pl); bx1 = max(p[0] for pl in PB for p in pl)
    PA = [polys([c])[0] for c in A]
    bod = [pl for pl in PA if min(p[1] for p in pl) < yhi - 5 and max(p[1] for p in pl) > ylo + 5]
    if not bod: return acc_d
    ax0 = min(p[0] for pl in bod for p in pl); ax1 = max(p[0] for pl in bod for p in pl)
    dx = (ax0 + ax1)/2 - (bx0 + bx1)/2
    sh = [[(x + dx, y) for x, y in pl] for pl in outer]
    def ink(pt): return inside(pt, sh)
    marks = []
    for c, pl in zip(A, PA):
        cxm = sum(p[0] for p in pl)/len(pl); cym = sum(p[1] for p in pl)/len(pl)
        if not ink((cxm, cym)) and not (min(p[1] for p in pl) < yhi - 5 and max(p[1] for p in pl) > ylo + 5 and
                                          min(p[0] for p in pl) < ax1 and max(p[0] for p in pl) > ax0 and abs(sa(pl)) > 0.25*abs(sa(PB[0]))):
            marks.append(c)
    body = [[[k, [[x + dx, y] for x, y in ps]] for k, ps in c] for c in B]
    return fmt(body + marks)
def composable(c):
    nfd = unicodedata.normalize('NFD', c); b = nfd[0]
    return c != b and b.isalpha() and b not in 'iIjJ' and not (set(nfd) & NOCOMP)

def drop_tiny(dR, dB, lim=2.0):
    """đoạn dài < lim u (ở một trong hai master) — mẩu nối của bản vẽ bị luật làm mảnh co lại: bỏ ở CẢ HAI master (giữ tương thích)"""
    R, B = parse(dR), parse(dB); n = 0
    if len(R) != len(B): return dR, dB, 0
    for cr, cb in zip(R, B):
        if len(cr) != len(cb): continue
        j = 1
        while j < len(cr) - 2:                                    # không đụng đoạn cuối (điểm khép contour)
            if cr[j][0] == cb[j][0] and cr[j][0] in 'LC':
                L = [math.dist(c[j - 1][1][-1], c[j][1][-1]) for c in (cr, cb)]
                if min(L) < lim:
                    del cr[j]; del cb[j]; n += 1; continue
            j += 1
    return (fmt(R), fmt(B), n) if n else (dR, dB, 0)
def lerp_d(a, b, t):
    A, B = parse(a), parse(b); done = set()                       # parse dùng chung đối tượng điểm (điểm khép = điểm M): nội suy MỖI điểm một lần
    for ca, cb in zip(A, B):
        for (_, pa), (_, pb) in zip(ca, cb):
            for p, q in zip(pa, pb):
                if id(p) in done: continue
                done.add(id(p)); p[0] += (q[0] - p[0])*t; p[1] += (q[1] - p[1])*t
    return fmt(A)

def main():
    hair = os.environ.get('DIZAI_HAIR')                             # trục HAIR (designer 26/11 "thanh slide variable điều khiển nét mỏng"):
    if hair:                                                        # master nét mảnh mảnh hơn — cùng hệ luật, chuẩn nét mảnh × r
        r_ = float(hair)/LINE_T['Regular']; HAIR_R[0] = r_
        for D_ in (LINE_T, RING_T, ARCH_T):
            for w in D_: D_[w] *= r_
        print('HAIR: nét mảnh', {w: round(LINE_T[w], 1) for w in LINE_T}, 'cong', {w: round(RING_T[w], 1) for w in RING_T})
    O = json.load(open(os.path.join(SRC, 'outlines.json'))); SP = json.load(open(os.path.join(SRC, 'spacing.json')))
    chars = list(SP['Regular']); low = set(lower_set(chars)); G = {}; NF = {'Regular': 0, 'Bold': 0}; NT = dict(NF)
    for c in chars:                                               # mẩu nối < 3 u của bản vẽ (nách K): bỏ TRƯỚC mọi luật (không có tiếp tuyến)
        if f'{c}-Regular' in O:
            O[f'{c}-Regular'], O[f'{c}-Bold'], _ = drop_tiny(O[f'{c}-Regular'], O[f'{c}-Bold'], 3.0)
    for c in chars:
        if f'{c}-Regular' not in O: continue
        for w in ('Regular', 'Bold'):
            d = O[f'{c}-{w}']
            if c in low: d = g1(d, c)
            if c in TCH:
                for _ in range(2):                                          # tt: hai đầu t
                    cs_ = parse(d)
                    if not t_head(cs_, OVH[w]): break
                    d = fmt(cs_)
            d = g4(d, c, w)
            d, nf, nt, mask = g23(d, c, w, low, mask if w == 'Bold' else None); NF[w] += nf; NT[w] += nt
            G[f'{c}-{w}'] = d
        b_ = unicodedata.normalize('NFD', c)[0]
        CAP_ = b_.isupper() and CAPS_AS_SERIF                         # chữ HOA: độ dày y như AnNam Serif (chỉ khác loe)
        if b_ in EFAM and not CAP_:                                   # G9 đỉnh e = chuẩn nét mảnh
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = e_top(G[f'{c}-{w}'], RING_T[w])
        if b_ in SFAM and not CAP_:                                   # G7 s S: nét mảnh = RING_T (cùng chuẩn vòng), mép lòng, lặp Newton
            for w in ('Regular', 'Bold'):
                G[f'{c}-{w}'] = s_thin(G[f'{c}-{w}'], w)
        if b_ in RING and not CAP_:
            for w in ('Regular', 'Bold'):
                base = RING[b_]
                if (base, w) not in RINGK: RINGK[(base, w)] = solve_ring(O[f'{base}-{w}'], G[f'{base}-{w}'], w, base == 'Q')
                G[f'{c}-{w}'] = ring_scale(G[f'{c}-{w}'], RINGK[(base, w)], base == 'Q')
        if c in TBAR and not CAP_:                                    # G11 thanh T = chuẩn nét mảnh
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = bar_thin(G[f'{c}-{w}'], w)[0]
        if c.isalpha() and len(c) == 1 and c.isascii() and c not in G10_SKIP and not CAP_:      # G10 nét mảnh cong (lòng kéo dãn đứng)
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = g10(G[f'{c}-{w}'], w)
        if ((c.isalpha() and len(c) == 1 and c.isascii()) or c in DIGIT_G8) and not CAP_:   # G8 tuyệt đối mọi chữ gốc (đoạn thẳng nét mảnh = chuẩn, gồm thanh e f t); S72: + số 4 7
            for w in ('Regular', 'Bold'):
                G[f'{c}-{w}'], G8R[(c, w)] = g8_solve(G[f'{c}-{w}'], c, w, low)
        if c == '4':                                                  # G19 thanh số 4 một đường thẳng xuyên thân (designer 23/11 "sửa luôn thanh số 4")
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = bar4(G[f'{c}-{w}'])
        if c in TCH:                                                  # G15 thanh t hai bên mảnh đều
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = tbar_eq(G[f'{c}-{w}'])
        if c in ARMD:                                                 # G13 tay loe đầu thanh dài bằng nhau (cả Æ Œ)
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = arm_depth(G[f'{c}-{w}'], w)[0]
        for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(G[f'{c}-Regular'], G[f'{c}-Bold'], t)
    for c in APEX_KEEP:                                            # G16 đỉnh A cắt như AnNam Serif
        if f'{c}-Regular' not in G: continue
        for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = apex_keep(G[f'{c}-{w}'], O[f'{c}-{w}'])
        for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(G[f'{c}-Regular'], G[f'{c}-Bold'], t)
    if 'B-Regular' in G:                                          # G18 eo B = chuẩn nét ngang Golden
        for w in ('Regular', 'Bold'): G[f'B-{w}'] = b_waist(G[f'B-{w}'], RING_T[w]*BAR_K)
        for w, t in TW.items(): G[f'B-{w}'] = lerp_d(G['B-Regular'], G['B-Bold'], t)
    for c_ in 't':                                                # G45 lòng móc t khoét sâu, đáy mảnh — trước G43 / G46 để j, l theo
        if f'{c_}-Regular' not in G: continue
        for w in ('Regular', 'Bold'): G[f'{c_}-{w}'] = t_hook_deep(G[f'{c_}-{w}'], TH_K*HAIR_R[0])   # trục HAIR: đáy móc mảnh theo tỉ lệ nét mảnh
        for w, t in TW.items(): G[f'{c_}-{w}'] = lerp_d(G[f'{c_}-Regular'], G[f'{c_}-Bold'], t)
    if 'f-Regular' in G and 't-Regular' in G:                     # G48 móc trên f = móc t lật dọc
        rr = {w: f_from_t(G[f'f-{w}'], G[f't-{w}']) for w in ('Regular', 'Bold')}
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'f-{w}'] = rr[w]
            for w, t in TW.items(): G[f'f-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
        else: print('G48 f: R / B không tương thích')
    if 'l-Regular' in G and 't-Regular' in G:                     # G46 móc l = móc t
        rr = {w: l_hook_from_t(G[f'l-{w}'], G[f't-{w}']) for w in ('Regular', 'Bold')}
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'l-{w}'] = rr[w]
            for w, t in TW.items(): G[f'l-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
    for c in 'jȷ':                                                # G43 móc j = móc t lật gương
        if f'{c}-Regular' in G and 't-Regular' in G:
            rr = {w: j_from_t(G[f'{c}-{w}'], G[f't-{w}']) for w in ('Regular', 'Bold')}
            if horn_compat(rr['Regular'], rr['Bold']):
                for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = rr[w]
                for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
    LIGS = (('ﬀ', 'f', 'f'), ('\ue000', 'f', 't'), ('\ue001', 't', 'f'), ('\ue002', 't', 't'))
    if all(f'{a}-Regular' in G for a in 'tfn'):                   # G50 chữ ghép = t / f Golden + thanh nối cùng độ dày thanh t
        for lig, a, b in LIGS:
            if f'{lig}-Regular' not in G: continue
            rr = {w: lig_build(G[f'{a}-{w}'], G[f'{b}-{w}'], G[f'f-{w}'], G[f'n-{w}'], G[f't-{w}']) for w in ('Regular', 'Bold')}
            if all(rr.values()) and horn_compat(rr['Regular'], rr['Bold']):
                for w in ('Regular', 'Bold'): G[f'{lig}-{w}'] = rr[w]
                for w, t in TW.items(): G[f'{lig}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
            elif all(rr.values()):
                for w in ('Regular', 'Bold'): G[f'{lig}-{w}'] = rr[w]
                for w in TW: G[f'{lig}-{w}'] = lig_build(G[f'{a}-{w}'], G[f'{b}-{w}'], G[f'f-{w}'], G[f'n-{w}'], G[f't-{w}'])
                print('G50', repr(lig), 'R / B lệch cấu trúc → dựng riêng từng weight')
    tfn = {}
    for c in sorted(TF_SET):                                      # G42 chân loe nét mảnh dài, lài (mọi weight)
        if f'{c}-Regular' in G:
            TF_N[0] = 0
            kk_ = (TF_K, TF_WK) if c.isupper() else (TF_K_LOW, TF_WK_LOW)   # chữ thường: loe nhẹ hơn (y Bold: nét mảnh 38 khi ×2.4)
            if c in TF_K_CH: kk_ = (TF_K_CH[c], kk_[1])
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = thin_flare(G[f'{c}-{w}'], *kk_, dabs=TF_DABS.get(c))
            tfn[c] = TF_N[0]
            for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(G[f'{c}-Regular'], G[f'{c}-Bold'], t)
    print('G42 chân loe nét mảnh (R + B):', tfn)
    if '2-Regular' in G and '5-Regular' in G:                     # G51 đế số 2 DÀY = thanh trên số 5 (bản vẽ designer: đế 90.7 / 130.4)
        T5 = {w: bar5_t(G[f'5-{w}']) for w in ('Regular', 'Bold')}
        rr = {w: two_joint(digit2(G[f'2-{w}'], T5[w], RING_T[w]), LINE_T[w]*BAR_K) for w in ('Regular', 'Bold')}
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'2-{w}'] = rr[w]
            for w, t in TW.items(): G[f'2-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
        print('G51 đế số 2 = thanh số 5:', {w: round(v, 1) for w, v in T5.items()})
    if os.environ.get('DIZAI_HAIR'):                              # trục HAIR: số lấy nét mảnh từ bước Serif (hair_sync) → chạy lại luật số với chuẩn mới
        XT_ = 503.4; nd = 0
        for c in '0123456789':
            if f'{c}-Regular' not in G: continue
            rr = {}
            for w in ('Regular', 'Bold'):
                d = G[f'{c}-{w}']
                try:
                    if c in '0689': d = ring_scale(d, solve_ring(d, d, w, False), False)
                    elif c in '35': d = smooth_cl(g8_solve(g10(d, w), c, w, low, XT_)[0])
                    elif c == '4': d = bar4(g8_solve(d, c, w, low, XT_)[0])
                    elif c == '7': d = seven_bar(d, LINE_T[w]*BAR_K)
                    elif c == '2': d = two_joint(digit2(d, bar5_t(G[f'5-{w}']), RING_T[w]), LINE_T[w]*BAR_K)   # G51 đế dày giữ (chỉ cung trên theo nét mảnh)
                    if c in '369': d = run_thin(d, 'top' if c == '6' else 'bottom', RING_T[w])
                except Exception as e_: print('HAIR số', c, w, e_); d = G[f'{c}-{w}']
                rr[w] = d
            if horn_compat(rr['Regular'], rr['Bold']) and horn_compat(rr['Regular'], G[f'{c}-Regular']):
                for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = rr[w]
                for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
                nd += 1
        print('HAIR số theo chuẩn nét mảnh mới:', nd)
    for c in '247':                                               # G47 móc số dài bằng móc E
        if f'{c}-Regular' in G:
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = digit_arm(G[f'{c}-{w}'], w)
    for c in (ARMD - {'T'}) | set('247'):                         # G28 dáng móc nét ngang dài, lài (mọi weight); T theo E (G26); số 2 4 7 (designer 26/11)
        if f'{c}-Regular' in G:
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = flare_set(G[f'{c}-{w}'])
            for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(G[f'{c}-Regular'], G[f'{c}-Bold'], t)
    if 'z-Regular' in G and 'Z-Regular' in G:                     # G32 móc z = móc Z Golden
        rr = {w: z_from_Z(G[f'z-{w}'], G[f'Z-{w}']) for w in ('Regular', 'Bold')}
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'z-{w}'] = rr[w]
            for w, t in TW.items(): G[f'z-{w}'] = lerp_d(G['z-Regular'], G['z-Bold'], t)
    if 'T-Regular' in G and 'E-Regular' in G:                     # G26 móc T = móc E Golden (loe Golden)
        for w in ('Regular', 'Bold'): G[f'T-{w}'] = t_flare(G[f'T-{w}'], G[f'E-{w}'])
        for w, t in TW.items(): G[f'T-{w}'] = lerp_d(G['T-Regular'], G['T-Bold'], t)
    for c in STEMBOWL:                                            # G20 phần nối bụng–thân D P B R mỏng (sau G18 eo B)
        if f'{c}-Regular' not in G: continue
        for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = joint_thin(G[f'{c}-{w}'], JOINT_K*LINE_T[w])   # G87: nối bụng–thân theo nét mảnh từng weight (Bold +30 %)
        for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(G[f'{c}-Regular'], G[f'{c}-Bold'], t)
    if 'l-Regular' in G and 't-Regular' in G:                     # G14 chân l = chân t
        for w in ('Regular', 'Bold'): G[f'l-{w}'] = l_from_t(G[f'l-{w}'], G[f't-{w}'])
        for w, t in TW.items(): G[f'l-{w}'] = lerp_d(G['l-Regular'], G['l-Bold'], t)
    for c in chars:                                               # G8 chữ có dấu / chữ ghép: r của chữ gốc
        b_ = unicodedata.normalize('NFD', c)[0]
        if c == b_ or f'{c}-Regular' not in G or b_ in NOHAIR or not ((b_, 'Regular') in G8R): continue
        for w in ('Regular', 'Bold'):
            r = G8R[(b_, w)]
            if abs(r - 1) > 0.01: G[f'{c}-{w}'] = g8_apply(G[f'{c}-{w}'], c, w, r, low)
        for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(G[f'{c}-Regular'], G[f'{c}-Bold'], t)
    nrb = 0
    for c in chars:                                               # chữ có dấu = chữ gốc + dấu (sau mọi luật)
        b_ = unicodedata.normalize('NFD', c)[0]
        if f'{c}-Regular' not in G or f'{b_}-Regular' not in G: continue
        if composable(c):
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = compose(G[f'{b_}-{w}'], G[f'{c}-{w}'])
            nrb += 1
        elif c != b_:
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = rebase(O[f'{c}-{w}'], O[f'{b_}-{w}'], G[f'{b_}-{w}'], G[f'{c}-{w}'])
        else: continue
        for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(G[f'{c}-Regular'], G[f'{c}-Bold'], t)
    if 'Đ-Regular' in G and 'D-Regular' in G:                     # G29 Đ = D Golden + thanh
        rr = {w: bar_compose(O[f'Đ-{w}'], O[f'D-{w}'], G[f'D-{w}'], LINE_T[w]*BAR_K) for w in ('Regular', 'Bold')}
        if all(rr.values()):
            for w in ('Regular', 'Bold'): G[f'Đ-{w}'] = rr[w]
            if horn_compat(rr['Regular'], rr['Bold']):
                for w, t in TW.items(): G[f'Đ-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
    if 'đ-Regular' in G and 'd-Regular' in G:                     # G38 đ = d Golden + thanh Golden
        rr = {w: bar_add(G[f'đ-{w}'], G[f'd-{w}'], G[f'd-{w}'], tgt=LINE_T.get(w, LINE_T['Regular'])*BAR_K) for w in ('Regular', 'Medium', 'SemiBold', 'Bold')}
        if all(rr.values()):
            for w in rr: G[f'đ-{w}'] = rr[w]
            if horn_compat(rr['Regular'], rr['Bold']):
                for w, t in TW.items(): G[f'đ-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
        else: print('G38 đ: không tách được thanh')
    nh = 0
    for c in chars:                                               # G17 chữ có sừng = chữ không sừng đã xử lý + sừng (từng weight)
        b2 = no_horn(c)
        if not b2 or f'{c}-Regular' not in G or f'{b2}-Regular' not in G: continue
        if unicodedata.normalize('NFD', c)[0] == 'u':               # họ ư thường: G37 dựng từ ơ + u Golden (horn_flare_all)
            nh += 1; continue
        rr = {w: horn_splice(O[f'{c}-{w}'], O[f'{b2}-{w}'], G[f'{b2}-{w}']) for w in ('Regular', 'Bold')}   # (sừng nguồn = Serif đã hạ G35)   # ghép sừng không boolean → R / B cùng cấu trúc
        if all(rr.values()) and horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = rr[w]
            for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
            nh += 1
        else: print('G17 không ghép được (giữ cách cũ):', c)
    print('G17 chữ có sừng = chữ gốc + sừng:', nh)
    horn_flare_all(G, chars, tip_src=O)
    ntiny = []
    for c in chars:
        if f'{c}-Regular' not in G: continue
        G[f'{c}-Regular'], G[f'{c}-Bold'], k = drop_tiny(G[f'{c}-Regular'], G[f'{c}-Bold'])
        if k:
            ntiny.append(c)
            for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(G[f'{c}-Regular'], G[f'{c}-Bold'], t)
    print('bỏ đoạn siêu ngắn (< 2 u):', ''.join(ntiny))
    print('chữ có dấu ghép = chữ gốc + dấu:', nrb)
    print('G8 hệ số nét mảnh:', ' '.join(f'{c}{w[0]}{r:.2f}' for (c, w), r in sorted(G8R.items()) if abs(r - 1) > 0.02))
    os.makedirs(OUT, exist_ok=True)
    for k_ in list(G):                                            # G39 mũi loe s / đuôi y hết gãy
        c_ = unicodedata.normalize('NFD', k_.rsplit('-', 1)[0])[:1]
        if c_ == 's': G[k_] = tip_unwiggle(G[k_])
        elif c_ == '&': G[k_] = tip_unwiggle(amp_waist(G[k_]))
        elif c_ in 'oO' and '\u031b' in unicodedata.normalize('NFD', k_.rsplit('-', 1)[0]): G[k_] = tip_unwiggle(G[k_])
        elif c_ == 'y': G[k_] = y_tail_fix(G[k_])
        elif c_ == 'W': G[k_] = straighten_ll(G[k_])
    ffx = {}
    for c in chars:                                               # G52 chân loe nét chéo hết gấp (R + B, M / SB nội suy)
        if f'{c}-Regular' not in G or f'{c}-Bold' not in G: continue
        rr = {w: flare_fair(G[f'{c}-{w}']) for w in ('Regular', 'Bold')}
        if not (rr['Regular'][1] or rr['Bold'][1]): continue
        if horn_compat(rr['Regular'][0], rr['Bold'][0]):
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = rr[w][0]
            for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(rr['Regular'][0], rr['Bold'][0], t)
            ffx[c] = rr['Regular'][1] + rr['Bold'][1]
    print('G52 chân loe nét chéo nắn hết gấp:', ffx)
    for ch_ in 'CG':                                              # G94 C G Bold nét mảnh bụng = RING_T (trước G55 Ç, G69 €)
        if f'{ch_}-Bold' not in G: continue
        G[f'{ch_}-Bold'] = c_ring_up(G[f'{ch_}-Bold'], RING_T['Bold'])
        if horn_compat(G[f'{ch_}-Regular'], G[f'{ch_}-Bold']):
            for w, t in TW.items(): G[f'{ch_}-{w}'] = lerp_d(G[f'{ch_}-Regular'], G[f'{ch_}-Bold'], t)
    print('G94 C G Bold nét mảnh bụng →', RING_T['Bold'])
    W4 = ('Regular', 'Medium', 'SemiBold', 'Bold'); g55 = []
    for acc, b_, kind_ in (('Ç', 'C', 'c'), ('ç', 'c', 'c'), ('Ø', 'O', 's'), ('ø', 'o', 's')):   # G55
        if f'{acc}-Regular' not in G or f'{b_}-Regular' not in G: continue
        f_ = (lambda w: cedilla_add(O[f'{acc}-{w}'], G[f'{b_}-{w}'])) if kind_ == 'c' else (lambda w: slash_add(O[f'{acc}-{w}'], O[f'{b_}-{w}'], G[f'{b_}-{w}']))
        rr = {w: f_(w) for w in ('Regular', 'Bold')}
        if not all(rr.values()): print('G55', acc, 'không dựng được'); continue
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'{acc}-{w}'] = rr[w]
            for w, t in TW.items(): G[f'{acc}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
        else:
            for w in W4:
                if f'{acc}-{w}' in O and f'{b_}-{w}' in G: G[f'{acc}-{w}'] = f_(w) or G[f'{acc}-{w}']
        g55.append(acc)
    if 'Ð-Regular' in G and 'Đ-Regular' in G:
        for w in W4: G[f'Ð-{w}'] = G[f'Đ-{w}']
        g55.append('Ð')
    print('G55 dựng lại từ chữ gốc Golden:', ''.join(g55))
    if '&-Regular' in G and 'A-Regular' in G:                     # G63 & dựng theo mẫu designer, nét mảnh / dày theo chuẩn từng weight
        def legw_(w):
            sp_ = _hspans(G[f'A-{w}'], 350.0); return sp_[-1][1] - sp_[-1][0]
        LW = {w: legw_(w) for w in ('Regular', 'Bold')}
        for w, t in (('Regular', 0.0), ('Medium', 1/3), ('SemiBold', 2/3), ('Bold', 1.0)):
            if f'&-{w}' in G: G[f'&-{w}'] = amp_build(t, w, LW['Regular'] + (LW['Bold'] - LW['Regular'])*t)
        print('G63 & theo mẫu: chân dày', {w: round(v) for w, v in LW.items()})
    g59 = []
    def put_(ch, f_):
        rr = {w: f_(w) for w in ('Regular', 'Bold')}
        if not all(rr.values()): print('G59', ch, 'không dựng được'); return
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w]
            for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
        else:                                                     # cấu trúc R / B lệch (boolean) → dựng riêng 4 weight (compat_masters ghép sau)
            for w in ('Regular', 'Medium', 'SemiBold', 'Bold'): G[f'{ch}-{w}'] = f_(w) or G[f'{ch}-{w}']
        g59.append(ch)
    def hlev(d):                                                  # mức y các đoạn ngang dài (thanh)
        out = set()
        for c in parse(d):
            cur = None
            for k, ps in c:
                if k == 'L' and cur is not None and abs(cur[1] - ps[0][1]) < 0.01 and abs(cur[0] - ps[0][0]) > 100: out.add(round(cur[1], 2))
                if ps: cur = ps[-1]
        return sorted(out)
    WS_ = ('Regular', 'Medium', 'SemiBold', 'Bold')
    if '¢-Regular' in G: put_('¢', lambda w: slash_add(O[f'¢-{w}'], O[f'c-{w}'], G[f'c-{w}']) if f'¢-{w}' in O else None)
    if 'µ-Regular' in G: put_('µ', lambda w: micro_build(O[f'µ-{w}'], G[f'u-{w}']) if f'µ-{w}' in O else None)
    if '¥-Regular' in G:
        yl = [y for y in hlev(O['¥-Regular']) if 150 < y < 420]
        if len(yl) == 4:
            cen = [(yl[0] + yl[1])/2, (yl[2] + yl[3])/2]
            cy_ = []                                              # góc nách tay–thân Y (nút sau điểm đầu): thanh trên nằm hẳn dưới góc ở mọi weight
            for w in ('Regular', 'Bold'):                         # (R góc 325 < mặt thanh 333 < B góc 343 → cấu trúc R / B lệch, Medium gãy 10.8°)
                c_ = parse(G[f'Y-{w}'])[0]
                if c_[1][0] == 'L': cy_.append(c_[1][1][0][1])
            if cy_:
                sh = max(0.0, cen[1] + LINE_T['Regular']*BAR_K/2 - (min(cy_) - 6))
                cen = [cen[0] - sh, cen[1] - sh]
            put_('¥', lambda w: yen_build(O[f'¥-{w}'], G[f'Y-{w}'], cen, LINE_T.get(w, LINE_T['Regular'])*BAR_K) if f'¥-{w}' in O else None)
    if '£-Regular' in G and 'L-Regular' in G:
        WL = {}
        for w in WS_:
            fl = [abs(cc[i][1][2][0] - st[i][0]) for cc in parse(G[f'L-{w}']) for (i, ts, st) in _flares(cc)]
            WL[w] = fl[0] if fl else 130.0
        LS = {}
        for w in WS_:
            sp_ = _hspans(G[f'L-{w}'], 300.0); LS[w] = (sp_[0][1] - sp_[0][0]) if sp_ else None
        put_('£', lambda w: pound_stem(pound_fix(G[f'£-{w}'], w, LINE_T.get(w, LINE_T['Regular'])*BAR_K, WL[w]), LS[w]) if LS[w] else
             pound_fix(G[f'£-{w}'], w, LINE_T.get(w, LINE_T['Regular'])*BAR_K, WL[w]))
    if '$-Regular' in G and 'S-Regular' in G:                     # G65 $ = S Golden + thanh đứng (designer 28/11 chọn)
        put_('$', lambda w: slash_add(O[f'$-{w}'], O[f'S-{w}'], G[f'S-{w}']) if f'$-{w}' in O else None)
    LST = {}
    for w in WS_:
        sp_ = _hspans(G[f'l-{w}'], 300.0) if f'l-{w}' in G else None; LST[w] = (sp_[0][1] - sp_[0][0]) if sp_ else None
    for ch in '†‡':                                               # G65 thân † ‡ = 0.6 × thân l (designer 28/11)
        if f'{ch}-Regular' in G: put_(ch, lambda w, ch=ch: dagger_widen(G[f'{ch}-{w}'], 300.0, 0.6*LST[w]) if LST[w] else None)
    if '¶-Regular' in G:                                          # G65 hai thân ¶ = 0.6 × thân l
        put_('¶', lambda w: stems_widen(G[f'¶-{w}'], 300.0, 0.6*LST[w]) if LST[w] else None)
    if '€-Regular' in G and 'C-Regular' in G:                     # G69 €: C Golden + 2 thanh LINE_T·BAR_K
        put_('€', lambda w: euro_build(O[f'€-{w}'] if f'€-{w}' in O else G[f'€-{w}'], G[f'C-{w}'], LINE_T.get(w, LINE_T['Regular'])*BAR_K))
    print('G59 ký hiệu theo quy tắc Golden:', ''.join(g59))
    if '£-Regular' in G:                                          # G61 cung trên £ mảnh
        rr = {w: pound_arc(G[f'£-{w}'], w) for w in ('Regular', 'Bold')}
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'£-{w}'] = rr[w]
            for w, t in TW.items(): G[f'£-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
    if '8-Regular' in G:                                          # G60 số 8 Bold: đỉnh / đáy vòng = Regular
        r8 = eight_fix(G['8-Regular'], G['8-Regular'], RING_T['Regular']); b8 = eight_fix(G['8-Bold'], G['8-Regular'], RING_T['Bold'])
        if horn_compat(r8, b8):
            G['8-Regular'], G['8-Bold'] = r8, b8
            for w, t in TW.items(): G[f'8-{w}'] = lerp_d(r8, b8, t)
    if '%-Regular' in G and '0-Regular' in G:                     # G66 % ‰: tương phản như 0, khe vòng–xiên đều
        def _thk(d):
            cs = [polys([c])[0] for c in parse(d)]; cs.sort(key=lambda P: -(max(p[0] for p in P) - min(p[0] for p in P)))
            o_, i_ = cs[0], cs[1]
            return max(min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in o_[::2]) for p in i_[::2])
        rk = _thk(G['0-Bold'])/_thk(G['0-Regular'])
        res, inf = pct_fix(G, O, RING_T, rk)
        for ch, rr in res.items():
            if horn_compat(rr['Regular'], rr['Bold']):
                for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w]
                for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
            else: print('G66', ch, 'R/B không tương thích')
        print('G66 % ‰:', {k: (tuple(round(x, 1) for x in v) if isinstance(v, tuple) else (round(v, 1) if v is not None else v)) for k, v in inf.items()}, 'k0', round(rk, 3))
    if '®-Regular' in G:                                          # G67 ®: R từ R Regular, thân × k, nét mảnh giữ
        sp_ = {w: _hspans(G[f'®-{w}'], 300.0) for w in ('Regular', 'Bold')}
        if all(len(v) == 4 for v in sp_.values()):
            k_ = (sp_['Bold'][1][1] - sp_['Bold'][1][0])/(sp_['Regular'][1][1] - sp_['Regular'][1][0])
            rg_ = {w: (hair_thin(G[f'®-{w}'], HAIR_R[0], LINE_T[w]/HAIR_R[0]) if HAIR_R[0] < 0.999 else G[f'®-{w}']) for w in ('Regular', 'Bold')}   # vòng: luật HAIR chung
            rr = {'Regular': reg_fix(G['®-Regular'], rg_['Regular'], 1.0, HAIR_R[0]), 'Bold': reg_fix(G['®-Regular'], rg_['Bold'], k_, HAIR_R[0])}
            if all(rr.values()) and horn_compat(rr['Regular'], rr['Bold']):
                for w in ('Regular', 'Bold'): G[f'®-{w}'] = rr[w]
                for w, t in TW.items(): G[f'®-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
                print('G67 ®: k', round(k_, 3))
            else: print('G67 ® không dựng được')
        else: print('G67 ® khung lạ', {w: len(v) for w, v in sp_.items()})
    if '©-Regular' in G:                                          # G68 ©: c từ c Regular, nét dày × k, nét mảnh giữ
        pr_ = {w: _copy_parts(G[f'©-{w}']) for w in ('Regular', 'Bold')}
        if all(pr_.values()):
            k_ = (pr_['Bold'][4] - pr_['Bold'][3])/(pr_['Regular'][4] - pr_['Regular'][3])
            rr = {'Regular': copy_fix(G['©-Regular'], G['©-Regular'], 1.0), 'Bold': copy_fix(G['©-Regular'], G['©-Bold'], k_)}
            if all(rr.values()) and horn_compat(rr['Regular'], rr['Bold']):
                for w in ('Regular', 'Bold'): G[f'©-{w}'] = rr[w]
                for w, t in TW.items(): G[f'©-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
                print('G68 ©: k', round(k_, 3))
            else: print('G68 © không dựng được')
        else: print('G68 © khung lạ')
    if HAIR_R[0] < 0.999:                                         # G54 trục HAIR cho nhóm không có luật nét mảnh riêng
        for c in sorted(HT_SET - set('ÇçØøÐ%‰®€')):                  # % ‰: G66 dựng với RING_T đã nhân HAIR
            if f'{c}-Regular' not in G: continue
            for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = hair_thin(G[f'{c}-{w}'], HAIR_R[0], LINE_T[w]/HAIR_R[0])
            for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(G[f'{c}-Regular'], G[f'{c}-Bold'], t)
    if '4-Regular' in G:                                          # G56 số 4: loe phải theo weight, đỉnh / đầu trái thanh không gai
        c0 = parse(G['4-Regular'])[0]
        Wr = c0[1][1][2][0] - c0[0][1][0][0] if c0[0][0] == 'M' and c0[1][0] == 'C' else None
        if Wr:
            rr = {w: four_fix(G[f'4-{w}'], w, Wr) for w in ('Regular', 'Bold')}
            if horn_compat(rr['Regular'], rr['Bold']):
                for w in ('Regular', 'Bold'): G[f'4-{w}'] = rr[w]
                for w, t in TW.items(): G[f'4-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
    if '4-Regular' in G:                                          # G71 số 4 kiểu mở theo bản vẽ mới (thay G70)
        rr = {}
        for w in ('Regular', 'Bold'):
            sp_ = _hspans(G[f'4-{w}'], 100.0); ft_ = four_foot(G[f'4-{w}'])
            if len(sp_) != 1 or not ft_: rr[w] = None; continue
            rr[w] = four_smooth(four_open(sp_[0][0], sp_[0][1], ft_, LINE_T[w], LINE_T[w]*BAR_K, ARM_D[w]/ARM_D['Regular']))[0]
        if all(rr.values()) and horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'4-{w}'] = rr[w]
            for w, t in TW.items(): G[f'4-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
            print('G71 số 4 mở: mặt thanh', FOUR_TOP, 'thanh', round(LINE_T['Regular']*BAR_K, 1), 'nhánh', LINE_T['Regular'])
        else: print('G71 số 4 không dựng được')
    if '2-Regular' in G:                                          # G57 móc phải đế số 2 theo bản vẽ, lớn dần theo weight
        rr = {w: two_flare(G[f'2-{w}'], w) for w in ('Regular', 'Bold')}
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'2-{w}'] = rr[w]
            for w, t in TW.items(): G[f'2-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
    if 'S-Regular' in G:                                          # G64b S đồng bộ đường cong thị giác hai bụng (designer duyệt 27/11)
        rr = {w: s_harmonize(G[f'S-{w}']) for w in ('Regular', 'Bold')}
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'S-{w}'] = rr[w]
            for w, t in TW.items(): G[f'S-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
            print('G64b S: đồng bộ đường cong hai bụng')
    if '3-Regular' in G:                                          # G53 góc trên số 3 đúng cap
        rr = {w: three_cap(G[f'3-{w}']) for w in ('Regular', 'Bold')}
        if horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'3-{w}'] = rr[w]
            for w, t in TW.items(): G[f'3-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
        else: print('G53 số 3: R / B lệch cấu trúc')
    nA = []                                                       # G72 chân loe A (cả chữ có dấu)
    for ch in 'AÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÄÅ':
        if f'{ch}-Regular' not in G: continue
        rr = {w: foot_g2(G[f'{ch}-{w}']) for w in ('Regular', 'Bold')}
        if all(v[1] == 1 for v in rr.values()) and horn_compat(rr['Regular'][0], rr['Bold'][0]):
            for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w][0]
            for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'][0], rr['Bold'][0], t)
            nA.append(ch)
    print('G72 chân loe A:', ''.join(nA))
    nY = []                                                       # G73 móc y (cả chữ có dấu, dời theo độ lệch nét chéo)
    def _yxo(d):
        c = parse(d)[0]; segs = [(k, ps) for k, ps in c if k != 'Z']; st = [segs[0][1][0]] + [ps[-1] for k, ps in segs[1:]]
        oi = [i for i in range(1, len(segs)) if segs[i][0] == 'L' and st[i-1][1] < -50 and segs[i][1][0][1] > 100]
        if not oi: return None
        O0, O1 = st[oi[0]-1], segs[oi[0]][1][0]; return O0[0] + (-160.8 - O0[1])*(O1[0] - O0[0])/(O1[1] - O0[1])
    for ch in 'yýỳỷỹỵÿ':
        if f'{ch}-Regular' not in G: continue
        rr = {}
        for w, tk in (('Regular', 90.6), ('Bold', 109.0)):
            try:
                cs_ = parse(G[f'{ch}-{w}']); bi = [i for i, c in enumerate(cs_) if min(p[1] for _, ps in c for p in ps) < -190 and max(p[1] for _, ps in c for p in ps) > 400]
                if len(bi) != 1: raise ValueError
                body = fmt([cs_[bi[0]]]); ref = fmt([c for c in parse(G[f'y-{w}']) if min(p[1] for _, ps in c for p in ps) < -190 and max(p[1] for _, ps in c for p in ps) > 400])
                dx_ = _yxo(body) - _yxo(ref) if ch != 'y' else 0.0
                rr[w] = ' '.join([fmt([c]) for i, c in enumerate(cs_) if i != bi[0]] + [y_hook3(body, tk, dx_)])
            except Exception as e_: rr[w] = None
        if all(rr.values()) and horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w]
            for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
            nY.append(ch)
    print('G73 móc y:', ''.join(nY))
    if 'a-Regular' in G:                                          # G75 a mới (cả chữ có dấu: thay phần thân a, giữ dấu)
        def _body(d):
            return [i for i, c in enumerate(parse(d)) if all(-20 <= p[1] <= 560 and -40 <= p[0] <= 480 for p in polys([c])[0])]
        st_ = {w: [b - a for a, b in _hspans(G[f'a-{w}'], 250.0)][-1] for w in ('Regular', 'Bold')}
        bw_ = {w: [b - a for a, b in _hspans(G[f'a-{w}'], 150.0)][0] for w in ('Regular', 'Bold')}
        AN = {'Regular': a_new(), 'Bold': a_new(st_['Bold'] - st_['Regular'], bw_['Bold'] - bw_['Regular'])}
        if HAIR_R[0] < 0.999: AN = {w: hair_thin(AN[w], HAIR_R[0], LINE_T[w]/HAIR_R[0]) for w in AN}
        ax0 = {w: min(p[0] for i in _body(G[f'a-{w}']) for p in polys([parse(G[f'a-{w}'])[i]])[0]) for w in ('Regular', 'Bold')}
        nA_ = []
        for ch in 'aàáảãạăằắẳẵặâầấẩẫậäå':
            if f'{ch}-Regular' not in G: continue
            rr = {}
            for w in ('Regular', 'Bold'):
                cs_ = parse(G[f'{ch}-{w}']); bi = _body(G[f'{ch}-{w}'])
                if len(bi) != 2: rr[w] = None; continue
                dx = min(p[0] for i in bi for p in polys([cs_[i]])[0]) - ax0[w]
                an = parse(AN[w])
                for c in an:
                    seen = set()
                    for _, ps in c:
                        for p in ps:
                            if id(p) not in seen: seen.add(id(p)); p[0] += dx
                rr[w] = ' '.join([fmt(an)] + [fmt([c]) for i, c in enumerate(cs_) if i not in bi])
            if all(rr.values()) and horn_compat(rr['Regular'], rr['Bold']):
                for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w]
                for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
                nA_.append(ch)
        print('G75 a mới:', ''.join(nA_), 'Δthân', round(st_['Bold'] - st_['Regular'], 1), 'Δbụng', round(bw_['Bold'] - bw_['Regular'], 1))
    nOV = []                                                      # G76 đáy bụng tròn = −11.3
    for ch in 'SUÙÚỦŨỤÛÜƯỪỨỬỮỰŠ359sš©®§':
        if f'{ch}-Regular' not in G: continue
        rr = {w: ov_align(G[f'{ch}-{w}'], deep=(ch == '3')) for w in ('Regular', 'Bold')}
        if any(v[1] for v in rr.values()) and horn_compat(rr['Regular'][0], rr['Bold'][0]):
            for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w][0]
            for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'][0], rr['Bold'][0], t)
            nOV.append(ch)
    print('G76 đáy tròn −11.3:', ''.join(nOV))
    if ',-Regular' in G and '\u0309-Regular' in G:                 # G80 dấu phẩy (+ họ dấu phẩy) + dấu hỏi mới
        CM = {'Regular': comma_new(), 'Bold': comma_new(164/120)}; HK_ = {'Regular': hook_new(), 'Bold': hook_new(203.0/164)}
        QS = {w: quote_set(CM[w], G, w) for w in ('Regular', 'Bold')}
        oldH = {w: G[f'\u0309-{w}'] for w in ('Regular', 'Bold')}
        n80 = []
        for ch in sorted({k.rsplit('-', 1)[0] for k in G if k.endswith('-Regular')}):
            if f'{ch}-Bold' not in G: continue
            rr = {}
            for w in ('Regular', 'Bold'):
                d_ = QS[w][ch] if ch in QS[w] else G[f'{ch}-{w}']
                d_, nh = hook_swap(d_, oldH[w], HK_[w])
                rr[w] = (d_, nh or ch in QS[w])
            if any(v[1] for v in rr.values()) and horn_compat(rr['Regular'][0], rr['Bold'][0]):
                for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w][0]
                for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'][0], rr['Bold'][0], t)
                n80.append(ch)
        print('G80 dấu phẩy / dấu hỏi:', len(n80), ''.join(n80))
    if 'T-Regular' in G and 'E-Regular' in G:                     # G81 loe T = loe E
        rr = {w: t_flare_e(G[f'T-{w}'], G[f'E-{w}']) for w in ('Regular', 'Bold')}
        if all(rr.values()) and horn_compat(rr['Regular'], rr['Bold']):
            for w in ('Regular', 'Bold'): G[f'T-{w}'] = rr[w]
            for w, t in TW.items(): G[f'T-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
            print('G81 loe T = E')
        else: print('G81 T không dựng được')
    n82 = []                                                      # G82 móc trong loe tay chéo V X Y (+ chữ có dấu)
    for ch in 'VXYÝỲỶỸỴŸ':
        if f'{ch}-Regular' not in G: continue
        rr = {w: vxy_soften(G[f'{ch}-{w}'], H*FL_UP) for w, H in (('Regular', 154.0), ('Bold', 168.0))}   # G89 ×1.2
        if all(v[1] for v in rr.values()) and horn_compat(rr['Regular'][0], rr['Bold'][0]):
            for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w][0]
            for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'][0], rr['Bold'][0], t)
            n82.append(ch)
    print('G82 móc trong V X Y:', ''.join(n82))
    if 'V-Regular' in G:                                          # G83 loe ngoài tay mảnh V Bold theo Regular
        kV = ARM_D['Bold']/ARM_D['Regular']
        for ch in 'Vvwyýỳỷỹỵÿ':                                  # (designer 29/11 "v thường bold cũng mất nét": v w y thường cùng lỗi)
            if f'{ch}-Regular' not in G: continue
            b_ = v_outer(G[f'{ch}-Regular'], G[f'{ch}-Bold'], kV, 700.0 if ch == 'V' else 535.0)
            if b_ and horn_compat(G[f'{ch}-Regular'], b_):
                G[f'{ch}-Bold'] = b_
                for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(G[f'{ch}-Regular'], b_, t)
                print('G83 loe ngoài Bold', ch, round(kV, 3))
    nOVn = 0                                                      # G77 nút cực trị về guide số chẵn
    for ch in sorted({k.rsplit('-', 1)[0] for k in G if k.endswith('-Regular')}):
        if f'{ch}-Bold' not in G: continue
        rr = {w: (lambda r1: (lambda r2: (r2[0], r1[1] + r2[1]))(ov_curve(r1[0], ch)))(ov_nodes(G[f'{ch}-{w}'], ch)) for w in ('Regular', 'Bold')}
        if any(v[1] for v in rr.values()) and horn_compat(rr['Regular'][0], rr['Bold'][0]):
            for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w][0]
            for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'][0], rr['Bold'][0], t)
            nOVn += 1
    print('G77 guide 544 / −11 / 711: chữ chỉnh', nOVn)
    if '?-Regular' in G and '2-Regular' in G:                     # G79 ? nét mảnh đỉnh = số 2
        rr = {}
        for w in ('Regular', 'Bold'):
            rr[w] = (q_new() if w == 'Regular' else q_new(34.0, 28.0, 164.0), 0.0)     # G79c bản vẽ mới
        if all(v[1] is not None for v in rr.values()) and horn_compat(rr['Regular'][0], rr['Bold'][0]):
            for w in ('Regular', 'Bold'): G[f'?-{w}'] = rr[w][0]
            for w, t in TW.items(): G[f'?-{w}'] = lerp_d(rr['Regular'][0], rr['Bold'][0], t)
            print('G79 ?: nâng lòng', {w: round(v[1], 1) for w, v in rr.items()})
            if '¿-Regular' in G:                                      # ¿ = ? đã sửa xoay 180° (cùng tâm với ¿ cũ: khớp điểm M)
                rq = {}
                for w in ('Regular', 'Bold'):
                    a_ = parse(G[f'?-{w}'])[0][0][1][0]; b_ = parse(G[f'¿-{w}'])[0][0][1][0]
                    A_, B_ = a_[0] + b_[0], a_[1] + b_[1]; cs_ = parse(G[f'?-{w}']); seen = set()
                    for c in cs_:
                        for _, ps in c:
                            for p in ps:
                                if id(p) in seen: continue
                                seen.add(id(p)); p[0], p[1] = A_ - p[0], B_ - p[1]
                    rq[w] = fmt(cs_)
                if horn_compat(rq['Regular'], rq['Bold']):
                    for w in ('Regular', 'Bold'): G[f'¿-{w}'] = rq[w]
                    for w, t in TW.items(): G[f'¿-{w}'] = lerp_d(rq['Regular'], rq['Bold'], t)
                    print('G79 ¿ = ? xoay')
    nAa = []                                                      # G74 lòng móc trên a (cả chữ có dấu)
    for ch in 'aàáảãạăằắẳẵặâầấẩẫậäå':
        if f'{ch}-Regular' not in G: continue
        rr = {w: a_fair(G[f'{ch}-{w}']) for w in ('Regular', 'Bold')}
        if all(v[1] is not None for v in rr.values()) and horn_compat(rr['Regular'][0], rr['Bold'][0]):
            for w in ('Regular', 'Bold'): G[f'{ch}-{w}'] = rr[w][0]
            for w, t in TW.items(): G[f'{ch}-{w}'] = lerp_d(rr['Regular'][0], rr['Bold'][0], t)
            nAa.append(ch)
    print('G74 móc trên a:', ''.join(nAa))
    json.dump(G, open(os.path.join(OUT, 'outlines.json'), 'w'))
    print('G6 lòng giãn:', {f'{b}-{w}': round(k, 3) for (b, w), k in RINGK.items()})
    print('golden:', len(G), 'glyph ·', len(low), 'ký tự chữ thường nâng x-height', XH0, '→', XH1, '· loe phóng', NF, '· nút nét mảnh dời', NT)

# ---------- G16 đỉnh A giữ mặt cắt (designer 23/11 "đầu A golden bị nhọn chứ không phải cắt như Serif") ----------
# Làm mảnh nét trái A (42 → 34) dời mép ngoài song song → đầu mép trượt trên đường cap, mặt cắt đỉnh hẹp lại (Regular 23 → 19 u,
# Bold 5.4 u → chéo nhau thành nhọn). Đặt lại: điểm trái mặt cắt = điểm phải − bề rộng mặt cắt AnNam Serif (mép mảnh xoay < 1°).
APEX_KEEP = set('AÆ')
APEX_W = 23.3                    # S76 (designer 23/11 "kích thước cắt các weight của A không đều"): mặt cắt đỉnh A mọi weight = Regular

def _isect(p, u, q, v):
    """giao đường (p, hướng u) × (q, hướng v)"""
    den = u[0]*v[1] - u[1]*v[0]
    if abs(den) < 1e-12: return None
    t = ((q[0] - p[0])*v[1] - (q[1] - p[1])*v[0])/den
    return (p[0] + u[0]*t, p[1] + u[1]*t)

def apex_set(d, W):
    """đỉnh A: mặt cắt rộng đúng W. Mép ngoài nét mảnh XOAY quanh điểm chân B (đầu trên = điểm phải − W); mép trong dựng lại song song,
    cách đúng bề dày hiện tại (góc thanh ngang, đỉnh lòng, đoạn chân dưới thanh = giao điểm) → chân loe giữ, nét mảnh đều"""
    cs = parse(d)
    ys = max((pts[-1][1] for c in cs for cmd, pts in c if pts), default=0)
    for c in cs:                                                    # mép ngoài: đoạn L tới điểm đỉnh từ dưới-trái
        for k, (cmd, pts) in enumerate(c):
            if cmd == 'L' and abs(pts[-1][1] - ys) < 0.6 and k > 0 and c[k - 1][1] and c[k - 1][1][-1][1] < ys - 300 and c[k - 1][1][-1][0] < pts[-1][0] + 1:
                L_ = pts[-1]; B = c[k - 1][1][-1]; outer = c; break
        else: continue
        break
    else: return d
    R_ = next((pts[-1] for cmd, pts in outer if pts and abs(pts[-1][1] - ys) < 0.6 and pts[-1] is not L_), None)
    if R_ is None: return d
    u0 = (L_[0] - B[0], L_[1] - B[1]); n0 = math.hypot(*u0); u0 = (u0[0]/n0, u0[1]/n0)
    # lòng: contour không chứa điểm đỉnh; mép trong = đoạn song song u0
    inner = None
    for c in cs:
        if c is outer: continue
        P = [pts[-1] for cmd, pts in c if pts]; n = len(P)
        for i in range(n):
            p1, p2 = P[i], P[(i + 1) % n]; v = (p2[0] - p1[0], p2[1] - p1[1]); vn = math.hypot(*v)
            if vn > 50 and abs(v[0]/vn*u0[1] - v[1]/vn*u0[0]) < 0.03:
                lo, hi = (p1, p2) if p1[1] < p2[1] else (p2, p1)
                other = next(P[j] for j in range(n) if P[j] is not lo and P[j] is not hi)
                inner = (lo, hi, other); break
        if inner: break
    if not inner: return d
    lo, hi, other = inner
    t = abs((lo[0] - B[0])*u0[1] - (lo[1] - B[1])*u0[0])                 # bề dày nét mảnh hiện tại
    Lnew = (R_[0] - W, ys); u = (Lnew[0] - B[0], Lnew[1] - B[1]); nu = math.hypot(*u); u = (u[0]/nu, u[1]/nu)
    nrm = (u[1], -u[0])
    if (lo[0] - B[0])*nrm[0] + (lo[1] - B[1])*nrm[1] < 0: nrm = (-nrm[0], -nrm[1])
    Q = (B[0] + nrm[0]*t, B[1] + nrm[1]*t)                              # một điểm trên mép trong mới
    L_[0], L_[1] = Lnew
    hx = (hi[0] - other[0], hi[1] - other[1])
    lo_n = _isect(Q, u, lo, (1, 0)); hi_n = _isect(Q, u, other, hx)
    if lo_n is None or hi_n is None: return d
    lo[0], lo[1] = lo_n; hi[0], hi[1] = hi_n
    for k, (cmd, pts) in enumerate(outer):                          # đoạn chân dưới thanh (song song cũ, không phải mép ngoài)
        if cmd != 'L' or pts[-1] is L_ or k == 0 or not outer[k - 1][1]: continue
        a_ = outer[k - 1][1][-1]; b_ = pts[-1]; v = (b_[0] - a_[0], b_[1] - a_[1]); vn = math.hypot(*v)
        if vn < 30 or abs(v[0]/vn*u0[1] - v[1]/vn*u0[0]) > 0.03 or max(a_[1], b_[1]) > ys - 100: continue
        for q_ in (a_, b_):
            r = _isect(Q, u, q_, (1, 0)); dxq = r[0] - q_[0]; q_[0] = r[0]
            if q_ is b_ and k + 1 < len(outer) and outer[k + 1][0] == 'C': outer[k + 1][1][0][0] += dxq
            if q_ is a_ and outer[k - 1][0] == 'C': outer[k - 1][1][1][0] += dxq
    return fmt(cs)

def apex_keep(d, d_serif):
    """Golden: mặt cắt đỉnh = AnNam Serif (= APEX_W)"""
    return apex_set(d, APEX_W)

# ---------- G17 chữ có sừng = chữ không sừng đã đồng bộ + mảnh sừng (designer 23/11 "nét mỏng chữ Ở bị mảnh hơn các chữ O còn lại",
# "các nét mảnh của golden vẫn không đều nhau"): sừng dính liền thân → rebase không khớp contour → Ơ Ư xử lý riêng, vòng / thân lệch O U
# (Serif Ơ Bold 68 / O 57; Golden ư 41 / u 34). Thân + dấu = Ó Ò … đã đồng bộ (tịnh tiến như ở nguồn); sừng = phần nguồn ngoài thân
# (thành phần chạm thân), kèm dải chồng 6 u vào thân.
import pathops
HORN = '\u031b'
G17_SKIP = set()           # (S77: horn_splice thay boolean — không còn chữ phải bỏ qua)
def _pp(d):
    p = pathops.Path()
    for c in parse(d):
        for cmd, pts in c:
            if cmd == 'M': p.moveTo(*pts[0])
            elif cmd == 'L': p.lineTo(*pts[0])
            elif cmd == 'C': p.cubicTo(*pts[0], *pts[1], *pts[2])
            elif cmd == 'Z': p.close()
    return p
def _pd(p):
    s_ = ''; last_ = None; first_ = None
    for v, pts in p.segments:
        if pts: last_n = tuple(pts[-1])
        if v == 'moveTo': s_ += 'M%.2f %.2f' % tuple(pts[0]); first_ = tuple(pts[0])
        elif v == 'lineTo': s_ += 'L%.2f %.2f' % tuple(pts[0])
        elif v == 'curveTo': s_ += 'C' + ' '.join('%.2f %.2f' % tuple(q) for q in pts)
        elif v == 'qCurveTo':
            q0 = last_
            for k in range(len(pts) - 1):
                c_ = pts[k]; e_ = pts[k + 1] if k == len(pts) - 2 else ((pts[k][0] + pts[k + 1][0])/2, (pts[k][1] + pts[k + 1][1])/2)
                c1 = (q0[0] + 2/3*(c_[0] - q0[0]), q0[1] + 2/3*(c_[1] - q0[1])); c2 = (e_[0] + 2/3*(c_[0] - e_[0]), e_[1] + 2/3*(c_[1] - e_[1]))
                s_ += 'C%.2f %.2f %.2f %.2f %.2f %.2f' % (*c1, *c2, *e_); q0 = e_
        elif v in ('closePath', 'endPath'): s_ += 'Z'
        if v in ('closePath', 'endPath'): last_ = first_
        elif pts: last_ = tuple(pts[-1])
    return s_
def _op(a, b, op): return pathops.op(a, b, op)
def no_horn(c):
    n = unicodedata.normalize('NFD', c)
    return unicodedata.normalize('NFC', n.replace(HORN, '')) if HORN in n else None
# ---------- G34 sừng ư dính vào loe (designer 25/11 "dấu ư k dính vào loe"): mép trong sừng (từ đỉnh sừng đi xuống) kết thúc TRÊN
# đường cong loe đầu thân phải (điểm nối ở HF_FRAC chiều cao loe), loe giữ nguyên cung của chữ gốc từ điểm nối tới góc đỉnh.
# Trước: Golden — mép trong sừng cắm vào thân DƯỚI loe → khe trắng hẹp giữa loe và sừng; Serif — loe bị thay bằng đoạn thẳng.
HORN_DY = 20.0   # G35 hạ sừng ư ơ thường 20 u (designer 26/11 "dời sừng xuống 1 chút … ơ cho đồng bộ"): đỉnh 570 → 550
HORN_SHIFT = 0.0   # G37 dời ngang sừng ư so với vị trí đầu sừng cũ
HORN_EMBED = 2.0  # G37 chân sừng ư chôn vào thân
HF_CUP = 18.0    # G36 Golden: khoảng lượn từ mép trong sừng vào chân loe
HF_FRAC = 0.15                                                  # 25/11 0.6 lấp mất serif → nối ở chân loe (designer 26/11 "mất nét serif")
def _horn_edges(sg, it):
    """mép ngoài (2 đoạn trước mặt đỉnh, đi lên tới đỉnh) / mép trong (đoạn sau mặt đỉnh) — điểm lấy mẫu"""
    sm = lambda seg, n=30: [_bz(seg, i/n) for i in range(n + 1)]
    n = len(sg)
    outer = [q for k in (it - 2, it - 1) for q in sm(sg[k % n])]
    inner = [q for k in (it + 1, it + 2) for q in sm(sg[k % n])]
    return outer, inner
def _horn_prof(ref_d, h):
    """G36 hồ sơ độ dày sừng ơ: [(khoảng cách dưới đỉnh, độ dày vuông góc)]"""
    for c in parse(ref_d):
        sg = _segs(c); n = len(sg)
        if not sg: continue
        top = max(q[1] for _, _, ps in sg for q in ps)
        if top < h + 2: continue
        it = next((i for i in range(n) if sg[i][1] == 'L' and min(sg[i][0][1], sg[i][2][0][1]) > top - 3), None)
        if it is None: return None
        outer, inner = _horn_edges(sg, it)
        pr = sorted((top - p[1], min(math.dist(p, q) for q in inner)) for p in outer if p[1] > h - 140)
        return pr
    return None
def _prof_at(pr, dy):
    if dy <= pr[0][0]: return pr[0][1]
    for (a, ta), (b, tb) in zip(pr, pr[1:]):
        if a <= dy <= b: return ta + (tb - ta)*(dy - a)/max(1e-9, b - a)
    return pr[-1][1]
def _fit_c(P0, P3, Q):
    """cubic P0 → P3 khớp bình phương tối thiểu các điểm Q (tham số theo dây cung)"""
    import numpy as np
    pts = [P0] + Q + [P3]; L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    ts = [x/L[-1] for x in L]
    A = []; B = []
    for t, q in zip(ts, pts):
        b0, b1, b2, b3 = (1 - t)**3, 3*(1 - t)**2*t, 3*(1 - t)*t*t, t**3
        A.append([b1, b2]); B.append([q[0] - b0*P0[0] - b3*P3[0], q[1] - b0*P0[1] - b3*P3[1]])
    X = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)[0]
    return [list(X[0]), list(X[1]), list(P3)]
def horn_flare(d, base_d, h, frac=None, ref=None):
    frac = HF_FRAC if frac is None else frac
    F = None                                                        # loe phải của chữ gốc: cung C đi lên, kết thúc ở góc đỉnh phải
    for c in parse(base_d):
        for sg in _segs(c):
            p0, k, ps = sg; e = ps[-1]
            if k != 'C': continue
            for a, b in ((p0, e), (e, p0)):
                if abs(b[1] - h) < 1.0 and h - a[1] > 20 and b[0] > a[0] and (F is None or b[0] > F[1][0]):
                    F = (a, b, sg if a is p0 else (tuple(e), 'C', [ps[1], ps[0], list(p0)]))
    if F is None: return d
    S, K, Fs = F
    cs = parse(d)
    for ci, c in enumerate(cs):
        sg = _segs(c); n = len(sg)
        if not sg or max(q[1] for _, _, ps in sg for q in ps) < h + 2: continue
        j = next((i for i in range(n) if math.dist(sg[i][0], K) < 2.0), None)          # đoạn bắt đầu ở góc đỉnh phải
        it = next((i for i in range(n) if sg[i][1] == 'L' and min(sg[i][0][1], sg[i][2][0][1]) > h + 2
                   and min(sg[i][0][0], sg[i][2][0][0]) > K[0] - 5), None)              # mặt đỉnh sừng (bên phải góc loe, trên đỉnh thân)
        if j is None or it is None: return d
        ii = (it + 1) % n
        if sg[ii][1] != 'C': return d
        lo, hi = 0.0, 1.0; yc = S[1] + frac*(K[1] - S[1])
        for _ in range(40):
            m = (lo + hi)/2
            if _bz(Fs, m)[1] < yc: lo = m
            else: hi = m
        tc = (lo + hi)/2; X = list(_bz(Fs, tc))
        p0, _, ps = sg[ii]; J = ps[2]
        T0 = p0; r = math.dist(X, T0)/max(1e-6, math.dist(J, T0))          # co tay nắm theo dây cung mới (giữ hướng hai đầu)
        inner = ('C', [[T0[0] + (ps[0][0] - T0[0])*r, T0[1] + (ps[0][1] - T0[1])*r], [X[0] + (ps[1][0] - J[0])*r, X[1] + (ps[1][1] - J[1])*r], X])
        pr = _horn_prof(ref, h) if ref else None
        if pr:                                                      # G36 mép trong sừng ư = mép ngoài lùi vào đúng độ dày sừng ơ (cùng weight)
            top = max(q[1] for _, _, ps_ in sg for q in ps_)
            outer, _ = _horn_edges(sg, it); outer = outer[::-1]     # từ đỉnh đi xuống
            mid = _bz(sg[ii], 0.5); PLb = polys(parse(base_d))
            def ins(q):
                k_ = 0
                for P_ in PLb:
                    for i_ in range(len(P_)):
                        (x1, y1), (x2, y2) = P_[i_ - 1], P_[i_]
                        if (y1 > q[1]) != (y2 > q[1]) and q[0] < x1 + (q[1] - y1)*(x2 - x1)/(y2 - y1): k_ += 1
                return k_ % 2 == 1
            Q = []
            for a_, b_ in zip(outer, outer[1:]):
                tx, ty = b_[0] - a_[0], b_[1] - a_[1]; tl = math.hypot(tx, ty)
                if tl < 1e-6: continue
                nx, ny = ty/tl, -tx/tl
                if (mid[0] - a_[0])*nx + (mid[1] - a_[1])*ny < 0: nx, ny = -nx, -ny
                t_ = _prof_at(pr, top - a_[1]); q = (a_[0] + nx*t_, a_[1] + ny*t_)
                if q[1] > top - 2: continue
                if ins(q):
                    yq = q[1]
                    if yq > S[1] + 1:                               # chạm loe: điểm nối = điểm loe cùng độ cao
                        lo, hi = 0.0, 1.0
                        for _ in range(40):
                            m = (lo + hi)/2
                            if _bz(Fs, m)[1] < yq: lo = m
                            else: hi = m
                        tc = (lo + hi)/2
                        X = list(_bz(Fs, tc)); Q = [q for q in Q if q[1] > X[1] + 3]
                        if len(Q) >= 4: inner = ('C', _fit_c(list(T0), X, Q))
                    else:                                           # chạm thân DƯỚI loe (Golden: thân cao hơn): mép trong đều nét tới ngang chân loe
                        X = list(S); Q = [q for q in Q if q[1] > X[1] + HF_CUP]   # rồi lượn vào chân loe (khấc đáy tròn)
                        if len(Q) >= 4: inner = ('C', _fit_c(list(T0), X, Q))
                        tc = 0.0
                    break
                Q.append(q)
        up = _cut(Fs, tc, 1.0)
        seq = []; k = j
        while k % n != ii: seq.append((sg[k % n][1], sg[k % n][2])); k += 1
        seq += [inner, up]
        cont = [['M', [list(K)]]] + [[kk, [list(q) for q in ps_]] for kk, ps_ in seq]
        cont[-1][1][-1] = cont[0][1][0]; cont.append(['Z', []])
        cs[ci] = cont
        return fmt(cs)
    return d
def horn_flare_all(G, chars, WS=('Regular', 'Medium', 'SemiBold', 'Bold'), tip_src=None):
    """G37 họ ư thường (ư ứ ừ ử ữ ự) và Ư hoa (Ư Ứ Ừ Ử Ữ Ự): sừng = sừng ơ / Ơ cùng bộ, cùng weight (designer 26/11 "Ư Ơ sừng phải có
    nét tạo giống nhau"). R / B rồi nội suy; nếu không tương thích thì từng weight."""
    n = 0
    for bu, hu, ho, bo in (('u', 'ư', 'ơ', 'o'), ('U', 'Ư', 'Ơ', 'O')):
        if f'{hu}-Regular' not in G or f'{ho}-Regular' not in G: continue
        h = max(p[1] for pl in polys(parse(G[f'{bu}-Regular'])) for p in pl)
        def tip_of(D_, w):                                          # đầu sừng của chữ KHÔNG dấu, chỉ xét phần cao hơn đỉnh thân
            P = [p for pl in polys(parse(D_[f'{hu}-{w}'])) for p in pl if p[1] > h + 2]
            t_ = max(p[1] for p in P); return max(p[0] for p in P if p[1] > t_ - 3)
        ux = lambda D_, w: max(p[0] for pl in polys(parse(D_[f'{bu}-{w}'])) for p in pl)
        SRC_ = tip_src if tip_src is not None else G
        TIP = {w: tip_of(SRC_, w) + (ux(G, w) - ux(SRC_, w) if tip_src is not None else 0.0) for w in WS if f'{hu}-{w}' in SRC_}
        for c in chars:
            if unicodedata.normalize('NFD', c)[0] != bu or not no_horn(c) or f'{c}-Regular' not in G: continue
            b2 = no_horn(c)
            rr = {}
            for w in WS:
                if f'{c}-{w}' not in G: continue
                r_ = horn_from_o(TIP[w], G[f'{ho}-{w}'], G[f'{bo}-{w}'], G[f'{b2}-{w}'])
                if r_ is None and bu == 'u': r_ = horn_flare(G[f'{c}-{w}'], G[f'{b2}-{w}'], h, ref=G.get(f'ơ-{w}'))
                rr[w] = r_ or G[f'{c}-{w}']
            if horn_compat(rr['Regular'], rr['Bold']):
                for w in ('Regular', 'Bold'): G[f'{c}-{w}'] = rr[w]
                for w, t in TW.items(): G[f'{c}-{w}'] = lerp_d(rr['Regular'], rr['Bold'], t)
            else:
                for w, d in rr.items(): G[f'{c}-{w}'] = d
            n += 1
    print('G37 sừng ư Ư = sừng ơ Ơ:', n)
# ---------- G37 sừng ư = sừng ơ (designer 26/11 "phần nối và độ cong sừng ư có vẻ khác ơ"): lấy nguyên chuỗi sừng của ơ cùng bộ /
# cùng weight, dời ngang cho đầu sừng ở đúng vị trí đầu sừng ư hiện có. Mép trong: kéo dài theo tiếp tuyến cuối vào thân (gặp loe → khấc
# chữ V như ơ gặp vòng). Mép ngoài: chân rời thân phải NẰM NGANG rồi cong lên, liền tiếp tuyến với cung sừng ơ (không gờ nhọn).
def _horn_run(src_c, src_b, tol=2.5):
    SC, SB_ = parse(src_c), parse(src_b); ss = [_segs(c) for c in SB_]
    on = lambda q: min(_near(s_, q)[0] for s_ in ss if s_) <= tol*tol
    for c in SC:
        sg = _segs(c); n = len(sg); off = [not on(sg[i][2][-1]) for i in range(n)]
        if not any(off) or all(off): continue
        i0 = next(i for i in range(n) if off[i] and not off[i - 1]); j = i0
        while off[j % n]: j += 1
        return [sg[k % n] for k in range(i0, j + 1)]
    return None
def horn_from_o(cur, ro, o, ub, embed=3.0, shift=None):
    run = _horn_run(ro, o)
    if not run: return None
    top_of = lambda d: max(p[1] for pl in polys(parse(d)) for p in pl)
    def tipx(d):
        t = top_of(d); return max(p[0] for pl in polys(parse(d)) for p in pl if p[1] > t - 3)
    rp = [q for _, _, ps in run for q in ps]; rt = max(q[1] for q in rp)
    tip_ro = max(q[0] for q in rp if q[1] > rt - 3)                 # đầu sừng tính trên CHUỖI SỪNG (không lẫn đỉnh vòng O hoa)
    sx = (cur if isinstance(cur, (int, float)) else tipx(cur)) - tip_ro + (HORN_SHIFT if shift is None else shift)
    run = [((p0[0] + sx, p0[1]), k, [[x + sx, y] for x, y in ps]) for p0, k, ps in run]
    a, e = run[0][0], run[-1][2][-1]
    if a[1] > e[1]:                                                 # chuỗi phải đi từ chân NGOÀI (thấp) lên đỉnh rồi xuống mép trong
        run = [(tuple(ps[-1]), k, ([[p0[0], p0[1]]] if k == 'L' else [ps[1], ps[0], [p0[0], p0[1]]])) for p0, k, ps in reversed(run)]
        a, e = run[0][0], run[-1][2][-1]
    PL = polys(parse(ub))
    def ins(q):
        k_ = 0
        for P_ in PL:
            for i_ in range(len(P_)):
                (x1, y1), (x2, y2) = P_[i_ - 1], P_[i_]
                if (y1 > q[1]) != (y2 > q[1]) and q[0] < x1 + (q[1] - y1)*(x2 - x1)/(y2 - y1): k_ += 1
        return k_ % 2 == 1
    def edge_x(y):
        xs = []
        for P_ in PL:
            for i_ in range(len(P_)):
                (x1, y1), (x2, y2) = P_[i_ - 1], P_[i_]
                if (y1 > y) != (y2 > y): xs.append(x1 + (y - y1)*(x2 - x1)/(y2 - y1))
        return max(xs)
    s0 = run[0]; h0 = s0[2][0] if s0[1] == 'C' else s0[2][0]
    ta = (h0[0] - a[0], h0[1] - a[1]); la = math.hypot(*ta); ta = (ta[0]/la, ta[1]/la)      # hướng rời chân ngoài (đi lên)
    Ps = None                                                       # mép ngoài kéo dài ngược tiếp tuyến tới khi vào thân (góc nối như ơ gặp vòng)
    for k_ in range(2, 200, 2):
        q = (a[0] - ta[0]*k_, a[1] - ta[1]*k_)
        if ins(q): Ps = [q[0] - ta[0]*embed, q[1] - ta[1]*embed]; break
    if Ps is None: return None
    foot = ('L', [list(a)])
    s1 = run[-1]; h1 = s1[2][1] if s1[1] == 'C' else s1[0]
    te = (e[0] - h1[0], e[1] - h1[1]); le = math.hypot(*te); te = (te[0]/le, te[1]/le)
    E = None
    for k_ in range(4, 200, 4):
        q = (e[0] + te[0]*k_, e[1] + te[1]*k_)
        if ins(q): E = (q[0] + te[0]*embed*2, q[1] + te[1]*embed*2); break
    if E is None: return None
    d = 'M%.2f %.2f' % tuple(Ps) + foot[0] + ' '.join('%.2f %.2f' % tuple(q) for q in foot[1])
    for p0, k, ps in run: d += k + ' '.join('%.2f %.2f' % tuple(q) for q in ps)
    d += 'L%.2f %.2f' % E + 'Z'
    out = _op(_pp(ub), _pp(d), pathops.PathOp.UNION); out.convertConicsToQuads()
    return _pd(out)
# ---------- G39 (designer 26/11 "2 đầu chân loe của s zoom gần có lỗi gãy nét", "đuôi y cũng vậy")
# s: đoạn cong ngắn đi vào mũi loe có điểm uốn (tay nắm cuối quặt ngược) → kéo tay nắm cuối về phía tay nắm đầu (hết uốn).
# y: đáy đuôi phẳng lại (điểm thứ hai cùng cao độ đáy); cung mép trên nối vào mép trái nét chéo: tay nắm tại chỗ nối dài ra YT_JOIN_K,
# tay nắm ở mũi ngắn lại YT_TIP_K → chỗ nối hết cong gắt.
YT_JOIN_K, YT_TIP_K = 1.8, 0.75
YT_THIN = 0.8                  # G41 móc đuôi y mỏng đi: mép trên (J → mũi) hạ về phía đáy × 0.8 (designer 26/11 "phần móc đuôi y hơi dày")
def tip_unwiggle(d, maxch=60.0, k=0.4):
    cr_ = lambda a, b: a[0]*b[1] - a[1]*b[0]
    cs = parse(d)
    for c in cs:
        segs = [i for i, (cmd, ps) in enumerate(c) if cmd in 'LC']
        for j, i in enumerate(segs):
            cmd, ps = c[i]
            if cmd != 'C': continue
            s0 = c[i - 1][1][-1]; h1, h2, e = ps
            v0 = (h1[0] - s0[0], h1[1] - s0[1]); v1 = (h2[0] - h1[0], h2[1] - h1[1]); v2 = (e[0] - h2[0], e[1] - h2[1])
            c1, c2 = cr_(v0, v1), cr_(v1, v2)
            if c1*c2 >= 0 or math.dist(s0, e) > maxch or min(abs(c1), abs(c2)) < 20: continue
            b = c[segs[(j + 1) % len(segs)]][1][0]
            ti = math.atan2(e[1] - h2[1], e[0] - h2[0]); to = math.atan2(b[1] - e[1], b[0] - e[0])
            if abs((math.degrees(to - ti) + 180) % 360 - 180) < 30: continue   # chỉ đoạn đi vào GÓC (mũi loe)
            ps[1] = [e[0] + (h1[0] - e[0])*k, e[1] + (h1[1] - e[1])*k]
    return fmt(cs)
def amp_waist(d, maxl=35.0):
    """G40 & (designer 26/11 "bụng nối của & có khấc hở"): eo phải — mép nét chéo (L) → mẩu cong ngắn (gờ) → bụng trên. Bỏ gờ: kéo
    dài mép chéo tới khi cắt cung bụng trên, cắt bụng trên tại đó (khấc chữ V gọn, không bậc)."""
    cs = parse(d); c = cs[0]; sg = _segs(c); n = len(sg)
    for i in range(n):
        a, b, cc = sg[i], sg[(i + 1) % n], sg[(i + 2) % n]
        if a[1] != 'L' or b[1] != 'C' or cc[1] != 'C': continue
        if math.dist(b[0], b[2][-1]) > maxl or math.dist(cc[0], cc[2][-1]) < 80: continue
        P0, P1 = a[0], a[2][0]; dx, dy = P1[0] - P0[0], P1[1] - P0[1]
        best = None
        for k in range(1, 400):
            t = k/400; q = _bz(cc, t)
            cr_ = (q[0] - P0[0])*dy - (q[1] - P0[1])*dx
            if best is not None and (cr_ > 0) != (best[1] > 0):
                lo, hi = best[0], t
                for _ in range(40):
                    m = (lo + hi)/2; qm = _bz(cc, m); cm = (qm[0] - P0[0])*dy - (qm[1] - P0[1])*dx
                    if (cm > 0) == (best[1] > 0): lo = m
                    else: hi = m
                tx = (lo + hi)/2; X = list(_bz(cc, tx))
                if (X[0] - P1[0])*dx + (X[1] - P1[1])*dy < 0: return d    # phải nằm PHÍA TRƯỚC mép chéo (kéo dài)
                newc = []
                for j in range(n):
                    if j == (i + 1) % n: continue
                    p0, k_, ps = sg[j]
                    if j == i: newc.append(('L', [X]))
                    elif j == (i + 2) % n: kk, pp = _cut(cc, tx, 1.0); newc.append((kk, pp))
                    else: newc.append((k_, [list(q) for q in ps]))
                start = sg[(i + 2) % n][0] if (i + 1) % n == 0 else sg[0][0]
                cont = [['M', [list(X) if (i + 1) % n == 0 else list(sg[0][0])]]] + [[k_, ps] for k_, ps in newc] + [['Z', []]]
                cs[0] = cont
                return fmt(cs)
            best = (t, cr_)
    return d
def straighten_ll(d, maxdeg=8.0):
    """G44 hai đoạn thẳng nối nhau gần thẳng hàng (gãy < maxdeg, vd. mép chéo W Bold từ w_thin) → điểm giữa chiếu lên đường nối hai đầu"""
    cs = parse(d)
    for c in cs:
        for i in range(1, len(c) - 1):
            if c[i][0] != 'L' or c[i + 1][0] != 'L': continue
            a = c[i - 1][1][-1]; b = c[i][1][0]; e = c[i + 1][1][0]
            t1 = math.atan2(b[1] - a[1], b[0] - a[0]); t2 = math.atan2(e[1] - b[1], e[0] - b[0])
            dd = abs((math.degrees(t2 - t1) + 180) % 360 - 180)
            if 0.3 < dd < maxdeg and math.dist(a, b) > 30 and math.dist(b, e) > 30:
                ux, uy = e[0] - a[0], e[1] - a[1]; L2 = ux*ux + uy*uy
                t = ((b[0] - a[0])*ux + (b[1] - a[1])*uy)/L2
                b[0], b[1] = a[0] + ux*t, a[1] + uy*t
    return fmt(cs)
def y_tail_fix(d):
    cs = parse(d)
    ci = min(range(len(cs)), key=lambda i: min(p[1] for _, ps in cs[i] for p in ps) if cs[i] else 1e9)
    c = cs[ci]
    if len(c) < 4 or c[0][0] != 'M' or c[1][0] != 'L': return d
    BL = c[0][1][0]; B2 = c[1][1][0]
    if abs(B2[1] - BL[1]) < 6: B2[1] = BL[1]
    i = max(i for i, (k, ps) in enumerate(c) if k == 'C'); J = c[i - 1][1][-1]; h1, h2, T = c[i][1]
    c[i][1][0] = [J[0] + (h1[0] - J[0])*YT_JOIN_K, J[1] + (h1[1] - J[1])*YT_JOIN_K]
    c[i][1][1] = [T[0] + (h2[0] - T[0])*YT_TIP_K, T[1] + (h2[1] - T[1])*YT_TIP_K]
    yb = BL[1]; A = c[i - 2][1][-1]; h1 = c[i][1][0]; h2 = c[i][1][1]      # G41: hạ mép trên móc về phía đáy (J trượt trên mép chéo)
    ny = yb + (J[1] - yb)*YT_THIN; t = (ny - A[1])/(J[1] - A[1]); nJ = [A[0] + (J[0] - A[0])*t, ny]
    d1 = (h1[0] - J[0], h1[1] - J[1]); J[0], J[1] = nJ; h1[0], h1[1] = nJ[0] + d1[0], nJ[1] + d1[1]
    for p_ in (h2, T): p_[1] = yb + (p_[1] - yb)*YT_THIN
    return fmt(cs)
# ---------- G42 chân loe NÉT MẢNH dài, lài như móc Z / T (designer 26/11 "Chân loe nét mảnh của M, N, W, V, Y, X, K cũng nên lài như Z
# và T", "chữ thường w v x y", "chân loe A cũng vậy"): cung loe nối mép nét (đoạn thẳng xiên / đứng) với mũi trên đường chân / đỉnh
# (đoạn ngang). Chỉ nét MẢNH (bề dày đo vuông góc < TF_THICK). Điểm nối trên mép nét trượt xa mũi hơn để chiều sâu cung = TF_K × cũ;
# tay nắm tại điểm nối dọc theo mép nét (liền tiếp tuyến), tay nắm ở mũi giữ hướng, co giãn theo dây cung.
TF_K, TF_THICK, TF_SET = float(os.environ.get('DIZAI_TF_K', 2.4)), 60.0, set('AKMNVWXYvwxy')
TF_WK = float(os.environ.get('DIZAI_TF_WK', 1.3))
TF_K_LOW, TF_WK_LOW = 1.8, 1.15
TF_DCAP = 0.26
TF_DABS = {'A': 0.226}           # G42 chân loe phía lòng A cao bằng loe trong nét mảnh V (161 / 711) (designer 26/11 "chân loe nét mỏng A nên giống của V")
TF_K_CH = {'A': float(os.environ.get('DIZAI_TF_KA', 2.4)), 'K': float(os.environ.get('DIZAI_TF_KK', 1.4))}   # G42 riêng từng chữ (designer 26/11 "chân loe A ở nét mỏng cao lên xíu")
TF_HV = float(os.environ.get('DIZAI_TF_HV', 0.12))
TF_HT, TF_HN = float(os.environ.get('DIZAI_TF_HT', 0.5)), float(os.environ.get('DIZAI_TF_HN', 0.55))   # tay nắm cung loe (tỉ lệ khoảng tới góc)   # G42 hệ số bề ngang loe (mũi ra xa mép nét)
TF_N = [0]
def thin_flare(d, k=None, wk=None, dabs=None):
    k = TF_K if k is None else k
    wk = TF_WK if wk is None else wk
    cs = parse(d); PL = polys(cs); HMAX = max(p[1] for P_ in PL for p in P_)
    def ins(q):
        n_ = 0
        for P_ in PL:
            for i_ in range(len(P_)):
                (x1, y1), (x2, y2) = P_[i_ - 1], P_[i_]
                if (y1 > q[1]) != (y2 > q[1]) and q[0] < x1 + (q[1] - y1)*(x2 - x1)/(y2 - y1): n_ += 1
        return n_ % 2 == 1
    hor_ = lambda a, b: abs(a[1] - b[1]) < 0.6 and abs(a[0] - b[0]) > 10
    edge_ = lambda a, b: abs(a[1] - b[1]) > 60
    for c in cs:                                                  # bỏ đoạn thẳng NGẮN chen giữa cung loe và mép nét (W: lệch 2° → gãy)
        i = 1
        while i + 1 < len(c):
            k0, k1 = c[i][0], c[i + 1][0]
            if k0 == 'L' and k1 == 'L' and i >= 1 and c[i - 1][0] == 'C':
                a = c[i - 1][1][-1]; b = c[i][1][0]; e2 = c[i + 1][1][0]
                if math.dist(a, b) < 25 and math.dist(b, e2) > 60:
                    c[i - 1][1][-1][0], c[i - 1][1][-1][1] = b[0], b[1]; del c[i]; continue
            if k0 == 'L' and k1 == 'L' and i + 2 < len(c) and c[i + 2][0] == 'C':
                a = c[i][1][0]; b = c[i + 1][1][0]; a0 = c[i - 1][1][-1]
                if math.dist(a, b) < 25 and math.dist(a0, a) > 60:
                    del c[i + 1]; continue
            i += 1
    for c in cs:                                                  # gộp cung loe 2 đoạn (W) → 1 cung, rồi xử lý như mọi chân loe
        i = 1
        while i + 2 < len(c):
            if c[i][0] == 'C' and c[i + 1][0] == 'C' and c[i - 1][0] == 'L' and c[i + 2][0] == 'L':
                a0 = c[i - 2][1][-1] if i >= 2 else c[0][1][0]; a1 = c[i - 1][1][-1]
                b0 = c[i + 1][1][-1]; b1 = c[i + 2][1][-1]
                if (hor_(a0, a1) and edge_(b0, b1)) or (edge_(a0, a1) and hor_(b0, b1)):
                    c[i:i + 2] = [['C', [c[i][1][0], c[i + 1][1][1], c[i + 1][1][2]]]]
            i += 1
    for c in cs:
        segs = [(kk, ps) for kk, ps in c if kk in 'LC']
        if not segs: continue
        M0 = c[0][1][0]
        starts = [M0] + [ps[-1] for _, ps in segs[:-1]]
        if math.dist(segs[-1][1][-1], M0) > 0.01:                    # đoạn đóng ngầm
            segs.append(('L', [M0])); starts.append(c[-2][1][-1] if c[-1][0] == 'Z' else c[-1][1][-1])
        n = len(segs)
        hor = lambda a, b: abs(a[1] - b[1]) < 0.6 and abs(a[0] - b[0]) > 10
        edge = lambda a, b: abs(a[1] - b[1]) > 60
        todo = []
        for j in range(n):
            kk, ps = segs[j]
            if kk != 'C': continue
            s0, e0 = starts[j], ps[2]
            pk, pps = segs[j - 1]; nk, nps = segs[(j + 1) % n]
            pa, pb = starts[j - 1], pps[-1]; na, nb = e0, nps[-1]
            if pk == 'L' and nk == 'L' and edge(pa, pb) and hor(na, nb): todo.append((j, 'start', s0, e0, pa))      # nút = đầu cung
            elif pk == 'L' and nk == 'L' and hor(pa, pb) and edge(na, nb): todo.append((j, 'end', e0, s0, nb))     # nút = cuối cung
        for j, side, node, tip, far in todo:
            ux, uy = far[0] - node[0], far[1] - node[1]; ul = math.hypot(ux, uy); ux, uy = ux/ul, uy/ul   # dọc mép, rời mũi
            q = (node[0] + ux*30, node[1] + uy*30); th = None
            for sg in (1, -1):
                nx, ny = -uy*sg, ux*sg
                if not ins((q[0] + nx*3, q[1] + ny*3)): continue
                t_ = 3
                while t_ < 200 and ins((q[0] + nx*t_, q[1] + ny*t_)): t_ += 2
                th = t_
            if th is None or th > TF_THICK: continue                  # nét đậm: giữ nguyên
            D = abs(tip[1] - node[1])
            if D < 5 or abs(uy) < 0.2: continue
            Dt = min(k*D, TF_DCAP*HMAX*max(1.0, k/TF_K))                               # trần chiều cao cung loe (v y: mép ngoài vốn đã cong dài)
            lim = 0.3*ul
            if dabs and ul < 0.5*HMAX:                                # mép nét bị thanh cắt ngắn (lòng A): cung loe cao theo chuẩn tuyệt đối
                Dt = max(Dt, dabs*HMAX); lim = ul - 12.0                 # (chừa 12 u trước chỗ gặp thanh)
            if Dt <= D + 1: continue
            ext = min((Dt - D)/abs(uy), lim); TF_N[0] += 1
            ps = segs[j][1]
            hT = ps[1] if side == 'start' else ps[0]; hN = ps[0] if side == 'start' else ps[1]
            if wk != 1.0:                                             # loe rộng thêm: mũi trượt ra ngoài dọc đoạn ngang
                xs_ = node[0] + (tip[1] - node[1])*ux/uy if abs(uy) > 1e-6 else node[0]   # mép nét kéo tới cao độ mũi
                sg_ = 1 if tip[0] > xs_ else -1
                tip[0] = xs_ + sg_*abs(tip[0] - xs_)*wk
            ch0 = math.dist(node, tip)
            node[0], node[1] = node[0] + ux*ext, node[1] + uy*ext
            ch1 = math.dist(node, tip)
            cx_ = node[0] + (tip[1] - node[1])*ux/uy                  # góc: mép nét kéo dài gặp đường chân / đỉnh
            hT[0], hT[1] = tip[0] + (cx_ - tip[0])*TF_HT, tip[1] + (node[1] - tip[1])*TF_HV   # tay nắm ở mũi: về phía góc, chếch nhẹ (mũi không nhọn 0°)
            hN[0], hN[1] = node[0] - ux*TF_HN*abs(tip[1] - node[1])/abs(uy), node[1] - uy*TF_HN*abs(tip[1] - node[1])/abs(uy)   # dọc mép nét về góc
    return fmt(cs)
# ---------- G43 móc j = móc t lật gương (designer 26/11 "bụng cong của móc t và j phải đồng bộ"): chuỗi móc t (2 cung ngoài, nhát cắt
# đứng, 2 cung lòng) lật ngang quanh trục giữa mép thân, dời xuống đáy j; thay chuỗi móc j (cung lòng → nhát cắt → cung ngoài).
TH_K = 0.6                     # G45 đáy móc t (→ j) = 0.6 × độ dày cũ (designer 26/11 "bụng khoét của móc t và j nên sâu hơn để đáy là nét mảnh")
def t_hook_deep(d, k=None):
    k = TH_K if k is None else k
    cs = parse(d); c = cs[0]
    ci = None
    for i, (kk, ps) in enumerate(c):
        if kk == 'L' and i > 0:
            a = c[i - 1][1][-1]; b = ps[0]
            if abs(a[0] - b[0]) < 0.6 and 40 < abs(a[1] - b[1]) < 200 and min(a[1], b[1]) < 50 and (ci is None or a[0] > c[ci - 1][1][-1][0]): ci = i
    if ci is None or ci + 2 >= len(c) or c[ci + 1][0] != 'C' or c[ci + 2][0] != 'C': return d
    B = c[ci + 1][1][2]
    yb = min(p[1] for p in polys(cs)[0] if abs(p[0] - B[0]) < 25)      # đáy ngoài dưới điểm đáy lòng
    dl = (B[1] - yb)*(1 - k)
    for q in (c[ci + 1][1][1], B, c[ci + 2][1][0]): q[1] -= dl
    return fmt(cs)
def l_hook_from_t(dl, dt):
    """G46 móc l = đúng móc t (designer 26/11 "móc chữ l đồng bộ với t"): 2 cung ngoài, nhát cắt, 2 cung lòng của t dời ngang vào thân l"""
    L = parse(dl); lc = L[0]; tc = parse(dt)[0]
    def cut(c):
        best = None
        for i, (k, ps) in enumerate(c):
            if k != 'L' or i < 3: continue
            a = c[i - 1][1][-1]; b = ps[0]
            if abs(a[0] - b[0]) < 0.6 and 40 < abs(a[1] - b[1]) < 200 and min(a[1], b[1]) < 50 and (best is None or a[0] > c[best - 1][1][-1][0]): best = i
        return best
    li, ti = cut(lc), cut(tc)
    if li is None or ti is None or li + 2 >= len(lc) or ti + 2 >= len(tc): return dl
    if [lc[li + k][0] for k in (-2, -1, 1, 2)] != ['C', 'C', 'C', 'C'] or [tc[ti + k][0] for k in (-2, -1, 1, 2)] != ['C', 'C', 'C', 'C']: return dl
    dx = lc[li - 3][1][-1][0] - tc[ti - 3][1][-1][0]
    for k in (-2, -1, 0, 1, 2):
        lc[li + k] = [tc[ti + k][0], [[p[0] + dx, p[1]] for p in tc[ti + k][1]]]
    lc[li - 3][1][-1][1] = tc[ti - 3][1][-1][1]                     # điểm rời mép thân ngoài cùng cao độ với t
    return fmt(L)
def f_from_t(df, dt):
    """G48 móc trên f = móc t lật dọc (designer 26/11 "bụng khoét móc trên của f cũng chưa đồng bộ với t"): chuỗi móc t (2 cung ngoài,
    nhát cắt, 2 cung lòng) lật quanh trục ngang sao cho đáy ngoài t thành đỉnh f hiện tại; thay chuỗi (cung lòng → nhát cắt → cung ngoài) của f"""
    F = parse(df); fc = F[0]; tc = parse(dt)[0]
    ti = None
    for i, (k, ps) in enumerate(tc):
        if k == 'L' and i >= 3:
            a = tc[i - 1][1][-1]; b = ps[0]
            if abs(a[0] - b[0]) < 0.6 and 40 < abs(a[1] - b[1]) < 200 and min(a[1], b[1]) < 50 and (ti is None or a[0] > tc[ti - 1][1][-1][0]): ti = i
    fi = None
    for i, (k, ps) in enumerate(fc):
        if k == 'L' and i >= 2:
            a = fc[i - 1][1][-1]; b = ps[0]
            if abs(a[0] - b[0]) < 0.6 and 40 < abs(a[1] - b[1]) < 200 and max(a[1], b[1]) > 600: fi = i
    if ti is None or fi is None or fi + 1 >= len(fc): return df
    if [tc[ti + k][0] for k in (-2, -1, 1, 2)] != ['C', 'C', 'C', 'C'] or fc[fi - 1][0] != 'C' or fc[fi + 1][0] != 'C': return df
    ftop = max(p[1] for p in polys(F)[0]); tbot = min(p[1] for _, ps in tc[ti - 2:ti + 3] for p in ps)
    tbot = min(tbot, min(p[1] for p in polys([tc])[0]))
    ay = ftop + tbot
    fl = lambda p: [p[0], ay - p[1]]
    hook = [(tc[ti + k][0], tc[ti + k][1]) for k in (-2, -1, 0, 1, 2)]
    starts = [tc[ti - 3][1][-1]] + [ps[-1] for _, ps in hook[:-1]]
    seq = []
    for (k, ps), st in zip(reversed(hook), reversed(starts)):
        seq.append(['L', [fl(st)]] if k == 'L' else ['C', [fl(ps[1]), fl(ps[0]), fl(st)]])
    p_ = fl(hook[-1][1][-1]); ybar = fc[fi - 3][1][-1][1] if fi >= 3 else -1e9
    if p_[1] < ybar + 4: p_[1] = ybar + 4                              # không thấp hơn mặt trên thanh f (Bold: móc t thấp hơn)
    fc[fi - 2][1][-1][0], fc[fi - 2][1][-1][1] = p_                    # mép phải thân lên tới điểm đầu móc mới
    end_ = seq[-1][1][-1]
    fc[fi - 1:fi + 2] = seq
    if fi + 1 == len(fc) - 1 or fc[-1][0] == 'Z':                       # điểm cuối móc = điểm đầu contour (M)
        fc[0][1][0][0], fc[0][1][0][1] = end_[0], end_[1]; seq[-1][1][-1] = fc[0][1][0]
    return fmt(F)
def j_from_t(dj, dt):
    T = parse(dt)[0]; J = parse(dj); jc = J[0]
    def cut_idx(c, side):
        best = None
        for i, (k, ps) in enumerate(c):
            if k != 'L' or i == 0: continue
            a = c[i - 1][1][-1]; b = ps[0]
            if abs(a[0] - b[0]) < 0.6 and 40 < abs(a[1] - b[1]) < 200 and min(a[1], b[1]) < 200:
                if best is None or (side*a[0] > side*c[best - 1][1][-1][0]): best = i
        return best
    ti = cut_idx(T, 1); ji = cut_idx(jc, -1)
    if ti is None or ji is None or ti < 3 or ji < 4: return dj
    if not all(T[ti + k][0] == 'C' for k in (-2, -1, 1, 2)) or not all(jc[ji + k][0] == 'C' for k in (-3, -2, -1, 1, 2)): return dj
    t0 = T[ti - 3][1][-1]                                         # điểm rời thân ngoài của t
    hook = [(T[ti + k][0], T[ti + k][1]) for k in (-2, -1, 0, 1, 2)]
    pts = [t0] + [ps[-1] for _, ps in hook]
    tb = min(p[1] for _, ps in hook for p in ps); jb = min(p[1] for _, ps in jc[ji - 3:ji + 3] for p in ps)
    xr = jc[ji + 2][1][-1][0]; ax = t0[0] + xr; dy = jb - tb
    mir = lambda p: [ax - p[0], p[1] + dy]
    # đảo chiều chuỗi + lật gương (giữ chiều contour)
    seq = []; starts = [t0] + [ps[-1] for _, ps in hook[:-1]]
    for (k, ps), st in zip(reversed(hook), reversed(starts)):
        if k == 'L': seq.append(['L', [mir(st)]])
        else: seq.append(['C', [mir(ps[1]), mir(ps[0]), mir(st)]])
    new_start = mir(hook[-1][1][-1])
    prev = jc[ji - 4][1]; prev[-1] = new_start                    # cuối mép thân trong j → điểm đầu móc mới
    jc[ji - 3:ji + 3] = seq
    return fmt(J)
# ---------- G50 chữ ghép ff ft tf tt (designer 26/11 "cặp chữ ghép tf ff gạch nối không đồng bộ độ dày với gạch ngang t f"; "chữ ft
# chữ t bất đồng bộ với t"): dựng lại từ t / f GOLDEN (cùng luật của ext ghép ở AnNam Serif, ref/symbols.py): chữ sau dời
# dl = mép phải thân f + lòng n − mép trái thân f (đo ở y 250); thanh nối = dải thanh t (đúng cao độ, đúng độ dày) từ mép phải
# thanh chữ trước tới thân chữ sau.
def _hspans(d, y):
    xs = []
    for pl in polys(parse(d)):
        for i in range(len(pl)):
            (x0, y0), (x1, y1) = pl[i], pl[(i + 1) % len(pl)]
            if (y0 - y)*(y1 - y) < 0: xs.append(x0 + (y - y0)*(x1 - x0)/(y1 - y0))
    xs.sort(); return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]
LIG_K = 0.8                                                       # G112 khoảng thân chữ ghép = 0.8 × lòng n (designer 02/12 "giảm khoảng cách ff ft tf tt")
def lig_build(da, db, df, dn, dt):
    sn = _hspans(dn, 250); st = _hspans(df, 250)
    if len(sn) < 2 or not st: return None
    dl = st[0][1] + LIG_K*(sn[1][0] - sn[0][1]) - st[0][0]
    ys = sorted(set(round(p[1], 2) for pl in polys(parse(dt)) for p in pl if 400 < p[1] < 560))
    yt = max(ys); yb = max(y for y in ys if y < yt - 5)             # thanh t: mặt trên (x-height) / mặt dưới
    ym = (yt + yb)/2
    ra = max(x for x0, x in _hspans(da, ym))                         # mép phải thanh chữ trước
    lb = min(x for x, x1 in _hspans(db, ym - 200)) + dl              # mép trái thân chữ sau (dưới thanh)
    bar = pathops.Path(); bar.moveTo(ra - 5, yb); bar.lineTo(lb + 5, yb); bar.lineTo(lb + 5, yt); bar.lineTo(ra - 5, yt); bar.close()
    B = _pp(fmt([[[k, [[x + dl, y] for x, y in ps]] for k, ps in c] for c in parse(db)]))
    out = _op(_op(_pp(da), B, pathops.PathOp.UNION), bar, pathops.PathOp.UNION); out.convertConicsToQuads()
    return merge_tiny(_pd(out))
def merge_tiny(d, lim=3.0):
    """bỏ đoạn cực ngắn (< lim u) do boolean tách cung: điểm cuối đoạn trước dời tới điểm cuối đoạn ngắn (tay nắm dời theo)"""
    cs = parse(d)
    for c in cs:
        j = 2
        while j < len(c) - 1:
            k, ps = c[j]; prev = c[j - 1]
            if k in 'LC' and prev[0] in 'LC' and math.dist(prev[1][-1], ps[-1]) < lim and j < len(c) - 2:
                dx, dy = ps[-1][0] - prev[1][-1][0], ps[-1][1] - prev[1][-1][1]
                if prev[0] == 'C': prev[1][1] = [prev[1][1][0] + dx, prev[1][1][1] + dy]
                prev[1][-1] = list(ps[-1]); del c[j]; continue
            j += 1
    return fmt(cs)

# ---------- G52 chân loe nét chéo hết gấp (designer 26/11 "kiểm tra chân loe dày của A có bị lỗi góc cong không — tương tự với các chữ
# khác, QA QC lại 1 lượt"): cung loe nối đoạn thẳng chéo (dài > 100, nghiêng 12–60°) với mép ngang (chân / đỉnh). Bán kính cong nhỏ
# nhất < FF_RMIN (W Bold 1.8: tay nắm nút dài 4.7 u; K k: loe cao 38 u, xoay ~100° trong 38 u → núm) → giữ mũi, hướng tiếp tuyến ở
# mũi và đường chéo; chọn độ dài hai tay nắm và (nếu cần) trượt nút lên dọc đường chéo (≤ FF_SLIDE u) để bán kính nhỏ nhất ≥ FF_RMIN,
# ưu tiên trượt ít nhất, rồi độ cong biến thiên đều nhất.
FF_RMIN, FF_SLIDE = 40.0, 120.0
def _kap(q, u):
    d1 = [3*(1-u)**2*(q[1][i]-q[0][i]) + 6*(1-u)*u*(q[2][i]-q[1][i]) + 3*u*u*(q[3][i]-q[2][i]) for i in (0, 1)]
    d2 = [6*(1-u)*(q[2][i]-2*q[1][i]+q[0][i]) + 6*u*(q[3][i]-2*q[2][i]+q[1][i]) for i in (0, 1)]
    return (d1[0]*d2[1] - d1[1]*d2[0])/max(math.hypot(*d1)**3, 1e-9)
def flare_fair(d):
    cs = parse(d); nfix = 0
    for c in cs:
        idx = [j for j, (k, ps) in enumerate(c) if k in 'LC']; n = len(idx)
        if n < 3: continue
        def stp(a): return c[idx[a - 1]][1][-1] if a > 0 else c[0][1][0]
        for a in range(n):
            j = idx[a]; k, ps = c[j]
            if k != 'C': continue
            jp, jn = idx[a - 1], idx[(a + 1) % n]
            s0, e0 = stp(a), ps[-1]
            pa, pb = stp(a - 1 if a > 0 else n - 1), c[jp][1][-1]
            na, nb = e0, c[jn][1][-1]
            def diag(kk, u, v): return kk == 'L' and math.dist(u, v) > 100 and 12 < math.degrees(math.atan2(abs(v[0]-u[0]), abs(v[1]-u[1]))) < 60
            def hor(kk, u, v): return kk == 'L' and abs(u[1] - v[1]) < 0.6
            if diag(c[jp][0], pa, pb) and hor(c[jn][0], na, nb): fwd = True     # chéo → cung → ngang: nút = đầu cung
            elif hor(c[jp][0], pa, pb) and diag(c[jn][0], na, nb): fwd = False
            else: continue
            q0 = [s0] + ps
            if 1/max(abs(_kap(q0, u/60)) for u in range(61)) >= FF_RMIN: continue
            if fwd: N, T, hN, hT, A_ = s0, e0, ps[0], ps[1], pa          # A_: đầu xa của đường chéo
            else:   N, T, hN, hT, A_ = e0, s0, ps[1], ps[0], nb
            dl = [A_[0] - N[0], A_[1] - N[1]]; L = math.hypot(*dl); dl = [dl[0]/L, dl[1]/L]       # hướng từ nút lên đường chéo
            tT = [hT[0] - T[0], hT[1] - T[1]]; LT = math.hypot(*tT)
            if LT < 1e-6: continue
            tT = [tT[0]/LT, tT[1]/LT]
            best = None
            aT = math.atan2(tT[1], tT[0]); aL = math.atan2(dl[1], dl[0])
            dA = (aL - aT + math.pi) % (2*math.pi) - math.pi            # quay hướng mũi dần về hướng đường chéo (nếu cần)
            for sl in [x*10.0 for x in range(int(FF_SLIDE/10) + 1)]:
                if sl > L - 40: break
                N2 = [N[0] + dl[0]*sl, N[1] + dl[1]*sl]; ch = math.dist(N2, T)
                for fa in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
                    a_ = aT + fa*dA; tt = [math.cos(a_), math.sin(a_)]
                    for la in [x/20 for x in range(2, 15)]:
                        for lb in [x/20 for x in range(2, 15)]:
                            HN = [N2[0] - dl[0]*la*ch, N2[1] - dl[1]*la*ch]; HT = [T[0] + tt[0]*lb*ch, T[1] + tt[1]*lb*ch]
                            q = [N2, HN, HT, T]
                            ks = [_kap(q, u/40) for u in range(41)]
                            if min(ks)*max(ks) < 0: continue
                            r = 1/max(abs(x) for x in ks)
                            sc = sum((ks[i + 1] - ks[i])**2 for i in range(40))
                            key = (0 if r >= FF_RMIN else 1, (sl + 100*fa) if r >= FF_RMIN else -r, sc)
                            if best is None or key < best[0]: best = (key, N2, HN, HT)
                if best and best[0][0] == 0: break
            if best is None: continue
            _, N2, HN, HT = best
            if fwd:
                c[j][1] = [HN, HT, ps[-1]]; c[jp][1][-1] = N2
                if jp == idx[0] and c[0][0] == 'M': pass
                if a == 0 or jp == idx[-1]: c[0][1][0] = N2 if a == 0 else c[0][1][0]
            else:
                c[j][1] = [HT, HN, N2]
            nfix += 1
    return fmt(cs), nfix

# ---------- G53 góc trên số 3 nằm đúng đường cap (designer 27/11 "số 3 variable bold lên bị lỗi nét"): nút đầu nét chéo lệch cap
# (Regular −5.2, Bold +5.6 → nội suy thành bậc / gai trên thanh đỉnh) — dời lên / xuống đúng cap, bỏ đoạn đứng suy biến
def three_cap(d, cap=700.0):
    cs = parse(d)
    for c in cs:
        pts = [p for _, ps in c for p in ps]
        stub = [p for p in pts if 0.3 < abs(p[1] - cap) < 60 and any(abs(q[0] - p[0]) < 0.5 and abs(q[1] - cap) < 0.01 for q in pts)]
        if not stub: continue
        x0 = stub[0][0]
        for p in pts:
            if abs(p[0] - x0) < 0.5 and 0.3 < abs(p[1] - cap) < 60: p[1] = cap
        out = [c[0]]; prev = c[0][1][0]
        for k, ps in c[1:]:
            if k == 'L' and math.dist(prev, ps[-1]) < 0.01: continue
            out.append([k, ps])
            if ps: prev = ps[-1]
        c[:] = out
    return fmt(cs)

# ---------- G54 trục HAIR cho nhóm chữ không có luật nét mảnh riêng (designer 27/11 "làm luôn nhóm chưa theo trục nét mảnh"):
# Ç ç Ø ø Æ Œ Ð ð þ ß ẞ r & € £ ¥ $ ¢ @ … — CHỈ ở master nét mảnh. Mỗi nút trên viền: tia theo pháp tuyến vào trong mực tới mép
# đối diện (mép đối gần song song, |cos| > 0.7); bề dày t < HT_MAX × chuẩn nét mảnh mặc định → nút (cùng tay nắm) dời vào trong
# (t − t·r)/2 → hai mép cùng thu, nét mảnh × r quanh đường giữa; nét dày (≥ HT_MAX) giữ nguyên.
HT_MAX = 1.9                 # (Bold ký hiệu nguồn Serif: nét mảnh 50–60)
HT_SET = set('ÇçØøÆŒÐðþßẞr€£@?¿§¶©®%‰#')   # (¢ µ ¥ dựng từ c u Y Golden — G59)
# ---- G66 % ‰: vòng có tương phản dày–mảnh như số 0 (designer 28/11 "kiểm tra lại glyph %", "số 0 đầu tiên xa thanh chéo hơn", "sửa luôn ‰")
PCT_TH = -math.pi/3                                               # trục lòng nghiêng 60° (giữ hướng lòng cũ, cùng chiều lòng 0)
PCT_BK = 0.85                                                     # bán trục nhỏ lòng Bold ≥ 0.85 × Regular (lòng nhỏ giữ theo Regular)
def _pct_ell(cx, cy, a, b, th, rev=False):
    K = 0.5523; c, s = math.cos(th), math.sin(th)
    P = lambda x, y: (cx + c*x - s*y, cy + s*x + c*y)
    pts = [(a, 0), (0, b), (-a, 0), (0, -b)]
    hs = [((a, K*b), (K*a, b)), ((-K*a, b), (-a, K*b)), ((-a, -K*b), (-K*a, -b)), ((K*a, -b), (a, -K*b))]
    if rev: pts = [(x, -y) for x, y in pts]; hs = [((x1, -y1), (x2, -y2)) for (x1, y1), (x2, y2) in hs]
    d = 'M%.2f %.2f' % P(*pts[0])
    for i in range(4): d += 'C%.2f %.2f %.2f %.2f %.2f %.2f' % (*P(*hs[i][0]), *P(*hs[i][1]), *P(*pts[(i + 1) % 4]))
    return d + 'Z'
def _pct_np(cx, cy, a, b, th, n=360):
    import numpy as np
    t = np.linspace(0, 2*np.pi, n, endpoint=False); c, s = math.cos(th), math.sin(th); x = a*np.cos(t); y = b*np.sin(t)
    return np.c_[cx + c*x - s*y, cy + s*x + c*y]
def _pct_gap(rx, ry, a, b, n=360):
    import numpy as np
    o = _pct_np(0, 0, rx, ry, 0, n); i_ = _pct_np(0, 0, a, b, PCT_TH, n)
    d = np.sqrt(((i_[:, None, :] - o[None, :, :])**2).sum(-1)).min(1); return float(d.min()), float(d.max())
def pct_counter(rx, ry, thin, thick, a0, b0):
    """bán trục lòng (a, b) để nét mảnh nhỏ nhất = thin, nét dày lớn nhất = thick (đo vuông góc giữa vòng ngoài và lòng)"""
    from scipy.optimize import minimize
    f = lambda v: sum((g - t)**2 for g, t in zip(_pct_gap(rx, ry, v[0], v[1], 240), (thin, thick)))
    r = minimize(f, [a0, b0], method='Nelder-Mead', options={'xatol': .02, 'fatol': .001}); return float(r.x[0]), float(r.x[1])
def _pct_sgap(P, a, b):
    import numpy as np
    a = np.array(a, float); b = np.array(b, float); ab = b - a; t = np.clip(((P - a) @ ab)/(ab @ ab), 0, 1)
    return float(np.hypot(*(P - (a + t[:, None]*ab)).T).min())
def pct_geo(src):
    """đọc khung %: vòng trên / dưới (bán trục, tâm), thanh xiên (x đáy trái, bề ngang, độ xiên)"""
    cs = parse(src); bb = []
    for c in cs:
        P = polys([c])[0]; xs = [p[0] for p in P]; ys = [p[1] for p in P]; bb.append((min(xs), max(xs), min(ys), max(ys), c))
    rings = sorted([b for b in bb if b[3] - b[2] > 250 and b[3] - b[2] < 330 and b[1] - b[0] > 150], key=lambda b: b[2])
    sl = [b for b in bb if b[3] - b[2] > 700][0]
    pts = [ps[-1] for k, ps in sl[4] if ps]; bot = sorted(p[0] for p in pts if p[1] < 0); top = sorted(p[0] for p in pts if p[1] > 700)
    lo, up = rings[0], rings[-1]
    return dict(rx=(up[1] - up[0])/2, ry=(up[3] - up[2])/2, cy_up=(up[2] + up[3])/2, cy_lo=(lo[2] + lo[3])/2, x_up=up[0], x_lo=lo[0],
                s0=bot[0], sw=bot[-1] - bot[0], dx=top[0] - bot[0], ylo=sl[2], yhi=sl[3])
def pct_build(g, rx, a, b, xo, s0, n_lo=1, ring_gap=0.0):
    """dựng lại %: hai (‰: ba) vòng ellipse + thanh xiên song song; lòng ellipse nghiêng PCT_TH"""
    up = (g['x_up'] + rx, g['cy_up']); los = [(xo + rx + k*(2*rx + ring_gap), g['cy_lo']) for k in range(n_lo)]
    sl = 'M%.2f %.2fL%.2f %.2fL%.2f %.2fL%.2f %.2fZ' % (s0, g['ylo'], s0 + g['sw'], g['ylo'], s0 + g['sw'] + g['dx'], g['yhi'], s0 + g['dx'], g['yhi'])
    parts = [_pct_ell(*c, rx, g['ry'], 0) for c in los] + [_pct_ell(*up, rx, g['ry'], 0), sl]
    parts += [_pct_ell(*up, a, b, PCT_TH, rev=True)] + [_pct_ell(*c, a, b, PCT_TH, rev=True) for c in los]
    return ' '.join(parts)
def pct_fix(G, O_, RT, ref_thick):
    """G66: Regular giữ nét dày hiện có, nét mảnh = RING_T; Bold nét dày = Regular × (0 Bold / 0 Regular), nét mảnh = RING_T;
    vòng Bold nới ngang cho lòng ≥ PCT_BK × lòng Regular; thanh xiên đặt cho khe vòng trên = khe vòng dưới = khe Regular (đo vuông góc)"""
    out = {}
    gR = pct_geo(G['%-Regular']); gB = pct_geo(G['%-Bold'])
    _, thR = _pct_gap(gR['rx'], gR['ry'], *_pct_ab(G['%-Regular'], gR))
    aR, bR = pct_counter(gR['rx'], gR['ry'], RT['Regular'], thR, 109, 57)
    thB = thR*ref_thick
    rxB = gB['rx']; aB, bB = pct_counter(rxB, gB['ry'], RT['Bold'], thB, 110, 45)
    while bB < PCT_BK*bR and rxB < gB['rx'] + 60:
        rxB += 1.0; aB, bB = pct_counter(rxB, gB['ry'], RT['Bold'], thB, aB, bB)
    def place(g, rx):                                                 # khe đều: x đáy thanh để khe vòng trên = tgt, rồi x vòng dưới
        ring = lambda cx, cy: _pct_np(cx, cy, rx, g['ry'], 0, 360)
        def gu(s0): return _pct_sgap(ring(g['x_up'] + rx, g['cy_up']), (s0, g['ylo']), (s0 + g['dx'], g['yhi']))
        def gl(s0, xo): return _pct_sgap(ring(xo + rx, g['cy_lo']), (s0 + g['sw'], g['ylo']), (s0 + g['sw'] + g['dx'], g['yhi']))
        return gu, gl
    def bis(f, tgt, lo, hi):
        for _ in range(60):
            m = (lo + hi)/2
            if (f(m) - tgt)*(f(lo) - tgt) > 0: lo = m
            else: hi = m
        return (lo + hi)/2
    gu, gl = place(gR, gR['rx'])
    tgt = (gu(gR['s0']) + gl(gR['s0'], gR['x_lo']))/2                # khe Regular = trung bình hai khe cũ
    s0R = bis(gu, tgt, gR['s0'] - 120, gR['s0'] + 120)
    xoR = bis(lambda x: gl(s0R, x), tgt, gR['x_lo'] - 120, gR['x_lo'] + 120)
    gu, gl = place(gB, rxB)
    s0B = bis(gu, tgt, gB['s0'] - 120, gB['s0'] + 160)
    xoB = bis(lambda x: gl(s0B, x), tgt, gB['x_lo'] - 120, gB['x_lo'] + 200)
    rgap = None
    if '‰-Regular' in G:                                              # khe giữa hai vòng dưới ‰ = Regular
        cs = sorted([polys([c])[0] for c in parse(G['‰-Regular'])], key=lambda P: min(p[0] for p in P))
        lows = sorted([P for P in cs if max(p[1] for p in P) < 330 and max(p[0] for p in P) - min(p[0] for p in P) > 150], key=lambda P: min(p[0] for p in P))
        if len(lows) >= 2: rgap = min(p[0] for p in lows[1]) - max(p[0] for p in lows[0])
    for ch, n in (('%', 1), ('‰', 2)):
        if f'{ch}-Regular' not in G or (n == 2 and rgap is None): continue
        out[ch] = {'Regular': pct_build(gR, gR['rx'], aR, bR, xoR, s0R, n, rgap or 0.0), 'Bold': pct_build(gB, rxB, aB, bB, xoB, s0B, n, rgap or 0.0)}
    info = dict(thR=thR, thB=thB, rxB=rxB, R=(aR, bR), B=(aB, bB), gap=tgt, s0=(s0R, s0B), xo=(xoR, xoB), rgap=rgap)
    return out, info
def _pct_ab(src, g):
    """bán trục lòng hiện có (vòng trên): nửa khoảng cách hai điểm xa nhất / gần nhất tới tâm"""
    cx, cy = g['x_up'] + g['rx'], g['cy_up']; best = None
    for c in parse(src):
        P = polys([c])[0]
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        if min(xs) > g['x_up'] and max(xs) < g['x_up'] + 2*g['rx'] and min(ys) > g['cy_up'] - g['ry'] and max(ys) < g['cy_up'] + g['ry']:
            r = [math.hypot(p[0] - cx, p[1] - cy) for p in P]; best = (max(r), min(r))
    return best

# ---- G67 ® (designer 29/11 duyệt): R trong ® mọi weight dựng từ R Regular — thân / bụng / chân × k (k = thân weight / thân Regular),
#      nét mảnh ngang + lòng bụng giữ Regular, loe giữ dáng Regular × k (Bold cũ: loe uốn chữ S, chân xoè quạt, nét mảnh 37 → 62, bậc 4 u)
def _reg_fmt(c):
    return ''.join(kk + ' '.join('%.2f %.2f' % tuple(p) for p in ps) for kk, ps in c) + 'Z'
def reg_fix(dR, dW, k, hr=1.0):
    P = [s for s in re.split(r'(?=M)', dR) if s.strip()]; ring = [s for s in re.split(r'(?=M)', dW) if s.strip()][:2]
    if len(P) != 4: return None
    R = [(kk, [list(p) for p in ps]) for kk, ps in parse(P[2])[0] if kk != 'Z']; C = [(kk, [list(p) for p in ps]) for kk, ps in parse(P[3])[0] if kk != 'Z']
    if [kk for kk, _ in R] != list('MLCLCLCLLLCLCLCC'): return None
    xL = R[3][1][0][0]; xS = R[7][1][0][0]; d = (xS - xL)*(k - 1)
    xat = lambda a, b, y: a[0] + (y - a[1])*(b[0] - a[0])/(b[1] - a[1])
    ym = (R[9][1][0][1] + R[8][1][0][1])/2
    dl = (xat(R[12][1][2], R[13][1][0], ym) - xat(R[8][1][0], R[9][1][0], ym))*(k - 1)
    cmax = max(p[0] for _, ps in C for p in ps); omax = R[14][1][2][0]; db = (omax - cmax)*(k - 1); x0b = R[0][1][0][0]
    ramp = lambda x: db*min(1, max(0, (x - x0b)/(omax - x0b)))
    legR = lambda y: xat(R[12][1][2], R[13][1][0], y)
    for i, (kk, ps) in enumerate(R):
        for j, p in enumerate(ps):
            x, y = p
            if i in (1, 2, 3, 4): p[0] = xL - (xL - x)*k                      # loe trái thân
            elif i in (5, 6): p[0] = xS + (x - xS)*k + d                      # loe phải chân thân
            elif i in (7, 8, 9, 10): p[0] = x + d                              # mép phải thân, mép trái chéo
            elif i in (11, 12): p[0] = x + d + dl + max(0, x - legR(y))*(k - 1)  # loe phải chân chéo
            elif i == 13 or (i == 14 and j == 0): p[0] = x + d + dl
            else: p[0] = x + d + ramp(x)                                       # bụng ngoài
    if hr < 0.999:                                                    # trục HAIR: nóc bụng + thanh nối mảnh × hr (giãn lòng theo chiều đứng quanh tâm lòng)
        cys = [p[1] for _, ps in C for p in ps]; cy0, cy1 = min(cys), max(cys); cm = (cy0 + cy1)/2
        dt = (R[0][1][0][1] - cy1)*(1 - hr); sc = (cy1 - cm + dt)/(cy1 - cm)
        for _, ps in C:
            for p in ps: p[1] = cm + (p[1] - cm)*sc
    for _, ps in C:
        for p in ps: p[0] += d
    xs = [p[0] for _, ps in R for p in ps]; cx = sum(p[0] for p in polys(parse(ring[0]))[0])/len(polys(parse(ring[0]))[0])
    sh = cx - (min(xs) + max(xs))/2
    for c in (R, C):
        for _, ps in c:
            for p in ps: p[0] += sh
    return ' '.join(ring + [_reg_fmt(R), _reg_fmt(C)])

# ---- G68 © (designer 29/11 duyệt): c trong © mọi weight dựng từ c Regular — nét dày trái × k, nét mảnh nóc / đáy + lòng + nhát cắt đầu nét giữ Regular
#      (Bold cũ: nét mảnh 38 → 62, mép trong đầu nét kéo xiên thành nêm có mũi, lòng bóp)
def _copy_parts(d):
    P = [s for s in re.split(r'(?=M)', d) if s.strip()]
    if len(P) != 3: return None
    c = [(kk, [list(p) for p in ps]) for kk, ps in parse(P[2])[0] if kk != 'Z']
    Ls = [i for i, (kk, _) in enumerate(c) if kk == 'L']
    if len(Ls) != 2: return None
    xo = min(p[0] for _, ps in c for p in ps); xi = min(ps[-1][0] for i, (_, ps) in enumerate(c) if Ls[0] < i < Ls[1])
    return P, c, Ls, xo, xi
def copy_fix(dR, dW, k):
    r = _copy_parts(dR)
    if not r: return None
    P, c, Ls, xo, xi = r; ring = [s for s in re.split(r'(?=M)', dW) if s.strip()][:2]
    cx = c[0][1][0][0]; d = (xi - xo)*(k - 1)
    for i, (kk, ps) in enumerate(c):
        if Ls[0] < i < Ls[1]: continue                                  # lòng giữ
        for p in ps:
            if p[0] < cx: p[0] -= d*min(1, (cx - p[0])/(cx - xo))      # mép ngoài trái: dời ra, giảm dần về đỉnh / đáy
    for _, ps in c:
        for p in ps: p[0] += d/2                                        # căn giữa vòng
    return ' '.join(ring + [_reg_fmt(c)])

# ---- G69 € (designer 29/11 duyệt): € = C Golden cùng weight (dời ngang cho mép phải = bản vẽ) + 2 thanh ngang LINE_T·BAR_K
#      (vị trí tâm + hai đầu thanh theo bản vẽ) — Bold cũ: nét mảnh 68–77, thanh 71
def euro_bars(src):
    bars = []
    for c in parse(src):
        cur = None
        for k, ps in c:
            if k == 'L' and cur is not None and abs(cur[1] - ps[0][1]) < 0.01 and 200 < cur[1] < 520 and abs(cur[0] - ps[0][0]) > 60:
                bars.append((round(cur[1], 2), min(cur[0], ps[0][0]), max(cur[0], ps[0][0])))
            if ps: cur = ps[-1]
    ys = sorted(set(b[0] for b in bars))
    if len(ys) != 4: return None
    return [((y0 + y1)/2, min(b[1] for b in bars if b[0] in (y0, y1)), max(b[2] for b in bars if b[0] in (y0, y1))) for y0, y1 in ((ys[0], ys[1]), (ys[2], ys[3]))]
def euro_build(src, dC, t):
    bs = euro_bars(src)
    if not bs: return None
    sh = max(p[0] for P in polys(parse(src)) for p in P) - max(p[0] for P in polys(parse(dC)) for p in P)
    cs = parse(dC); seen = set()
    for c in cs:
        for k, ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p)); p[0] += sh
    out = _pp(fmt(cs))
    for cy, x0, x1 in bs: out = _op(out, _rect(x0, cy - t/2, x1, cy + t/2), pathops.PathOp.UNION)
    out.convertConicsToQuads(); return merge_tiny(_pd(out))
# ---- G70 số 4 (designer 29/11 duyệt, bản vẽ Figma 2437:3790): thanh ngang là NÉT DÀY = thanh đỉnh số 5, mặt thanh cố định theo Regular
#      (đậm lên thanh dày xuống dưới — lòng không hẹp), đầu phải thanh cắt đứng + móc nhỏ như thanh số 5 (lật lên), nét xéo mảnh LINE_T
def _long_L(d, dymin):
    out = []
    for c in parse(d):
        cur = None
        for k, ps in c:
            if k == 'L' and cur is not None and abs(ps[0][1] - cur[1]) > dymin: out.append((tuple(cur), tuple(ps[0])))
            if ps: cur = ps[-1]
    return out
def four_bar(d, yb, yt):
    cs = parse(d)
    t0 = min(ps[-1][1] for k, ps in cs[1] if k in 'ML'); b0 = min(p[1] for k, ps in cs[0] for p in ps if p[1] > 100)
    dt = yt - t0; seen = set()
    for p in cs[0][1][1]:
        if p[1] > t0 + 0.01: p[1] += dt; seen.add(id(p))
    for c in cs:
        for k, ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p))
                if abs(p[1] - b0) < 0.01: p[1] = yb
                elif abs(p[1] - t0) < 0.01: p[1] = yt
    return fmt(cs)
def four_diag(d, T):
    cs = parse(d)
    if len(cs) != 2: return None
    oe = [s for s in _long_L(fmt([cs[0]]), 300) if s[0][0] < s[1][0] and s[1][1] > s[0][1]]
    if len(oe) != 1: return None
    a, b = oe[0]; dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy); nx, ny = dy/n, -dx/n
    pts = [ps[-1] for k, ps in cs[1] if k in 'ML']; xs = max(p[0] for p in pts); yb = min(p[1] for p in pts)
    ox, oy = a[0] + T*nx, a[1] + T*ny; xa = ox + (yb - oy)*dx/dy; yt = oy + (xs - ox)*dy/dx
    for k, ps in cs[1]:
        for p in ps:
            if abs(p[1] - yb) < 0.01 and p[0] < xs - 0.01: p[0] = xa
            elif abs(p[0] - xs) < 0.01 and p[1] > yb + 0.01: p[1] = yt
    return fmt(cs)
def five_hook(d5):
    c = parse(d5)[0]; tip = c[0][1][0]; h1, h2, e = c[1][1]; L = tip[0] - e[0]; D = e[1] - tip[1]
    return L, D, ((h2[0] - e[0])/L, (e[1] - h2[1])/D), ((h1[0] - e[0])/L, (e[1] - h1[1])/D)
def four_hook(d, arm, hk):
    L, D, (a1, b1), (a2, b2) = hk
    cs = parse(d); c = cs[0]; st = c[0][1][0]; yt = st[1]; xs = st[0]
    if c[1][0] != 'C' or c[2][0] != 'L': return None
    xe = xs + arm; x0 = xe - L
    c[1] = ('L', [[x0, yt]]); c.insert(2, ('C', [[x0 + a1*L, yt + b1*D], [x0 + a2*L, yt + b2*D], [xe, yt + D]])); c[3][1][0][0] = xe
    return fmt(cs)

# ---- G71 số 4 kiểu MỞ (designer 29/11, bản vẽ Figma 2437:3790 bản mới; duyệt phương án C): nhánh trái cong + loe đầu trên, đỉnh thân vát,
#      loe phải đầu thanh — nét theo chuẩn chung: thân = thân số, thanh ngang mảnh LINE_T·BAR_K (mặt thanh 170 mọi weight),
#      thân nhánh trái mảnh LINE_T (đo vuông góc), loe đầu nhánh + loe thanh × ARM_D[w]/ARM_D[Regular]
FOUR_FS = 708.5/250                                               # khung Figma 250 px = 708.5 u
FOUR_TOP = 170.0
FOUR_JOIN = 30.0
def _f4(x, y): return (x*FOUR_FS, (250 - y)*FOUR_FS)
def four_open(stemL, stemR, foot, T, tb, k, bt=FOUR_TOP):
    bb = bt - tb
    f0 = _f4(152, 174)
    Rf = lambda p: (stemR + (p[0] - f0[0])*k, bt + (p[1] - f0[1])*k)
    fa, h1, h2, f3, f4 = map(Rf, (_f4(154, 174), _f4(165.497, 174), _f4(175.857, 167.061), _f4(180.234, 156.431), _f4(187, 140)))
    a0 = _f4(116, 43); a1 = _f4(152, 0); yL = a1[1] - (stemR - stemL)*(a1[1] - a0[1])/(a1[0] - a0[0])
    ot = _f4(46, 13); yb0 = _f4(0, 174)[1]; sy = (ot[1] - bt)/(ot[1] - yb0)      # G71b nhánh co giãn đứng theo mặt thanh → giữ độ cong bản vẽ
    V = lambda p: (p[0], ot[1] - (ot[1] - p[1])*sy)
    o0 = (0.0, bt); oh = V(_f4(30.1127, 135.063)); om = V(_f4(43, 103.626)); oh2 = V(_f4(55.8873, 72.1888))
    tbd = (oh[0] - o0[0], oh[1] - o0[1]); tm = (oh2[0] - om[0], oh2[1] - om[1])
    hr_ = T/34.0                                                    # G71b nhánh trái theo đúng bản vẽ (designer 29/11), trục HAIR co theo LINE_T
    ib = (19*FOUR_FS + FOUR_JOIN)*hr_; im = (66 - 43)*FOUR_FS*hr_   # G71d mối nối nhánh–thanh dày thêm (dời nét trong +30, designer 29/11)
    it = (ot[0] + (99 - 46)*FOUR_FS*k, ot[1]); imid = (om[0] + im, om[1])
    ihd = (imid[0] - tm[0], imid[1] - tm[1]); ihu = (imid[0] + tm[0], imid[1] + tm[1]); ib_ = (o0[0] + ib, bt)
    f = lambda *pts: ' '.join('%.2f %.2f' % p for p in pts)
    return (f"M{f((stemR, bt))}L{f(fa)}C{f(h1, h2, f3)}L{f(f4)}L{f((f4[0], bb))}L{f((stemR, bb))}L{f((stemR, 69.8))}{foot}"
            f"L{f((stemL, bb))}L{f((0, bb))}L{f((0, bt))}C{f(o0, oh, om)}C{f(oh2, ot, ot)}L{f(it)}C{f(it, ihu, imid)}C{f(ihd, ib_, ib_)}"
            f"L{f((stemL, bt))}L{f((stemL, yL))}L{f((stemR, 708.5))}Z")
def four_foot(d):
    c = parse(d)[0]; s = ''; on = False
    for k, ps in c:
        if on:
            s += k + ' '.join('%.2f %.2f' % tuple(p) for p in ps)
            if k == 'C' and abs(ps[-1][1] - 69.8) < 0.01: return s
        if k == 'L' and abs(ps[0][1] - 69.8) < 0.01: on = True
    return None

# ---- G71c số 4: mỗi mép nhánh trái = MỘT cubic (fit từ 2 cubic bản vẽ, giữ hướng tiếp tuyến 2 đầu) — độ cong liền, hết tay nắm 0 ở hai đầu (designer 29/11 "chỗ cong cần smooth thêm")
import numpy as np
def _f4_bez(p0,p1,p2,p3,t):
    t=np.asarray(t)[:,None]; return (1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3
def _f4_fit1(pts,d0,d1):
    """một cubic qua 2 đầu, hướng tiếp tuyến cố định d0 (tại đầu), d1 (tại cuối, hướng vào), tối ưu độ dài tay nắm"""
    P=np.array(pts); p0,p3=P[0],P[-1]; d0=np.array(d0)/np.hypot(*d0); d1=np.array(d1)/np.hypot(*d1)
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=L/L[-1]
    a=b=L[-1]/3
    for _ in range(30):
        B0=(1-t)**3;B1=3*(1-t)**2*t;B2=3*(1-t)*t*t;B3=t**3
        base=np.outer(B0+B1,p0)+np.outer(B2+B3,p3)
        A=np.c_[ (B1[:,None]*d0).reshape(-1,1) if False else np.r_[B1*d0[0],B1*d0[1]], np.r_[B2*d1[0],B2*d1[1]] ]
        y=np.r_[P[:,0]-base[:,0],P[:,1]-base[:,1]]
        (a,b),*_=np.linalg.lstsq(A,y,rcond=None)
        p1=p0+a*d0; p2=p3+b*d1
        # reparam: chiếu điểm lên đường cong (Newton 1 bước)
        Q=_f4_bez(p0,p1,p2,p3,t); dq=3*((1-t)**2)[:,None]*(p1-p0)+6*((1-t)*t)[:,None]*(p2-p1)+3*(t**2)[:,None]*(p3-p2)
        t=np.clip(t-((Q-P)*dq).sum(1)/((dq*dq).sum(1)+1e-9),0,1); t[0]=0;t[-1]=1
    err=np.abs(np.hypot(*(_f4_bez(p0,p1,p2,p3,t)-P).T)).max()
    return p1,p2,err
def _f4_sample(segs,n=60):
    out=[]
    for p0,p1,p2,p3 in segs:
        out+=list(_f4_bez(np.array(p0),np.array(p1),np.array(p2),np.array(p3),np.linspace(0,1,n))[:-1])
    out.append(np.array(segs[-1][3])); return out
def four_smooth(d):
    c=parse(d)[0]
    # tìm 2 C của mép ngoài (sau L(0,bt)) và 2 C mép trong (sau L top)
    seq=[(k,[tuple(p) for p in ps]) for k,ps in c if k!='Z']
    idx=[i for i,(k,ps) in enumerate(seq) if k=='C']
    # mép ngoài: 2 C liên tiếp bắt đầu tại điểm x=0
    for j in range(len(seq)-1):
        if seq[j][0]=='L' and abs(seq[j][1][0][0])<0.01 and seq[j+1][0]=='C' and seq[j+2][0]=='C': io=j+1; break
    st=seq[io-1][1][-1]; A=seq[io][1]; B=seq[io+1][1]
    outer=[(st,A[0],A[1],A[2]),(A[2],B[0],B[1],B[2])]
    d0=np.subtract(A[1],st) if math.dist(A[0],st)<0.01 else np.subtract(A[0],st)
    d1=np.subtract(B[0],B[2]) if math.dist(B[1],B[2])<0.01 else np.subtract(B[1],B[2])
    p1,p2,e1=_f4_fit1(_f4_sample(outer),d0,d1)
    ii=io+3                     # sau L(top inner)
    st2=seq[ii-1][1][-1]; C1=seq[ii][1]; C2=seq[ii+1][1]
    inner=[(st2,C1[0],C1[1],C1[2]),(C1[2],C2[0],C2[1],C2[2])]
    e0=np.subtract(C1[1],st2) if math.dist(C1[0],st2)<0.01 else np.subtract(C1[0],st2)
    e1d=np.subtract(C2[0],C2[2]) if math.dist(C2[1],C2[2])<0.01 else np.subtract(C2[1],C2[2])
    q1,q2,e2=_f4_fit1(_f4_sample(inner),e0,e1d)
    new=seq[:io]+[('C',[tuple(p1),tuple(p2),B[2]])]+seq[io+2:ii]+[('C',[tuple(q1),tuple(q2),C2[2]])]+seq[ii+2:]
    s=''.join(k+' '.join('%.2f %.2f'%p for p in ps) for k,ps in new)+'Z'
    return s,(e1,e2)

# ---- G72 chân loe nét dày A (designer 29/11 "lại lỗi đường cong ngoài chỗ chân loe nét dày của chữ A"): đoạn chéo → 2 cung → mép đáy
#      thay bằng MỘT cung: hai tay nắm đầu nằm trên đường chéo (độ cong = 0 tại chỗ nối — hết khuỷu), giữ mũi và hướng mũi, trượt nút lên ≤ 100 u
def foot_g2(d, ymax=130.0):
    cs=parse(d); nfix=0
    for c in cs:
        idx=[j for j,(k,ps) in enumerate(c) if k in 'LC']; n=len(idx)
        if n<4: continue
        stp=lambda a: c[idx[a-1]][1][-1] if a>0 else c[0][1][0]
        for a in range(n):
            j0,j1,j2,j3=[idx[(a+i)%n] for i in range(4)]
            if not (c[j0][0]=='L' and c[j1][0]=='C' and c[j2][0]=='C' and c[j3][0]=='L'): continue
            A_=stp(a); P0=c[j0][1][-1]; T=c[j2][1][-1]; E=c[j3][1][-1]
            if not (math.dist(A_,P0)>100 and 12<math.degrees(math.atan2(abs(P0[0]-A_[0]),abs(P0[1]-A_[1])))<60): continue
            if not (abs(T[1]-E[1])<0.6 and abs(T[1])<0.6 and P0[1]<ymax): continue
            u=[P0[0]-A_[0],P0[1]-A_[1]]; L=math.hypot(*u); u=[u[0]/L,u[1]/L]
            h=c[j2][1][1]; e=[T[0]-h[0],T[1]-h[1]]; Le=math.hypot(*e); e=[e[0]/Le,e[1]/Le]
            best=None
            for sl in [x*5.0 for x in range(0,21)]:
                N=[P0[0]-u[0]*sl,P0[1]-u[1]*sl]
                # giao: N + s u = T - t e
                det=u[0]*e[1]-u[1]*e[0]
                if abs(det)<1e-9: continue
                rx,ry=T[0]-N[0],T[1]-N[1]
                s=(rx*e[1]-ry*e[0])/det; t=(u[0]*ry-u[1]*rx)/det
                if s<=5 or t<=5: continue
                X=[N[0]+u[0]*s,N[1]+u[1]*s]
                for fa in [x/20 for x in range(4,18)]:
                    for fb in [x/20 for x in range(10,21)]:
                        p2=[T[0]-e[0]*t*fb,T[1]-e[1]*t*fb]   # trên tiếp tuyến mũi (fb=1 → đúng giao điểm, κ0=0)
                        p1=[N[0]+u[0]*s*fa,N[1]+u[1]*s*fa]
                        q=[N,p1,p2,T]; ks=[_kap(q,i/40) for i in range(41)]
                        if min(ks)*max(ks)<0: continue
                        r=1/max(abs(x) for x in ks); k0=abs(ks[0])
                        sc=sum((ks[i+1]-ks[i])**2 for i in range(40))
                        km=max(abs(x) for x in ks); key=(0 if k0<=0.25*km else 1, -r+sl*0.05, sc)
                        if best is None or key<best[0]: best=(key,N,p1,p2,r)
            if not best: continue
            _,N,p1,p2,r=best
            P0o=c[j0][1][-1]; P0o[0],P0o[1]=N[0],N[1]
            c[j1]=('C',[p1,p2,T]); del c[j2]
            nfix+=1; break
    return fmt(cs),nfix

# ---- G73 móc y theo mẫu designer 29/11: mép trái đứng, góc dưới-trái vát, đáy tròn nối tiếp tuyến vào mép ngoài nét chéo; lòng móc cong lên
#      thành mũi nhọn ở mép trái; đáy móc dày 90.6 (Regular) / 109 (Bold), nét chéo giữ nguyên
Y_DESC = -200.8
def y_hook(d,thick,dx=0.0,XL=27.3,TIPY=-23.7,CUT=(46.0,18.4),BX=103.2,JOY=-160.8,LOWDX=37.4):
    c=parse(d)[0]; segs=[(k,[tuple(p) for p in ps]) for k,ps in c if k!='Z']
    st=[segs[0][1][0]]+[ps[-1] for k,ps in segs[1:]]
    oi=[i for i in range(1,len(segs)) if segs[i][0]=='L' and st[i-1][1]<-50 and segs[i][1][0][1]>100][0]
    O0,O1=st[oi-1],segs[oi][1][0]
    ii=[i for i in range(1,len(segs)) if segs[i][0]=='L' and segs[i][1][0][1]<-100 and st[i-1][1]>0][0]
    I0,I1=st[ii-1],segs[ii][1][0]
    xo=lambda y: O0[0]+(y-O0[1])*(O1[0]-O0[0])/(O1[1]-O0[1])
    xi=lambda y: I0[0]+(y-I0[1])*(I1[0]-I0[0])/(I1[1]-I0[1])
    u=(O1[0]-O0[0],O1[1]-O0[1]); Lu=math.hypot(*u); u=(u[0]/Lu,u[1]/Lu)
    v=(I1[0]-I0[0],I1[1]-I0[1]); Lv=math.hypot(*v); v=(v[0]/Lv,v[1]/Lv)
    XL=XL+dx; BX=BX+dx
    tip=(XL,TIPY); l0=(XL,Y_DESC+CUT[1]+5.5); ce=(XL+CUT[0],l0[1]-CUT[1])
    cd=(CUT[0]/math.hypot(*CUT),-CUT[1]/math.hypot(*CUT))
    B=(BX,Y_DESC); Jo=(xo(JOY),JOY)
    lowy=Y_DESC+thick; jiy=lowy+20.7; Ji=(xi(jiy),jiy); low=(Ji[0]-LOWDX,lowy)
    f=lambda *p:' '.join('%.2f %.2f'%q for q in p)
    kb=0.55*(Jo[0]-B[0])
    s=(f"M{f(tip)}L{f(l0)}L{f(ce)}C{f((ce[0]+cd[0]*15,ce[1]+cd[1]*15),(B[0]-15,Y_DESC),B)}"
       f"C{f((B[0]+kb,Y_DESC),(Jo[0]-u[0]*25,Jo[1]-u[1]*25),Jo)}")
    s+=''.join(k+' '.join('%.2f %.2f'%p for p in ps) for k,ps in segs[oi:ii])
    s+=(f"L{f(Ji)}C{f((Ji[0]+v[0]*10,Ji[1]+v[1]*10),(low[0]+14,lowy),low)}"
        f"C{f((low[0]-40,lowy),(tip[0]+0.57*45,tip[1]-0.82*45),tip)}Z")
    return s

# ---- G74 lòng móc trên chữ a (designer 29/11 "độ cong móc trên của a cũng gẫy"): 2 cung lòng móc nối ở đỉnh — độ cong dồn cả vào đỉnh
#      (bán kính ~80 ở đỉnh, ~500 ở hai đầu) → tối ưu tay nắm + x đỉnh: độ cong liền (G2) và đều, giữ 3 điểm (đầu, đỉnh y, cuối) + hướng 2 đầu
def fair_arch(P0,d0,N,P3,d3):
    from scipy.optimize import minimize
    """2 cubic P0→N→P3, tiếp tuyến ngang tại N (đỉnh), hướng d0 tại P0, d3 tại P3 (hướng vào P3); tối ưu tay nắm + x của N: độ cong đều + G2"""
    d0=np.array(d0)/np.hypot(*d0); d3=np.array(d3)/np.hypot(*d3)
    def build(v):
        a0,a1,b1,b3,nx=v
        n=(nx,N[1])
        q1=[P0,(P0[0]+d0[0]*a0,P0[1]+d0[1]*a0),(n[0]-a1,n[1]),n]
        q2=[n,(n[0]+b1,n[1]),(P3[0]-d3[0]*b3,P3[1]-d3[1]*b3),P3]
        return q1,q2
    def cost(v):
        if min(v[:4])<5: return 1e9
        q1,q2=build(v)
        ks=[_kap(q1,u/30) for u in range(31)]+[_kap(q2,u/30) for u in range(31)]
        if max(ks)*min(ks)<0: return 1e9
        dk=np.diff(ks)
        return float(np.sum(dk**2))*1e6+ (ks[30]-ks[31])**2*1e9 + ((ks[30]-ks[29])-(ks[32]-ks[31]))**2*1e9 + max(abs(k) for k in ks)*2e4
    v0=[60,60,55,80,N[0]]
    r=minimize(cost,v0,method='Nelder-Mead',options={'maxiter':4000,'xatol':0.01,'fatol':1e-6})
    return build(r.x),r.x
def a_fair(d):
    cs = parse(d)
    for c in cs:
        r = _a_fair_c(c)
        if r is not None: return fmt(cs), r
    return d, None
def _a_fair_c(c):
    segs=[(k,ps) for k,ps in c if k in 'LC']; st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
    # tìm C,C: (40,371)->(190,516)->(303,368)
    for i in range(len(segs)-1):
        if segs[i][0]=='C' and segs[i+1][0]=='C' and st[i][1]>300 and segs[i][1][2][1]>480 and segs[i+1][1][2][1]>300 and segs[i+1][1][2][1]<420 and st[i][1]<420:
            break
    else: return None
    A=segs[i][1]; B=segs[i+1][1]; P0=tuple(st[i]); N=tuple(A[2]); P3=tuple(B[2])
    d0=(A[0][0]-P0[0],A[0][1]-P0[1]); d3=(P3[0]-B[1][0],P3[1]-B[1][1])
    (q1,q2),v=fair_arch(P0,d0,N,P3,d3)
    A[0][:]=q1[1]; A[1][:]=q1[2]; A[2][0]=q1[3][0]
    B[0][:]=q2[1]; B[1][:]=q2[2]
    return v

# ---- G75 a mới theo bản vẽ Figma 2442:798 (designer 29/11 "vẽ lại bụng a mới"): thân + móc trên (contour Subtract) ∪ bụng lưỡi liềm
#      (contour Exclude) — quy đổi 266.56 px = 544.1 u; đáy bụng kéo về guide đáy tròn −11.3 (bản vẽ −5.1); khấc 0.6 u mép trái thân bỏ;
#      nút lệch ≤ 8° nắn thẳng hàng; Bold: mép phải thân + loe chân + vai ngoài dời = chênh thân a cũ, mép ngoài trái bụng dời = chênh bụng a cũ
A_TOP="M83.79 0 C102.083 0 118.417 3.59366 132.79 10.7803 C147.163 17.6403 158.434 27.6042 166.601 40.6709 C174.767 53.7374 178.851 69.5806 178.851 88.2002 L178.851 235.2 C178.851 241.08 180.157 246.634 182.771 251.86 C185.711 256.76 189.141 261.661 193.061 266.561 L128.87 266.561 L128.87 239.12 L128.87 215.11 L128.87 147.001 C128.772 146.745 128.672 146.488 128.571 146.232 L128.571 102.115 C128.67 102.214 128.771 102.311 128.87 102.41 L128.87 86.2402 C128.87 72.5203 126.257 60.2702 121.03 49.4902 C115.804 38.3837 108.943 29.7271 100.45 23.5205 C92.2835 16.9872 83.3 13.7207 73.5 13.7207 C63.0467 13.7207 53.2472 17.3144 44.1006 24.501 C34.954 31.6876 26.6236 40.6703 19.1104 51.4502 C11.597 62.2302 5.22667 73.3372 0 84.7705 L0 18.1309 C7.83997 12.5775 17.3133 8.65678 28.4199 6.37012 C39.5264 3.75681 50.3066 2.12405 60.7598 1.4707 C71.213 0.490705 78.89 8.64619e-06 83.79 0 Z"
A_BOWL="M146 16.5 C112.5 48.9404 58.4999 64.4406 53 115.165 C48.1196 160.177 72.0003 177.5 95.1377 177.5 C118.275 177.5 139.996 159.68 146 149.83 L146 168.5 C136.833 182.333 113.5 201 77.5 201 C41.5 201 -4.24377e-06 178.102 0 127.5 C6.16908e-06 53.9404 78 51.9404 146 0 L146 16.5 Z"
A_S=544.1/266.561
A_BASE=555.561
def _a_conv(d,ox,oy):
    toks=re.findall(r'[MLCZ]|-?[\d.]+(?:e-?\d+)?',d); out=''; nums=[]
    i=0
    while i<len(toks):
        t=toks[i]
        if t in 'MLCZ': out+=t; i+=1; continue
        x=float(toks[i])+ox; y=float(toks[i+1])+oy; i+=2
        out+='%.2f %.2f '%((x-226.9999)*A_S,(A_BASE-y)*A_S)
    return out
def a_fix_top(d):
    # khấc mép trái thân: các điểm x∈[296.5,297.7] → 297.6 ; bỏ đoạn suy biến sau
    cs=parse(d)
    for c in cs:
        for k,ps in c:
            for p in ps:
                if 296.5<p[0]<297.7: p[0]=297.6
    return merge_tiny(fmt(cs))
def bowl_drop(d,target=-11.3,Y0=100.0):
    cs=parse(d); seen=set(); c=cs[0]
    ymin=min(p[1] for Q in polys([c]) for p in Q); k=(Y0-target)/(Y0-ymin)
    for _,ps in c:
        for p in ps:
            if id(p) in seen: continue
            seen.add(id(p))
            if p[1]<Y0: p[1]=Y0-(Y0-p[1])*k
    return fmt(cs)
def smooth_nodes_a(d,maxdeg=8.0):
    cs=parse(d)
    for c in cs:
        segs=[(k,ps) for k,ps in c if k in 'LC']; n=len(segs)
        st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        for i in range(n):
            (k1,a),(k2,b)=segs[i],segs[(i+1)%n]; N=a[-1]
            hin=a[1] if k1=='C' else st[i]; hout=b[0]
            v1=(N[0]-hin[0],N[1]-hin[1]); v2=(hout[0]-N[0],hout[1]-N[1]); l1=math.hypot(*v1); l2=math.hypot(*v2)
            if l1<1e-6 or l2<1e-6: continue
            ang=math.degrees(math.acos(max(-1,min(1,(v1[0]*v2[0]+v1[1]*v2[1])/l1/l2))))
            if ang<0.3 or ang>maxdeg: continue
            if k1=='C' and k2=='C':
                u=(v1[0]/l1+v2[0]/l2,v1[1]/l1+v2[1]/l2); lu=math.hypot(*u); u=(u[0]/lu,u[1]/lu)
                a[1][0],a[1][1]=N[0]-u[0]*l1,N[1]-u[1]*l1; b[0][0],b[0][1]=N[0]+u[0]*l2,N[1]+u[1]*l2
            elif k1=='L' and k2=='C':
                u=(v1[0]/l1,v1[1]/l1); b[0][0],b[0][1]=N[0]+u[0]*l2,N[1]+u[1]*l2
            elif k1=='C' and k2=='L':
                u=(v2[0]/l2,v2[1]/l2); a[1][0],a[1][1]=N[0]-u[0]*l1,N[1]-u[1]*l1
    return fmt(cs)
def a_bold_of(top,bowl,dS,dB):
    ct=parse(top); seen=set(); c0=ct[0]
    ax=c0[0][1][0][0]                                            # đỉnh vai (nút M)
    sh=[]                                                         # vai ngoài: các đoạn từ đỉnh tới khi chạm mép phải thân
    for k,ps in c0[1:]:
        sh.append(ps)
        if ps[-1][0]>=399.0: break
    sx=(399.62+dS-ax)/(399.62-ax)                                 # G75b vai Bold: giãn ngang đều quanh đỉnh (giữ phân bố độ cong — designer 29/11)
    for ps in sh:
        for p in ps:
            if id(p) in seen: continue
            seen.add(id(p)); p[0]=ax+(p[0]-ax)*sx
    for _,ps in c0:
        for p in ps:
            if id(p) in seen: continue
            seen.add(id(p))
            if p[0]>=399.0: p[0]+=dS
    cb=parse(bowl); c=cb[0]; seen=set()
    # mép ngoài bụng: từ L(…,~61) tới hết
    Ls=[i for i,(k,ps) in enumerate(c) if k=='L']
    for i,(k,ps) in enumerate(c):
        if i<=Ls[0] or (len(Ls)>1 and i>=Ls[-1]): continue
        for p in ps:
            if id(p) in seen: continue
            seen.add(id(p))
            if p[0]<220: p[0]-=dB*(220-p[0])/220
    return fmt(ct),fmt(cb)
def a_union(t,b):
    out=_op(_pp(t),_pp(b),pathops.PathOp.UNION); out.convertConicsToQuads()
    return merge_tiny(_pd(out))
def a_new(dS=0.0, dB=0.0):
    t = smooth_nodes_a(a_fix_top(_a_conv(A_TOP, 243.9287109375, 289))); b = smooth_nodes_a(bowl_drop(_a_conv(A_BOWL, 226.9999999999997, 357.060546875)))
    if dS or dB:
        t, b = a_bold_of(t, b, dS, dB); t, b = smooth_nodes_a(t), smooth_nodes_a(b)
    return a_union(t, b)
# ---- G76 đáy bụng tròn về CÙNG guide −11.3 (designer 29/11 "kiểm tra vị trí tất cả đáy nét bụng tròn đã align vào cùng 1 guide chưa"):
#      S U Ư Š (−14.2), 3 5 9, s — contour có đáy tròn lệch > 0.6: co giãn đứng phần dưới (đáy + 100) cho đáy đúng −11.3
OV_BOT = -11.0                                                   # G77: guide số chẵn (designer 29/11 "không nên để lẻ")
def ov_align(d, target=OV_BOT, H=100.0, deep=False):
    cs = parse(d); n = 0
    for c in cs:
        Q = polys([c])[0]; ymin = min(p[1] for p in Q)
        if not (-25 <= ymin <= (15 if deep else -1)) or abs(ymin - target) <= 0.6: continue
        if any(abs(ps[-1][1]) < 0.5 for k, ps in c if k == 'L'): continue      # có góc / đoạn thẳng trên baseline → không đụng
        Y0 = ymin + (250.0 if ymin > -1 else H); k = (Y0 - target)/(Y0 - ymin); seen = set()     # 3 Bold đáy +11.7 (hụt overshoot): giãn 250 u
        for _, ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p))
                if p[1] < Y0: p[1] = Y0 - (Y0 - p[1])*k
        n += 1
    return fmt(cs), n

# ---- G77 guide overshoot số chẵn (designer 29/11 "align luôn các đỉnh về 544 — không nên để lẻ"): nút cực trị tiếp tuyến ngang
#      (cả 2 tay nắm) — đỉnh x-height chữ thường [538.5, 547] → 544; đáy tròn [−16.5, −6] → −11; đỉnh chữ hoa / số 711.3 ± 0.6 → 711
OV_TOPX, OV_TOPC = 544.0, 711.0
def ov_nodes(d, ch):
    cs = parse(d); n = 0
    for c in cs:
        segs = [(k, ps) for k, ps in c if k in 'LC']; m = len(segs)
        for i in range(m):
            (k1, a), (k2, b) = segs[i], segs[(i + 1) % m]
            if k1 != 'C' or k2 != 'C': continue
            N = a[2]; h1 = a[1]; h2 = b[0]
            if abs(h1[1] - N[1]) > 0.6 or abs(h2[1] - N[1]) > 0.6: continue
            y = N[1]; t = None
            if -16.5 <= y <= -6: t = OV_BOT
            elif ch.islower() and 538.5 <= y <= 547: t = OV_TOPX
            elif (ch.isupper() or ch.isdigit() or ch in '?&') and abs(y - 711.3) <= 0.6: t = OV_TOPC
            if t is None or abs(y - t) < 0.01: continue
            dy = t - y; N[1] += dy; h1[1] += dy; h2[1] += dy; n += 1
    return fmt(cs), n

def _bez_y(q, t):
    return (1-t)**3*q[0][1] + 3*(1-t)**2*t*q[1][1] + 3*(1-t)*t*t*q[2][1] + t**3*q[3][1]
def ov_curve(d, ch):
    """G77b cực trị nằm GIỮA đoạn cong (b d p q m r s …): dời nút gần cực trị nhất (+ 2 tay nắm) cho cực trị thật đúng guide, lặp ≤ 6 lần"""
    cs = parse(d); n = 0
    for c in cs:
        for _ in range(6):
            segs = [(k, ps) for k, ps in c if k in 'LC']; m = len(segs)
            st = [c[0][1][0]] + [ps[-1] for _, ps in segs[:-1]]
            todo = None
            for i, (k, ps) in enumerate(segs):
                if k != 'C': continue
                q = [st[i]] + ps
                ys = [_bez_y(q, j/40) for j in range(41)]
                for j in range(1, 40):
                    y = ys[j]
                    mx = y >= ys[j-1] and y >= ys[j+1]; mn = y <= ys[j-1] and y <= ys[j+1]
                    if not (mx or mn) or abs(ys[j-1] - y) + abs(ys[j+1] - y) < 1e-9: continue
                    t = None
                    if mn and -16.5 <= y <= -6: t = OV_BOT
                    elif mx and ch.islower() and 538.5 <= y <= 547: t = OV_TOPX
                    elif mx and (ch.isupper() or ch.isdigit() or ch in '?&') and abs(y - 711.3) <= 0.6: t = OV_TOPC
                    if t is not None and abs(y - t) > 0.05: todo = (i, j/40, t - y); break
                if todo: break
            if not todo: break
            i, tt, dy = todo
            Np = ps_end = segs[i][1][2] if tt >= 0.5 else st[i]
            # nút + 2 tay nắm kề
            k_, ps_ = segs[i]
            if tt >= 0.5:
                Np = ps_[2]; hs = [ps_[1]] + ([segs[(i+1) % m][1][0]] if segs[(i+1) % m][0] == 'C' else [])
            else:
                Np = st[i]; hs = [ps_[0]] + ([segs[i-1][1][1]] if segs[i-1][0] == 'C' else [])
            for p in [Np] + hs: p[1] += dy*1.0
            n += 1
    return fmt(cs), n

# ---- G73b móc y (designer 29/11 ảnh 83: "cắt lại độ dài đuôi y", "fix bụng cong đuôi y bị lỗi nét"): mũi đuôi hạ −23.7 → −58.4 (đuôi ngắn ~35 u),
#      góc vát 33.6 × 14.3; đáy (vát → mép ngoài chéo) và lòng (chéo → mũi) mỗi mép MỘT cung tối ưu độ cong đều — hết khuỷu chỗ lòng nối chéo
def _y3_bez(q,t):
    t=np.asarray(t)[:,None]; q=[np.array(p) for p in q]
    return (1-t)**3*q[0]+3*(1-t)**2*t*q[1]+3*(1-t)*t*t*q[2]+t**3*q[3]
def _y3_fitC(P0,d0,P3,d3,ytarget,mode):
    from scipy.optimize import minimize
    """1 cubic P0→P3, hướng d0 (rời P0), d3 (tới P3); tối ưu độ dài tay nắm: độ cong đều + cực trị y = ytarget (mode 'min')"""
    d0=np.array(d0)/np.hypot(*d0); d3=np.array(d3)/np.hypot(*d3); L=math.dist(P0,P3)
    def q_(v): return [P0,(P0[0]+d0[0]*v[0],P0[1]+d0[1]*v[0]),(P3[0]-d3[0]*v[1],P3[1]-d3[1]*v[1]),P3]
    def cost(v):
        if min(v)<2: return 1e9
        q=q_(v); ks=[_kap(q,u/40) for u in range(41)]
        if max(ks)*min(ks)<0: return 1e9
        ys=_y3_bez(q,np.linspace(0,1,81))[:,1]
        return float(np.sum(np.diff(ks)**2))*1e6 + (ys.min()-ytarget)**2*50 + max(abs(k) for k in ks)*1e3
    best=None
    for a0 in (0.3,0.5,0.7):
        for b0 in (0.3,0.5,0.7):
            r=minimize(cost,[L*a0,L*b0],method='Nelder-Mead',options={'maxiter':3000,'xatol':0.01,'fatol':1e-7})
            if best is None or r.fun<best.fun: best=r
    return q_(best.x)
def y_hook3(d,thick,dx=0.0,XL=27.3,TIPY=-58.4,CUT=(33.6,14.3),JOY=-157.9,JIY=45.0):
    c=parse(d)[0]; segs=[(k,[tuple(p) for p in ps]) for k,ps in c if k!='Z']
    st=[segs[0][1][0]]+[ps[-1] for k,ps in segs[1:]]
    oi=[i for i in range(1,len(segs)) if segs[i][0]=='L' and st[i-1][1]<-50 and segs[i][1][0][1]>100][0]
    O0,O1=st[oi-1],segs[oi][1][0]
    ii=[i for i in range(1,len(segs)) if segs[i][0]=='L' and segs[i][1][0][1]<-50 and st[i-1][1]>0][0]
    I0,I1=st[ii-1],segs[ii][1][0]
    xo=lambda y: O0[0]+(y-O0[1])*(O1[0]-O0[0])/(O1[1]-O0[1])
    xi=lambda y: I0[0]+(y-I0[1])*(I1[0]-I0[0])/(I1[1]-I0[1])
    u=(O1[0]-O0[0],O1[1]-O0[1]); v=(I1[0]-I0[0],I1[1]-I0[1])
    XL=XL+dx
    tip=(XL,TIPY); l0=(XL,Y_DESC+CUT[1]+4.5); ce=(XL+CUT[0],l0[1]-CUT[1])
    Jo=(xo(JOY),JOY)
    qo=_y3_fitC(ce,(CUT[0],-CUT[1]),Jo,u,Y_DESC,'min')                    # đáy: góc vát → mép ngoài chéo, đáy = Y_DESC
    lowy=Y_DESC+thick; Ji=(xi(lowy+JIY),lowy+JIY)
    vn=(-v[0],-v[1]) if v[1]>0 else v                                 # hướng xuống
    qi=_y3_fitC(Ji,vn,tip,(-0.57,0.82),lowy,'min')                       # lòng: chéo → mũi, đáy lòng = Y_DESC+thick
    f=lambda *p:' '.join('%.2f %.2f'%tuple(q) for q in p)
    s=f"M{f(tip)}L{f(l0)}L{f(ce)}C{f(qo[1],qo[2],qo[3])}"
    s+=''.join(k+' '.join('%.2f %.2f'%p for p in ps) for k,ps in segs[oi:ii])
    s+=f"L{f(Ji)}C{f(qi[1],qi[2],qi[3])}Z"
    return s

# ---- G79 dấu ? (designer 29/11 "hơi thiếu nét mảnh nét dày rõ"): đỉnh lòng cung trên nâng cho nét mảnh đỉnh = nét mảnh đỉnh số 2 (đo đứng x=190)
#      (Regular 46 → 35, Bold 97 → 34); nét dày bên phải giữ (100 / 134)
def q_fix(d, thin, top=711.0):
    """lòng cung trên ?: nút đỉnh lòng (cực đại y của mép trong) nâng lên top − thin (kèm 2 tay nắm) — nét mảnh đỉnh = thin"""
    cs=parse(d); c=cs[0]
    segs=[(k,ps) for k,ps in c if k in 'LC']; n=len(segs)
    st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
    best=None
    for i,(k,ps) in enumerate(segs):
        if k=='C' and 100<ps[2][0]<300 and 550<ps[2][1]<700 and segs[(i+1)%n][0]=='C' and (best is None or ps[2][1]>segs[best][1][2][1]): best=i
    if best is None: return d,None
    k,ps=segs[best]; N=ps[2]; h1=ps[1]; h2=segs[best+1][1][0]
    dy=(top-thin)-N[1]
    for p in (N,h1,h2): p[1]+=dy
    return fmt(cs),dy

# ---- G79b làm mượt chuỗi cong (designer 29/11 "các đường cong không smooth", "kiểm tra độ gợn tự nhiên cho cả regular và bold"):
#      mỗi chuỗi C liền giữa 2 góc: tối ưu nút trong (±6 u, ±12°) + tay nắm — G2 ở nút, độ cong biến thiên đều, bám hình cũ
import numpy as np
def _fc_bz(q,t):
    t=np.asarray(t)[:,None]; return (1-t)**3*q[0]+3*(1-t)**2*t*q[1]+3*(1-t)*t*t*q[2]+t**3*q[3]
def _fc_kap(q,t):
    d1=3*(1-t)**2*(q[1]-q[0])+6*(1-t)*t*(q[2]-q[1])+3*t*t*(q[3]-q[2])
    d2=6*(1-t)*(q[2]-2*q[1]+q[0])+6*t*(q[3]-2*q[2]+q[1])
    return (d1[0]*d2[1]-d1[1]*d2[0])/max(np.hypot(*d1)**3,1e-9)
def fair_chain(qs, dev=6.0, ang=12.0):
    from scipy.optimize import minimize
    """qs: list cubic (np arrays 4x2) nối G1; giữ 2 đầu + hướng 2 đầu; tối ưu nút trong (±dev, ±ang°) + độ dài tay nắm:
    độ cong liền (G2) + biến thiên đều, bám hình cũ"""
    n=len(qs); Q=[np.array(q,float) for q in qs]
    ref=np.vstack([_fc_bz(q,np.linspace(0,1,25)) for q in Q])
    P=[Q[0][0]]+[q[3] for q in Q]
    tang=[]
    for i in range(n+1):
        if i==0: v=Q[0][1]-Q[0][0]
        elif i==n: v=Q[-1][3]-Q[-1][2]
        else: v=(Q[i-1][3]-Q[i-1][2])/max(np.hypot(*(Q[i-1][3]-Q[i-1][2])),1e-9)+(Q[i][1]-Q[i][0])/max(np.hypot(*(Q[i][1]-Q[i][0])),1e-9)
        tang.append(math.atan2(v[1],v[0]))
    lens=[]
    for q in Q: lens+= [np.hypot(*(q[1]-q[0])), np.hypot(*(q[3]-q[2]))]
    x0=[]; bnd=[]
    for i in range(1,n): x0+=[0,0,0]; bnd+=[(-dev,dev),(-dev,dev),(-math.radians(ang),math.radians(ang))]
    x0+=lens; bnd+=[(max(2,l*0.3),l*2.5+5) for l in lens]
    def build(x):
        pts=[P[0].copy()]; th=[tang[0]]
        for i in range(1,n):
            dx,dy,da=x[3*(i-1):3*i]; pts.append(P[i]+np.array([dx,dy])); th.append(tang[i]+da)
        pts.append(P[n].copy()); th.append(tang[n])
        L=x[3*(n-1):]
        qs2=[]
        for i in range(n):
            a=pts[i]; b=pts[i+1]; ua=np.array([math.cos(th[i]),math.sin(th[i])]); ub=np.array([math.cos(th[i+1]),math.sin(th[i+1])])
            qs2.append(np.array([a,a+ua*L[2*i],b-ub*L[2*i+1],b]))
        return qs2
    def cost(x):
        q2=build(x); ks=[]; jumps=0
        for j,q in enumerate(q2):
            kk=[_fc_kap(q,t) for t in np.linspace(0,1,21)]
            if j>0: jumps+=(kk[0]-ks[-1])**2
            ks+=kk
        ks=np.array(ks); sm=np.sum(np.diff(ks)**2)
        sign=0
        cur=np.vstack([_fc_bz(q,np.linspace(0,1,25)) for q in q2])
        d=np.min(np.hypot(*(cur[:,None,:]-ref[None,:,:]).transpose(2,0,1)),axis=1)
        return sm*1e6+jumps*1e8+np.sum(d**2)*0.5
    r=minimize(cost,x0,method='L-BFGS-B',bounds=bnd,options={'maxiter':400})
    return build(r.x)
def _fc_chains(c, corner=10.0):
    """chuỗi đoạn C liền (G1 ≤ corner°) trong contour → list (i0,i1) chỉ số segs"""
    segs=[(k,ps) for k,ps in c if k in 'LC']; n=len(segs)
    st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
    def smooth_at(i):  # nút cuối seg i nối seg i+1
        (k1,a),(k2,b)=segs[i],segs[(i+1)%n]
        if k1!='C' or k2!='C': return False
        v1=np.subtract(a[2],a[1]); v2=np.subtract(b[0],a[2])
        if np.hypot(*v1)<1e-6 or np.hypot(*v2)<1e-6: return False
        cs=np.dot(v1,v2)/np.hypot(*v1)/np.hypot(*v2); return math.degrees(math.acos(max(-1,min(1,cs))))<corner
    out=[]; i=0
    # bắt đầu từ một góc
    starts=[i for i in range(n) if not smooth_at(i)]
    if not starts: return segs,st,[]
    s0=(starts[0]+1)%n; i=s0; cur=[]
    for _ in range(n):
        if segs[i][0]=='C': cur.append(i)
        if not smooth_at(i) or segs[i][0]!='C':
            if len(cur)>=2: out.append(cur)
            cur=[]
        i=(i+1)%n
    return segs,st,out
def fair_glyph(d):
    cs=parse(d); n=0
    for c in cs:
        segs,st,ch=_fc_chains(c)
        for idx in ch:
            qs=[np.array([st[i]]+[list(p) for p in segs[i][1]],float) for i in idx]
            q2=fair_chain(qs)
            for j,i in enumerate(idx):
                ps=segs[i][1]
                ps[0][0],ps[0][1]=q2[j][1]; ps[1][0],ps[1][1]=q2[j][2]; ps[2][0],ps[2][1]=q2[j][3]
            n+=1
    return fmt(cs),n

# ---- G79c dấu ? theo bản vẽ Figma 2447:780 (designer 29/11 "làm lại theo bản vẽ"): quy đổi 285.19 px = 714 u (đỉnh 711, đáy chấm −3);
#      Bold: hông phải + 2 tay nắm dời cứng +34, đáy cổ phải +28 (chênh ? cũ), chấm Ø 119.5 → 164; nét mảnh đỉnh giữ như bản vẽ (42.5)
Q_HOOK="M74.5 0 C23 0 0 33.4992 0 33.4992 L0 92.9992 C10.6667 70.9992 38 16.9992 75.5 16.9992 C113 16.9992 113 51 107 68.4992 C92.5667 110.594 53.5 109.5 61.5 198.999 L84.5 198.999 C84.5 123 141 113.499 148 68.4992 C155 23.4992 121 0 74.5 0 Z"
Q_S=714.0/285.193; Q_BASE=285.193-3.0/Q_S
def q_conv(d,ox=0.0,oy=0.0):
    toks=re.findall(r'[MLCZ]|-?[\d.]+(?:e-?\d+)?',d); out=''; i=0
    while i<len(toks):
        t=toks[i]
        if t in 'MLCZ': out+=t; i+=1; continue
        x=float(toks[i])+ox; y=float(toks[i+1])+oy; i+=2
        out+='%.2f %.2f '%(x*Q_S,(Q_BASE-y)*Q_S)
    return out
def q_new(dT=0.0,dN=0.0,dot=119.46):
    cs=parse(q_conv(Q_HOOK)); c=cs[0]; seen=set()
    segs=[(k,ps) for k,ps in c if k in 'LC']
    iL=[i for i,(k,ps) in enumerate(segs) if k=='L'][-1]
    L_=segs[iL][1]; C1=segs[iL+1][1]; C2=segs[iL+2][1]
    st_L=segs[iL-1][1][-1]                                           # đáy cổ trái
    for p in (L_[0],C1[0]): p[0]+=dN                              # đáy cổ phải + tay nắm đứng: dời cứng dN
    for p in (C1[1],C1[2],C2[0]): p[0]+=dT                         # hông phải + 2 tay nắm: dời cứng dT (giữ tiếp tuyến)
    C2[1][0]+=dT*0.3                                               # tay nắm sát đỉnh (ngang) — giữ tiếp tuyến ngang ở đỉnh
    r=dot/2; cy=-3.0+r
    cx=(L_[0][0]+st_L[0])/2                                    # chấm căn giữa đáy cổ (designer 29/11 "dấu chấm phải canh ngay glyph đáy dưới")
    k=0.5523*r
    dotd=('M%.2f %.2fC%.2f %.2f %.2f %.2f %.2f %.2fC%.2f %.2f %.2f %.2f %.2f %.2fC%.2f %.2f %.2f %.2f %.2f %.2fC%.2f %.2f %.2f %.2f %.2f %.2fZ'%
        (cx+r,cy, cx+r,cy+k, cx+k,cy+r, cx,cy+r, cx-k,cy+r, cx-r,cy+k, cx-r,cy, cx-r,cy-k, cx-k,cy-r, cx,cy-r, cx+k,cy-r, cx+r,cy-k, cx+r,cy))
    return fmt(cs)+' '+dotd

# ---- G80 dấu phẩy + dấu hỏi theo bản vẽ Figma 2447:787 / 2447:791 (designer 29/11 "update lại dấu phẩy", "update luôn dấu hỏi",
#      "các dấu được dùng từ dấu phẩy cũng update luôn kể cả dấu \""): phẩy = chấm Ø120 (= dấu chấm) ∪ đuôi (3 u/px, đáy −105);
#      dấu hỏi giữ cỡ cũ (rộng 164 u); Bold: phẩy × 164/120 quanh đáy chấm, dấu hỏi × 203/164 quanh đáy giữa
CM_DOT=(50,47,40)          # x, y, Ø (px)
CM_TAIL="M0 61.5 C9 46.5 10 35.5 7.5 23.5 L28.04 0 C36.54 24.5 24 45 11.5 61.5 L0 61.5 Z"; CM_TO=(60.5,59.5)
HK="M34 0 C10.4 0 0 16.4023 0 31.3978 L21.5 31.3978 C21.5 24.4023 25.5 16.8978 34 16.8978 C42.5 16.8978 45.5 23.3978 45.5 29.3978 C45.5 42.3978 29.5 42.8978 29.5 63.3978 L44.5 63.3978 C44.5 50.4023 67 41.9023 67 27.4023 C67 15.9069 58.5 0 34 0 Z"
def _mk_cv(d,f):
    toks=re.findall(r'[MLCZ]|-?[\d.]+(?:e-?\d+)?',d); out=''; i=0
    while i<len(toks):
        t=toks[i]
        if t in 'MLCZ': out+=t; i+=1; continue
        x,y=f(float(toks[i]),float(toks[i+1])); i+=2; out+='%.2f %.2f '%(x,y)
    return out
def comma_new(sc=1.0):
    s=3.0
    X=lambda x: (x-CM_DOT[0])*s; Y=lambda y: -3+(CM_DOT[1]+CM_DOT[2]-y)*s
    r=CM_DOT[2]/2*s; cx,cy=r,-3+r; k=0.5523*r
    dot=('M%.2f %.2fC%.2f %.2f %.2f %.2f %.2f %.2fC%.2f %.2f %.2f %.2f %.2f %.2fC%.2f %.2f %.2f %.2f %.2f %.2fC%.2f %.2f %.2f %.2f %.2f %.2fZ'%
        (cx+r,cy, cx+r,cy+k, cx+k,cy+r, cx,cy+r, cx-k,cy+r, cx-r,cy+k, cx-r,cy, cx-r,cy-k, cx-k,cy-r, cx,cy-r, cx+k,cy-r, cx+r,cy-k, cx+r,cy))
    tail=_mk_cv(CM_TAIL,lambda x,y:(X(x+CM_TO[0]),Y(y+CM_TO[1])))
    out=_op(_pp(dot),_pp(tail),pathops.PathOp.UNION); out.convertConicsToQuads(); d=merge_tiny(_pd(out))
    d=smooth_nodes_a(d)                                               # chỗ nối đuôi–chấm lệch 3.1° → thẳng hàng
    if sc!=1.0: d=_mk_cv(d,lambda x,y:(x*sc,-3+(y+3)*sc))
    return d
def hook_new(sc=1.0, s=164.0/67):
    # đáy giữa (x 37, y 63.4 px) → (0, 583.08)
    return _mk_cv(HK,lambda x,y:((x-37.0)*s*sc, 583.08+(63.3978-y)*s*sc))

def _mk_bb(d):
    P = [p for Q in polys(parse(d)) for p in Q]
    return min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
def _mk_sig(c):
    pts = [p for _, ps in c for p in ps]; mx = min(p[0] for p in pts); my = min(p[1] for p in pts)
    return sorted((round(p[0] - mx), round(p[1] - my)) for p in pts)
def hook_swap(d, old, new):
    """G80 thay mọi contour cùng hình dấu hỏi cũ (so tập điểm, bất kể điểm bắt đầu) bằng dấu hỏi mới — khớp tâm ngang bbox + đáy"""
    so = _mk_sig(parse(old)[0]); ob = _mk_bb(old); nb = _mk_bb(new); cs = parse(d); out = []; n = 0
    for c in cs:
        sc = _mk_sig(c)
        cbb = _mk_bb(fmt([c]))
        same_box = len(sc) == len(so) and abs((cbb[1] - cbb[0]) - (ob[1] - ob[0])) < 2.5 and abs((cbb[3] - cbb[2]) - (ob[3] - ob[2])) < 2.5 and cbb[2] > 560
        if same_box or (len(sc) == len(so) and all(abs(a[0] - b[0]) <= 3 and abs(a[1] - b[1]) <= 3 for a, b in zip(sc, so))):
            cb = _mk_bb(fmt([c])); dx = (cb[0] + cb[1])/2 - (nb[0] + nb[1])/2; dy = cb[2] - nb[2]
            out.append(_mk_cv(new, lambda x, y: (x + dx, y + dy))); n += 1
        else: out.append(fmt([c]))
    return ' '.join(out), n
def quote_set(C, G, w):
    """G80 họ dấu phẩy: , ‚ „ ; (đáy) · ’ ” ' " (đỉnh 711) · ‘ “ (xoay 180°) — khoảng cách 2 dấu giữ như cũ"""
    out = {}; cb = _mk_bb(C); up = 711.0 - cb[3]
    R_ = _mk_cv(C, lambda x, y: (x, y + up)); rb = _mk_bb(R_); cx, cy = (rb[0] + rb[1])/2, (rb[2] + rb[3])/2
    L_ = _mk_cv(R_, lambda x, y: (2*cx - x, 2*cy - y))
    nw = cb[1] - cb[0]
    def gap(ch):                                                  # giữ KHE TRẮNG cũ giữa 2 dấu (phẩy mới rộng hơn)
        cs = parse(G[f'{ch}-{w}']); bx = sorted((min(p[0] for p in polys([c])[0]), max(p[0] for p in polys([c])[0])) for c in cs)
        return (bx[1][0] - bx[0][1]) + nw if len(bx) > 1 else 181.0
    out[','] = C; out['‚'] = C; out['’'] = R_; out["'"] = R_; out['‘'] = L_
    for ch, base in (('„', C), ('”', R_), ('"', R_), ('“', L_)):
        g = gap(ch); out[ch] = base + ' ' + _mk_cv(base, lambda x, y, g=g: (x + g, y))
    if f';-{w}' in G:
        cs = parse(G[f';-{w}']); keep = [fmt([c]) for c in cs if min(p[1] for p in polys([c])[0]) > 0]
        out[';'] = ' '.join(keep + [C])
    return out

# ---- G81 loe thanh ngang T = loe E (designer 29/11 "loe thanh ngang T không bằng của E"): T 82 / 124 → E 130.2 / 181.2 (rộng × cao, cùng tay nắm);
#      thanh phẳng giữa thân và loe ≥ 15 u — Regular giữ bề ngang T, Bold rộng thêm cho đủ chỗ; trái = phải đối xứng qua trục thân
def t_flare_e(dT, dE, flat=15.0):
    cE = parse(dE)[0]; segs = [(k, ps) for k, ps in cE if k in 'LC']; st = [cE[0][1][0]] + [ps[-1] for _, ps in segs[:-1]]
    fl = None
    # mặt dưới thanh đỉnh E (G87: thanh Bold dày hơn → không cố định 672.8): đoạn L ngang cao nhất dưới 700
    hb = [ps[0][1] for i, (k, ps) in enumerate(segs) if k == 'L' and abs(ps[0][1] - st[i][1]) < 0.5 and 600 < ps[0][1] < 699 and abs(ps[0][0] - st[i][0]) > 20]
    barE = max(hb) if hb else 672.8
    for i, (k, ps) in enumerate(segs):
        if k == 'C' and abs(ps[2][1] - barE) < 1 and abs(st[i][1] - ps[2][1]) > 40: fl = (st[i], ps); break
    if not fl: return None
    s0, (h1, h2, e) = fl; W = s0[0] - e[0]; H = e[1] - s0[1]
    r1 = (h1[0] - e[0], h1[1] - e[1]); r2 = (h2[0] - e[0], h2[1] - e[1])
    sp = _hspans(dT, 300.0)
    if len(sp) != 1: return None
    sl, sr = sp[0]; cx = (sl + sr)/2
    P = [p for Q in polys(parse(dT)) for p in Q]; oldR = max(p[0] for p in P)
    ex = max(sr + flat, oldR - W)
    f = lambda *q: ' '.join('%.2f %.2f' % t for t in q)
    m = lambda q: (2*cx - q[0], q[1])
    Rs = (ex + W, 700 - H if abs(700 - (e[1] + 27.2) ) < 1 else e[1] - H)
    Rs = (ex + W, e[1] - H + (barE - e[1])); top = 700.0; bar = barE
    Rs = (ex + W, bar - H); R1 = (ex + r1[0], bar + r1[1]); R2 = (ex + r2[0], bar + r2[1]); Re = (ex, bar)
    foot = parse(dT)[0]
    # chân thân giữ nguyên: lấy đoạn từ L(sr, 59.33…) xuống đáy rồi lên (sl, …)
    segT = [(k, ps) for k, ps in foot if k in 'LC']
    i0 = [i for i, (k, ps) in enumerate(segT) if k == 'L' and abs(ps[0][0] - sr) < 0.6 and ps[0][1] < 100][0]
    i1 = [i for i, (k, ps) in enumerate(segT) if k == 'L' and abs(ps[0][0] - sl) < 0.6 and abs(ps[0][1] - bar) < 0.6][0]
    mid = ''.join(k + ' '.join('%.2f %.2f' % tuple(p) for p in ps) for k, ps in segT[i0:i1])
    d = (f"M{f(Rs)}C{f(R1, R2, Re)}L{f((sr, bar))}" + mid + f"L{f((sl, bar))}L{f(m(Re))}C{f(m(R2), m(R1), m(Rs))}L{f((m(Rs)[0], top))}L{f((Rs[0], top))}Z")
    dx = -min(m(Rs)[0], 0.0) if m(Rs)[0] < 0 else -m(Rs)[0]
    cs = parse(d); seen = set()
    for c in cs:
        for _, ps in c:
            for p in ps:
                if id(p) not in seen: seen.add(id(p)); p[0] += dx
    return fmt(cs)

# ---- G94 C G Bold: nét mảnh bụng (đỉnh / đáy, sát đầu nét) = RING_T (designer 29/11 "sửa luôn chỗ mảnh của €" — € dựng từ C):
#      lòng (đoạn giữa hai nhát cắt đứng) co dọc quanh tâm lòng tới khi chỗ mảnh nhất = tgt
def c_ring_up(d, tgt):
    def thin(dd):
        cs_ = parse(dd); P = [p for Q in polys(cs_) for p in Q]; xR = max(p[0] for p in P); xL = min(p[0] for p in P)
        best = 1e9
        for k in range(40):
            x = xL + (xR - xL)*(0.35 + 0.6*k/39)
            sp = []
            ys = []
            for Q in polys(cs_):
                n_ = len(Q)
                for i in range(n_):
                    (x1, y1), (x2, y2) = Q[i][:2], Q[(i+1) % n_][:2]
                    if (x1 <= x) != (x2 <= x): ys.append(y1 + (x - x1)*(y2 - y1)/(x2 - x1))
            ys.sort()
            if len(ys) >= 2: best = min(best, ys[1] - ys[0], ys[-1] - ys[-2])   # chỉ cung dưới cùng / trên cùng (bỏ đầu thanh G)
        return best
    cs = parse(d); c = cs[0]; segs = [(k, ps) for k, ps in c if ps]; st = [segs[0][1][0]] + [ps[-1] for _, ps in segs[1:]]
    xR = max(p[0] for p in st)
    cut = [i for i in range(1, len(segs)) if segs[i][0] == 'L' and abs(st[i-1][0] - xR) < 0.5 and abs(segs[i][1][0][0] - xR) < 0.5]
    if not cut: return d
    a = cut[0]                                                    # nhát cắt trên (C) / đầu nét trên (G)
    b = next((i for i in range(a + 1, len(segs)) if segs[i][0] == 'L'), None)   # đoạn L kế: nhát cắt dưới (C) / gai đứng (G)
    if b is None: return d
    pts = []
    for i in range(a, b):
        for p in segs[i][1]:
            if not any(p is q for q in pts): pts.append(p)
    y0 = [p[1] for p in pts]; cy = (max(y0) + min(y0))/2
    lo, hi = 0.9, 1.0
    for _ in range(30):
        g = (lo + hi)/2
        for p, yy in zip(pts, y0): p[1] = cy + (yy - cy)*g
        if thin(fmt(cs)) < tgt: hi = g
        else: lo = g
    for p, yy in zip(pts, y0): p[1] = cy + (yy - cy)*lo
    return fmt(cs)

# ---- G82 móc trong loe tay chéo V X Y (designer 29/11 "giảm móc trong của loe nét dày và mỏng thanh xéo X Y V cho lài bớt giống chân loe A"):
#      cung móc trong cao = móc trong chân A (154 Regular / 168 Bold), tay nắm theo tỉ lệ A (0.601 H dọc chéo, 0.264 H ở mũi),
#      hướng vào mũi nghiêng 27° (như A), toả ra phía mũi; mũi giữ nguyên
def _vx_inner(d, ytips=(0.0,700.0)):
    """các cung móc trong: C nối đường chéo dài (L) với mũi ở y = 0 / 700, mũi gần tâm chữ hơn mũi kia của cùng đầu nét"""
    cs=parse(d); P=[p for Q in polys(cs) for p in Q]; cx=(min(p[0] for p in P)+max(p[0] for p in P))/2
    out=[]
    for ci,c in enumerate(cs):
        segs=[(k,ps) for k,ps in c if k in 'LC']; n=len(segs); st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        for i,(k,ps) in enumerate(segs):
            if k!='C': continue
            a,b=st[i],ps[2]
            for tip_end in (True,False):
                if tip_end: T,J=b,a; dg=segs[i-1]; other=st[i-1]; tn=segs[(i+1)%n]; P2=tn[1][-1]
                else: T,J=a,b; dg=segs[(i+1)%n]; other=dg[1][-1]; tn=segs[i-1]; P2=st[i-1]
                if not any(abs(T[1]-yt)<0.6 for yt in ytips): continue
                if dg[0]!='L' or math.dist(other,J)<100 or abs(other[1]-J[1])<60: continue
                if tn[0]!='L' or abs(P2[1]-T[1])>0.6: continue
                inner = abs(T[0]-cx) < abs(P2[0]-cx)
                out.append(dict(ci=ci,i=i,tip_end=tip_end,T=tuple(T),J=tuple(J),other=tuple(other),inner=inner,H=abs(T[1]-J[1])))
    return out
VX_ANG=27.0
def vxy_soften(d, H, kJ=0.601, kT=0.264):
    cs=parse(d); fl=_vx_inner(fmt(cs)); n=0
    cs=parse(d)
    for f in _vx_inner(d):
        if not f['inner']: continue
        o=f['other']; J0=f['J']; T=f['T']
        if abs(o[0]-J0[0])<20: continue                       # thân đứng (Y) — bỏ
        c=cs[f['ci']]; segs=[(k,ps) for k,ps in c if k in 'LC']; st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        i=f['i']; ps=segs[i][1]
        if f['tip_end']: Jp=st[i]; hJ,hT=ps[0],ps[1]
        else: Jp=ps[2]; hJ,hT=ps[1],ps[0]
        # hướng tới mũi (giữ)
        sgn=1 if T[1]>J0[1] else -1                            # mũi trên (700) hay dưới (0)
        ty=T[1]-sgn*H
        t=(ty-o[1])/(J0[1]-o[1]); Jn=(o[0]+(J0[0]-o[0])*t, ty)
        xl=o[0]+(J0[0]-o[0])*(T[1]-o[1])/(J0[1]-o[1])          # đường chéo kéo dài tới mép ngang
        sx=1 if T[0]>=xl else -1                               # loe toả ra phía mũi (như A)
        e=(sx*math.cos(math.radians(VX_ANG)), sgn*math.sin(math.radians(VX_ANG)))
        u=(T[0]-Jn[0],T[1]-Jn[1]); dl=(J0[0]-o[0],J0[1]-o[1]); L=math.hypot(*dl); u=(dl[0]/L,dl[1]/L)   # hướng dọc chéo về phía mũi
        Jp[0],Jp[1]=Jn
        hJ[0],hJ[1]=Jn[0]+u[0]*kJ*H,Jn[1]+u[1]*kJ*H
        hT[0],hT[1]=T[0]-e[0]*kT*H,T[1]-e[1]*kT*H
        n+=1
    return fmt(cs),n

# ---- G83 loe NGOÀI tay mảnh V Bold (designer 29/11 "V không mất nét loe ngoài"): Bold mép ngoài tay phải chạy thẳng tới đỉnh (cung 349 u, không loe)
#      → dựng lại theo loe ngoài Regular (cao, độ toả ở mũi, tay nắm) × ARM_D[Bold]/ARM_D[Regular]
def v_outer(dR, dB, k, top=700.0, force=False):
    """loe ngoài Bold = loe ngoài Regular × k, cho từng phía (trái / phải) khi Bold không lớn dần đúng chiều
    (thẳng — mất loe — hoặc nhỏ hơn Regular)"""
    xl = lambda o, J, y: o[0] + (J[0] - o[0])*(y - o[1])/(J[1] - o[1])
    def outs(d): return [f for f in _vx_inner(d, ytips=(0.0, top)) if not f['inner'] and abs(f['T'][1] - top) < 0.6]
    FR = sorted(outs(dR), key=lambda f: f['T'][0]); FB = sorted(outs(dB), key=lambda f: f['T'][0])
    if len(FR) != len(FB) or not FR: return None
    cs = parse(dB); n = 0
    for fr, fb in zip(FR, FB):
        if not force and not (fb['H'] < fr['H']*0.98 or fb['H'] > fr['H']*k*1.4): continue
        o, J, T = fr['other'], fr['J'], fr['T']; H = abs(T[1] - J[1]); spread = T[0] - xl(o, J, T[1])
        cr = parse(dR)[fr['ci']]; sr = [(kk, ps) for kk, ps in cr if kk in 'LC']; pr = sr[fr['i']][1]
        if fr['tip_end']: hJ_, hT_ = pr[0], pr[1]
        else: hJ_, hT_ = pr[1], pr[0]
        h1 = (hJ_[0] - J[0], hJ_[1] - J[1]); h2 = (hT_[0] - T[0], hT_[1] - T[1])
        c = cs[fb['ci']]; segs = [(kk, ps) for kk, ps in c if kk in 'LC']; st = [c[0][1][0]] + [ps[-1] for _, ps in segs[:-1]]
        i = fb['i']; ps = segs[i][1]; ob, Jb, Tb = fb['other'], fb['J'], fb['T']
        sg = 1 if Tb[1] > Jb[1] else -1
        yJ = Tb[1] - sg*H*k; Jn = (xl(ob, Jb, yJ), yJ); Tx = xl(ob, Jb, Tb[1]) + spread*k
        if fb['tip_end']: Jp, hJ, hT, Tp = st[i], ps[0], ps[1], ps[2]
        else: Jp, hJ, hT, Tp = ps[2], ps[1], ps[0], st[i]
        Jp[0], Jp[1] = Jn; Tp[0] = Tx
        ud = (Jb[0] - ob[0], Jb[1] - ob[1]); lu = math.hypot(*ud); lh = math.hypot(*h1)*k   # tay nắm nút nối: đúng hướng chéo Bold (G1)
        hJ[0], hJ[1] = Jn[0] + ud[0]/lu*lh, Jn[1] + ud[1]/lu*lh
        hT[0], hT[1] = Tx + h2[0]*k, Tb[1] + h2[1]*k
        n += 1
    return fmt(cs) if n else None

# ---- G84 loe ngoài tay chéo X Y x (+ chữ có dấu) + đầu nét giữa w (designer 29/11 "chân loe nét mỏng w thường nhỏ hơn v. x X Y các chân loe
#      cảm giác mất nét loe ngoài"): mũi thẳng (chéo → mũi → mép ngang) được chèn loe ngoài theo loe V / v cùng weight (nét mảnh = tay mảnh,
#      nét dày = tay dày); w: đoạn vát đầu nét giữa → móc cong như móc trong tay mảnh v; loe trái w = loe trái v
def flare_params(d, top):
    """từ V / v: loe ngoài trái (tay dày) + phải (tay mảnh): H, spread, tay nắm chuẩn hoá theo H (hướng chéo / hướng mũi)"""
    xl=lambda o,J,y: o[0]+(J[0]-o[0])*(y-o[1])/(J[1]-o[1])
    out={}
    fl=sorted([f for f in _vx_inner(d,ytips=(0.0,top)) if not f['inner'] and abs(f['T'][1]-top)<0.6],key=lambda f:f['T'][0])
    cs=parse(d)
    for name,f in zip(('thick','thin'),fl):
        o,J,T=f['other'],f['J'],f['T']; H=abs(T[1]-J[1]); sp=abs(T[0]-xl(o,J,T[1]))
        c=cs[f['ci']]; segs=[(k,ps) for k,ps in c if k in 'LC']; ps=segs[f['i']][1]
        hJ,hT=(ps[0],ps[1]) if f['tip_end'] else (ps[1],ps[0])
        lJ=math.dist(hJ,J)/H
        e=(T[0]-hT[0],T[1]-hT[1]); lT=math.hypot(*e)/H; ang=math.atan2(abs(e[1]),abs(e[0]))
        out[name]=dict(H=H,sp=sp,lJ=lJ,lT=lT,ang=ang)
    return out
def add_outer(d, P, ytops, cx=None):
    """mũi thẳng (đường chéo L → mũi → mép ngang L) chưa có loe ngoài: chèn loe theo P[thin|thick]"""
    cs=parse(d); allp=[p for Q in polys(cs) for p in Q]; cxx=(min(p[0] for p in allp)+max(p[0] for p in allp))/2 if cx is None else cx
    n=0
    for c in cs:
        changed=True
        while changed:
            changed=False
            segs=[(k,ps) for k,ps in c if k in 'LC']; m=len(segs)
            st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
            for i in range(m):
                k,ps=segs[i]; T=ps[-1]; o=st[i]
                if k!='L' or not any(abs(T[1]-yt)<0.6 for yt in ytops): continue
                if math.dist(o,T)<150 or abs(o[0]-T[0])<20 or abs(o[1]-T[1])<100: continue
                nk,nps=segs[(i+1)%m]; P2=nps[-1]
                if nk!='L' or abs(P2[1]-T[1])>0.6: continue
                if abs(T[0]-cxx) < abs(P2[0]-cxx): continue           # mũi trong (đã có móc trong)
                # loại nét: bề ngang nét dọc chéo ở 120 u dưới mũi
                sg=1 if T[1]>o[1] else -1; yy=T[1]-sg*120
                sp_=[b-a for a,b in _hspans(fmt([c]),yy) if a-2<=o[0]+(T[0]-o[0])*(yy-o[1])/(T[1]-o[1])<=b+2]
                typ='thick' if sp_ and sp_[0]>75 else 'thin'
                q=P[typ]; H=q['H']
                ud=(T[0]-o[0],T[1]-o[1]); L=math.hypot(*ud); u=(ud[0]/L,ud[1]/L)
                t=(T[1]-sg*H-o[1])/(T[1]-o[1]); J=[o[0]+(T[0]-o[0])*t, T[1]-sg*H]
                sx=1 if T[0]>P2[0] else -1
                Tn=[T[0]+sx*q['sp'],T[1]]
                hJ=[J[0]+u[0]*q['lJ']*H, J[1]+u[1]*q['lJ']*H]
                e=(sx*math.cos(q['ang']), sg*math.sin(q['ang']))
                hT=[Tn[0]-e[0]*q['lT']*H, Tn[1]-e[1]*q['lT']*H]
                # sửa: L o→J, chèn C J→Tn
                idx=[j for j,(kk,_) in enumerate(c) if kk in 'LC'][i]
                c[idx]=('L',[J]); c.insert(idx+1,('C',[hJ,hT,Tn]))
                n+=1; changed=True; break
            if changed: continue
            # chiều ngược: mép ngang L → mũi T → đường chéo L (T là điểm đầu đoạn chéo)
            for i in range(m):
                k,ps=segs[i]; T=ps[-1]
                nk,nps=segs[(i+1)%m]; o=nps[-1]; P2=st[i]
                if k!='L' or nk!='L' or not any(abs(T[1]-yt)<0.6 for yt in ytops) or abs(P2[1]-T[1])>0.6: continue
                if math.dist(o,T)<150 or abs(o[0]-T[0])<20 or abs(o[1]-T[1])<100: continue
                if abs(T[0]-cxx) < abs(P2[0]-cxx): continue
                sg=1 if T[1]>o[1] else -1; yy=T[1]-sg*120
                sp_=[b-a for a,b in _hspans(fmt([c]),yy) if a-2<=o[0]+(T[0]-o[0])*(yy-o[1])/(T[1]-o[1])<=b+2]
                typ='thick' if sp_ and sp_[0]>75 else 'thin'
                q=P[typ]; H=q['H']
                ud=(T[0]-o[0],T[1]-o[1]); L=math.hypot(*ud); u=(ud[0]/L,ud[1]/L)
                t=(T[1]-sg*H-o[1])/(T[1]-o[1]); J=[o[0]+(T[0]-o[0])*t, T[1]-sg*H]
                sx=1 if T[0]>P2[0] else -1
                e=(sx*math.cos(q['ang']), sg*math.sin(q['ang']))
                hJ=[J[0]+u[0]*q['lJ']*H, J[1]+u[1]*q['lJ']*H]
                # T dịch ra ngoài (T là điểm cuối mép ngang — cũng có thể là điểm M)
                T[0]=T[0]+sx*q['sp']
                hT=[T[0]-e[0]*q['lT']*H, T[1]-e[1]*q['lT']*H]
                idx=[j for j,(kk,_) in enumerate(c) if kk in 'LC'][(i+1)%m]
                c[idx]=('C',[hT,hJ,J]); c.insert(idx+1,('L',[list(o)]))
                n+=1; changed=True; break
    return fmt(cs),n
def inner_params(d, top):
    """móc trong tay mảnh (phải) của v: H, lJ, lT, ang"""
    fl=[f for f in _vx_inner(d,ytips=(0.0,top)) if f['inner'] and abs(f['T'][1]-top)<0.6]
    f=max(fl,key=lambda f:f['T'][0]); cs=parse(d); c=cs[f['ci']]; segs=[(k,ps) for k,ps in c if k in 'LC']; ps=segs[f['i']][1]
    J,T=f['J'],f['T']; H=abs(T[1]-J[1]); hJ,hT=(ps[0],ps[1]) if f['tip_end'] else (ps[1],ps[0])
    e=(T[0]-hT[0],T[1]-hT[1])
    return dict(H=H,lJ=math.dist(hJ,J)/H,lT=math.hypot(*e)/H,ang=math.atan2(abs(e[1]),abs(e[0])))
def w_mid(d, q, top=535.0):
    """w: đầu nét giữa — đoạn vát thẳng (chéo → vát → mũi) thành móc loe cong như móc trong tay mảnh v"""
    cs=parse(d); n=0
    for c in cs:
        segs=[(k,ps) for k,ps in c if k in 'LC']; m=len(segs); st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        for i in range(m):
            (k1,a),(k2,b)=segs[i],segs[(i+1)%m]
            if k1!='L' or k2!='L': continue
            o=st[i]; B=a[0]; T=b[0]
            if abs(T[1]-top)>0.6 or not (top-160<B[1]<top-40) or o[1]>B[1]-150: continue
            # B: đỉnh đường chéo, T: mũi; vát B→T đổi hướng
            H=q['H']; ud=(B[0]-o[0],B[1]-o[1]); L=math.hypot(*ud); u=(ud[0]/L,ud[1]/L)
            yJ=T[1]-H; t=(yJ-o[1])/(B[1]-o[1]); J=[o[0]+(B[0]-o[0])*t, yJ]
            xl=o[0]+(B[0]-o[0])*(T[1]-o[1])/(B[1]-o[1]); sx=1 if T[0]>=xl else -1
            e=(sx*math.cos(q['ang']), math.sin(q['ang']))
            hJ=[J[0]+u[0]*q['lJ']*H, J[1]+u[1]*q['lJ']*H]; hT=[T[0]-e[0]*q['lT']*H, T[1]-e[1]*q['lT']*H]
            idx=[j for j,(kk,_) in enumerate(c) if kk in 'LC']
            c[idx[i]]=('L',[J]); c[idx[(i+1)%m]]=('C',[hJ,hT,list(T)])
            n+=1; break
        if n: continue
        # chiều ngược: mép ngang → mũi T → vát → B → chéo
        segs=[(k,ps) for k,ps in c if k in 'LC']; m=len(segs); st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        for i in range(m):
            (k0,a0),(k1,a),(k2,b)=segs[i],segs[(i+1)%m],segs[(i+2)%m]
            if k0!='L' or k1!='L' or k2!='L': continue
            T=a0[0]; B=a[0]; o=b[0]
            if abs(T[1]-top)>0.6 or not (top-160<B[1]<top-40) or o[1]>B[1]-150 or abs(st[i][1]-top)>0.6: continue
            H=q['H']; ud=(o[0]-B[0],o[1]-B[1]); L=math.hypot(*ud); u=(-ud[0]/L,-ud[1]/L)    # hướng lên dọc chéo
            yJ=T[1]-H; t=(yJ-o[1])/(B[1]-o[1]); J=[o[0]+(B[0]-o[0])*t, yJ]
            xl=o[0]+(B[0]-o[0])*(T[1]-o[1])/(B[1]-o[1]); sx=1 if T[0]>=xl else -1
            e=(sx*math.cos(q['ang']), math.sin(q['ang']))
            hJ=[J[0]+u[0]*q['lJ']*H, J[1]+u[1]*q['lJ']*H]; hT=[T[0]-e[0]*q['lT']*H, T[1]-e[1]*q['lT']*H]
            idx=[j for j,(kk,_) in enumerate(c) if kk in 'LC']
            c[idx[(i+1)%m]]=('C',[hT,hJ,J])
            n+=1; break
    return fmt(cs),n

# ---- G85 w thường: loe ngoài + móc trong = v cùng weight (designer 29/11 "chân loe w thường đang nhỏ hơn v": loe trái 70 / 97 vs 92 / 120,
#      móc trong tay mảnh 71 vs 112) — chạy sau ghép cấu trúc (ov_final)
_w_xl=lambda o,J,y: o[0]+(J[0]-o[0])*(y-o[1])/(J[1]-o[1])
def side_inner_params(d, top):
    """móc trong trái / phải (theo x mũi) của v: H, lJ, lT, ang"""
    cs=parse(d); fl=sorted([f for f in _vx_inner(d,ytips=(top,)) if f['inner']],key=lambda f:f['T'][0]); out=[]
    for f in fl:
        c=cs[f['ci']]; segs=[(k,ps) for k,ps in c if k in 'LC']; ps=segs[f['i']][1]
        J,T=f['J'],f['T']; H=abs(T[1]-J[1]); hJ,hT=(ps[0],ps[1]) if f['tip_end'] else (ps[1],ps[0])
        e=(T[0]-hT[0],T[1]-hT[1]); out.append(dict(H=H,lJ=math.dist(hJ,J)/H,lT=math.hypot(*e)/H,ang=math.atan2(abs(e[1]),abs(e[0])),sp=T[0]-_w_xl(f['other'],J,T[1])))
    return out
def set_inner_sides(d, Q, top):
    """móc trong w: trái ← Q[0] (tay dày v), phải ← Q[-1] (tay mảnh v)"""
    fl=sorted([f for f in _vx_inner(d,ytips=(top,)) if f['inner'] and abs(f['other'][0]-f['J'][0])>=20],key=lambda f:f['T'][0])
    cs=parse(d); n=0
    for k_,f in enumerate(fl):
        q=Q[0] if k_==0 else Q[-1]
        o=f['other']; J0=f['J']; T=f['T']; H=q['H']
        c=cs[f['ci']]; segs=[(k,ps) for k,ps in c if k in 'LC']; st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        i=f['i']; ps=segs[i][1]
        if f['tip_end']: Jp=st[i]; hJ,hT=ps[0],ps[1]
        else: Jp=ps[2]; hJ,hT=ps[1],ps[0]
        sg=1 if T[1]>J0[1] else -1; ty=T[1]-sg*H; t=(ty-o[1])/(J0[1]-o[1]); Jn=(o[0]+(J0[0]-o[0])*t, ty)
        dl=(J0[0]-o[0],J0[1]-o[1]); L=math.hypot(*dl); u=(dl[0]/L,dl[1]/L)
        x_=_w_xl(o,J0,T[1])
        if 'sp' in q:                                                 # G85c độ toả ở mũi = v
            Tp=ps[2] if f['tip_end'] else st[i]; Tp[0]=x_+q['sp']; T=tuple(Tp)
        sx=1 if T[0]>=x_ else -1; e=(sx*math.cos(q['ang']), sg*math.sin(q['ang']))
        Jp[0],Jp[1]=Jn; hJ[0],hJ[1]=Jn[0]+u[0]*q['lJ']*H,Jn[1]+u[1]*q['lJ']*H; hT[0],hT[1]=T[0]-e[0]*q['lT']*H,T[1]-e[1]*q['lT']*H
        n+=1
    return fmt(cs),n

def w_fold(d, top=535.0):
    """G85b w: bỏ đoạn "gấp" ở mép phải đầu nét giữa (designer 29/11 ảnh 84): chéo đậm → bẻ ngắn ra ngoài → đỉnh
    ⇒ mép chéo đậm chạy thẳng tới đỉnh (bỏ nút bẻ)"""
    cs = parse(d); n = 0
    for c in cs:
        idx = [j for j, (k, _) in enumerate(c) if k in 'LC']; segs = [c[j] for j in idx]; m = len(segs)
        st = [c[0][1][0]] + [ps[-1] for _, ps in segs[:-1]]
        for i in range(m - 1):
            (k1, a), (k2, b) = segs[i], segs[i + 1]
            if k1 != 'L' or k2 != 'L': continue
            o, B, T = st[i], a[0], b[0]
            if abs(T[1] - top) > 0.6 or not (top - 40 < B[1] < top - 1) or o[1] > B[1] - 150: continue
            a1 = math.atan2(B[1] - o[1], B[0] - o[0]); a2 = math.atan2(T[1] - B[1], T[0] - B[0])
            if abs((a2 - a1 + math.pi) % (2*math.pi) - math.pi) < math.radians(8): continue
            x = o[0] + (B[0] - o[0])*(top - o[1])/(B[1] - o[1])
            T[0] = x                                                  # mũi về đúng đường chéo kéo dài
            del c[idx[i]]; n += 1; break
    return fmt(cs), n

def hair_thin(d, r, t0=34.0):
    cs = parse(d); P = polys(cs); mv = {}
    smooth = []                                                   # nút liền tiếp tuyến (< 2°) có một phía là đoạn thẳng: nắn lại tay nắm sau khi dời
    for c in cs:
        segs = [(k, ps) for k, ps in c if k in 'LC']; n = len(segs)
        if n < 2: continue
        st = [c[0][1][0]] + [ps[-1] for _, ps in segs[:-1]]
        for i in range(n):
            k, ps = segs[i]; nk, nps = segs[(i + 1) % n]
            if k == 'L' and nk == 'L':                                # hai đoạn thẳng gần thẳng hàng: giữ thẳng hàng sau khi dời
                a = st[i]; b = nps[0]; p = ps[-1]
                u1 = unit((p[0] - a[0], p[1] - a[1])); u2 = unit((b[0] - p[0], b[1] - p[1]))
                if u1 and u2 and u1[0]*u2[0] + u1[1]*u2[1] > math.cos(math.radians(2)): smooth.append((st, segs, i))
            if (k == 'L') != (nk == 'L'):
                a = ps[-2] if k == 'C' else st[i]; b = nps[0]; p = ps[-1]
                u1 = unit((p[0] - a[0], p[1] - a[1])); u2 = unit((b[0] - p[0], b[1] - p[1]))
                if u1 and u2 and u1[0]*u2[0] + u1[1]*u2[1] > math.cos(math.radians(2)): smooth.append((st, segs, i))
        for i in range(n):
            k, ps = segs[i]; p = ps[-1]; nk, nps = segs[(i + 1) % n]
            a = ps[-2] if k == 'C' else st[i]; b = nps[0]
            tin = unit((p[0] - a[0], p[1] - a[1])); tout = unit((b[0] - p[0], b[1] - p[1]))
            cands = []
            for tv in ([unit((tin[0] + tout[0], tin[1] + tout[1]))] if tin and tout and tin[0]*tout[0] + tin[1]*tout[1] > 0.87 else [tin, tout]):
                if not tv: continue
                nv = (-tv[1], tv[0])
                if not inside((p[0] + nv[0]*2, p[1] + nv[1]*2), P): nv = (-nv[0], -nv[1])
                if not inside((p[0] + nv[0]*2, p[1] + nv[1]*2), P): continue
                h = ray(p, nv, P, 1.0)
                if h is None: continue
                t, nn = h
                if abs(nn[0]*tv[0] + nn[1]*tv[1]) > 0.72 or t >= HT_MAX*t0: continue   # mép đối gần song song (pháp tuyến ⟂ tiếp tuyến)
                cands.append((t, nv))
            if not cands: continue
            t, nv = min(cands); m = (t - t*r)/2
            mv[id(p)] = (nv[0]*m, nv[1]*m)
    for c in cs:
        segs = [ps for k, ps in c if k in 'LC']
        M_ = c[0][1][0]
        if segs and M_ is not segs[-1][-1] and id(segs[-1][-1]) in mv and math.dist(segs[-1][-1], M_) < 0.01:
            mv[id(M_)] = mv[id(segs[-1][-1])]                     # điểm đầu contour (M) trùng điểm cuối đoạn cuối
        st = [c[0][1][0]] + [ps[-1] for ps in segs[:-1]]
        for i, ps in enumerate(segs):
            if len(ps) == 3:
                d0 = mv.get(id(st[i])); d1 = mv.get(id(ps[2]))
                if d0: ps[0][0] += d0[0]; ps[0][1] += d0[1]
                if d1: ps[1][0] += d1[0]; ps[1][1] += d1[1]
        done = set()
        for p in [c[0][1][0]] + [ps[-1] for ps in segs]:
            if id(p) in mv and id(p) not in done: p[0] += mv[id(p)][0]; p[1] += mv[id(p)][1]; done.add(id(p))
    for st, segs, i in smooth:                                    # đoạn thẳng đổi hướng → tay nắm cung kề quay theo (giữ độ dài)
        n = len(segs); k, ps = segs[i]; nk, nps = segs[(i + 1) % n]; p = ps[-1]
        if k == 'L' and nk == 'L':
            a = st[i]; b = nps[0]; ux, uy = b[0] - a[0], b[1] - a[1]; L2 = ux*ux + uy*uy
            if L2 > 1e-9:
                t_ = ((p[0] - a[0])*ux + (p[1] - a[1])*uy)/L2; p[0], p[1] = a[0] + ux*t_, a[1] + uy*t_
            continue
        if k == 'L':
            a = st[i]; u = unit((p[0] - a[0], p[1] - a[1])); h = nps[0]
        else:
            b = nps[0]; u = unit((p[0] - b[0], p[1] - b[1])); h = ps[1]
        if not u: continue
        L = math.dist(h, p); h[0], h[1] = p[0] + u[0]*L, p[1] + u[1]*L
    return fmt(cs)

# ---------- G55 Ç ç Ø ø Ð = chữ gốc GOLDEN + phụ kiện (designer 27/11 "làm luôn nhóm chưa theo trục nét mảnh"): trước đây lấy nguyên
# bản Serif (C / O bên trong không qua luật Golden, không theo trục HAIR). Móc Ç ç = phần nguồn dưới y −12 (dưới điểm vượt đáy C) + dải cổ
# chôn 8 u vào đáy chữ; gạch Ø ø = bao lồi hai đầu gạch nằm ngoài vòng ngoài O nguồn; Ð = Đ.
def _hull(pts):
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
def _poly_path(P):
    q = pathops.Path(); q.moveTo(*P[0])
    for p in P[1:]: q.lineTo(*p)
    q.close(); return q
def cedilla_add(src_acc, new_b, ycut=-12.0, neck=8.0):
    low = pathops.Path(); low.moveTo(-3000, -3000); low.lineTo(3000, -3000); low.lineTo(3000, ycut); low.lineTo(-3000, ycut); low.close()
    ced = _op(_pp(src_acc), low, pathops.PathOp.INTERSECTION)
    if not list(ced.segments): return None
    xs = [x for x0, x1 in _hspans(_pd(ced), ycut - 0.5) for x in (x0, x1)]
    if not xs: return None
    band = _poly_path([(min(xs), ycut - 1), (max(xs), ycut - 1), (max(xs), ycut + neck), (min(xs), ycut + neck)])
    out = _op(_op(_pp(new_b), ced, pathops.PathOp.UNION), band, pathops.PathOp.UNION); out.convertConicsToQuads()
    return merge_tiny(_pd(out))
def slash_add(src_acc, src_b, new_b):
    oy = [p[1] for c in parse(src_b) for p in pts_of(c)]; top, bot = max(oy), min(oy)
    caps_lo, caps_hi = [], []                                      # nhát cắt hai đầu gạch: đoạn thẳng nằm hẳn dưới đáy / trên đỉnh vòng O
    for c in parse(src_acc):
        cur = None
        for k, ps in c:
            if k == 'L' and cur is not None and math.dist(cur, ps[0]) > 15:
                if max(cur[1], ps[0][1]) < bot: caps_lo.append((list(cur), list(ps[0])))
                if min(cur[1], ps[0][1]) > top: caps_hi.append((list(cur), list(ps[0])))
            if ps: cur = ps[-1]
    if not caps_lo or not caps_hi: return None
    lo = min(caps_lo, key=lambda s_: s_[0][1] + s_[1][1]); hi = max(caps_hi, key=lambda s_: s_[0][1] + s_[1][1])
    H = _hull(lo + hi)
    out = _op(_pp(new_b), _poly_path(H), pathops.PathOp.UNION); out.convertConicsToQuads()
    return merge_tiny(_pd(out))

# ---------- G56 số 4 (designer 27/11 "sửa luôn đoạn ngắn số 4. càng bold càng bị nhỏ chân loe"): (a) loe phải thanh: mép cắt phải
# cố định x 530 → Bold loe chỉ rộng 61 / cao 64 (Regular 99 / 114). Bề rộng loe = W_R × ARM_D[w] / ARM_D[R], mũi cao ARM_D[w] trên đáy
# thanh (= móc E), cung co giãn theo hộp mới. (b) đỉnh: mép ngoài nét chéo chạm cap lùi ≥ 4 u so với mép phải thân (master nét mảnh
# vượt thân → gai / đoạn dài 0). (c) mép ngoài nét chéo bắt đầu ở đầu trái thanh không thấp hơn đáy thanh + 3 (tịnh tiến cả đường).
def four_fix(d, w, Wr):
    cs = parse(d); c = cs[0]
    if c[0][0] != 'M' or len(c) < 12 or c[1][0] != 'C' or c[2][0] != 'L': return d
    N = c[0][1][0]; h1, h2, T = c[1][1]; R2 = c[2][1][0]                  # nút (mép phải thân, mặt trên thanh) → mũi loe → mép cắt phải
    bb = R2[1]                                                            # đáy thanh
    W0, D0 = T[0] - N[0], T[1] - N[1]
    if W0 < 1 or D0 < 1: return d
    W1 = Wr*ARM_D[w]/ARM_D['Regular']; D1 = bb + ARM_D[w] - N[1]
    sx, sy = W1/W0, D1/D0
    for p in (h1, h2, T): p[0], p[1] = N[0] + (p[0] - N[0])*sx, N[1] + (p[1] - N[1])*sy
    for k, ps in c:                                                       # mép cắt phải dời theo mũi
        for p in ps:
            if abs(p[0] - (N[0] + W0)) < 0.01: p[0] = T[0]
    # (b) (c): đoạn trái thanh → mép ngoài chéo → đỉnh
    for i in range(len(c) - 2):
        if c[i][0] == 'L' and c[i + 1][0] == 'L' and c[i + 2][0] == 'L':
            P0 = c[i][1][0]; P1 = c[i + 1][1][0]; P2 = c[i + 2][1][0]
            if abs(P0[0]) < 0.5 and P1[1] > 650 and abs(P2[1] - P1[1]) < 0.01 and P2[0] > P1[0] - 50:
                dx, dy = P1[0] - P0[0], P1[1] - P0[1]
                if P0[1] < bb + 3:
                    dl = bb + 3 - P0[1]; P0[1] += dl; P1[0] -= dl*dx/dy
                if P1[0] > P2[0] - 4: P1[0] = P2[0] - 4
                break
    return fmt(cs)

# ---------- G57 móc phải đế số 2 (đế dày G51): G47 đặt mũi cao ARM_D trên ĐÁY đế → đế dày nuốt móc (R 35 × 23, B 30 × 20, càng đậm
# càng nhỏ). Móc = bản vẽ designer (R: rộng 89, cao 46 trên mặt đế), các weight × ARM_D[w] / ARM_D[R]; mép phải giữ, cung co giãn.
TWO_FL = (89.0, 46.0)
def two_flare(d, w):
    cs = parse(d); c = cs[0]; k_ = ARM_D[w]/ARM_D['Regular']
    for i in range(1, len(c) - 1):
        if c[i][0] == 'L' and c[i + 1][0] == 'C' and c[i + 2][0] == 'L':
            N = c[i][1][0]; h1, h2, T = c[i + 1][1]; B_ = c[i + 2][1][0]
            if abs(B_[0] - T[0]) < 0.01 and B_[1] < 1 and abs(h1[1] - N[1]) < 0.01 and T[1] > N[1] and N[1] > 40:
                W0, H0 = T[0] - N[0], T[1] - N[1]; W1, H1 = TWO_FL[0]*k_, TWO_FL[1]*k_
                N2 = [T[0] - W1, N[1]]; T2 = [T[0], N[1] + H1]
                h1[0], h1[1] = N2[0] + (h1[0] - N[0])*W1/W0, N[1]
                h2[0], h2[1] = N2[0] + (h2[0] - N[0])*W1/W0, N[1] + (h2[1] - N[1])*H1/H0
                N[0] = N2[0]; T[1] = T2[1]
                return fmt(cs)
    return d

# ---------- G58 & nét mảnh theo chuẩn Golden (designer 27/11 "glyph & khi bold lên các nét đều nhau chứ không giữ nét dày nét mỏng —
# chỉnh cho đồng bộ với các glyph khác"): & lấy từ Serif, Bold nét mảnh 64–110 (S B Bold: 34). Nút nét mảnh = nút có bề dày ở Regular
# < AMP_THIN (đo theo pháp tuyến vào mực, mép đối gần song song); ở MỌI weight dời nút vào trong để bề dày về chuẩn LINE_T (4 lượt đo —
# nửa phần dư mỗi lượt, hai mép cùng thu). Cấu trúc R / B giống nhau → cùng chỉ số nút.
AMP_THIN = 56.0
AMP_DL = 2.3                 # (δ ≈ 50 theo pháp tuyến, nút nét mảnh / nách giữ: mực B/R ≈ 1.17 như a)
def _node_thick(cs, P):
    out = []
    for c in cs:
        segs = [(k, ps) for k, ps in c if k in 'LC']; n = len(segs)
        st = [c[0][1][0]] + [ps[-1] for _, ps in segs[:-1]]
        for i, (k, ps) in enumerate(segs):
            p = ps[-1]; nk, nps = segs[(i + 1) % n]; a = ps[-2] if k == 'C' else st[i]; b = nps[0]
            tv = unit((b[0] - a[0], b[1] - a[1])); r = None
            if tv:
                nv = (-tv[1], tv[0])
                if not inside((p[0] + nv[0]*2, p[1] + nv[1]*2), P): nv = (-nv[0], -nv[1])
                if inside((p[0] + nv[0]*2, p[1] + nv[1]*2), P):
                    h = ray(p, nv, P, 1.0)
                    if h and abs(h[1][0]*tv[0] + h[1][1]*tv[1]) < 0.72: r = (h[0], nv)
            out.append((p, r))
    return out
def amp_bold(dR, delta, t_lo=56.0, t_hi=90.0, smooth=2, ky=0.0):
    """G58 & đậm dựng từ & Regular (designer 27/11 "audit lại glyph &"): làm đậm NGANG giữ tương phản — mỗi nút dời ngang
    delta · n_x · f, n = pháp tuyến ra ngoài, f = trọng số nét dày (bề dày Regular t_lo → t_hi: 0 → 1) làm trơn dọc contour (trung bình
    với nút kề, 2 lượt) → nét đứng / chéo dày thêm 2·delta·n_x², nét ngang mảnh (n_x ≈ 0) giữ nguyên, mép ngang (chân, nhát cắt) không
    đổi cao độ. Tay nắm dời theo pha trộn hai đầu (2/3–1/3), nút trơn giữ trơn."""
    cs = parse(dR); P = polys(cs); T = _node_thick(cs, P)
    R0 = parse(dR)                                                # bản Regular (so điểm uốn sau khi dời)
    sm = []
    for c in cs:
        segs = [ps for k, ps in c if k in 'LC']; n = len(segs)
        for i in range(n):
            ps, nps = segs[i], segs[(i + 1) % n]
            pin = ps[1] if len(ps) == 3 else None; pout = nps[0] if len(nps) == 3 else None
            if pin is not None and pout is not None:
                u1 = unit((ps[2][0] - pin[0], ps[2][1] - pin[1])); u2 = unit((pout[0] - ps[2][0], pout[1] - ps[2][1]))
                if u1 and u2 and u1[0]*u2[0] + u1[1]*u2[1] > math.cos(math.radians(3)): sm.append((ps, nps))
    # trọng số f theo nút (thứ tự T = thứ tự điểm cuối đoạn), làm trơn dọc từng contour
    k_ = 0; F = []
    for c in cs:
        n = len([1 for k, ps in c if k in 'LC']); f = []
        for j in range(n):
            r = T[k_ + j][1]
            f.append(min(max(((r[0] if r else t_hi) - t_lo)/(t_hi - t_lo), 0.0), 1.0) if r else None)
        f = [x if x is not None else 0.0 for x in f]
        raw = list(f)
        for _ in range(smooth): f = [(f[j - 1] + 2*f[j] + f[(j + 1) % n])/4 for j in range(n)]
        f = [0.0 if raw[j] <= 0.0 else f[j] for j in range(n)]       # nút nét mảnh giữ nguyên (nét mảnh không dày theo weight)
        segs_ = [ps for k, ps in c if k in 'LC']; st_ = [c[0][1][0]] + [ps[-1] for ps in segs_[:-1]]
        for j in range(n):                                        # nút kề góc nhọn (nách): dời ít (cung ngắn vào nách không bị ép gãy)
            ps_ = segs_[j]; p_ = ps_[-1]; nps_ = segs_[(j + 1) % n]
            a__ = ps_[-2] if len(ps_) == 3 else st_[j]; b__ = nps_[0]
            ti_ = unit((p_[0] - a__[0], p_[1] - a__[1])); to_ = unit((b__[0] - p_[0], b__[1] - p_[1]))
            if ti_ and to_ and ti_[0]*to_[0] + ti_[1]*to_[1] < math.cos(math.radians(30)):
                for jj in (j - 1, (j + 1) % n):
                    if math.dist(segs_[jj][-1], p_) < 80: f[jj] = 0.0
        F += f; k_ += n
    flat = {}                                                     # nút trên đoạn thẳng ngang / đứng: giữ mép
    for c in cs:
        cur = c[0][1][0]
        for k, ps in c:
            if k == 'L':
                for q, o in ((cur, ps[0]), (ps[0], cur)):
                    if abs(q[1] - o[1]) < 0.01: flat.setdefault(id(q), set()).add('h')
                    if abs(q[0] - o[0]) < 0.01: flat.setdefault(id(q), set()).add('v')
            if ps: cur = ps[-1]
    mv = {}; k_ = 0
    for c in cs:
        segs = [ps for k, ps in c if k in 'LC']; n = len(segs)
        st = [c[0][1][0]] + [ps[-1] for ps in segs[:-1]]
        for i in range(n):
            ps = segs[i]; p = ps[-1]; nps = segs[(i + 1) % n]
            a_ = ps[-2] if len(ps) == 3 else st[i]; b_ = nps[0]
            tv = unit((b_[0] - a_[0], b_[1] - a_[1]))
            if not tv: continue
            nv = (tv[1], -tv[0])                                  # pháp tuyến ra ngoài (contour ngược chiều kim đồng hồ: mực bên trái)
            if inside((p[0] + nv[0]*2, p[1] + nv[1]*2), P): nv = (-nv[0], -nv[1])
            fl = flat.get(id(p), set())
            dx_, dy_ = delta*nv[0]*F[k_ + i], (delta*nv[1]*F[k_ + i]*ky if 'h' not in fl else 0.0)
            ti = unit((p[0] - a_[0], p[1] - a_[1])); to = unit((b_[0] - p[0], b_[1] - p[1]))
            if ti and to and ti[0]*to[0] + ti[1]*to[1] < math.cos(math.radians(30)) and not fl:
                dx_, dy_ = 0.0, 0.0                                   # góc nhọn (nách chân / bụng): giữ chỗ — dời theo pháp tuyến trung bình làm cung kề gãy
            mv[id(p)] = (dx_ if 'v' not in fl else 0.0, dy_)
        k_ += n
    for c in cs:
        segs = [ps for k, ps in c if k in 'LC']; st = [c[0][1][0]] + [ps[-1] for ps in segs[:-1]]
        M_ = c[0][1][0]
        if segs and M_ is not segs[-1][-1] and id(segs[-1][-1]) in mv: mv[id(M_)] = mv[id(segs[-1][-1])]
        for i, ps in enumerate(segs):
            if len(ps) == 3:
                d0 = mv.get(id(st[i]), (0.0, 0.0)); d1 = mv.get(id(ps[2]), (0.0, 0.0))
                ps[0][0] += d0[0]; ps[0][1] += d0[1]; ps[1][0] += d1[0]; ps[1][1] += d1[1]   # tay nắm dời đúng như điểm neo → giữ tiếp tuyến (mũi chân loe, đáy bụng)
        done = set()
        for p in [M_] + [ps[-1] for ps in segs]:
            if id(p) in mv and id(p) not in done: p[0] += mv[id(p)][0]; p[1] += mv[id(p)][1]; done.add(id(p))
    for c, c0 in zip(cs, R0):                                    # cung vốn một chiều cong mà sau khi dời có điểm uốn → tay nắm giữ hướng / tỉ lệ của Regular
        cur, cur0 = c[0][1][0], c0[0][1][0]
        for (k, ps), (k0, ps0) in zip(c, c0):
            if k == 'C' and k0 == 'C':
                q0 = [cur0] + ps0; q = [cur] + ps
                k0s = [_kap(q0, t/30) for t in range(31)]; k1s = [_kap(q, t/30) for t in range(31)]
                if min(k0s)*max(k0s) >= 0 and min(k1s)*max(k1s) < 0:     # giữ hướng tay nắm (G1), chỉ đổi độ dài → hết điểm uốn, đổi ít nhất
                    v0 = (ps[0][0] - cur[0], ps[0][1] - cur[1]); v1 = (ps[1][0] - ps[2][0], ps[1][1] - ps[2][1]); bst = None
                    for sa in [x/10 for x in range(2, 25)]:
                        for sb in [x/10 for x in range(2, 25)]:
                            q = [cur, [cur[0] + v0[0]*sa, cur[1] + v0[1]*sa], [ps[2][0] + v1[0]*sb, ps[2][1] + v1[1]*sb], ps[2]]
                            kk = [_kap(q, t/30) for t in range(31)]
                            if min(kk)*max(kk) < 0: continue
                            sc_ = abs(sa - 1) + abs(sb - 1)
                            if bst is None or sc_ < bst[0]: bst = (sc_, q)
                    if bst: ps[0], ps[1] = bst[1][1], bst[1][2]
            if ps: cur = ps[-1]
            if ps0: cur0 = ps0[-1]
    for ps, nps in sm:
        p = ps[2]; a_, b_ = ps[1], nps[0]
        u1 = unit((p[0] - a_[0], p[1] - a_[1])); u2 = unit((b_[0] - p[0], b_[1] - p[1]))
        if not u1 or not u2: continue
        u = unit((u1[0] + u2[0], u1[1] + u2[1]))
        if not u: continue
        L1, L2 = math.dist(a_, p), math.dist(p, b_)
        a_[0], a_[1] = p[0] - u[0]*L1, p[1] - u[1]*L1; b_[0], b_[1] = p[0] + u[0]*L2, p[1] + u[1]*L2
    return fmt(cs)
def thin_nodes(d, idx, tgt, it=4):
    for _ in range(it):
        cs = parse(d); P = polys(cs); T = _node_thick(cs, P)
        mv = {}
        for j in idx:
            if j >= len(T) or T[j][1] is None: continue
            p, (t, nv) = T[j]
            if t > tgt + 0.5: mv[id(p)] = (nv[0]*(t - tgt)/2, nv[1]*(t - tgt)/2)
        if not mv: break
        for c in cs:
            segs = [ps for k, ps in c if k in 'LC']; st = [c[0][1][0]] + [ps[-1] for ps in segs[:-1]]
            M_ = c[0][1][0]
            if segs and M_ is not segs[-1][-1] and id(segs[-1][-1]) in mv: mv[id(M_)] = mv[id(segs[-1][-1])]
            for i, ps in enumerate(segs):
                if len(ps) == 3:
                    d0 = mv.get(id(st[i])); d1 = mv.get(id(ps[2]))
                    if d0: ps[0][0] += d0[0]; ps[0][1] += d0[1]
                    if d1: ps[1][0] += d1[0]; ps[1][1] += d1[1]
            done = set()
            for p in [M_] + [ps[-1] for ps in segs]:
                if id(p) in mv and id(p) not in done: p[0] += mv[id(p)][0]; p[1] += mv[id(p)][1]; done.add(id(p))
        d = fmt(cs)
    return d

# ---------- G59 ¢ µ ¥ £ theo quy tắc Golden (designer 27/11 "chân loe của ký hiệu bảng Anh và Yên đã đúng quy tắc chung chưa", "cả glyph
# này nữa" (¢), "kiểm tra luôn" (µ)): lấy nguyên Serif → nét mảnh / thanh dày theo weight, loe không theo luật.
#  ¢ = c Golden + thanh đứng (bao lồi hai nhát cắt đầu thanh của ¢ nguồn, như gạch Ø)
#  µ = u Golden + thân trái kéo thẳng xuống đáy descender (dải bằng thân trái u, từ y 300 xuống đáy đuôi nguồn)
#  ¥ = Y Golden + 2 thanh dày chuẩn nét ngang (BAR), tâm thanh theo Regular nguồn, bề ngang theo nguồn từng weight
#  £: thanh giữa + đế = chuẩn nét ngang (tâm thanh giữa giữ; mặt trên đế hạ xuống), loe phải đế = loe L (rộng × cao như G13 / ARM_D)
def _rect(x0, y0, x1, y1): return _poly_path([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def micro_build(src, du):
    ys = [p[1] for c in parse(src) for p in pts_of(c)]; yd = min(ys)
    sp = _hspans(du, 300.0)
    if not sp: return None
    x0, x1 = sp[0]
    out = _op(_pp(du), _rect(x0, yd, x1, 300.0), pathops.PathOp.UNION); out.convertConicsToQuads()
    return merge_tiny(_pd(out))
def yen_build(src, dY, centers, t):
    xs = []
    for c in parse(src):
        cur = None
        for k, ps in c:
            if k == 'L' and cur is not None and abs(cur[1] - ps[0][1]) < 0.01 and 150 < cur[1] < 420 and abs(cur[0] - ps[0][0]) > 60: xs += [cur[0], ps[0][0]]
            if ps: cur = ps[-1]
    if not xs: return None
    out = _pp(dY)
    for cy in centers: out = _op(out, _rect(min(xs), cy - t/2, max(xs), cy + t/2), pathops.PathOp.UNION)
    out.convertConicsToQuads(); return merge_tiny(_pd(out))
def stems_widen(d, yref, tgt, edges=None):
    """G65 thân đứng của ký hiệu (¶) = tgt: mỗi khoảng mực đo ngang ở yref — mép trái / phải (mọi điểm, cả tay nắm, đúng trên đường mép đứng)
    nới đều ra hai phía"""
    sp = _hspans(d, yref)
    if not sp: return d
    cs = parse(d); seen = set()
    for xl, xr in sp:
        dl = (tgt - (xr - xl))/2
        if dl <= 0.3: continue
        for c in cs:
            for k, ps in c:
                for p in ps:
                    if id(p) in seen: continue
                    if abs(p[0] - xl) < 0.6: p[0] -= dl; seen.add(id(p))
                    elif abs(p[0] - xr) < 0.6: p[0] += dl; seen.add(id(p))
    return fmt(cs)
def dagger_widen(d, yref, tgt):
    """G65 thân † ‡ = tgt: co giãn ngang quanh trục thân (giữ dáng thon) — chỉ các điểm trong vùng thân (|x − tâm| ≤ nửa bề ngang + 2),
    tay ngang giữ nguyên chiều dài (đầu tay dời ra đúng bằng mép thân)"""
    sp = _hspans(d, yref)
    if not sp: return d
    xl, xr = sp[0]; cx = (xl + xr)/2; h = (xr - xl)/2; k = tgt/(xr - xl)
    cs = parse(d); seen = set()
    for c in cs:
        for kk, ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p)); u = p[0] - cx
                if abs(u) <= h*1.6 + 2: p[0] = cx + u*k
                else: p[0] += (h*k - h)*(1 if u > 0 else -1)
    return fmt(cs)
def pound_stem(d, tgt):
    """G59b thân £ = thân L cùng weight (designer 28/11 "nét dày của £ chưa đủ dày"): mép thân trái / phải (đo ngang ở y 420) nới đều ra hai
    phía; mọi điểm (cả tay nắm) nằm đúng trên hai đường mép đứng dời theo → góc nối đế, thanh giữa, cung trên đi theo"""
    sp = [x for x in _hspans(d, 420.0)]
    if not sp: return d
    xl, xr = sp[0]; dl = (tgt - (xr - xl))/2
    if dl <= 0.3: return d
    cs = parse(d); seen = set()
    for c in cs:
        for k, ps in c:
            for p in ps:
                if id(p) in seen or p[1] < 20: continue
                if abs(p[0] - xl) < 0.6: p[0] -= dl; seen.add(id(p))
                elif abs(p[0] - xr) < 0.6: p[0] += dl; seen.add(id(p))
    return fmt(cs)
def pound_fix(d, w, t, Wl):
    cs = parse(d); c = cs[0]; P = pts_of(c)
    hy = sorted({round(p[1], 2) for p in P if 0 < p[1] < 420})
    # thanh giữa: hai mức y có ≥ 3 điểm ở 250–420
    lv = [y for y in hy if 250 < y < 420 and sum(1 for p in P if abs(p[1] - y) < 0.01) >= 3]
    if len(lv) >= 2:
        y0, y1 = lv[0], lv[-1]; cy = (y0 + y1)/2
        for p in P:
            if abs(p[1] - y0) < 0.01: p[1] = cy - t/2
            elif abs(p[1] - y1) < 0.01: p[1] = cy + t/2
    # mặt trên đế: mức y thấp có ≥ 3 điểm (< 120)
    lb = [y for y in hy if 10 < y < 120 and sum(1 for p in P if abs(p[1] - y) < 0.01) >= 3]
    if lb:
        yb = lb[0]
        cur = c[0][1][0]                                          # cung nối thân–đế: tay nắm co giãn đứng theo (giữ dáng cung khi hạ mặt đế)
        for k, ps in c:
            if k == 'C':
                a_, e_ = cur, ps[2]
                for end, oth in ((a_, e_), (e_, a_)):
                    if abs(end[1] - yb) < 0.01 and abs(oth[1] - yb) > 1:
                        for h in (ps[0], ps[1]): h[1] = t + (h[1] - yb)*(oth[1] - t)/(oth[1] - yb)
                        break
            if ps: cur = ps[-1]
        for p in P:
            if abs(p[1] - yb) < 0.01: p[1] = t
    # loe phải đế: C từ mép cắt phải (L lên mũi) → nút trên mặt đế
    for i in range(2, len(c)):
        if c[i][0] == 'C' and c[i - 1][0] == 'L' and abs(c[i][1][2][1] - t) < 0.01:
            T = c[i - 1][1][0]; h1, h2, N = c[i][1]; B0 = c[i - 2][1][-1]
            if T[1] > t and T[0] > N[0] and abs(B0[1]) < 0.01 and abs(B0[0] - T[0]) < 0.01:   # mép cắt phải đứng từ đường chân
                ad = ARM_D.get(w, ARM_D['Regular'] + (ARM_D['Bold'] - ARM_D['Regular'])*TW.get(w, 0.0))
                W0, H0 = T[0] - N[0], T[1] - N[1]; W1, H1 = Wl, ad - t
                if W0 < 1 or H0 < 1: break
                N2x = T[0] - W1
                for h in (h1, h2): h[0], h[1] = T[0] - (T[0] - h[0])*W1/W0, N[1] + (h[1] - N[1])*H1/H0
                N[0] = N2x; T[1] = N[1] + H1
                break
    return fmt(cs)

# ---------- G60 số 8 nét mảnh giữ chuẩn mọi weight (designer 27/11 "số 8 bold lên vòng trên mất nét mỏng và dày"): Bold đỉnh vòng trên
# 69 / đáy vòng dưới 42 (Regular 41 / 33). Lòng vòng trên giãn đứng quanh đáy lòng → đỉnh dày = Regular; lòng vòng dưới giãn quanh đỉnh lòng
# → đáy dày = Regular. Đo theo tia đứng qua giữa lòng.
def _vhits(d, x):
    ys = []
    for pl in polys(parse(d)):
        for i in range(len(pl)):
            (x0, y0), (x1, y1) = pl[i], pl[(i + 1) % len(pl)]
            if (x0 - x)*(x1 - x) < 0: ys.append(y0 + (x - x0)*(y1 - y0)/(x1 - x0))
    return sorted(ys)
def eight_fix(dB, dR, tgt=None):
    csB = parse(dB); csR = parse(dR)
    if len(csB) != 3 or len(csR) != 3: return dB
    def info(cs, d):
        cn = sorted(cs[1:], key=lambda c: max(p[1] for p in polys([c])[0]))      # [dưới, trên]
        out = []
        for c in cn:
            P = polys([c])[0]; xs = [p[0] for p in P]; ys = [p[1] for p in P]; cx = (min(xs) + max(xs))/2
            h = _vhits(d, cx); out.append((c, min(ys), max(ys), h))
        return out
    IB, IR = info(csB, dB), info(csR, dR)
    (cl, l0, l1, hB), (cu, u0, u1, _) = IB
    tR_top = IR[1][3][-1] - IR[1][2]; tR_bot = IR[0][1] - IR[0][3][0]       # Regular: đỉnh trên (mép ngoài − đỉnh lòng), đáy dưới
    if tgt: tR_top = tR_bot = tgt                                 # (designer 27/11 "8 thường cũng bị": đỉnh / đáy = chuẩn nét mảnh cong RING_T)
    yTop = max(p[1] for p in polys([csB[0]])[0]); yBot = min(p[1] for p in polys([csB[0]])[0])
    def uniq(c):
        seen = {}; [seen.setdefault(id(p), p) for k, ps in c for p in ps]; return seen.values()
    nt = yTop - tR_top; ku = (nt - u0)/(u1 - u0)
    for p in uniq(cu): p[1] = u0 + (p[1] - u0)*ku
    base_ = {id(p): p[1] for p in uniq(cl)}
    def minbot():                                                 # bề dày đáy NHỎ NHẤT thật (dò dọc bề ngang lòng dưới)
        d_ = fmt(csB); P_ = polys([cl])[0]; xs_ = [q[0] for q in P_]; m = 1e9
        for k_ in range(1, 40):
            x_ = min(xs_) + (max(xs_) - min(xs_))*k_/40; h_ = _vhits(d_, x_)
            if len(h_) >= 4: m = min(m, h_[1] - h_[0])
        return m
    lo, hi = 0.7, 1.3
    for _ in range(30):                                           # kl: giãn lòng dưới quanh đỉnh lòng → đáy mảnh nhất = tR_bot
        kl = (lo + hi)/2
        for p in uniq(cl): p[1] = l1 - (l1 - base_[id(p)])*kl
        if minbot() > tR_bot: lo = kl
        else: hi = kl
    return fmt(csB)
# ---------- G61 £ cung trên nét mảnh (designer 27/11 "vòng bụng cong của ký tự £ nên là nét mỏng"): nút đỉnh cung trong (tiếp tuyến ngang)
# nâng lên để đỉnh cung dày = RING_T; các điểm cùng cao độ (tay nắm ngang) nâng theo.
def pound_arc(d, w):
    cs = parse(d); c = cs[0]; P = pts_of(c)
    ytop = max(p[1] for p in P)
    cand = []
    cur = c[0][1][0]
    for k, ps in c:
        if k == 'C':
            N = ps[2]
            if ytop - 200 < N[1] < ytop - 10 and abs(ps[1][1] - N[1]) < 0.01: cand.append(N[1])
        if ps: cur = ps[-1]
    if not cand: return d
    yi = max(cand); ny = ytop - RING_T.get(w, RING_T['Regular'])
    seen = set()
    for p in P:
        if id(p) not in seen and abs(p[1] - yi) < 0.01: p[1] = ny; seen.add(id(p))
    return fmt(cs)

# ---------- G62 & làm trơn (designer 27/11 "ký tự & vẫn lỗi"): mép trong tay phải (4 cung gần thẳng, độ dốc đổi chiều → gợn) và góc
# lòng dưới chỗ chân nối bụng (3 cung ngắn) → mỗi chuỗi thay bằng MỘT cung: giữ hai đầu + hướng tiếp tuyến hai đầu, độ dài tay nắm
# chọn để cung sát chuỗi cũ nhất (không điểm uốn).
def no_infl(d):
    """cung có điểm uốn (độ cong đổi dấu, |k| > 1/3000) → giữ hướng tay nắm (G1), đổi độ dài ít nhất để hết điểm uốn"""
    cs = parse(d)
    for c in cs:
        cur = c[0][1][0]
        for k, ps in c:
            if k == 'C':
                q0 = [cur] + ps; kk = [_kap(q0, t/30) for t in range(31)]
                if min(kk)*max(kk) < 0 and min(abs(min(kk)), abs(max(kk))) > 1/3000:
                    v0 = (ps[0][0] - cur[0], ps[0][1] - cur[1]); v1 = (ps[1][0] - ps[2][0], ps[1][1] - ps[2][1]); bst = None
                    for sa in [x/20 for x in range(2, 50)]:
                        for sb in [x/20 for x in range(2, 50)]:
                            q = [cur, [cur[0] + v0[0]*sa, cur[1] + v0[1]*sa], [ps[2][0] + v1[0]*sb, ps[2][1] + v1[1]*sb], ps[2]]
                            k2 = [_kap(q, t/30) for t in range(31)]
                            if min(k2)*max(k2) < 0 and min(abs(min(k2)), abs(max(k2))) > 1/3000: continue
                            sc_ = abs(sa - 1) + abs(sb - 1)
                            if bst is None or sc_ < bst[0]: bst = (sc_, q)
                    if bst: ps[0], ps[1] = bst[1][1], bst[1][2]
            if ps: cur = ps[-1]
    return fmt(cs)
def arm_inner(d):
    """G62b & mép trong tay phải: MỘT cung một chiều cong — ở chỗ nối song song mép ngoài tay (tiếp tuyến đầu cung mép ngoài), ở đầu tay
    theo hướng nhát cắt cũ; độ dài tay nắm chọn cho độ cong biến thiên đều nhất, không điểm uốn"""
    cs = parse(d); c = cs[0]
    if len(c) < 17 or c[14][0] != 'L' or c[15][0] != 'C' or c[11][0] != 'C': return d
    P0 = c[14][1][0]; P3 = c[15][1][2]; h0 = c[15][1][0]
    J = c[10][1][0]; a1 = c[11][1][0]
    u0 = unit((h0[0] - P0[0], h0[1] - P0[1])); u1 = unit((a1[0] - J[0], a1[1] - J[1]))
    if not u0 or not u1: return d
    ch = math.dist(P0, P3); best = None
    uc = unit((P0[0] - P3[0], P0[1] - P3[1]))                     # dây cung (từ chỗ nối lên đầu tay)
    for m in [x/10 for x in range(0, 31)]:                        # hướng ở chỗ nối: từ hướng mép ngoài (m 0) qua dây cung (m 1) sang phía kia — ưu tiên m nhỏ
        u1m = unit((u1[0]*(1 - m) + uc[0]*m, u1[1]*(1 - m) + uc[1]*m))
        for a in [x/40 for x in range(2, 28)]:
            for b in [x/40 for x in range(2, 28)]:
                q = [P0, [P0[0] + u0[0]*a*ch, P0[1] + u0[1]*a*ch], [P3[0] + u1m[0]*b*ch, P3[1] + u1m[1]*b*ch], P3]
                ks = [_kap(q, t/40) for t in range(41)]
                if min(ks)*max(ks) < -1e-12 or max(abs(x) for x in ks) > 1/60.0: continue   # không điểm uốn, bán kính ≥ 60
                sc = m*10 + sum((ks[i + 1] - ks[i])**2 for i in range(40))*1e4
                if best is None or sc < best[0]: best = (sc, q)
        if best is not None: break
    if best is None: return d
    q = best[1]; c[15][1] = [q[1], q[2], P3]
    return fmt(cs)
def chain_one(d, ci, i0, i1):
    """thay các đoạn C c[i0..i1] (liền nhau) của contour ci bằng một cung"""
    cs = parse(d); c = cs[ci]
    if not all(c[i][0] == 'C' for i in range(i0, i1 + 1)): return d
    P0 = c[i0 - 1][1][-1]; P3 = c[i1][1][2]
    u0 = unit((c[i0][1][0][0] - P0[0], c[i0][1][0][1] - P0[1])); u1 = unit((c[i1][1][1][0] - P3[0], c[i1][1][1][1] - P3[1]))
    if not u0 or not u1: return d
    samp = []; p0 = P0
    for i in range(i0, i1 + 1):
        q = [p0] + c[i][1]; samp += [bz(*q, t/12) for t in range(13)]; p0 = c[i][1][2]
    ch = math.dist(P0, P3); best = None
    for a in [x/40 for x in range(2, 30)]:
        for b in [x/40 for x in range(2, 30)]:
            q = [P0, [P0[0] + u0[0]*a*ch, P0[1] + u0[1]*a*ch], [P3[0] + u1[0]*b*ch, P3[1] + u1[1]*b*ch], P3]
            cp = [bz(*q, t/60) for t in range(61)]
            e = sum(min(math.dist(sp, r) for r in cp)**2 for sp in samp[::2])
            ks = [_kap(q, t/30) for t in range(31)]
            if min(ks)*max(ks) < 0: e += 1e6                          # không điểm uốn
            if best is None or e < best[0]: best = (e, q)
    q = best[1]
    c[i0:i1 + 1] = [['C', [q[1], q[2], P3]]]
    return fmt(cs)

# ---------- G63 & dựng lại theo mẫu designer (Figma "Đìzai Serif — WIP" node 2430:3773, 27/11 "vẽ lại & theo mẫu cho chuẩn hơn"):
# & = vòng trên (elip − elip lòng nghiêng) ∪ bụng (vòng elip, khoét góc trên phải, đầu phải nhát cắt ngang) ∪ nét chéo (hình bình hành
# thẳng, cắt ngang hai đầu; chân cắt tại đường chân) ∪ tay phải (mảnh loe nối đầu bụng lên nhát cắt ngang). Toạ độ khung Figma → font:
# đỉnh vòng 71 → 708, đáy bụng 353.46 → −11 (vượt), X 81.958 → 0.
AMP_FIG = [  # (path Figma cục bộ, ma trận [[a, b, tx], [c, d, ty]])
    ("M35.1718 95 C20.0497 76.2305 3.90285 28.8889 0 7.04775 L22.3457 0 C35.1718 50 73.9403 91.6483 95 95 L35.1718 95 Z", [[1, 0, 251.042724609375], [0, -1, 299]]),
    ("M101.946 0 C105.291 9.34443e-06 108.598 0.138402 111.859 0.405273 L103.042 0.405273 L103.042 18.2197 C90.495 16.4361 77.7518 18.5105 66.4863 25.0146 "
     "C36.8065 42.1505 28.6224 83.5401 48.2061 117.46 C67.7898 151.379 107.726 164.986 137.405 147.851 C152.398 139.195 161.905 124.35 165.119 107.405 "
     "L200.868 107.405 C189.814 145.006 149.718 172.865 101.946 172.865 C45.6433 172.865 0.000243198 134.168 0 86.4326 C0 38.6973 45.6432 6.86356e-05 101.946 0 Z",
     [[1, 0, 81.957763671875], [0, 1, 180.5947265625]]),
    ("M0 0 L37.9231 0 L206 177 L168.077 177 L0 0 Z", [[1, 0, 143.042724609375], [0, 1, 182]]),
    ("M74.5 0 C115.645 0 149 27.7583 149 62 C149 96.2417 115.645 124 74.5 124 C33.3548 124 0 96.2417 0 62 C0 27.7583 33.3548 0 74.5 0 Z "
     "M108.708 43.75 C95.5912 21.0311 69.6426 11.4566 50.75 22.3643 C31.8576 33.272 27.1753 60.5312 40.292 83.25 C53.4088 105.969 79.3574 115.543 98.25 104.636 "
     "C117.142 93.728 121.825 66.4688 108.708 43.75 Z", [[1, 0, 105], [0, 1, 71]]),
]
def _svg_path(dstr, m, f):
    toks = re.findall(r'[MLCZ]|-?[\d.]+(?:e-?\d+)?', dstr); p = pathops.Path(); i = 0; cmd = None
    def pt():
        nonlocal i
        x, y = float(toks[i]), float(toks[i + 1]); i += 2
        fx, fy = m[0][0]*x + m[0][1]*y + m[0][2], m[1][0]*x + m[1][1]*y + m[1][2]
        return f(fx, fy)
    while i < len(toks):
        t = toks[i]
        if t in 'MLCZ': cmd = t; i += 1
        if cmd == 'M': p.moveTo(*pt()); cmd = 'L'
        elif cmd == 'L': p.lineTo(*pt())
        elif cmd == 'C': a = pt(); b = pt(); c = pt(); p.cubicTo(*a, *b, *c)
        elif cmd == 'Z': p.close(); cmd = None
    return p
def amp_from_sample():
    s_ = (708 + 11)/(353.4599609375 - 71); x0 = 81.957763671875
    f = lambda x, y: ((x - x0)*s_, 708 - (y - 71)*s_)
    parts = [_svg_path(d_, m_, f) for d_, m_ in AMP_FIG]
    clip = pathops.Path(); clip.moveTo(-3000, 0); clip.lineTo(3000, 0); clip.lineTo(3000, 3000); clip.lineTo(-3000, 3000); clip.close()
    parts[2] = _op(parts[2], clip, pathops.PathOp.INTERSECTION)     # chân nét chéo cắt tại đường chân
    out = parts[0]
    for q in parts[1:]: out = _op(out, q, pathops.PathOp.UNION)
    out.convertConicsToQuads()
    return merge_tiny(_pd(out))

# ---------- G63b & tham số theo mẫu (designer 27/11 "đảm bảo đồng bộ nét mảnh và dày như các glyph khác"): dựng lại từ CÁC HÌNH GỐC của mẫu
# (Figma): vòng trên = elip (179.5, 133; 74.5 × 62) − lòng elip xoay 30° (39.5 × 47.5, tâm 179.5, 134.5); bụng = elip (183.9, 267.0;
# 101.95 × 86.43) − lòng elip xoay 30° (62.05 × 70.92, cùng tâm) − chữ nhật (185–312, 181–288); nét chéo = hình bình hành; tay = mảnh loe.
# Tham số theo weight: đỉnh / đáy vòng & bụng (nét mảnh) = RING_T (lòng co / giãn đứng + dời đứng để hai khe bằng nhau); thành hai bên
# (nét dày) = mẫu + AMP_SIDE·t mỗi bên (elip ngoài nới ngang); nét chéo = bề ngang chân dày A cùng weight; tay nới ngang AMP_ARM·t.
AMP_S = (708 + 11)/(353.4599609375 - 71)
AMP_SIDE, AMP_ARM = 25.0, 30.0
AMP_LC = [None]
def _ell_pts(cx, cy, rx, ry, rot=0.0, n=180, kv=1.0):
    c, s_ = math.cos(rot), math.sin(rot)
    return [(cx + rx*math.cos(2*math.pi*i/n)*c - ry*math.sin(2*math.pi*i/n)*s_, cy + kv*(rx*math.cos(2*math.pi*i/n)*s_ + ry*math.sin(2*math.pi*i/n)*c)) for i in range(n)]
def _ell_path(cx, cy, rx, ry, rot, f, kv=1.0):
    k = 0.5522847498; c, s_ = math.cos(rot), math.sin(rot)
    def P(x, y): return f(cx + x*c - y*s_, cy + kv*(x*s_ + y*c))     # (kv: co / giãn theo trục đứng màn hình — elip xoay vẫn là elip)
    p = pathops.Path(); p.moveTo(*P(rx, 0))
    for (x1, y1, x2, y2, x3, y3) in ((rx, k*ry, k*rx, ry, 0, ry), (-k*rx, ry, -rx, k*ry, -rx, 0), (-rx, -k*ry, -k*rx, -ry, 0, -ry), (k*rx, -ry, rx, -k*ry, rx, 0)):
        p.cubicTo(*P(x1, y1), *P(x2, y2), *P(x3, y3))
    p.close(); return p
def _vgaps(O, C):
    """khe đứng nhỏ nhất trên / dưới giữa elip ngoài O (cx, cy, rx, ry) và lòng C (điểm) — hệ y xuống"""
    cx, cy, rx, ry = O; top = bot = 1e9
    for x, y in C:
        u = (x - cx)/rx
        if abs(u) >= 1: continue
        h = ry*math.sqrt(1 - u*u)
        if y < cy: top = min(top, y - (cy - h))
        else: bot = min(bot, (cy + h) - y)
    return top, bot
def _fit_counter(O, cc, a, b, rot, t):
    """giãn lòng CHỈ theo trục đứng (kv) + dời đứng → khe trên = khe dưới = t (thành hai bên giữ như mẫu)"""
    for it in range(60):
        lo, hi = 0.5, 2.0
        for _ in range(40):
            kv = (lo + hi)/2
            tp, bt = _vgaps(O, _ell_pts(cc[0], cc[1], a, b, rot, kv=kv))
            if (tp + bt)/2 > t: lo = kv
            else: hi = kv
        dy = (tp - bt)/2; cc = (cc[0], cc[1] - dy)
        if abs(dy) < 0.01: break
    return cc, kv
def clean_tiny(d, lim=6.0):
    """bỏ đoạn ngắn (< lim) do boolean để lại — kể cả đoạn khép contour: điểm cuối đoạn trước dời tới điểm cuối đoạn ngắn (tay nắm theo)"""
    cs = parse(d); out = []
    for c in cs:
        segs = [[k, [list(p) for p in ps]] for k, ps in c if k in 'LC']
        start = list(c[0][1][0])
        changed = True
        while changed and len(segs) > 3:
            changed = False
            n = len(segs)
            for i in range(n):
                a = start if i == 0 else segs[i - 1][1][-1]
                e = segs[i][1][-1]
                if math.dist(a, e) < lim:
                    j = (i - 1) % n; pv = segs[j]
                    dx, dy = e[0] - a[0], e[1] - a[1]
                    if pv[0] == 'C': pv[1][1] = [pv[1][1][0] + dx, pv[1][1][1] + dy]
                    pv[1][-1] = list(e)
                    if i == 0: start = list(e)
                    if j == n - 1: start = list(e)
                    del segs[i]; changed = True; break
        out.append([['M', [start]]] + segs + [['Z', []]])
    return fmt(out)
def amp_param(t_, w):
    ring = RING_T.get(w, RING_T['Regular'] + (RING_T['Bold'] - RING_T['Regular'])*t_)
    S = AMP_S; tt = ring/S; side = AMP_SIDE*t_/S; x0 = 81.957763671875
    f = lambda x, y: ((x - x0)*S, 708 - (y - 71)*S)
    rot = -math.radians(30)                                      # ma trận Figma [[.866, .5], [−.5, .866]]
    # vòng trên
    Ol = (179.5, 133.0, 74.5 + side, 62.0)
    cl, kl = _fit_counter(Ol, (179.5, 134.5), 39.5, 47.5, rot, tt)
    lc_ = _ell_path(cl[0], cl[1], 39.5, 47.5, rot, f, kl)
    loop = _op(_ell_path(Ol[0], Ol[1], Ol[2], Ol[3], 0, f), lc_, pathops.PathOp.DIFFERENCE)
    AMP_LC[0] = lc_                                               # lòng vòng trên: trừ lại sau khi hợp (nét chéo / đỉnh bụng không lấn vào lòng)
    # bụng
    Ob = (183.9, 267.03, 101.95 + side, 86.43)
    cb, kb_ = _fit_counter(Ob, (183.9, 267.03), 62.05, 70.92, rot, tt)
    bowl = _op(_ell_path(Ob[0], Ob[1], Ob[2], Ob[3], 0, f), _ell_path(cb[0], cb[1], 62.05, 70.92, rot, f, kb_), pathops.PathOp.DIFFERENCE)
    cut = pathops.Path(); [None for _ in ()]
    cut.moveTo(*f(185, 181)); cut.lineTo(*f(312 + side, 181)); cut.lineTo(*f(312 + side, 288)); cut.lineTo(*f(185, 288)); cut.close()
    bowl = _op(bowl, cut, pathops.PathOp.DIFFERENCE)
    return loop, bowl, f, S
def amp_build(t_, w, legw):
    loop, bowl, f, S = amp_param(t_, w)
    # nét chéo: bề ngang = legw (đơn vị font), tâm theo mẫu
    hw = legw/S/2; mid0 = 143.042724609375 + 37.9231/2; mid1 = 311.12 + 37.9231/2
    leg = pathops.Path(); leg.moveTo(*f(mid0 - hw, 182)); leg.lineTo(*f(mid0 + hw, 182)); leg.lineTo(*f(mid1 + hw, 359)); leg.lineTo(*f(mid1 - hw, 359)); leg.close()
    clip = pathops.Path(); clip.moveTo(-3000, 0); clip.lineTo(3000, 0); clip.lineTo(3000, 3000); clip.lineTo(-3000, 3000); clip.close()
    leg = _op(leg, clip, pathops.PathOp.INTERSECTION)
    # tay: hai mép NỐI TIẾP hai mép đầu bụng (designer 27/11 "bold lên phần móc lên cảm giác không liền với nét bụng dưới"): chân tay = nhát
    # cắt đầu bụng (y 288 Figma), mép trái từ mép lòng bụng, mép phải từ mép ngoài bụng, cùng tiếp tuyến bụng ở đó; đầu tay = nhát cắt ngang
    # mẫu (mép trái nới da theo weight) với hướng tiếp tuyến mẫu; tay nắm chọn không điểm uốn, độ cong biến thiên đều nhất
    da = AMP_ARM*t_/S
    yc = 708 - (288 - 71)*S; bw = _pd(bowl)
    sp0 = [sp for sp in _hspans(bw, yc - 0.5) if sp[0] > 380]; sp1 = [sp for sp in _hspans(bw, yc - 8.0) if sp[0] > 370]
    if not sp0 or not sp1: return None
    (xl0, xr0), (xl1, xr1) = sp0[-1], sp1[-1]
    BL, BR = (xl0, yc), (xr0, yc)
    uL = unit((xl0 - xl1, 7.5)); uR = unit((xr0 - xr1, 7.5))           # hướng đi lên của mép lòng / mép ngoài bụng tại nhát cắt
    TL = f(286.2147 - da, 204.0); TR = f(346.042724609375, 204.0)
    uTL = unit((-15.1219, -18.7695)); uTR = (math.cos(math.radians(20)), math.sin(math.radians(20)))   # mép phải tới mũi nghiêng 20° (mẫu 9° = mũi kim, QA "gai")
    def edge(P0, u0, P3, u3):
        ch = math.dist(P0, P3); best = None
        for a in [x/20 for x in range(2, 16)]:
            for b in [x/20 for x in range(2, 16)]:
                q = [P0, [P0[0] + u0[0]*a*ch, P0[1] + u0[1]*a*ch], [P3[0] - u3[0]*b*ch, P3[1] - u3[1]*b*ch], P3]
                ks = [_kap(q, t/30) for t in range(31)]
                sc = sum((ks[i + 1] - ks[i])**2 for i in range(30))*1e6 + (1e3 if min(ks)*max(ks) < -1e-10 else 0)
                if best is None or sc < best[0]: best = (sc, q)
        return best[1]
    qL = edge(BL, uL, TL, (-uTL[0], -uTL[1]))                         # chân trái → đầu trái
    qR = edge(BR, uR, TR, uTR)                                        # chân phải → mũi
    arm = pathops.Path(); arm.moveTo(BL[0], BL[1] - 2.0); arm.lineTo(*BL)
    arm.cubicTo(*qL[1], *qL[2], *qL[3]); arm.lineTo(*TR)
    arm.cubicTo(*qR[2], *qR[1], *qR[0]); arm.lineTo(BR[0], BR[1] - 2.0); arm.close()
    if arm.area < 0: pass
    out = loop
    for q in (bowl, leg, arm): out = _op(out, q, pathops.PathOp.UNION)
    out = _op(out, AMP_LC[0], pathops.PathOp.DIFFERENCE)
    out.convertConicsToQuads()
    return clean_tiny(merge_tiny(_pd(out)), 9.0)

# ---------- G64 S hai bụng cùng độ căng (designer 27/11 "2 bụng cong trên dưới của S đang cong không đồng bộ"): góc ngoài trên-trái (bụng
# trên) và góc ngoài dưới-phải (bụng dưới) là cặp đối xứng tâm — tay nắm (theo phần chiều cao / chiều rộng góc) đặt bằng trung bình hai góc.
# Điểm neo, hướng tiếp tuyến (đứng / ngang) giữ nguyên → liền tiếp tuyến.
def s_balance(d):
    cs = parse(d); c = cs[0]
    def find(pred):
        cur = c[0][1][0]
        for i, (k, ps) in enumerate(c):
            if k == 'C' and pred(cur, ps): return i, cur
            if ps: cur = ps[-1]
        return None, None
    ys = [p[1] for _, ps in c for p in ps]; ymid = (max(ys) + min(ys))/2
    # góc trên-trái: điểm đầu tiếp tuyến đứng (x nhỏ nhất), điểm cuối là đỉnh (tiếp tuyến ngang), nằm nửa trên
    iu, su = find(lambda a, ps: abs(ps[0][0] - a[0]) < 0.5 and abs(ps[1][1] - ps[2][1]) < 0.5 and a[1] > ymid and ps[2][1] > a[1] and ps[2][0] > a[0])
    il, sl = find(lambda a, ps: abs(ps[0][0] - a[0]) < 0.5 and abs(ps[1][1] - ps[2][1]) < 0.5 and a[1] < ymid and ps[2][1] < a[1] and ps[2][0] < a[0])
    if iu is None or il is None: return d
    def frac(a, ps): return abs(ps[0][1] - a[1])/abs(ps[2][1] - a[1]), abs(ps[2][0] - ps[1][0])/abs(ps[2][0] - a[0])
    fu, fl = frac(su, c[iu][1]), frac(sl, c[il][1])
    fy, fx = (fu[0] + fl[0])/2, (fu[1] + fl[1])/2
    for a, i in ((su, iu), (sl, il)):
        ps = c[i][1]; sy = 1 if ps[2][1] > a[1] else -1; sx = 1 if ps[2][0] > a[0] else -1
        ps[0][1] = a[1] + sy*fy*abs(ps[2][1] - a[1]); ps[1][0] = ps[2][0] - sx*fx*abs(ps[2][0] - a[0])
    return fmt(cs)

# ---------- G64b S đồng bộ đường cong thị giác hai bụng (designer 27/11 "ý tôi không phải kích thước bụng mà là đường cong thị giác"): mỗi cặp
# cung đối xứng tâm (bụng trên ↔ bụng dưới: mép ngoài nét giữa→bụng, góc ngoài, đầu nét ngoài / trong, lòng bụng, mép trong nét giữa)
# — giữ điểm neo + hướng tiếp tuyến (liền G1), chọn độ dài tay nắm của CẢ HAI cung để (1) đồ thị độ cong (chuẩn hoá theo dây cung, theo
# tham số) của hai cung trùng nhau, (2) mỗi cung độ cong biến thiên đều, (3) độ cong nối tiếp ở nút (G2) với cung kề.
S_PAIRS = ((9, 2), (10, 3), (11, 4), (13, 6), (14, 7), (1, 8))
def _kprof(q, n=16):
    ch = math.dist(q[0], q[3]) or 1.0
    return [_kap(q, t/n)*ch for t in range(n + 1)]
def s_harmonize(d, it=2):
    cs = parse(d); c = cs[0]
    if len(c) != 16: return d
    def st(i): return c[i - 1][1][-1] if i > 1 else c[0][1][0]
    grid = [x/40 for x in range(6, 26)]
    for _ in range(it):
        for a, b in S_PAIRS:
            if c[a][0] != 'C' or c[b][0] != 'C': continue
            qa = [st(a)] + c[a][1]; qb = [st(b)] + c[b][1]
            def dirs(q):
                return unit((q[1][0] - q[0][0], q[1][1] - q[0][1])), unit((q[2][0] - q[3][0], q[2][1] - q[3][1])), math.dist(q[0], q[3])
            ua0, ua1, cha = dirs(qa); ub0, ub1, chb = dirs(qb)
            if not all((ua0, ua1, ub0, ub1)): continue
            def mk(q, u0, u1, ch, l1, l2): return [q[0], [q[0][0] + u0[0]*l1*ch, q[0][1] + u0[1]*l1*ch], [q[3][0] + u1[0]*l2*ch, q[3][1] + u1[1]*l2*ch], q[3]]
            # độ cong cung kề ở hai đầu (G2)
            def nb(i):
                pv = [st(i - 1)] + c[i - 1][1] if c[i - 1][0] == 'C' else None
                nx_ = [st(i + 1)] + c[i + 1][1] if i + 1 < len(c) - 1 and c[i + 1][0] == 'C' else None
                return (_kap(pv, 1.0) if pv else None), (_kap(nx_, 0.0) if nx_ else None)
            na, nb_ = nb(a), nb(b)
            PA = {(l1, l2): mk(qa, ua0, ua1, cha, l1, l2) for l1 in grid for l2 in grid}
            PB = {(l1, l2): mk(qb, ub0, ub1, chb, l1, l2) for l1 in grid for l2 in grid}
            KA = {k: _kprof(q) for k, q in PA.items()}; KB = {k: _kprof(q) for k, q in PB.items()}
            def own(K, q, n_, ch):
                sc = sum((K[i + 1] - K[i])**2 for i in range(len(K) - 1))
                if min(K)*max(K) < 0: sc += 50
                if n_[0] is not None: sc += 0.5*((_kap(q, 0.0) - n_[0])*ch)**2
                if n_[1] is not None: sc += 0.5*((_kap(q, 1.0) - n_[1])*ch)**2
                return sc
            OA = {k: own(KA[k], PA[k], na, cha) for k in PA}; OB = {k: own(KB[k], PB[k], nb_, chb) for k in PB}
            # tách: chọn cặp (ka, kb) — duyệt ka, với mỗi ka lấy kb tốt nhất (đồ thị độ cong gần nhau)
            best = None
            ka_list = sorted(OA, key=OA.get)[:60]; kb_list = sorted(OB, key=OB.get)[:60]
            for ka in ka_list:
                for kb in kb_list:
                    diff = sum((x - y)**2 for x, y in zip(KA[ka], KB[kb]))
                    sc = OA[ka] + OB[kb] + 2.0*diff
                    if best is None or sc < best[0]: best = (sc, ka, kb)
            _, ka, kb = best
            c[a][1] = PA[ka][1:]; c[b][1] = PB[kb][1:]
    return fmt(cs)

def horn_compat(a, b):
    sig = lambda d: [[k for k, _ in c] for c in parse(d)]
    return sig(a) == sig(b)
def horn_compose(src_c, src_b, new_b, hdy=0.0):
    SC, SB_ = parse(src_c), parse(src_b)
    dx, dy = horn_align(SC, SB_)
    mv = lambda d: fmt([[[k, [[x + dx, y + dy] for x, y in ps]] for k, ps in c] for c in parse(d)])
    srcC = _pp(src_c); srcB = _pp(mv(src_b)); newB = _pp(mv(new_b))
    return _horn_bool(srcC, srcB, newB, hdy)
def horn_align(SC, SB_):
    dx = dy = None                                                 # tịnh tiến thân: contour lòng khớp hình (nguồn)
    for sb in SB_:
        for sc in SC:
            P, Q = pts_of(sc), pts_of(sb)
            if [k for k, _ in sc] != [k for k, _ in sb] or len(P) != len(Q): continue
            ddx, ddy = P[0][0] - Q[0][0], P[0][1] - Q[0][1]
            if max(abs(p[0] - q[0] - ddx) + abs(p[1] - q[1] - ddy) for p, q in zip(P, Q)) < 0.5: dx, dy = ddx, ddy; break
        if dx is not None: break
    if dx is None:                                                 # dự phòng: căn trọng tâm lòng (contour ngược chiều lớn nhất)
        def cen(cs_):
            best = None
            for c in cs_:
                P = pts_of(c)
                if len(P) < 3: continue
                a = 0.5*sum(P[i-1][0]*P[i][1] - P[i][0]*P[i-1][1] for i in range(len(P)))
                if best is None or abs(a) > abs(best[0]): best = (a, c)
            outer_sign = best[0] > 0 if best else True
            hs = [c for c in cs_ if len(pts_of(c)) >= 3 and (0.5*sum(pts_of(c)[i-1][0]*pts_of(c)[i][1] - pts_of(c)[i][0]*pts_of(c)[i-1][1] for i in range(len(pts_of(c)))) > 0) != outer_sign]
            if not hs: return None
            h = max(hs, key=lambda c: (max(p[0] for p in pts_of(c)) - min(p[0] for p in pts_of(c)))*(max(p[1] for p in pts_of(c)) - min(p[1] for p in pts_of(c))))
            P = pts_of(h); return ((min(p[0] for p in P) + max(p[0] for p in P))/2, (min(p[1] for p in P) + max(p[1] for p in P))/2)
        a_, b_ = cen(SC), cen(SB_)
        if a_ is not None and b_ is not None: dx, dy = a_[0] - b_[0], a_[1] - b_[1]
        else:                                                      # không có lòng kín (U): căn mép trái + mép dưới thân (sừng ở trên-phải)
            allc = [p for c in SC for p in pts_of(c)]; allb = [p for c in SB_ for p in pts_of(c)]
            dx = min(p[0] for p in allc) - min(p[0] for p in allb); dy = min(p[1] for p in allc) - min(p[1] for p in allb)
    return dx, dy
def _horn_bool(srcC, srcB, newB, dy=0.0):
    diff = _op(srcC, srcB, pathops.PathOp.DIFFERENCE)
    band = pathops.Path(); band.addPath(srcB); band.stroke(12, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4); band.convertConicsToQuads()
    horn = pathops.Path()
    for cont in diff.contours:                                     # thành phần chạm thân = sừng (dấu là thành phần rời)
        q = pathops.Path(); q.addPath(cont)
        if list(_op(q, band, pathops.PathOp.INTERSECTION).segments): horn = _op(horn, q, pathops.PathOp.UNION)
    if not list(horn.segments): return None
    hb = pathops.Path(); hb.addPath(horn); hb.stroke(12, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4); hb.convertConicsToQuads()
    hb = _op(_op(hb, horn, pathops.PathOp.UNION), srcC, pathops.PathOp.INTERSECTION)   # sừng + dải 6 u (trong nét nguồn)
    if dy: hb = _pp(fmt([[[k, [[x, y - dy] for x, y in ps]] for k, ps in c] for c in parse(_pd(hb))]))   # G35 hạ sừng
    out = _op(newB, hb, pathops.PathOp.UNION); out.convertConicsToQuads()
    return _pd(out)

def _bz(seg, t):
    """điểm trên đoạn (p0, cmd, pts) tại t"""
    p0, k, ps = seg
    if k == 'L': return (p0[0] + (ps[0][0] - p0[0])*t, p0[1] + (ps[0][1] - p0[1])*t)
    a, b, c_, d_ = p0, ps[0], ps[1], ps[2]; u = 1 - t
    return tuple(u**3*a[i] + 3*u*u*t*b[i] + 3*u*t*t*c_[i] + t**3*d_[i] for i in (0, 1))
def _cut(seg, t0, t1):
    """phần [t0, t1] của đoạn → (cmd, pts)"""
    p0, k, ps = seg
    if k == 'L': return ('L', [list(_bz(seg, t1))])
    P = [p0, ps[0], ps[1], ps[2]]
    def sub(P, t):                                                  # de Casteljau: (trái, phải)
        a = [[P[i][j] + (P[i+1][j] - P[i][j])*t for j in (0, 1)] for i in range(3)]
        b = [[a[i][j] + (a[i+1][j] - a[i][j])*t for j in (0, 1)] for i in range(2)]
        c_ = [b[0][j] + (b[1][j] - b[0][j])*t for j in (0, 1)]
        return [P[0], a[0], b[0], c_], [c_, b[1], a[2], P[3]]
    R = sub(P, t0)[1] if t0 > 0 else P
    tt = (t1 - t0)/(1 - t0) if t0 < 1 else 1
    L = sub(R, tt)[0] if tt < 1 else R
    return ('C', [list(L[1]), list(L[2]), list(L[3])])
def _segs(c):
    out, cur = [], None
    for k, ps in c:
        if k == 'M': cur = ps[0]
        elif k in 'LC': out.append((tuple(cur), k, ps)); cur = ps[-1]
    if out and (abs(out[-1][2][-1][0] - out[0][0][0]) > 1e-6 or abs(out[-1][2][-1][1] - out[0][0][1]) > 1e-6):
        out.append((tuple(cur), 'L', [list(out[0][0])]))
    return out
def _near(segs, q):
    best = None
    for i, sg in enumerate(segs):
        for n in range(0, 201):
            t = n/200; p = _bz(sg, t); dd = (p[0] - q[0])**2 + (p[1] - q[1])**2
            if best is None or dd < best[0]: best = (dd, i, t)
    dd, i, t = best; h = 1/200                                     # tinh chỉnh quanh t
    for _ in range(40):
        for t_ in (max(0.0, t - h), min(1.0, t + h)):
            p = _bz(segs[i], t_); d2 = (p[0] - q[0])**2 + (p[1] - q[1])**2
            if d2 < dd: dd, t = d2, t_
        h *= 0.6
    return (dd, i, t)
HORN_CUT = [None]
def horn_splice(src_c, src_b, new_b, tol=2.5, hdy=0.0, snap_stem=False, extra_dx=0.0):
    """G17 (bản tương thích R / B): sừng = chuỗi đoạn của contour nguồn chữ có sừng nằm NGOÀI chữ gốc nguồn (J1 → J2);
    cắt contour chữ gốc mới tại điểm gần J1 / J2 nhất và chèn chuỗi sừng vào (nối bằng đoạn thẳng ngắn). Không dùng boolean →
    cấu trúc điểm của Regular / Bold giống nhau (nội suy / variable đúng)."""
    SC, SB_ = parse(src_c), parse(src_b)
    dx, dy = horn_align(SC, SB_)
    NB = [[[k, [[x + dx, y + dy] for x, y in ps]] for k, ps in c] for c in parse(new_b)]
    SBm = [[[k, [[x + dx, y + dy] for x, y in ps]] for k, ps in c] for c in SB_]
    sb_segs = [_segs(c) for c in SBm]
    def on_b(q):
        return min(_near(ss, q)[0] for ss in sb_segs if ss) <= tol*tol
    run = None
    for c in SC:
        sg = _segs(c); n = len(sg)
        off = [not on_b(sg[i][2][-1]) for i in range(n)]            # điểm cuối đoạn i nằm ngoài chữ gốc
        if not any(off) or all(off): continue
        i0 = next(i for i in range(n) if off[i] and not off[i - 1])   # đoạn đầu tiên đi ra khỏi chữ gốc
        j = i0
        while off[j % n]: j += 1
        if sum(1 for i in range(n) if off[i] and not off[i - 1]) != 1: return None   # một sừng / contour
        run = [sg[k % n] for k in range(i0, j + 1)]; src_cont = c; break
    if run and hdy: run = [((p0[0], p0[1] - hdy), k, [[x, y - hdy] for x, y in ps]) for p0, k, ps in run]   # G35 hạ sừng (mép chôn tự cắt lại theo thân mới)
    if run and snap_stem:                                           # G37 sừng ư = sừng ơ dời ngang: chân mép ngoài sừng đặt lên mép phải thân
        L0 = min((run[0][0], run[-1][2][-1]), key=lambda q: q[1])
        xs = []
        for P_ in polys(NB):
            for i_ in range(len(P_)):
                (x1, y1), (x2, y2) = P_[i_ - 1], P_[i_]
                if (y1 > L0[1]) != (y2 > L0[1]): xs.append(x1 + (L0[1] - y1)*(x2 - x1)/(y2 - y1))
        if xs:
            sx = max(xs) - L0[0] - HORN_EMBED + extra_dx
            run = [((p0[0] + sx, p0[1]), k, [[x + sx, y] for x, y in ps]) for p0, k, ps in run]
    if not run: return None
    PL = polys(NB)                                                  # cắt chuỗi sừng tại chỗ ra / vào thân MỚI (thân Golden cao hơn nguồn)
    def inside(q):
        k = 0
        for P in PL:
            for i in range(len(P)):
                (x1, y1), (x2, y2) = P[i - 1], P[i]
                if (y1 > q[1]) != (y2 > q[1]) and q[0] < x1 + (q[1] - y1)*(x2 - x1)/(y2 - y1): k += 1
        return k % 2 == 1
    def bis(sg, a, b):                                              # inside(a) != inside(b) → t biên
        ia = inside(_bz(sg, a))
        for _ in range(30):
            m = (a + b)/2
            if inside(_bz(sg, m)) == ia: a = m
            else: b = m
        return (a + b)/2
    samp = [(i, n/40) for i in range(len(run)) for n in range(0, 41)]
    ins = [inside(_bz(run[i], t)) for i, t in samp]
    if all(ins): return None
    if not any(ins): ins = [True] + [False]*(len(samp) - 2) + [True]   # hai đầu nằm đúng trên biên thân mới
    e = next(k for k in range(1, len(samp)) if ins[k - 1] and not ins[k]) if ins[0] else 0
    f = next(k for k in range(len(samp) - 1, 0, -1) if ins[k] and not ins[k - 1]) if ins[-1] else len(samp) - 1
    (ia, ta), (ib, tb) = samp[e], samp[f]
    if e == 1 and not inside(_bz(run[0], 0.0)): ta = 0.0
    elif ins[0]: ta = bis(run[ia], samp[e - 1][1] if samp[e - 1][0] == ia else 0.0, ta)
    if f == len(samp) - 1 and not inside(_bz(run[-1], 1.0)): tb = 1.0
    elif ins[-1]: tb = bis(run[ib], samp[f - 1][1] if samp[f - 1][0] == ib else 0.0, tb)
    new_run = []
    for i in range(ia, ib + 1):
        t0 = ta if i == ia else 0.0; t1 = tb if i == ib else 1.0
        if t1 - t0 < 1e-4: continue
        st = _bz(run[i], t0); k_, ps_ = _cut(run[i], t0, t1); new_run.append((st, k_, ps_))
    if not new_run: return None
    run = new_run
    J1, J2 = run[0][0], run[-1][2][-1]
    area = lambda sg: sum(a_[0]*b_[1] - b_[0]*a_[1] for a_, b_ in zip([x[0] for x in sg], [x[0] for x in sg[1:] + sg[:1]]))
    s_src = area(_segs(src_cont))
    for ci, c in enumerate(NB):
        sg = _segs(c)
        if not sg: continue
        if (area(sg) > 0) != (s_src > 0):                               # thân mới ngược chiều contour nguồn → đảo
            sg = [(tuple(ps[-1]), k, ([[p0[0], p0[1]]] if k == 'L' else [ps[1], ps[0], [p0[0], p0[1]]])) for p0, k, ps in reversed(sg)]
        a, b = _near(sg, J1), _near(sg, J2)
        if a[0] > 40**2 or b[0] > 40**2: continue
        (_, i1, t1), (_, i2, t2) = a, b
        snap = lambda i, t: (i, 0.0) if t < 0.03 else (((i + 1) % len(sg), 0.0) if t > 0.97 else (i, t))   # bám điểm neo: R / B cắt cùng đoạn
        (i1, t1), (i2, t2) = snap(i1, t1), snap(i2, t2)
        HORN_CUT[0] = (ci, i1, i2)
        if (i1, t1) == (i2, t2): return None
        n = len(sg); out = []
        p1 = _bz(sg[i1], t1); p2 = _bz(sg[i2], t2)
        # J2' → … → J1' (phần thân giữ lại), rồi J1' → J1 → sừng → J2 → J2'
        segs_keep = []
        if i2 == i1 and t2 < t1: return None
        k = i2; tstart = t2
        while True:
            if k % n == i1 and (k != i2 or t1 > tstart):
                if t1 > tstart: segs_keep.append(_cut(sg[i1], tstart, t1))
                break
            if tstart < 1: segs_keep.append(_cut(sg[k % n], tstart, 1.0))
            k += 1; tstart = 0.0
            if k - i2 > n + 1: return None
        cont = [['M', [list(p2)]]] + [[kk, ps] for kk, ps in segs_keep]
        hr = [[kk, [list(p) for p in ps]] for _, kk, ps in run]
        d1 = (p1[0] - J1[0])**2 + (p1[1] - J1[1])**2; d2 = (p2[0] - J2[0])**2 + (p2[1] - J2[1])**2
        if d1 > 15**2 or d2 > 15**2: return None
        if d1 > 1.0: hr = [['L', [list(J1)]]] + hr                       # đầu sừng nguồn nằm ngoài thân mới (thân Golden hẹp hơn): nối thẳng vào thân
        if d2 > 1.0: hr = hr + [['L', [list(p2)]]]
        else: hr[-1][1][-1] = list(p2)                                 # J ≈ p: trùng điểm, không đoạn suy biến
        cont += hr + [['Z', []]]
        def _sa(cc):
            P_ = polys([cc])[0]; return sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(P_, P_[1:] + P_[:1]))
        if (_sa(cont) > 0) != (_sa(c) > 0):                         # giữ chiều contour gốc (lòng ngược chiều) — không thì tô kín lòng (SVG nonzero)
            sg2 = _segs(cont)
            rv = [(tuple(ps[-1]), k, ([[p0[0], p0[1]]] if k == 'L' else [ps[1], ps[0], [p0[0], p0[1]]])) for p0, k, ps in reversed(sg2)]
            cont = [['M', [list(rv[0][0])]]] + [[k, [list(q) for q in ps]] for _, k, ps in rv] + [['Z', []]]
            if cont[-2][0] == 'L' and abs(cont[-2][1][0][0] - cont[0][1][0][0]) < 0.01 and abs(cont[-2][1][0][1] - cont[0][1][0][1]) < 0.01: cont.pop(-2)
        NB[ci] = cont
        return fmt(NB)
    return None

# ---------- G18 eo B = chuẩn nét mảnh (designer 23/11 "sửa luôn Ơ Ư, D, B các cho đều nét mảnh"): eo giữa hai bụng là hai CUNG
# (đáy lòng trên, đỉnh lòng dưới) → G8 (đoạn thẳng) bỏ sót: Serif Bold 44 / 56.5, Golden Regular 27 / 30. Đo khe hẹp nhất giữa hai lòng
# (dọc), dời đáy lòng trên lên và đỉnh lòng dưới xuống mỗi bên ½ phần thiếu / thừa (điểm cực + tay nắm kề).
def _holes(cs):
    out = []
    for c in cs:
        P = pts_of(c)
        if len(P) < 3: continue
        a = 0.5*sum(P[i-1][0]*P[i][1] - P[i][0]*P[i-1][1] for i in range(len(P)))
        out.append((a, c))
    big = max(out, key=lambda t: abs(t[0]))[0]
    return [c for a, c in out if (a > 0) != (big > 0)]
def b_waist(d, tgt):
    cs = parse(d); H = _holes(cs)
    if len(H) != 2: return d
    sm = lambda c, k: sum(p[1] for p in pts_of(c))/len(pts_of(c))
    up, lo = sorted(H, key=lambda c: -sm(c, 0))
    def sample(c, n=60):
        out = []
        for cmd, pts in c:
            pass
        P = polys([c])[0]; return P
    PU, PL = polys([up])[0], polys([lo])[0]
    allx = [p[0] for c in cs for p in pts_of(c)]; gx0, gx1 = min(allx), max(allx)
    xs0 = max(min(p[0] for p in PU), min(p[0] for p in PL), gx0 + 0.35*(gx1 - gx0))      # đo ở 35–80 % bề ngang (giữa eo, xa thân)
    xs1 = min(max(p[0] for p in PU), max(p[0] for p in PL), gx0 + 0.80*(gx1 - gx0))
    if xs1 - xs0 < 20: return d
    def yat(P, x, low):
        ys = []
        for i in range(len(P)):
            (x1, y1), (x2, y2) = P[i - 1], P[i]
            if (x1 - x) * (x2 - x) <= 0 and x1 != x2: ys.append(y1 + (y2 - y1)*(x - x1)/(x2 - x1))
        return (min(ys) if low else max(ys)) if ys else None
    gaps = []
    for k in range(0, 41):
        x = xs0 + (xs1 - xs0)*k/40; a = yat(PU, x, True); b = yat(PL, x, False)
        if a is not None and b is not None: gaps.append(a - b)
    if not gaps: return d
    g = min(gaps); dl = (tgt - g)/2
    if abs(dl) < 0.3: return d
    ymin_u = min(p[1] for p in pts_of(up)); ymax_l = max(p[1] for p in pts_of(lo))
    def shift(c, yref, dy):
        for cmd, pts in c:
            for q in pts:
                if abs(q[1] - yref) < 1.5: q[1] += dy
    shift(up, ymin_u, dl); shift(lo, ymax_l, -dl)
    return fmt(cs)

if __name__ == '__main__':
    main()

# ---------- G21 dấu sắc / huyền cắt ngang (designer 23/11 "dấu sắc và huyền nên cắt như này", "nâng chiều dài lên sau khi cắt để dễ đọc") ----------
# Dấu sắc / huyền là một nét xiên: hai cạnh dài (cung) + hai nhát cắt (đoạn thẳng xiên). Luật: nhát cắt nằm NGANG như chân dấu mũ;
# đầu dưới cắt ngang ở điểm thấp nhất cũ (khoảng cách tới chữ không đổi; cạnh còn lại kéo dài thẳng theo tiếp tuyến), đầu trên cắt ngang ở
# đáy + MARK_H × chiều cao cũ (bỏ mũi nhọn; mẫu designer).
MARK_EXT = 0.18
MARK_H = 0.91                  # chiều cao dấu sau cắt / chiều cao dấu cũ (đo mẫu "Chiếu" designer: 43 / 47 px, cắt bỏ mũi nhọn)
ACUTE_GRAVE = {'̀', '́'}
def _ag_contour(c):
    ks = [k for k, _ in c if k in 'LC']
    if len(ks) != 4 or ks.count('L') != 2 or ks.count('C') != 2: return False
    return ks in (['C', 'L', 'C', 'L'], ['L', 'C', 'L', 'C'])
def _ycut_curve(p0, c1, c2, p3, y, from_end):
    """cắt cung (p0..p3) tại mép ngang y: trả về (cmd, pts) phần giữ lại (from_end: giữ phần cuối) + điểm cắt"""
    f = lambda t: (1-t)**3*p0[1] + 3*(1-t)**2*t*c1[1] + 3*(1-t)*t*t*c2[1] + t**3*p3[1]
    lo, hi = 0.0, 1.0; up = f(1.0) > f(0.0)
    for _ in range(50):
        m = (lo + hi)/2
        if (f(m) < y) == up: lo = m
        else: hi = m
    t = (lo + hi)/2
    P = [p0, c1, c2, p3]
    a = [[P[i][j] + (P[i+1][j] - P[i][j])*t for j in (0, 1)] for i in range(3)]
    b = [[a[i][j] + (a[i+1][j] - a[i][j])*t for j in (0, 1)] for i in range(2)]
    m_ = [b[0][j] + (b[1][j] - b[0][j])*t for j in (0, 1)]
    return ([list(P[0]), a[0], b[0], m_], [m_, b[1], a[2], list(P[3])])
def mark_cut(c, ext=MARK_EXT):
    """contour dấu sắc / huyền (C L C L) → hai nhát cắt ngang; LUÔN ra đúng cấu trúc C L C L (cắt cung: tách de Casteljau; kéo dài:
    dời điểm cuối + tay nắm kề theo tiếp tuyến) → mọi weight cùng cấu trúc, nội suy đúng."""
    sg = []; cur = None
    for k, ps in c:
        if k == 'M': cur = ps[0]
        elif k in 'LC': sg.append([k, list(cur)] + [list(p) for p in ps]); cur = ps[-1]
    while sg[0][0] != 'C': sg = sg[1:] + sg[:1]                    # C L C L
    e1, cut1, e2, cut2 = [list(map(lambda v: list(v) if isinstance(v, list) else v, s_)) for s_ in sg]
    ys = [p[1] for s_ in sg for p in s_[1:]]; H = max(ys) - min(ys)
    top_is_1 = (cut1[1][1] + cut1[2][1]) > (cut2[1][1] + cut2[2][1])
    lo_cut = cut2 if top_is_1 else cut1
    y_bot = min(lo_cut[1][1], lo_cut[2][1]); y_top = y_bot + MARK_H*H
    y1, y2 = (y_top, y_bot) if top_is_1 else (y_bot, y_top)
    def adj_end(e, y):
        p0, c1, c2, p3 = e[1], e[2], e[3], e[4]
        if (p3[1] - y)*(p3[1] - p0[1]) > 0:                        # cung vượt mép → cắt, giữ phần đầu
            L, R = _ycut_curve(p0, c1, c2, p3, y, False); e[1:] = [list(L[0]), list(L[1]), list(L[2]), list(L[3])]
        else:                                                       # thiếu → kéo dài theo tiếp tuyến cuối
            dx, dy = p3[0] - c2[0], p3[1] - c2[1]
            if abs(dy) > 1e-6:
                s_ = (y - p3[1])/dy; v = (dx*s_, dy*s_)
                e[4] = [p3[0] + v[0], y]; e[3] = [c2[0] + v[0], c2[1] + v[1]]
    def adj_start(e, y):
        p0, c1, c2, p3 = e[1], e[2], e[3], e[4]
        if (p0[1] - y)*(p0[1] - p3[1]) > 0:
            L, R = _ycut_curve(p0, c1, c2, p3, y, True); e[1:] = [list(R[0]), list(R[1]), list(R[2]), list(R[3])]
        else:
            dx, dy = p0[0] - c1[0], p0[1] - c1[1]
            if abs(dy) > 1e-6:
                s_ = (y - p0[1])/dy; v = (dx*s_, dy*s_)
                e[1] = [p0[0] + v[0], y]; e[2] = [c1[0] + v[0], c1[1] + v[1]]
    adj_end(e1, y1); adj_start(e2, y1); adj_end(e2, y2); adj_start(e1, y2)
    e1[4][1] = e2[1][1] = y1; e2[4][1] = e1[1][1] = y2               # mép cắt ngang tuyệt đối
    return [['M', [e1[1]]], ['C', [e1[2], e1[3], e1[4]]], ['L', [e2[1]]], ['C', [e2[2], e2[3], e2[4]]], ['L', [list(e1[1])]], ['Z', []]]   # bản sao: dời ngang không cộng hai lần
def mark_fix(d, ch):
    import unicodedata as _u
    if not (set(_u.normalize('NFD', ch)) & ACUTE_GRAVE) and ch not in '´`ˊˋ̀́`´': return d
    cs = parse(d); out = []
    def gap(a, others):                                           # khe nhỏ nhất (lấy mẫu 2 u) giữa contour a và các contour khác
        A = polys([a])[0]; best = 1e9
        def dens(pl):
            r = []
            for i in range(len(pl)):
                (x1, y1), (x2, y2) = pl[i - 1], pl[i]; n = max(1, int(math.hypot(x2 - x1, y2 - y1)/2))
                r += [(x1 + (x2 - x1)*k/n, y1 + (y2 - y1)*k/n) for k in range(n)]
            return r
        Ad = dens(A)
        for o in others:
            for q in dens(polys([o])[0]):
                for p in Ad:
                    dd = (p[0] - q[0])**2 + (p[1] - q[1])**2
                    if dd < best: best = dd
        return math.sqrt(best)
    for i, c in enumerate(cs):
        if not _ag_contour(c): out.append(c); continue
        ymin_c = min(p[1] for p in polys([c])[0])
        others = [o for j, o in enumerate(cs) if j != i and min(p[1] for p in polys([o])[0]) > 400]   # chỉ các dấu khác (mũ / trăng), không phải thân chữ
        g0 = gap(c, others) if others else 1e9
        nc = mark_cut(c)
        if others and gap(nc, others) < min(g0, 60) - 1:          # dấu mới lấn dấu mũ / chữ: dời ngang ra xa tới khi khe = khe cũ
            cx = sum(p[0] for p in polys([nc])[0])/len(polys([nc])[0])
            ox = sum(p[0] for o in others for p in polys([o])[0])/sum(len(polys([o])[0]) for o in others)
            oy = max(p[1] for o in others for p in polys([o])[0])
            below = oy < ymin_c + 25                                # dấu kia nằm dưới (trăng ắ): dời LÊN; bên cạnh (mũ ế): dời NGANG
            sx = 1 if cx >= ox else -1
            for _ in range(40):
                for k_, ps_ in nc:
                    for p in ps_:
                        if below: p[1] += 2
                        else: p[0] += 2*sx
                if gap(nc, others) >= min(g0, 60) - 1: break
        out.append(nc)
    return fmt(out)
