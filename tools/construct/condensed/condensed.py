"""AnNam Condensed (chữ hoa) — dựng từ AnNam Golden đã build (out/golden). Rule book: docs/18-annam-condensed.md
C1 co ngang 0.70 · C2 giữ độ dày vuông góc từng nét · C3 chân loe giữ cỡ Golden · C4 làm đều độ cong bụng
C5 K tay trên dày bằng chân · C6 dấu co theo chữ, giữ độ dày · C7 chữ thường = chữ hoa (ß → SS)
    DIZAI_OUT=out/condensed python3 tools/construct/condensed/condensed.py
"""
import os, sys, json, time, unicodedata
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..'), os.path.join(H, '..', 'golden')]
import golden as GD, cond, fair, refit
ROOT = os.path.join(H, '..', '..', '..')
SRC = os.path.join(ROOT, 'out', 'golden'); OUT = os.environ.get('DIZAI_OUT') or os.path.join(ROOT, 'out', 'condensed')
K = 0.70
KEEP = set(".,:;!¡'\"‘’‚“”„·•…|¦′″()[]{}/\\-­–—_  ")     # dấu câu / ngoặc: giữ nguyên Golden (đã hẹp; chấm phải tròn)
DROP = {'ﬀ', '', '', ''}                           # chữ ghép f/t — không cần ở họ chữ hoa
SS_GAP = 30.0

def uc(c):
    if c == 'ı': return 'I'
    if c == 'ȷ': return 'J'
    u = c.upper()
    return u if len(u) == 1 and u != c else None


BASE_OF = {'Đ': 'D', 'Ð': 'D'}                                   # C10 chữ = chữ gốc + thanh: bụng / thân lấy đúng chữ gốc Condensed
def base_keep(ga, gb, na, nb):
    """ga/gb: Golden chữ ghép / chữ gốc; na/nb: Condensed. Kết quả = contour chữ gốc Condensed (đúng chiều chữ gốc) + các nút thanh
    chèn vào cạnh thân thẳng đứng chứa chúng: nút trên cạnh thân bám cạnh thân Condensed, đầu thanh giữ độ vươn của bản co."""
    GA, GB, NA, NB = (GD.parse(x) for x in (ga, gb, na, nb))
    if not (len(GA) == len(GB) == len(NA) == len(NB)): return na
    if any([k for k, _ in a] != [k for k, _ in b] for a, b in zip(GA, NA)) or any([k for k, _ in a] != [k for k, _ in b] for a, b in zip(GB, NB)): return na
    from collections import Counter
    E = lambda C: [ps[-1] if ps else None for k, ps in C]
    cnt = Counter(round(a[0] - b[0], 1) for ca, cb in zip(GA, GB) for a in E(ca) if a for b in E(cb) if b and abs(a[1] - b[1]) < 0.3)
    dxg = cnt.most_common(1)[0][0]
    def find(p, cb):
        return next((j for j, q in enumerate(E(cb)) if q and abs(p[0] - q[0] - dxg) < 0.5 and abs(p[1] - q[1]) < 0.5), None)
    # tịnh tiến Condensed: nút trùng có x Golden nhỏ nhất (mép trái thân)
    cand = [(e[0], ci, i, find(e, GB[ci])) for ci, ca in enumerate(GA) for i, e in enumerate(E(ca)) if e and find(e, GB[ci]) is not None]
    _, ci0, i0, j0 = min(cand); dxn = NA[ci0][i0][1][-1][0] - NB[ci0][j0][1][-1][0]
    out = []
    for ci, (ca, cb, na_, nb_) in enumerate(zip(GA, GB, NA, NB)):
        eg = E(ca); n = len(ca) - 1                                # bỏ Z
        free = [i for i in range(1, n) if eg[i] and find(eg[i], cb) is None]
        if any(ca[i][0] != 'L' for i in free): return na
        runs = []
        for i in free:
            if runs and i == runs[-1][-1] + 1: runs[-1].append(i)
            else: runs.append([i])
        oc = [[k, [[x + dxn, y] for x, y in ps]] for k, ps in nb_]
        ins = {}
        for r in runs:
            ys = (eg[r[0]][1], eg[r[-1]][1]); xs = eg[r[0]][0] - dxg
            seg = next((jj for jj in range(1, len(cb)) if cb[jj][0] == 'L' and cb[jj][1] and abs(cb[jj - 1][1][-1][0] - xs) < 0.5
                        and abs(cb[jj][1][-1][0] - xs) < 0.5 and min(cb[jj - 1][1][-1][1], cb[jj][1][-1][1]) <= min(ys)
                        and max(ys) <= max(cb[jj - 1][1][-1][1], cb[jj][1][-1][1])), None)
            if seg is None: return na
            up = cb[seg][1][-1][1] > cb[seg - 1][1][-1][1]
            rr = r if (ys[1] > ys[0]) == up else r[::-1]
            b0, b1 = nb_[seg - 1][1][-1], nb_[seg][1][-1]
            pts = []; delta = 0.0
            for i in rr:
                g = eg[i]; q = na_[i][1][-1]
                if abs(g[0] - dxg - xs) < 0.5:
                    t = (g[1] - b0[1])/(b1[1] - b0[1]) if b1[1] != b0[1] else 0.0
                    x = b0[0] + t*(b1[0] - b0[0]) + dxn; delta = x - q[0]; pts.append([x, q[1]])
                else: pts.append([q[0] + delta, q[1]])
            ins.setdefault(seg, []).extend(pts)
        res = []
        for jj, s_ in enumerate(oc):
            if jj in ins: res += [['L', [p]] for p in ins[jj]]
            res.append(s_)
        out.append(res)
    return GD.fmt(out)

