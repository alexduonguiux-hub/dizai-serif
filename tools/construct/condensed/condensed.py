"""AnNam Condensed (chữ hoa) — dựng từ AnNam Golden đã build (out/golden). Rule book: docs/18-annam-condensed.md
C1 co ngang 0.70 · C2 giữ độ dày vuông góc từng nét · C3 chân loe giữ cỡ Golden · C4 làm đều độ cong bụng
C5 K tay trên dày bằng chân · C6 dấu co theo chữ, giữ độ dày · C7 chữ thường = chữ hoa (ß → SS)
    DIZAI_OUT=out/condensed python3 tools/construct/condensed/condensed.py
"""
import os, sys, json, time
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..'), os.path.join(H, '..', 'golden')]
import golden as GD, cond, fair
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

def work(args):
    c, w, d = args
    t = time.time()
    try:
        x = cond.condense(d, K, glyph=c)
        f, dev = fair.fair(x)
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
    for c in chars:
        if c in KEEP:
            for w in ('Regular', 'Bold'): N[f'{c}-{w}'] = O[f'{c}-{w}']
            continue
        if c in lower or c == 'ß': continue
        if (c, 'Regular') not in R or (c, 'Bold') not in R: bad.append((c, 'lỗi co')); continue
        fr, xr, _ = R[(c, 'Regular')]; fb, xb, _ = R[(c, 'Bold')]
        if GD.horn_compat(fr, fb): N[f'{c}-Regular'], N[f'{c}-Bold'] = fr, fb
        elif GD.horn_compat(xr, xb): N[f'{c}-Regular'], N[f'{c}-Bold'] = xr, xb; bad.append((c, 'bỏ fair (R/B lệch)'))
        else: bad.append((c, 'R/B lệch'))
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
    os.makedirs(OUT, exist_ok=True)
    json.dump(N, open(os.path.join(OUT, 'outlines.json'), 'w'), ensure_ascii=False)
    devs = sorted(((v[2], c, w) for (c, w), v in R.items()), reverse=True)[:8]
    print('glyph', len({k.rsplit("-", 1)[0] for k in N}), '· lỗi', err, '· chú ý', bad)
    print('fair lệch hình lớn nhất', [(round(d, 1), c, w) for d, c, w in devs])

if __name__ == '__main__':
    main()
