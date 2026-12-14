"""C7: chữ thường dùng y spacing / kerning của chữ hoa (outline giống hệt)."""
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
from condensed import uc
OUT = os.environ['DIZAI_OUT']
SP = json.load(open(os.path.join(OUT, 'spacing.json'))); KN = json.load(open(os.path.join(OUT, 'kerning.json')))
n = m = 0
for w in SP:
    for c in list(SP[w]):
        u = uc(c)
        if u and u in SP[w] and c != 'ß': SP[w][c] = dict(SP[w][u]); n += 1
for w in KN:
    E = KN[w].get('exc', {}); E2 = {}
    for key, v in E.items():
        a, b = key[0], key[2:]
        ua, ub = (uc(a) or a) if a != 'ß' else a, (uc(b) or b) if b != 'ß' else b
        if (ua, ub) == (a, b): E2[key] = v
    for key, v in list(E2.items()):                                  # nhân ngoại lệ chữ hoa cho mọi tổ hợp hoa / thường
        a, b = key[0], key[2:]
        la = [a] + [c for c in SP['Regular'] if uc(c) == a and c != 'ß']; lb = [b] + [c for c in SP['Regular'] if uc(c) == b and c != 'ß']
        for x in la:
            for y in lb:
                if (x, y) != (a, b): E2[f'{x}|{y}'] = v; m += 1
    KN[w]['exc'] = E2
json.dump(SP, open(os.path.join(OUT, 'spacing.json'), 'w'), ensure_ascii=False)
json.dump(KN, open(os.path.join(OUT, 'kerning.json'), 'w'), ensure_ascii=False)
print('chữ thường ← chữ hoa: spacing', n, '· ngoại lệ kerning thêm', m)