def horn_keep(ga, na):
    """C11 sừng Ư (một tấm chung với Ơ, giữ cỡ Golden): các đoạn sừng = đoạn Golden tịnh tiến theo mép phải thân Condensed
    (khe sừng – chân loe đỉnh thân giữ như Golden, không dính)"""
    GA, NA = GD.parse(ga), GD.parse(na)
    if len(GA) != len(NA): return na
    out = []
    for ca, cn in zip(GA, NA):
        if [k for k, _ in ca] != [k for k, _ in cn]: return na
        e = [ps[-1] if ps else None for k, ps in ca]
        i0 = next((i for i in range(1, len(ca) - 1) if ca[i][0] == 'L' and e[i] and e[i - 1] and abs(e[i][0] - e[i - 1][0]) < 0.5
                   and 500 < e[i][1] < 600 and e[i + 1] and e[i + 1][0] > e[i][0] + 5), None)
        if i0 is None: out.append(cn); continue
        xs = e[i0][0]; j = next((j for j in range(i0 + 2, len(ca)) if e[j] and abs(e[j][0] - xs) < 0.5), None)
        if j is None or j - i0 > 10: out.append(cn); continue
        while j + 1 < len(ca) and e[j + 1] and e[j][1] < 695 and j - i0 < 12: j += 1     # + cạnh thân & chân loe đỉnh thân tới đỉnh (y 700)
        dx = cn[i0][1][-1][0] - xs; oc = [list(s) for s in cn]
        for i in range(i0 + 1, j + 1): oc[i] = [ca[i][0], [[x + dx, y] for x, y in ca[i][1]]]
        out.append(oc)
    return GD.fmt(out)

BAR_OF = {'$': 'S', '¢': 'c'}                                    # C14 chữ gốc + thanh dọc (Golden: $ = S ∪ thanh, ¢ = c ∪ thanh)
def _cub(P, t):
    import numpy as np
    P = np.array(P, float); return (1-t)**3*P[0] + 3*(1-t)**2*t*P[1] + 3*(1-t)*t*t*P[2] + t**3*P[3]
