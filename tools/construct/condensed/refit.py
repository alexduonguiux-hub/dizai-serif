"""C4 (sửa theo designer 14/12 "không còn cảm giác bị bóp"): NHỊP CONG GIỮ NHƯ GOLDEN.
Mỗi đoạn cong sau khi co: điểm neo = phép giữ độ dày (C2); hướng tiếp tuyến = tiếp tuyến Golden co ngang (nút trơn vẫn trơn);
độ dài hai tay nắm = tối ưu để biên dạng độ cong chuẩn hoá κ(s)/κ̄ dọc cung trùng Golden → cung hẹp lại nhưng
độ cong không dồn vào đỉnh (chỉ số bóp P = κmax/κ̄ ≈ Golden)."""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..'), os.path.join(H, '..', 'golden')]
import numpy as np, golden as GD
from scipy.optimize import minimize
from fair import _kap, _bz
NS = 48
def profile(S, n=NS):
    t = np.linspace(0, 1, 400); p = _bz(S, t); k = _kap(S, t)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L = s[-1]
    if L < 1e-6: return None, 0, 0
    g = np.linspace(0, L, n); kk = np.interp(g, s, k); km = np.trapezoid(kk, g) / L
    return kk, km, L
def _u(v):
    n = np.linalg.norm(v); return v / n if n > 1e-9 else None
def _ray(E, p, v, tmax=260.0):
    a = E[:, :2]; b = E[:, 2:]; e = b - a; w = a - p
    den = v[0]*e[:, 1] - v[1]*e[:, 0]
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (w[:, 0]*e[:, 1] - w[:, 1]*e[:, 0])/den; s = (w[:, 0]*v[1] - w[:, 1]*v[0])/den
    ok = (np.abs(den) > 1e-9) & (t > 0.8) & (s >= 0) & (s <= 1)
    if not ok.any(): return None
    r = float(t[ok].min()); return r if r < tmax else None
def _inside(polys, q):
    c = False
    for pl in polys:
        x0, y0 = pl[-1]
        for x1, y1 in pl:
            if (y0 > q[1]) != (y1 > q[1]) and q[0] < x0 + (q[1]-y0)*(x1-x0)/(y1-y0): c = not c
            x0, y0 = x1, y1
    return c
UT = (0.25, 0.5, 0.75)
def thick(S, E, polys):
    """độ dày vuông góc của đoạn S tại UT (tia pháp tuyến về phía mực)"""
    out = []
    for u in UT:
        p = _bz(S, [u])[0]; d = _u(3*(1-u)**2*(S[1]-S[0]) + 6*(1-u)*u*(S[2]-S[1]) + 3*u*u*(S[3]-S[2]))
        if d is None: out.append(None); continue
        n = np.array([-d[1], d[0]])
        if not _inside(polys, p + n*1.5): n = -n
        out.append(_ray(E, p + n*0.3, n))
    return out
def _edges(cs, skip=None, n=24):
    E = []; polys = []
    for ci, c in enumerate(cs):
        st = None; pl = []
        for si, (k, ps) in enumerate(c):
            if k == 'M': st = ps[0]; continue
            if not ps: continue
            if k == 'C': pts = _bz(np.array([st] + ps, float), np.linspace(0, 1, n + 1))
            else: pts = np.array([st, ps[0]], float)
            pl += [list(q) for q in pts[1:]]
            if (ci, si) != skip: E += [[*pts[m], *pts[m+1]] for m in range(len(pts) - 1)]
            st = ps[-1]
        polys.append(pl)
    return np.array(E, float), polys