def _split(P, t0, t1):
    """đoạn con [t0, t1] của Bézier bậc ba P (4 điểm)"""
    import numpy as np
    P = np.array(P, float)
    def dc(Q, t):
        a = Q[:3] + t*(Q[1:] - Q[:3]); b = a[:2] + t*(a[1:] - a[:2]); c = b[0] + t*(b[1] - b[0])
        return np.array([Q[0], a[0], b[0], c]), np.array([c, b[1], a[2], Q[3]])
    _, R = dc(P, t0)
    if t1 >= 1 - 1e-9: return R
    L, _ = dc(R, (t1 - t0)/(1 - t0) if t0 < 1 - 1e-9 else 0.0)
    return L
def _segs(cs):
    out = []
    for ci, c in enumerate(cs):
        st = None
        for i, (k, ps) in enumerate(c):
            if k == 'M': st = ps[0]; continue
            if not ps: continue
            P = [st] + ps if k == 'C' else [st, st, ps[0], ps[0]]
            out.append((ci, i, k, P)); st = ps[-1]
    return out
def bar_union(ga, gb, nb, _sh=None):
    """C14: chữ ghép = chữ gốc ∪ thanh dọc. Đoạn của chữ ghép Golden là đoạn con của chữ gốc (cắt bởi mép thanh) hoặc mép thanh:
    dựng lại trên chữ gốc Condensed, mép thanh = mép Golden dời theo tâm chữ gốc (bề dày thanh = Golden). Giữ cấu trúc nút Golden."""
    import numpy as np
    GA, GB, NB = GD.parse(ga), GD.parse(gb), GD.parse(nb)
    if len(GB) != len(NB) or any([k for k, _ in a] != [k for k, _ in b] for a, b in zip(GB, NB)): return None
    SB, SN = _segs(GB), _segs(NB)
    allx = lambda cs: [p[0] for c in cs for k, ps in c for p in ps]
    gbx = (min(allx(GB)) + max(allx(GB)))/2; nbx = (min(allx(NB)) + max(allx(NB)))/2
    def onbase(p):
        best = None
        for si, (_, _, k, P) in enumerate(SB):
            ts = np.linspace(0, 1, 401); Q = np.array([_cub(P, t) for t in ts]); d = np.hypot(Q[:, 0] - p[0], Q[:, 1] - p[1])
            j = int(d.argmin())
            if d[j] < 8.0 and (best is None or d[j] < best[2]): best = (si, ts[j], d[j])
        return best
    # mép thanh Golden: x của các đoạn L đứng không nằm trên chữ gốc
    ex = set()
    for c in GA:
        st = None
        for k, ps in c:
            if k == 'M': st = ps[0]; continue
            if k == 'L' and abs(ps[0][0] - st[0]) < 0.3 and abs(ps[0][1] - st[1]) > 1 and onbase([(st[0] + ps[0][0])/2, (st[1] + ps[0][1])/2]) is None:
                ex.add(round(st[0], 1))
            if ps: st = ps[-1]
    if len(ex) != 2: return None
    def edge(p):
        for e in ex:
            if abs(p[0] - e) < 0.5: return e
        return None
    # dời thanh: mặc định theo tâm chữ gốc; kẹp để mỗi mép cắt đúng các đoạn chữ gốc như Golden (giữ cấu trúc nút)
    lo, hi = -1e9, 1e9
    for c in GA:
        st = None
        for k, ps in c:
            if k == 'M': st = ps[0]; continue
            if not ps: continue
            p_ = ps[-1]; mid = _cub([st] + ps, 0.5) if k == 'C' else [(st[0] + p_[0])/2, (st[1] + p_[1])/2]
            ob = onbase(mid)
            if ob is not None:
                QN = np.array([_cub(SN[ob[0]][3], u) for u in np.linspace(0, 1, 201)])
                for q in (st, p_):
                    e = edge(q)
                    if e is not None:
                        lo = max(lo, QN[:, 0].min() - e + 1.0); hi = min(hi, QN[:, 0].max() - e - 1.0)
            st = p_
    s0 = nbx - gbx
    if lo > hi:
        if os.environ.get('BAR_DBG'): print('bar_union lo>hi', lo, hi, s0)
        return None
    if _sh is None:                                                   # khe hai bên thanh cân nhau (tỉ lệ so với Golden), trong khoảng cho phép
        def holes(d):
            P_ = GD.polys(GD.parse(d)); return [max(q[0] for q in p) - min(q[0] for q in p) for p in P_[1:]]
        hg = holes(ga); best = None
        for t in np.arange(max(lo, s0 - 30), min(hi, s0 + 30) + 0.01, 1.0):
            d = bar_union(ga, gb, nb, float(t))
            if d is None: continue
            hn = holes(d)
            if len(hn) != len(hg): continue
            sc = min(a/b for a, b in zip(hn, hg)) if hg else 0.0
            sc -= 0.002*abs(t - s0)
            if best is None or sc > best[0]: best = (sc, d)
        return best[1] if best else bar_union(ga, gb, nb, float(min(max(s0, lo), hi)))
    sh = _sh
    newx = {e: e + sh for e in ex}
    out = []
    for c in GA:
        segs_ = [(k, ps) for k, ps in c]
        # vị trí mới từng nút
        st = None; nodes = []
        for k, ps in segs_:
            if k == 'M': st = ps[0]; nodes.append(None); continue
            if not ps: nodes.append(None); continue
            nodes.append(ps[-1]); st = ps[-1]
        res = []; st = None; stn = None
        for k, ps in segs_:
            if k == 'M': st = ps[0]; continue
            if not ps: res.append(['Z', []]); continue
            p = ps[-1]; mid = _cub([st] + ps, 0.5) if k == 'C' else [(st[0] + p[0])/2, (st[1] + p[1])/2]
            ob = onbase(mid)
            if ob is None:                                            # mép thanh (L đứng) hoặc mẩu thanh thò ra
                e = edge(st); e2 = edge(p)
                if k != 'L' or e is None or e2 is None: return None
                res.append(['L', None, ('bar', newx[e2], p[1], newx[e], st[1])]); st = p; continue
            si, tm, _ = ob; P = SB[si][3]; PN = np.array(SN[si][3], float)
            ts = np.linspace(0, 1, 2001); Q = np.array([_cub(P, t) for t in ts])
            t0 = float(ts[np.hypot(Q[:, 0] - st[0], Q[:, 1] - st[1]).argmin()]); t1 = float(ts[np.hypot(Q[:, 0] - p[0], Q[:, 1] - p[1]).argmin()])
            def tnew(t, q):
                e = edge(q)
                if e is None or min(abs(t), abs(1 - t)) < 1e-6: return t
                X = newx[e]; QN = np.array([_cub(PN, u) for u in ts]); cand = np.where(np.diff(np.sign(QN[:, 0] - X)))[0]
                if not len(cand): return None
                j = min(cand, key=lambda j: abs(ts[j] - t)); a, b = ts[j], ts[j + 1]
                for _ in range(40):
                    m = (a + b)/2
                    if (_cub(PN, a)[0] - X)*(_cub(PN, m)[0] - X) <= 0: b = m
                    else: a = m
                return (a + b)/2
            n0, n1 = tnew(t0, st), tnew(t1, p)
            if n0 is None or n1 is None: return None
            if n0 <= n1: S_ = _split(PN, n0, n1)
            else: S_ = _split(PN, n1, n0)[::-1]
            res.append([k, [list(x) for x in (S_[1:] if k == 'C' else S_[3:])], list(S_[0])]); st = p
        segs2 = [r for r in res if r[0] != 'Z']; n = len(segs2)
        for i, r in enumerate(segs2):                                 # mép thanh: điểm cuối = điểm đầu đoạn con kế (giao điểm mới)
            if r[1] is None:
                _, x2, y2, x1, y1 = r[2]; nx = segs2[(i + 1) % n]
                r[1] = [list(nx[2])] if nx[1] is not None and len(nx) > 2 and isinstance(nx[2], list) else [[x2, y2]]
        m0 = c[0][1][0]; em = edge(m0)                               # điểm M là góc thanh (contour khép ngầm) → giữ góc đó
        mp = [newx[em], m0[1]] if em is not None and onbase(m0) is None else list(segs2[-1][1][-1])
        cs_out = [['M', [mp]]] + [[r[0], r[1]] for r in segs2] + [['Z', []]]
        out.append(cs_out)
    return GD.fmt(out)

FOUR_K = K                                                         # C8 khe nhát cắt thân 4 – râu ≥ K × khe Golden
def _bz(P, t):
    import numpy as np
    P = np.array(P, float); return (1-t)**3*P[0] + 3*(1-t)**2*t*P[1] + 3*(1-t)*t*t*P[2] + t**3*P[3]
def _four_parts(d):
    import numpy as np
    from shapely.geometry import LineString
    c = GD.parse(d)[0]; st = None; segs = []
    for i, (k, ps) in enumerate(c):
        if k == 'M': st = ps[0]; continue
        if not ps: continue
        segs.append((i, k, st, ps)); st = ps[-1]
    dg = [s for s in segs if s[1] == 'C' and s[2][1] > 600 and s[3][-1][1] < 200]
    ct = [s for s in segs if s[1] == 'L' and s[3][0][1] > 690 and 500 < s[2][1] < 690]
    if not dg or not ct: return None
    t = np.linspace(0, 1, 200)[:, None]
    return c, LineString(_bz([dg[0][2]] + dg[0][3], t)), ct[0]
def four_cut(d, dg):
    """C8 (designer 14/12 "nét cắt xéo chân đứng số 4 nên cắt xéo thêm để k dính vào râu"): góc dưới nhát cắt xéo đầu thân 4
    trượt xuống theo mép trái thân tới khi khe nhát cắt – râu ≥ FOUR_K × khe Golden"""
    from shapely.geometry import LineString
    a = _four_parts(dg); b = _four_parts(d)
    if not a or not b: return d, None
    _, Lg, cg = a; c, Lc, cc = b
    need = FOUR_K * Lg.distance(LineString([cg[2], cg[3][0]]))
    lo_, top = list(cc[2]), cc[3][0]
    gap = lambda y: Lc.distance(LineString([[lo_[0], y], top]))
    if gap(lo_[1]) >= need: return d, round(gap(lo_[1]), 1)
    y0, y1 = lo_[1], 320.0                                           # trượt XUỐNG: nhát cắt dốc hơn, cắt sâu hơn vào góc thân
    if gap(y1) < need: return d, None
    for _ in range(40):
        m = (y0 + y1) / 2
        if gap(m) < need: y0 = m
        else: y1 = m
    for k_, ps in c:                                                 # dời mọi điểm trùng góc dưới (đầu nhát cắt = cuối nét mép thân)
        for q in ps:
            if abs(q[0] - lo_[0]) < 1e-6 and abs(q[1] - lo_[1]) < 1e-6: q[1] = y1
    cs = GD.parse(d); cs[0] = c
    return GD.fmt(cs), round(gap(y1), 1)