WT = 0.7                                                         # cân nhịp cong ↔ độ dày (đo trên 0 O C S 2)
def refit_seg(Sg, P0, P3, k, Tg=None, E=None, polys=None):
    """Sg: đoạn Golden (4×2); P0, P3: neo sau co. Trả về đoạn mới hoặc None (giữ nguyên)."""
    kg, kmg, Lg = profile(Sg)
    if kg is None or abs(kmg) * Lg < 0.30: return None              # gần thẳng: không cần
    pg = kg / kmg
    sc = np.array([k, 1.0])
    u0 = _u((Sg[1] - Sg[0]) * sc) if np.linalg.norm(Sg[1] - Sg[0]) > 1e-6 else _u((Sg[2] - Sg[0]) * sc)
    u1 = _u((Sg[3] - Sg[2]) * sc) if np.linalg.norm(Sg[3] - Sg[2]) > 1e-6 else _u((Sg[3] - Sg[1]) * sc)
    if u0 is None or u1 is None: return None
    L = np.linalg.norm(P3 - P0)
    if L < 1e-6: return None
    ag = np.linalg.norm(Sg[1] - Sg[0]) / np.linalg.norm(Sg[3] - Sg[0]); bg = np.linalg.norm(Sg[3] - Sg[2]) / np.linalg.norm(Sg[3] - Sg[0])
    def seg(v): return np.array([P0, P0 + u0 * v[0] * L, P3 - u1 * v[1] * L, P3])
    def cost(v):
        if v[0] < 0.02 or v[1] < 0.02 or v[0] > 1.4 or v[1] > 1.4: return 1e9
        kc, kmc, _ = profile(seg(v))
        if kc is None or kmc * kmg <= 0: return 1e8
        c = float(np.mean((kc / kmc - pg) ** 2)) + 0.02 * ((v[0] - ag) ** 2 + (v[1] - bg) ** 2)
        if Tg is not None:
            Tc = thick(seg(v), E, polys)
            c += WT * sum(((tc - tg) / tg) ** 2 for tc, tg in zip(Tc, Tg) if tc and tg and tg < 200)
        return c
    best = None
    starts = [[ag, bg], [ag * 1.15, bg * 1.15], [0.4, 0.4], [0.55, 0.55]]
    for st in starts:
        r = minimize(cost, st, method='Nelder-Mead', options={'xatol': 1e-4, 'fatol': 1e-7, 'maxiter': 600})
        if best is None or r.fun < best.fun: best = r
    return seg(best.x)
def _straight(P, tol=0.6):
    P = np.array(P, float); v = P[3] - P[0]; L = np.linalg.norm(v)
    if L < 1.0: return False
    n = np.array([-v[1], v[0]])/L
    return all(abs(float(np.dot(q - P[0], n))) < tol and -0.5 <= float(np.dot(q - P[0], v))/L/L <= 1.5 for q in P[1:3])
def refit(dg, dc, k, passes=2):
    cg = GD.parse(dg); cc = GD.parse(dc)
    cc = [[[kk, [list(p) for p in ps]] for kk, ps in b] for b in cc]
    Eg, pg_ = _edges(cg)
    for _ in range(passes):
        for ci, (a, b) in enumerate(zip(cg, cc)):
            sg = sc_ = None
            for si, ((ka, pa), (kb, pb)) in enumerate(zip(a, b)):
                if ka == 'M': sg, sc_ = pa[0], pb[0]; continue
                if not pa: continue
                if ka == 'C' and _straight([sg] + pa):                              # C13 đoạn cong thẳng hàng = đoạn thẳng (cond đã đặt tay nắm)
                    sg, sc_ = pa[-1], pb[-1]; continue
                if ka == 'C':
                    Sg = np.array([sg] + pa, float); P0 = np.array(sc_, float); P3 = np.array(pb[-1], float)
                    dxg = Sg[3][0] - Sg[0][0]; kx = k
                    if abs(dxg) > 8 and (P3[0] - P0[0]) / dxg > 0.93: kx = 1.0          # chân loe không co
                    Eg_s, _ = _edges(cg, skip=(ci, si)); Tg = thick(Sg, Eg_s, pg_)
                    E, polys = _edges(cc, skip=(ci, si))
                    S = refit_seg(Sg, P0, P3, kx, Tg, E, polys)
                    if S is not None: pb[0], pb[1] = list(S[1]), list(S[2])
                sg, sc_ = pa[-1], pb[-1]
    return GD.fmt(cc)