def ring_keep(d, dg):
    """C6b: vòng dấu nhỏ khép kín (khuyên Å å ̊) không co — giữ tròn như Golden, đặt vào tâm mới (lòng không bít)"""
    cg = GD.parse(dg); cc = GD.parse(d)
    if len(cg) != len(cc): return d
    Pg = GD.polys(cg); Pc = GD.polys(cc)
    bb = lambda pl: (min(p[0] for p in pl), max(p[0] for p in pl), min(p[1] for p in pl), max(p[1] for p in pl))
    Bg = [bb(pl) for pl in Pg]; Bc = [bb(pl) for pl in Pc]
    for i, b in enumerate(Bg):
        holes = [j for j, b2 in enumerate(Bg) if j != i and b[0] < b2[0] and b2[1] < b[1] and b[2] < b2[2] and b2[3] < b[3]]
        if not holes or b[1] - b[0] > 260 or b[3] - b[2] > 260 or not (b[2] > 450 or b[3] < 0): continue
        dx = (Bc[i][0] + Bc[i][1]) / 2 - (b[0] + b[1]) / 2; dy = (Bc[i][2] + Bc[i][3]) / 2 - (b[2] + b[3]) / 2
        for j in [i] + holes:
            cc[j] = [[k, [[p[0] + dx, p[1] + dy] for p in ps]] for k, ps in cg[j]]
    return GD.fmt(cc)

def _sig(d):
    return [[k for k, ps in c] for c in GD.parse(d)]

def work(args):
    c, w, d = args
    t = time.time()
    try:
        x = cond.condense(d, K, glyph=c)
        f = cond.g1_restore(d, refit.refit(d, x, K)); dev = 0.0      # C4: nhịp cong Golden + độ dày (thay bước làm đều cũ)
        return c, w, f, x, dev, time.time() - t, None
    except Exception as e:                                           # lỗi → báo, giữ bản chưa fair nếu có
        return c, w, None, None, 0, time.time() - t, repr(e)

def main():
    O = json.load(open(os.path.join(SRC, 'outlines.json')))
    chars = sorted({k.rsplit('-', 1)[0] for k in O}, key=ord)
    chars = [c for c in chars if c not in DROP]
    lower = {c: uc(c) for c in chars if uc(c) and uc(c) in chars and c != 'ß'}
    todo = [c for c in chars if c not in lower and c != 'ß' and c not in KEEP]
    jobs = [(c, w, O[f'{c}-{w}']) for c in todo for w in ('Regular', 'Bold')]
    print('co', len(todo), 'glyph ×2 master · chữ thường → hoa', len(lower), '· giữ nguyên', sum(c in KEEP for c in chars), flush=True)
    R = {}; err = []; slow = []
    with Pool(int(os.environ.get('DIZAI_JOBS', os.cpu_count() or 2))) as P:
        for n, (c, w, f, x, dev, dt, e) in enumerate(P.imap_unordered(work, jobs, chunksize=1)):
            if e: err.append((c, w, e)); continue
            R[(c, w)] = (f, x, dev)
            if n % 40 == 0: print(f'  {n}/{len(jobs)}', flush=True)
    N = {}
    bad = []
    def ungap(c, d, w):
        """các phần rời (contour ngoài + lòng) xếp theo x, giao nhau theo y: khe ≥ K × khe Golden (‰ ™ %…)"""
        def groups(dd):
            cs = GD.parse(dd); P = GD.polys(cs); G = []
            bb = [(min(p[0] for p in pl), max(p[0] for p in pl), min(p[1] for p in pl), max(p[1] for p in pl)) for pl in P]
            for i, b in enumerate(bb):
                host = [j for j, b2 in enumerate(bb) if j != i and b2[0] <= b[0] and b2[1] >= b[1] and b2[2] <= b[2] and b2[3] >= b[3]]
                G.append(host[0] if host else i)
            return cs, bb, G
        cso, bbo, Go = groups(O[f'{c}-{w}']); csn, bbn, Gn = groups(d)
        roots = sorted({g for g in Go}, key=lambda i: bbo[i][0])
        if len(roots) < 2 or Go != Gn: return d
        shift = {}; acc = 0.0
        for a, b in zip(roots, roots[1:]):
            yo = min(bbo[a][3], bbo[b][3]) - max(bbo[a][2], bbo[b][2]); gap0 = bbo[b][0] - bbo[a][1]
            if yo > 0 and gap0 > 0:
                need = K * gap0 - (bbn[b][0] + acc - (bbn[a][1] + shift.get(a, 0.0)))
                if need > 0: acc += need
            shift[b] = acc
        if acc <= 0: return d
        out = [[[k, [[p[0] + shift.get(Gn[i], 0.0), p[1]] for p in ps]] for k, ps in c_] for i, c_ in enumerate(csn)]
        return GD.fmt(out)
    for c in chars:
        if c in KEEP:
            for w in ('Regular', 'Bold'): N[f'{c}-{w}'] = O[f'{c}-{w}']
            continue
        if c in lower or c == 'ß': continue
        if (c, 'Regular') not in R or (c, 'Bold') not in R: bad.append((c, 'lỗi co')); continue
        fr, xr, _ = R[(c, 'Regular')]; fb, xb, _ = R[(c, 'Bold')]
        fr, xr, fb, xb = ungap(c, fr, 'Regular'), ungap(c, xr, 'Regular'), ungap(c, fb, 'Bold'), ungap(c, xb, 'Bold')
        fr, xr = ring_keep(fr, O[f'{c}-Regular']), ring_keep(xr, O[f'{c}-Regular']); fb, xb = ring_keep(fb, O[f'{c}-Bold']), ring_keep(xb, O[f'{c}-Bold'])
        if c == '4':
            fr, gr = four_cut(fr, O['4-Regular']); fb, gb = four_cut(fb, O['4-Bold']); xr, _ = four_cut(xr, O['4-Regular']); xb, _ = four_cut(xb, O['4-Bold'])
            print('C8 khe nhát cắt 4 – râu R / B:', gr, gb)
        if GD.horn_compat(fr, fb): N[f'{c}-Regular'], N[f'{c}-Bold'] = fr, fb
        elif GD.horn_compat(xr, xb): N[f'{c}-Regular'], N[f'{c}-Bold'] = xr, xb; bad.append((c, 'bỏ fair (R/B lệch)'))
        else: bad.append((c, 'R/B lệch'))
    for c in chars:                                                  # C11 sừng Ư
        if 'Ư' in unicodedata.normalize('NFC', unicodedata.normalize('NFD', c)[:2]) and f'{c}-Regular' in N:
            for w in ('Regular', 'Bold'): N[f'{c}-{w}'] = horn_keep(O[f'{c}-{w}'], N[f'{c}-{w}'])
    for c, b in BASE_OF.items():                                     # C10 Đ Ð = D + thanh
        if f'{c}-Regular' in N and f'{b}-Regular' in N:
            for w in ('Regular', 'Bold'): N[f'{c}-{w}'] = base_keep(O[f'{c}-{w}'], O[f'{b}-{w}'], N[f'{c}-{w}'], N[f'{b}-{w}'])
    for c, u in lower.items():
        for w in ('Regular', 'Bold'):
            if f'{u}-{w}' in N: N[f'{c}-{w}'] = N[f'{u}-{w}']
    for w in ('Regular', 'Bold'):                                    # C7 ß → SS (hai S cạnh nhau)
        s = N[f'S-{w}']; P_ = [p for pl in GD.polys(GD.parse(s)) for p in pl]
        dx = max(p[0] for p in P_) - min(p[0] for p in P_) + SS_GAP
        cs = GD.parse(s); cs2 = [[[k, [[p[0] + dx, p[1]] for p in ps]] for k, ps in c] for c in GD.parse(s)]
        N[f'ß-{w}'] = GD.fmt(cs + cs2)
    for c in {k.rsplit('-', 1)[0] for k in N}:
        for w, t in GD.TW.items():
            N[f'{c}-{w}'] = GD.lerp_d(N[f'{c}-Regular'], N[f'{c}-Bold'], t)
            src = lower.get(c, c)                                      # nút trơn ở Golden cùng weight phải trơn ở bản nội suy (Ỡ Medium)
            if c not in KEEP and c != 'ß' and f'{src}-{w}' in O and _sig(O[f'{src}-{w}']) == _sig(N[f'{c}-{w}']):
                N[f'{c}-{w}'] = cond.g1_restore(O[f'{src}-{w}'], N[f'{c}-{w}'])
    os.makedirs(OUT, exist_ok=True)
    json.dump(N, open(os.path.join(OUT, 'outlines.json'), 'w'), ensure_ascii=False)
    devs = sorted(((v[2], c, w) for (c, w), v in R.items()), reverse=True)[:8]
    print('glyph', len({k.rsplit("-", 1)[0] for k in N}), '· lỗi', err, '· chú ý', bad)
    print('fair lệch hình lớn nhất', [(round(d, 1), c, w) for d, c, w in devs])

if __name__ == '__main__':
    main()
