"""G88 (designer 29/11): o e c rộng thêm · bụng b d p q theo o · x v y w k K nới bằng cách XOAY từng nét chéo (giữ bề dày vuông góc)
+ chân loe chéo kiểu x / X (mép ngoài thẳng, móc trong cao lài) · bỏ móc chân nét chéo đậm K k · w giữ đỉnh giữa · nối râu r mảnh, hạ 20.
Chạy trong ov_final (sau ghép cấu trúc) trên Regular + Bold, Medium / SemiBold nội suy; chữ có dấu thay phần chữ gốc + dời dấu."""
import math, numpy as np
import golden as GD


xl=lambda o,J,y: o[0]+(J[0]-o[0])*(y-o[1])/(J[1]-o[1])
def hook_params(d, tops):
    """móc trong của x / X: thin (H lớn) / thick (H nhỏ): H, lJ, lT, ang"""
    cs=GD.parse(d); out={}
    fl=[f for f in GD._vx_inner(d,ytips=tops) if f['inner']]
    for f in fl:
        c=cs[f['ci']]; segs=[(k,ps) for k,ps in c if k in 'LC']; ps=segs[f['i']][1]
        J,T=f['J'],f['T']; H=abs(T[1]-J[1]); hJ,hT=(ps[0],ps[1]) if f['tip_end'] else (ps[1],ps[0])
        e=(T[0]-hT[0],T[1]-hT[1]); q=dict(H=H,lJ=math.dist(hJ,J)/H,lT=math.hypot(*e)/H,ang=math.atan2(abs(e[1]),abs(e[0])),off=abs(T[0]-xl(f['other'],J,T[1]))/H)
        out.setdefault('thin' if _is_thin(d,f) else 'thick',q)
    return {'thin':out.get('thin',out.get('thick')),'thick':out.get('thick',out.get('thin'))}
def straighten_outer(d, tops):
    """loe ngoài (cung chéo → mũi) → mép thẳng: L tới mũi mới trên đường chéo kéo dài"""
    cs=GD.parse(d); n=0
    while True:
        fl=[f for f in GD._vx_inner(GD.fmt(cs),ytips=tops) if not f['inner'] and abs(f['other'][0]-f['J'][0])>20]
        if not fl: break
        f=fl[0]; c=cs[f['ci']]; idx=[j for j,(k,_) in enumerate(c) if k in 'LC']; segs=[c[j] for j in idx]
        st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        i=f['i']; o,J,T=f['other'],f['J'],f['T']; Tx=xl(o,J,T[1])
        ps=segs[i][1]
        if f['tip_end']: Tp=ps[2]; Tp[0]=Tx; c[idx[i]]=('L',[Tp])
        else: Tp=st[i]; Tp[0]=Tx; c[idx[i]]=('L',[ps[2]])
        # bỏ nút J thừa (L→L thẳng hàng): giữ để cấu trúc R/B như nhau
        n+=1
        if n>8: break
    return GD.fmt(cs),n
def _is_thin(d,f):
    """bề dày vuông góc của nét chéo ngay dưới/trên điểm nối J (< 60 → nét mảnh)"""
    o,J=f['other'],f['J']; sg=1 if f['T'][1]>J[1] else -1; y=J[1]-sg*15
    t=(y-o[1])/(J[1]-o[1]); xe=o[0]+(J[0]-o[0])*t
    sp=[s for s in spans(d,y) if s[0]-2<=xe<=s[1]+2]
    if not sp: return f['H']>85
    w=sp[0][1]-sp[0][0]; b=(J[0]-o[0])/(J[1]-o[1]); return w*math.cos(math.atan(b))<60
def set_inner(d, P, tops, skip=None):
    cs=GD.parse(d); n=0
    for f in GD._vx_inner(d,ytips=tops):
        if not f['inner']: continue
        o=f['other']; J0=f['J']; T=f['T']
        if abs(o[0]-J0[0])<20: continue
        if skip and skip(f): continue
        q=P['thin'] if _is_thin(d,f) else P['thick']
        H=q['H']; c=cs[f['ci']]; segs=[(k,ps) for k,ps in c if k in 'LC']; st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        i=f['i']; ps=segs[i][1]
        if f['tip_end']: Jp=st[i]; hJ,hT=ps[0],ps[1]
        else: Jp=ps[2]; hJ,hT=ps[1],ps[0]
        sg=1 if T[1]>J0[1] else -1; ty=T[1]-sg*H
        t=(ty-o[1])/(J0[1]-o[1]); Jn=(o[0]+(J0[0]-o[0])*t, ty)
        dl=(J0[0]-o[0],J0[1]-o[1]); L=math.hypot(*dl); u=(dl[0]/L,dl[1]/L)
        x_=xl(o,J0,T[1]); sx=1 if T[0]>=x_ else -1
        e=(sx*math.cos(q['ang']), sg*math.sin(q['ang']))
        if 'off' in q:
            Tp=ps[2] if f['tip_end'] else st[i]; Tp[0]=x_+sx*q['off']*H; T=(Tp[0],Tp[1])
        Jp[0],Jp[1]=Jn
        hJ[0],hJ[1]=Jn[0]+u[0]*q['lJ']*H,Jn[1]+u[1]*q['lJ']*H
        hT[0],hT[1]=T[0]-e[0]*q['lT']*H,T[1]-e[1]*q['lT']*H
        n+=1
    return GD.fmt(cs),n

def ink(d):
    P=[p for Q in GD.polys(GD.parse(d)) for p in Q]; return min(p[0] for p in P),max(p[0] for p in P)
def shear_v(d, dx, top, ylo=0.0):
    """mở 2 tay chữ V: điểm bên trái đường phân giữa dời trái, bên phải dời phải, tỉ lệ (y−ylo)/(top−ylo) — đáy (đỉnh nhọn) đứng yên"""
    cs=GD.parse(d); P=[p for Q in GD.polys(cs) for p in Q]
    bot=[p for p in P if p[1]<ylo+1]; xb=(min(p[0] for p in bot)+max(p[0] for p in bot))/2 if bot else (min(p[0] for p in P)+max(p[0] for p in P))/2
    tp=[p for p in P if abs(p[1]-top)<1]; xt=(min(p[0] for p in tp)+max(p[0] for p in tp))/2
    seen=set()
    for c in cs:
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p))
                f=min(1,max(0,(p[1]-ylo)/(top-ylo)))
                xm=xb+(xt-xb)*f
                p[0]+= (dx/2)*f*(1 if p[0]>xm else -1)
    return GD.fmt(cs)
XS_STEM=[125.0]
def k_widen(d, dx, ya=380.0, yl=330.0, xs=175.0, top=700.0):
    """K: tay (trên ya) + chân (dưới yl) dời phải theo khoảng cách tới chỗ nối; thân (x ≤ xs) đứng yên"""
    XS_STEM[0]=GD._hspans(d,500.0)[0][1]
    cs=GD.parse(d); seen=set()
    for c in cs:
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p))
                if p[0]<=xs and (p[1]>=ya+150 or p[1]<=yl-150 or p[0]<=XS_STEM[0]+2): continue   # thân + cụm loe đầu thân đứng yên
                if p[1]>=ya: p[0]+=dx*(p[1]-ya)/(top-ya)
                elif p[1]<=yl: p[0]+=dx*(yl-p[1])/yl
    return GD.fmt(cs)

def drop_collinear(d, deg=1.0):
    """bỏ nút nằm giữa 2 đoạn L thẳng hàng (nút J thừa sau khi bỏ loe) — để co giãn sau đó không tạo gãy"""
    cs=GD.parse(d)
    for c in cs:
        while True:
            segs=[(j,k,ps) for j,(k,ps) in enumerate(c) if k in 'LC']; m=len(segs)
            st=[c[0][1][0]]+[ps[-1] for _,_,ps in segs[:-1]]
            hit=None
            for i in range(m-1):
                (j1,k1,a),(j2,k2,b)=segs[i],segs[i+1]
                if k1=='L' and k2=='L':
                    o,J,T=st[i],a[0],b[0]
                    a1=math.atan2(J[1]-o[1],J[0]-o[0]); a2=math.atan2(T[1]-J[1],T[0]-J[0])
                    if abs((a2-a1+math.pi)%(2*math.pi)-math.pi)<math.radians(deg) and math.dist(o,J)>20: hit=j1; break
            if hit is None: break
            del c[hit]
        # điểm đầu đường viền (M) thẳng hàng giữa đoạn đóng L (về M) và đoạn L đầu: dời M sang điểm kế, bỏ đoạn L đầu
        segs=[(j,k,ps) for j,(k,ps) in enumerate(c) if k in 'LC']
        if len(segs)>3 and segs[0][1]=='L' and segs[-1][1]=='L' and segs[-2][1]=='L':
            P0=c[0][1][0]; P1=segs[0][2][0]; Pn=segs[-2][2][0]; Pc=segs[-1][2][0]
            if math.dist(Pc,P0)<0.01 and math.dist(Pn,P0)>20 and math.dist(P0,P1)>20:
                a1=math.atan2(P0[1]-Pn[1],P0[0]-Pn[0]); a2=math.atan2(P1[1]-P0[1],P1[0]-P0[0])
                if abs((a2-a1+math.pi)%(2*math.pi)-math.pi)<math.radians(deg):
                    c[0]=('M',[[P1[0],P1[1]]]); del c[segs[0][0]]
                    segs=[(j,k,ps) for j,(k,ps) in enumerate(c) if k in 'LC']
                    segs[-1][2][0][:]=[P1[0],P1[1]]
    return GD.fmt(cs)

def side_inner_params(d, top):
    """móc trong trái / phải (theo x mũi) của v: H, lJ, lT, ang"""
    cs=GD.parse(d); fl=sorted([f for f in GD._vx_inner(d,ytips=(top,)) if f['inner']],key=lambda f:f['T'][0]); out=[]
    for f in fl:
        c=cs[f['ci']]; segs=[(k,ps) for k,ps in c if k in 'LC']; ps=segs[f['i']][1]
        J,T=f['J'],f['T']; H=abs(T[1]-J[1]); hJ,hT=(ps[0],ps[1]) if f['tip_end'] else (ps[1],ps[0])
        e=(T[0]-hT[0],T[1]-hT[1]); out.append(dict(H=H,lJ=math.dist(hJ,J)/H,lT=math.hypot(*e)/H,ang=math.atan2(abs(e[1]),abs(e[0]))))
    return out
def set_inner_sides(d, Q, top):
    """móc trong w: trái ← Q[0] (tay dày v), phải ← Q[-1] (tay mảnh v)"""
    fl=sorted([f for f in GD._vx_inner(d,ytips=(top,)) if f['inner'] and abs(f['other'][0]-f['J'][0])>=20],key=lambda f:f['T'][0])
    cs=GD.parse(d); n=0
    for k_,f in enumerate(fl):
        q=Q[0] if k_==0 else Q[-1]
        o=f['other']; J0=f['J']; T=f['T']; H=q['H']
        c=cs[f['ci']]; segs=[(k,ps) for k,ps in c if k in 'LC']; st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        i=f['i']; ps=segs[i][1]
        if f['tip_end']: Jp=st[i]; hJ,hT=ps[0],ps[1]
        else: Jp=ps[2]; hJ,hT=ps[1],ps[0]
        sg=1 if T[1]>J0[1] else -1; ty=T[1]-sg*H; t=(ty-o[1])/(J0[1]-o[1]); Jn=(o[0]+(J0[0]-o[0])*t, ty)
        dl=(J0[0]-o[0],J0[1]-o[1]); L=math.hypot(*dl); u=(dl[0]/L,dl[1]/L)
        x_=xl(o,J0,T[1]); sx=1 if T[0]>=x_ else -1; e=(sx*math.cos(q['ang']), sg*math.sin(q['ang']))
        Jp[0],Jp[1]=Jn; hJ[0],hJ[1]=Jn[0]+u[0]*q['lJ']*H,Jn[1]+u[1]*q['lJ']*H; hT[0],hT[1]=T[0]-e[0]*q['lT']*H,T[1]-e[1]*q['lT']*H
        n+=1
    return GD.fmt(cs),n

def merge_cc(d, tops, zone=90.0):
    """hai cung C liền nhau sát mũi chân (trong vùng ±zone quanh y mũi, không thuộc thân đứng) → một cung C"""
    cs=GD.parse(d)
    for c in cs:
        k=1
        while k+1<len(c):
            a,b=c[k],c[k+1]
            if a[0]=='C' and b[0]=='C' and b[1]:
                pts=a[1]+b[1]; ys=[p[1] for p in pts]
                near=any(all(abs(y-t)<=zone for y in ys) for t in tops)
                xs=[p[0] for p in pts]
                if near and max(xs)-min(xs)>4:
                    c[k]=('C',[a[1][0],b[1][1],b[1][2]]); del c[k+1]; continue
            k+=1
    return GD.fmt(cs)

def no_hook(d, tops, pick):
    """bỏ móc trong ở chân nét chéo (pick(f) True): mép trong chạy thẳng tới đường chân (mũi mới trên đường mép kéo dài)"""
    cs=GD.parse(d); n=0
    for f in GD._vx_inner(d,ytips=tops):
        if not f['inner'] or abs(f['other'][0]-f['J'][0])<20 or not pick(f): continue
        c=cs[f['ci']]; idx=[j for j,(k,_) in enumerate(c) if k in 'LC']; segs=[c[j] for j in idx]
        st=[c[0][1][0]]+[ps[-1] for _,ps in segs[:-1]]
        i=f['i']; ps=segs[i][1]; o,J,T=f['other'],f['J'],f['T']; Tx=xl(o,J,T[1])
        if f['tip_end']: Tp=ps[2]; Tp[0]=Tx; c[idx[i]]=('L',[Tp])
        else: Tp=st[i]; Tp[0]=Tx; c[idx[i]]=('L',[ps[2]])
        n+=1
    return drop_collinear(GD.fmt(cs)),n


def bbx(c): P=GD.polys([c])[0]; return min(p[0] for p in P),max(p[0] for p in P)
def widen_round(d, dW):
    """o / e: vòng ngoài giãn ngang để rộng thêm dW; lòng giãn sao cho nét hai bên giữ nguyên độ dày (cùng tâm)"""
    cs=GD.parse(d); bb=[bbx(c) for c in cs]; o=max(range(len(cs)),key=lambda i:bb[i][1]-bb[i][0])
    x0,x1=bb[o]; cx=(x0+x1)/2; Wo=x1-x0; f=(Wo+dW)/Wo
    seen=set()
    for i,c in enumerate(cs):
        a,b=bb[i]; w_=b-a
        if i==o: g=f
        else:
            # lòng: hai bên nét giữ độ dày → lòng rộng thêm đúng dW
            g=(w_+dW)/w_
        cc=(a+b)/2 if i!=o else cx
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p)); p[0]=cc+(p[0]-cc)*g
    return GD.fmt(cs)
def widen_split(d, dW):
    """x: điểm bên trái tâm dời trái dW/2, bên phải dời phải — giữ bề ngang nét"""
    cs=GD.parse(d); P=[p for Q in GD.polys(cs) for p in Q]; cx=(min(p[0] for p in P)+max(p[0] for p in P))/2; seen=set()
    for c in cs:
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p)); p[0]+= dW/2*(1 if p[0]>cx else -1)
    return GD.fmt(cs)
def widen_bowl(d, dW, side):
    """b p (bụng phải, side=+1) / d q (bụng trái, side=−1): giãn vùng bụng ra xa thân thêm dW; lòng giãn giữ độ dày nét bụng"""
    cs=GD.parse(d); P=[p for Q in GD.polys(cs) for p in Q]
    sp=GD._hspans(d,270.0)
    if len(sp)<2: return None
    if side>0: xs=sp[0][1]; xb=max(p[0] for p in P)          # mép phải thân, cực phải bụng
    else: xs=sp[-1][0]; xb=min(p[0] for p in P)
    W=abs(xb-xs); seen=set()
    bbs=[bbx(c) for c in cs]
    for i,c in enumerate(cs):
        a,b=bbs[i]
        is_counter = len(cs)>1 and (b-a) < (max(p[0] for p in P)-min(p[0] for p in P))*0.8 and i!=0
        if is_counter:
            xin = a if side>0 else b; xc = b if side>0 else a; Wc=abs(xc-xin); g=(Wc+dW)/Wc; base=xin
        else:
            g=(W+dW)/W; base=xs
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p))
                if (p[0]-base)*side>0: p[0]=base+(p[0]-base)*g
    return GD.fmt(cs)

def widen_c(d, dW):
    """c (G89): nét trái (x ≤ mép lòng ở xích đạo) dời −dW/2 nguyên khối, đầu nét (x ≥ nhát cắt) dời +dW/2 nguyên khối, giữa giãn tuyến tính — hai cung trên/dưới dài ra, độ dày giữ"""
    cs=GD.parse(d); P=[p for c in cs for _,ps in c for p in ps]
    xR=max(p[0] for p in P); xs=sorted(set(round(p[0],2) for p in P if abs(p[1]-270)<60))
    xL=[x for x in xs if x>20][0]
    seen=set()
    for p in P:
        if id(p) in seen: continue
        seen.add(id(p))
        if p[1]<-15: continue                     # móc ç đứng yên (tâm c không đổi)
        t=min(max((p[0]-xL)/(xR-xL),0),1); p[0]+=dW*(t-0.5)
    return GD.fmt(cs)


def lines(cs, minlen=90):
    """đoạn L dài → đường x = a + b·y; gộp đoạn thẳng hàng"""
    L=[]
    for ci,c in enumerate(cs):
        prev=c[0][1][0]
        for k,ps in c:
            if not ps: continue
            q=ps[-1]
            if k=='L' and abs(q[1]-prev[1])>1 and math.hypot(q[0]-prev[0],q[1]-prev[1])>=minlen:
                b=(q[0]-prev[0])/(q[1]-prev[1]); a=prev[0]-b*prev[1]
                for e in L:
                    if abs(e['b']-b)<0.02 and abs((e['a']-a)+(e['b']-b)*300)<3: break
                else: L.append({'a':a,'b':b})
            prev=q
    return L
def strokes(cs, maxspan=240):
    """mép cùng độ nghiêng, xếp theo vị trí, ghép từng cặp liền nhau → nét"""
    L=lines(cs); S=[]; groups=[]
    for e in L:
        for g in groups:
            if abs(g[0]['b']-e['b'])<0.03: g.append(e); break
        else: groups.append([e])
    for g in groups:
        g.sort(key=lambda e:e['a']+e['b']*270)
        for k in range(0,len(g)-1,2):
            e,f=g[k],g[k+1]
            S.append({'a':(e['a']+f['a'])/2,'b':(e['b']+f['b'])/2,'edges':[e,f]})
    return S
def c_at(s,y): return s['a']+s['b']*y
def setD(s,y0,d0,y1,d1):
    """D(y) tuyến tính qua (y0,d0) (y1,d1); r giữ bề dày vuông góc"""
    s['beta']=(d1-d0)/(y1-y0); s['alpha']=d0-s['beta']*y0
    th=math.atan(s['b']); th2=math.atan(s['b']+s['beta']); s['r']=math.cos(th)/math.cos(th2)
def fixed(s): s['alpha']=s['beta']=0.0; s['r']=1.0
def tx(s,p):
    y=p[1]; c=c_at(s,y); return c+s['alpha']+s['beta']*y+(p[0]-c)*s['r']
def hs(s,y): e,f=s['edges']; return abs((e['a']-f['a'])+(e['b']-f['b'])*y)/2
def nearest(S,p): return min(S,key=lambda s:(abs(p[0]-c_at(s,p[1]))-hs(s,p[1]))*math.cos(math.atan(s['b'])))
def edge_of(S,p,q):
    if abs(q[1]-p[1])<1: return None
    b=(q[0]-p[0])/(q[1]-p[1]); a=p[0]-b*p[1]
    for s in S:
        for e in s['edges']:
            if abs(e['b']-b)<0.02 and abs((e['a']-a)+(e['b']-b)*300)<3: return s,a,b
    return None
def remap(d, spec, keep=None):
    """spec(S) gán D cho từng nét. Điểm → nét gần nhất; điểm nối giữa 2 mép thuộc 2 nét khác nhau → giao 2 mép đã biến đổi"""
    cs=GD.parse(d); S=strokes(cs); spec(S)
    new={}
    for c in cs:
        segs=[(k,ps) for k,ps in c if ps]; n=len(segs)
        ons=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]
        # segs[0] is M
        for k in range(1,n):
            kind,ps=segs[k]; p0=ons[k-1]; q=ps[-1]
            if kind=='C':
                s0=nearest(S,p0); s1=nearest(S,q)
                new[id(ps[0])]=(ps[0][0] if keep and keep(p0) else tx(s0,ps[0]),ps[0][1]); new[id(ps[1])]=(ps[1][0] if keep and keep(q) else tx(s1,ps[1]),ps[1][1])
        for k in range(len(ons)):
            p=ons[k]
            if id(p) in new and k>0: pass
            # incoming / outgoing L
            pin = ons[k-1] if k>0 else None
            kin = segs[k][0] if k>0 else None
            kout = segs[k+1][0] if k+1<n else None
            pout = ons[k+1] if k+1<len(ons) else None
            ei = edge_of(S,pin,p) if kin=='L' and pin is not None else None
            eo = edge_of(S,p,pout) if kout=='L' and pout is not None else None
            if ei and eo and ei[0] is not eo[0]:
                # mép biến đổi: x' = c'(y) + (a + b y - c(y)) r = A + B y
                def AB(e):
                    s,a,b=e; return (s['a']+s['alpha']+(a-s['a'])*s['r'], s['b']+s['beta']+(b-s['b'])*s['r'])
                A1,B1=AB(ei); A2,B2=AB(eo)
                if abs(B1-B2)>1e-6:
                    y=(A2-A1)/(B1-B2); new[id(p)]=(A1+B1*y,y); continue
            if keep and keep(p): new[id(p)]=(p[0],p[1]); continue
            s=(ei or eo)[0] if (ei or eo) else nearest(S,p)
            new[id(p)]=(tx(s,p),p[1])
    for c in cs:
        for _,ps in c:
            for p in ps:
                if id(p) in new: p[0],p[1]=new[id(p)]
    return GD.fmt(cs),S


def spans(d,y):
    xs=[]
    for P in GD.polys(GD.parse(d)):
        n=len(P)
        for i in range(n):
            (x1,y1),(x2,y2)=P[i][:2],P[(i+1)%n][:2]
            if (y1<=y)!=(y2<=y): xs.append(x1+(y-y1)*(x2-x1)/(y2-y1))
    xs.sort(); return [(xs[i],xs[i+1]) for i in range(0,len(xs)-1,2)]
def vspans(d,x):
    xs=[]
    for P in GD.polys(GD.parse(d)):
        n=len(P)
        for i in range(n):
            (x1,y1),(x2,y2)=P[i][:2],P[(i+1)%n][:2]
            if (x1<=x)!=(x2<=x): xs.append(y1+(x-x1)*(y2-y1)/(x2-x1))
    xs.sort(); return [(xs[i],xs[i+1]) for i in range(0,len(xs)-1,2)]
def bz(p0,p1,p2,p3,n=300):
    t=np.linspace(0,1,n)[:,None]; p0,p1,p2,p3=map(np.array,(p0,p1,p2,p3))
    return (1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t**2*p2+t**3*p3
def find(cs):
    """chuỗi r: L(stem, a) — C inner1 — C inner2 — L terminal — C outer — L(stem, top)"""
    for c in cs:
        segs=c
        for i in range(len(segs)-3):
            t1,p1=segs[i]; t2,p2=segs[i+1]; t3,p3=segs[i+2]
            if t1=='L' and t2=='C' and t3=='C' and p2[2][1]>p1[-1][1] and p3[-1][0]>p2[-1][0]+80:
                for j in range(i+3,min(i+6,len(segs))):
                    if segs[j][0]=='C' and segs[j][1][-1][0]<p3[-1][0]-80 and abs(segs[j][1][-1][0]-p1[-1][0])<2:
                        return segs[i],segs[i+1],segs[i+2],segs[j]
    return None
def thick(st,s1,s2,ou):
    inner=np.vstack([np.array([[st[0],y] for y in np.linspace(st[1]-80,st[1],40)]),bz(st,*s1),bz(s1[-1],*s2)])
    prev=ou[0]; outer=bz(*ou)
    return min(np.min(np.hypot(*(inner-p).T)) for p in outer[outer[:,0]<s1[-1][0]+30])
def r_join(d,tgt=28.0):
    cs=GD.parse(d); f=find(cs)
    if not f: return d,None
    L,C1,C2,CO=f
    st=L[1][-1]; a0=st[1]
    # outer curve start = previous seg end
    for c in cs:
        for k,s in enumerate(c):
            if s is CO: ostart=c[k-1][1][-1]
    E=C1[1][2]; h2o=list(C1[1][1]); te=np.array(E)-np.array(h2o); te/=np.linalg.norm(te)
    def setup(dy, phi=math.radians(40)):
        st[1]=a0+dy; P=np.array(st); ds=np.array([math.sin(phi),math.cos(phi)])
        # giao tia đầu (từ thân) với tia tiếp tuyến cuối (lùi từ E)
        A=np.c_[ds,te]; sol=np.linalg.solve(A,np.array(E)-P); X=P+ds*sol[0]
        h1=P+(X-P)*2/3; h2=np.array(E)+(X-np.array(E))*2/3
        C1[1][0][:]=list(h1); C1[1][1][:]=list(h2)
    lo,hi=0.0,60.0
    for _ in range(30):
        m=(lo+hi)/2; setup(m)
        t=thick(st,C1[1],C2[1],(ostart,*CO[1]))
        if t>tgt: lo=m
        else: hi=m
    setup(lo); return GD.fmt(cs),(round(lo,1),round(thick(st,C1[1],C2[1],(ostart,*CO[1])),1))


def fit(P, t0, t1):
    """cubic qua P[0], P[-1], tiếp tuyến t0 (đầu), t1 (cuối); tìm độ dài tay bằng bình phương nhỏ nhất"""
    P=np.asarray(P); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=d/d[-1]
    B=lambda u:[(1-u)**3,3*(1-u)**2*u,3*(1-u)*u**2,u**3]
    b0,b1,b2,b3=[np.array(x)[:,None] for x in B(u)]
    base=b0*P[0]+(b1+b2)*0+b3*P[-1]+b1*P[0]+b2*P[-1]
    A=np.c_[(b1*t0).reshape(-1,1) if False else np.r_[(b1[:,0]*t0[0]),(b1[:,0]*t0[1])], np.r_[(b2[:,0]*-t1[0]),(b2[:,0]*-t1[1])]]
    r=np.r_[P[:,0]-base[:,0],P[:,1]-base[:,1]]
    l,_res,_,_=np.linalg.lstsq(A,r,rcond=None); l=np.clip(l,5,None)
    return P[0]+t0*l[0], P[-1]-t1*l[1]
def r_join2(d, tgt=28.0, drop=20.0, Lw=70.0):
    cs=GD.parse(d); L,C1,C2,CO=find(cs)
    st=L[1][-1]; xs=st[0]
    for c in cs:
        for k,s in enumerate(c):
            if s is CO: ostart=c[k-1][1][-1]
    tb=C2[1][2]                                   # đáy nhát cắt đầu râu
    outer=bz(ostart,*CO[1],n=400)                 # đầu râu → thân
    inner_old=np.vstack([np.array([[xs,y] for y in np.linspace(st[1]-80,st[1],40)]),bz(st,*C1[1]),bz(C1[1][2],*C2[1])])
    tang=np.gradient(outer,axis=0); tang/=np.linalg.norm(tang,axis=1)[:,None]
    nrm=np.c_[-tang[:,1],tang[:,0]]               # pháp tuyến; chọn hướng vào trong (xuống)
    if nrm[200,1]>0: nrm=-nrm
    told=np.array([np.min(np.hypot(*(inner_old-p).T)) for p in outer])
    t0=told[0]; tj=told[-1]
    tnew=tgt+(told-tj)*(t0-tgt)/(t0-tj)
    pts=outer+nrm*tnew[:,None]
    pts=pts[pts[:,0]>=xs]                         # cắt ở mép thân
    # nối điểm cuối về đúng mép thân
    p_,q_=pts[-1],pts[-2]
    # giữ nhát cắt đầu râu: điểm đầu = tb
    pts=np.vstack([tb,pts[1:]])
    pts=np.vstack([pts,[xs,pts[-1][1]+(pts[-1][1]-pts[-2][1])/(pts[-1][0]-pts[-2][0]+1e-9)*(xs-pts[-1][0])]])
    pts=pts[::-1]                                 # thân → đầu râu
    # G88 designer 29/11 "dời điểm nối râu r xuống xíu cho râu cong hơn": mép dưới gần thân võng xuống, điểm nối hạ `drop`
    sx=pts[:,0]-xs; wgt=np.clip(1-sx/Lw,0,1)**2; pts=pts.copy(); pts[:,1]-=drop*wgt
    # chia 2 tại điểm có x ~ x của E cũ
    m=int(np.argmin(abs(pts[:,0]-C1[1][2][0])))
    tg=lambda i:(pts[min(i+3,len(pts)-1)]-pts[max(i-3,0)])/np.linalg.norm(pts[min(i+3,len(pts)-1)]-pts[max(i-3,0)])
    t_s=(pts[3]-pts[0]); t_s/=np.linalg.norm(t_s); t_m=tg(m)
    t_e=np.array(C2[1][2])-np.array(C2[1][1]); t_e/=np.linalg.norm(t_e)
    h3,h4=fit(pts[m:],t_m,t_e)
    P0,Pm=pts[0],pts[m]; sol=np.linalg.solve(np.c_[t_s,-t_m],Pm-P0); X=P0+t_s*sol[0]
    h1=P0+(X-P0)*2/3; h2=Pm+(X-Pm)*2/3
    st[1]=float(pts[0][1])
    C1[1][0][:]=list(h1); C1[1][1][:]=list(h2); C1[1][2][:]=list(pts[m])
    C2[1][0][:]=list(h3); C2[1][1][:]=list(h4)
    return GD.fmt(cs),(round(st[1],1),)


def thin_min(d):
    cs=GD.parse(d); L,C1,C2,CO=find(cs); st=L[1][-1]
    for c in cs:
        for k,s in enumerate(c):
            if s is CO: os_=c[k-1][1][-1]
    inner=np.vstack([[[st[0],y] for y in np.linspace(st[1]-80,st[1],40)],bz(st,*C1[1]),bz(C1[1][2],*C2[1])]); outer=bz(os_,*CO[1])
    return min(np.min(np.hypot(*(inner-p).T)) for p in outer)
def r_final(d, want):
    t=want
    for _ in range(8):
        dd=GD.smooth_nodes_a(r_join2(d,tgt=t)[0]); m=thin_min(dd); t+=want-m
        if abs(want-m)<0.3: break
    return dd,round(m,1)


# ---------- G88 áp dụng ----------
DW = 30.0                       # o e c, bụng b d p q, x, K: rộng thêm (đơn vị)
W_ADD = 10.0                    # w: rộng hơn bản trước 10 (designer "w hơi rộng quá")
K_RATIO = 459.0/493.0           # k / x giữ tỉ lệ bản v0.935 (designer chọn phương án B)
LAI_THIN, LAI_THICK = 1.2*1.2, 1.2   # móc chân chéo kiểu x: nét mảnh lài 20 % + "cao lài đồng loạt 20 %"; nét dày 20 %
LAI_X = 1.2                     # K theo X: 20 %
R_DROP = 20.0                   # râu r: điểm nối hạ 20
HOOK_REF = {"Regular": {"x": {"thin": {"H": 85.19, "lJ": 0.40884, "lT": 0.41740, "ang": 0.48604, "off": 0.98824}, "thick": {"H": 71.51, "lJ": 0.40702, "lT": 0.39838, "ang": 0.56571, "off": 0.89021}},
                          "X": {"thin": {"H": 154.0, "lJ": 0.60101, "lT": 0.26398, "ang": 0.47135, "off": 0.70590}, "thick": {"H": 154.0, "lJ": 0.60101, "lT": 0.26398, "ang": 0.47135, "off": 0.41996}}},
            "Bold":    {"x": {"thin": {"H": 80.06, "lJ": 0.44557, "lT": 0.44576, "ang": 0.28080, "off": 1.08099}, "thick": {"H": 67.83, "lJ": 0.39891, "lT": 0.39872, "ang": 0.56585, "off": 0.86939}},
                          "X": {"thin": {"H": 168.0, "lJ": 0.60100, "lT": 0.26402, "ang": 0.47131, "off": 0.72031}, "thick": {"H": 168.0, "lJ": 0.60100, "lT": 0.26402, "ang": 0.47131, "off": 0.38126}}}}
# móc chân chéo x / X bản v0.935 (trước G89) — gốc cố định cho G88 (G89 FLARE_KY làm móc x đầu vào đổi không đều → không đọc lại)
def _sw(s,y=270): return 2*hs(s,y)*math.cos(math.atan(s['b']))
def _ref_w(d):
    S=strokes(GD.parse(d)); W=sorted(_sw(s) for s in S if abs(s['b'])>0.01 and _sw(s)>15); return W[0],W[-1]
def _sp_x(h):
    def f(S):
        for s in S:
            if s['b']>0: setD(s,0,-h,535,h)
            else: setD(s,0,h,535,-h)
    return f
def _sp_v(h,top=535):
    def f(S):
        for s in S: setD(s,0,0,top,h if s['b']>0 else -h)
    return f
W_SLANT = 20.0                  # G99 w: tăng độ xéo các nét, giữ bề ngang (designer 29/11) — đỉnh ngoài đứng yên, đáy dời vào W_SLANT, đỉnh giữa dời 2·W_SLANT
def _sp_w(h, sl=0.0):
    def f(S):
        S2=sorted(S,key=lambda s:c_at(s,270)); D=[(-h/2,-h),(-h/2,0),(h/2,0),(h/2,h)]
        X=[(sl,0),(sl,2*sl),(-sl,-2*sl),(-sl,0)]
        for s,(d0,d1),(e0,e1) in zip(S2,D,X): setD(s,0,d0+e0,535,d1+e1)
    return f
def _sp_k(D,top,yarm,yleg,ref):
    def f(S):
        for s in S:
            if abs(s['b'])<0.01: fixed(s); continue
            if s['b']>0: setD(s,yarm,0,top,D)
            else: setD(s,yleg,0,0,D)
            cur=_sw(s); tgt=ref[0] if cur<60 else ref[1]
            s['r']*=tgt/(cur*s['r']*math.cos(math.atan(s['b']+s['beta']))/math.cos(math.atan(s['b'])))
    return f
def _lai(P,kt,kk):
    out={}
    for nm,kf in (('thin',kt),('thick',kk)):
        t=dict(P[nm]); t['off']=t['off']/kf; t['H']=t['H']*kf; out[nm]=t
    return out
def build_weight(O, w, thin_t):
    """chữ gốc mới cho một master (Regular / Bold)"""
    N={}
    for ch in 'oe': N[ch]=GD.smooth_nodes_a(widen_round(O[f'{ch}-{w}'],DW))
    N['c']=GD.smooth_nodes_a(c_term(widen_c(O[f'c-{w}'],DW)))
    for ch,sd in (('b',1),('p',1),('d',-1),('q',-1)): N[ch]=GD.smooth_nodes_a(widen_bowl(O[f'{ch}-{w}'],DW,sd))
    x0=remap(O['x-'+w],_sp_x(DW/2))[0]
    Px=_lai(HOOK_REF[w]['x'],LAI_THIN,LAI_THICK)
    N['x']=GD.smooth_nodes_a(set_inner(x0,Px,(0.0,535.0))[0])
    PX=_lai(HOOK_REF[w]['X'],LAI_X,LAI_X)
    xa,xb=ink(N['x'])
    for ch in 'vy':
        d=drop_collinear(straighten_outer(O[f'{ch}-{w}'],(535.0,))[0])
        a0,b0=ink(d); d=remap(d,_sp_v(((xb-xa)-(b0-a0))/2))[0]
        N[ch]=GD.smooth_nodes_a(set_inner(d,Px,(535.0,))[0])
    d=drop_collinear(straighten_outer(O['w-'+w],(535.0,))[0])
    a0,b0=ink(d); a1,b1=ink(O['w-'+w]); d=remap(d,_sp_w(((b1-a1)+W_ADD-(b0-a0))/2,W_SLANT))[0]
    wa,wb=ink(d); N['w']=GD.smooth_nodes_a(set_inner(d,Px,(535.0,),skip=lambda f:abs(f['T'][0]-(wa+wb)/2)<120)[0])
    refX=_ref_w(O['X-'+w]); refx=_ref_w(O['x-'+w])
    def mkK(D):
        d=drop_collinear(straighten_outer(O['K-'+w],(0.0,700.0))[0]); stR=spans(d,200)[0][1]
        d=remap(d,_sp_k(D,700,340,409,refX),keep=lambda p:p[0]<=stR+1)[0]
        return GD.smooth_nodes_a(set_inner(d,PX,(0.0,700.0))[0])   # chân chéo dày có móc trong (designer 29/11 "thêm móc trong cho nét dày k và K")
    def mkk(D):
        d=drop_collinear(straighten_outer(merge_cc(O['k-'+w],(0.0,535.0)),(0.0,535.0))[0]); stR=spans(d,150)[0][1]
        d=remap(d,_sp_k(D,535,300,326,refx),keep=lambda p:p[0]<=stR+1)[0]
        return GD.smooth_nodes_a(set_inner(d,Px,(0.0,535.0))[0])
    for ch,mk,tgt in (('K',mkK,(lambda a,b:b-a)(*ink(O['H-'+w]))),   # G97 K = bề ngang H (designer 29/11)
                     ('k',mkk,K_RATIO*(xb-xa))):
        D=30.0
        for _ in range(6):
            a2,b2=ink(mk(D)); D+=tgt-(b2-a2)
        N[ch]=mk(D)
    N['r']=r_final(O['r-'+w],thin_t)[0]
    return N
def widen_horn(d, old_o, dW):
    """ơ (sừng liền vòng ngoài): phần o giãn như widen_round, sừng (x > mép phải o) dời +dW/2 nguyên khối; dấu dời theo tâm"""
    ob=[_bb(P) for P in GD.polys(GD.parse(old_o))]; o_out=max(ob,key=lambda b:b[2]-b[0]); o_in=min(ob,key=lambda b:b[2]-b[0])
    cs=GD.parse(d); gb=[_bb(P) for P in GD.polys(cs)]
    i_in=min(range(len(cs)),key=lambda i:sum(abs(u-v) for u,v in zip(gb[i],o_in)))
    i_out=min(range(len(cs)),key=lambda i:abs(gb[i][0]-o_out[0])+abs(gb[i][1]-o_out[1])+abs(gb[i][3]-o_out[3]) if i!=i_in else 1e9)
    x0,x1=o_out[0],o_out[2]; cx=(x0+x1)/2; f=(x1-x0+dW)/(x1-x0)
    a,b=o_in[0],o_in[2]; cc=(a+b)/2; g=(b-a+dW)/(b-a)
    seen=set()
    for i,c in enumerate(cs):
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p))
                if i==i_in: p[0]=cc+(p[0]-cc)*g
                elif i==i_out: p[0]=p[0]+dW/2 if p[0]>x1 else cx+(p[0]-cx)*f
    return GD.fmt(cs)
def c_term(d, kH=1.3, dx=15.0):
    """G93 (designer 29/11 "điều chỉnh nét cắt của c để chân loe c rộng và lớn hơn", phương án B) — c: nhát cắt đứng ở hai đầu — kéo dài mặt cắt × kH (điểm trong trượt dọc), dời nhát cắt ra ngoài dx theo tiếp tuyến cung ngoài"""
    cs=GD.parse(d); c=cs[0]; segs=[(k,ps) for k,ps in c if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]; m=len(segs)
    xR=max(p[0] for p in st)
    for i in range(1,m):
        k,ps=segs[i]
        if k!='L' or abs(st[i-1][0]-xR)>0.5 or abs(ps[0][0]-xR)>0.5: continue
        a,b=st[i-1],ps[0]                                  # a → b: nhát cắt
        # cung ngoài chạm a hoặc b: điểm nào gần đường đáy / đỉnh hơn (ngoài)
        outer,inner=(a,b) if abs(a[1]-270)>abs(b[1]-270) else (b,a)
        # tay nắm kề điểm ngoài (cung ngoài) và kề điểm trong (cung trong)
        def nbh(p):
            hs=[]
            for kk,qs in segs:
                if kk=='C':
                    if qs[2] is p: hs.append(qs[1])
                    if any(qs[0] is x for x in []): pass
            for j in range(1,m):
                kk,qs=segs[j]
                if kk=='C' and st[j-1] is p: hs.append(qs[0])
            return hs
        ho=[h for h in nbh(outer)][0]; hi=[h for h in nbh(inner)][0]
        # dời ra ngoài theo tiếp tuyến cung ngoài
        tx,ty=outer[0]-ho[0],outer[1]-ho[1]; L=math.hypot(tx,ty); tx,ty=tx/L,ty/L
        sdy=ty/tx*dx if tx else 0
        H=abs(inner[1]-outer[1]); sg=1 if inner[1]>outer[1] else -1
        outer[0]+=dx; outer[1]+=sdy; ho[0]+=dx*0.5; ho[1]+=sdy*0.5
        ny=outer[1]+sg*H*kH; dyi=ny-inner[1]
        inner[0]=outer[0]; inner[1]=ny; hi[0]+=dx*0.5; hi[1]+=dyi*0.6
    return GD.fmt(cs)

ACC = {'o':'òóôõöọỏốồổỗộơớờởỡợ','e':'èéêëẹẻẽếềểễệ','c':'ç','d':'đ','y':'ýỳỷỹỵÿ'}
def _bb(P): return (min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P))
def _accent(old_base, new_base, glyph):
    """thay phần chữ gốc trong glyph có dấu; dấu dời theo tâm chữ (sừng ơ: theo mép phải)"""
    ob=[_bb(P) for P in GD.polys(GD.parse(old_base))]
    cs=GD.parse(glyph); gb=[_bb(P) for P in GD.polys(cs)]
    base_i=[]; 
    for b in ob:
        m=sorted((sum(abs(u-v) for u,v in zip(b,g)),i) for i,g in enumerate(gb) if i not in base_i)
        if not m or m[0][0]>40: return None
        base_i.append(m[0][1])
    oa,obb=ink(old_base); na,nb=ink(new_base); dc=((na+nb)-(oa+obb))/2; dr=nb-obb
    new_cs=GD.parse(new_base); out=[]
    for i,c in enumerate(cs):
        if i in base_i: continue
        b=gb[i]; dx=dr if (b[0]>(oa+obb)/2 and b[1]>200 and b[3]<620) else dc
        seen=set()
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p)); p[0]+=dx
        out.append(c)
    return GD.fmt(new_cs+out)
def apply(O, TW, thin):
    """O: outlines (sau ghép). thin: {'Regular': t, 'Bold': t} nét mảnh cong (nối râu r)"""
    old={k:v for k,v in O.items()}
    R=build_weight(old,'Regular',thin['Regular']); B=build_weight(old,'Bold',thin['Bold'])
    bad=[]; done=[]
    for ch in R:
        if not GD.horn_compat(R[ch],B[ch]): bad.append(ch); continue
        O[f'{ch}-Regular']=R[ch]; O[f'{ch}-Bold']=B[ch]
        for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(R[ch],B[ch],t)
        done.append(ch)
    miss=[]
    for base,chars in ACC.items():
        if base not in done: continue
        for a in chars:
            if f'{a}-Regular' not in O: continue
            res={}
            for w in ['Regular','Bold']+list(TW):
                r_=_accent(old[f'{base}-{w}'],O[f'{base}-{w}'],old[f'{a}-{w}'])
                if r_ is None: break
                res[w]=r_
            else:
                O.update({f'{a}-{w}':v for w,v in res.items()}); continue
            fb={'ç':lambda d,w:c_term(widen_c(d,DW)),'đ':lambda d,w:widen_bowl(d,DW,-1)}.get(a)
            if a in 'ơớờởỡợ': fb=lambda d,w:widen_horn(d,old[f'o-{w}'],DW)
            if fb:
                rR=GD.smooth_nodes_a(fb(old[f'{a}-Regular'],'Regular')); rB=GD.smooth_nodes_a(fb(old[f'{a}-Bold'],'Bold'))
                if GD.horn_compat(rR,rB):
                    O[f'{a}-Regular']=rR; O[f'{a}-Bold']=rB
                    for w,t in TW.items(): O[f'{a}-{w}']=GD.lerp_d(rR,rB,t)
                    continue
            miss.append(a)
    return done,bad,miss


# ---------- G89b chân loe thân đứng dựng từ bản vẽ (a æ 1 4 7 …) không qua FLARE_KY: cao thêm FL_UP, giữ bề ngang ----------
FL_LINES = (0.0, 535.0, 700.0, 698.6, -201.0)
def stem_flare_up(d, k, thin_only=False):
    """chân loe: chuỗi 1–2 cung C từ mũi (trên đường chân / đỉnh) tới mép nét (đoạn L dài > 40, đứng hoặc chéo).
    Co giãn dọc quanh mũi × k; điểm nối J trượt theo mép nét; bề ngang loe giữ."""
    cs=GD.parse(d); n=0
    for c in cs:
        segs=[(kk,ps) for kk,ps in c if ps]; m=len(segs)
        st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]          # st[i] = điểm cuối seg i (seg 0 = M)
        used=set()
        for i in range(m):
            tip=st[i]
            if not any(abs(tip[1]-L)<0.6 for L in FL_LINES): continue
            for dr in (1,-1):
                chain=[]; j=i
                while True:
                    sj = j+1 if dr>0 else j
                    if sj<1 or sj>=m or segs[sj][0]!='C' or len(chain)>=2: break
                    chain.append(sj); j = j+1 if dr>0 else j-1
                if not chain: continue
                Jidx = j                                             # điểm cuối chuỗi
                nxt = Jidx+1 if dr>0 else Jidx
                if dr<0 and nxt==0 and segs[m-1][0]=='L' and math.dist(st[m-1],st[0])<0.01:
                    J=st[0]; q=st[m-2]
                else:
                    if nxt<1 or nxt>=m or segs[nxt][0]!='L': continue
                    J=st[Jidx]; q=st[nxt] if dr>0 else st[nxt-1]
                if math.dist(J,q)<40 or not (8<abs(J[1]-tip[1])<200) or abs(J[0]-tip[0])<4: continue
                if (q[1]-J[1])*(J[1]-tip[1])<=0 or abs(q[1]-J[1])<30: continue
                key=tuple(sorted(chain))
                if key in used: continue
                h=J[1]-tip[1]; kk_=k
                if callable(k):
                    yy=J[1]+20*(1 if q[1]>J[1] else -1); bb=(q[0]-J[0])/(q[1]-J[1]); xe=J[0]+bb*(yy-J[1])
                    sp=[s_ for s_ in spans(GD.fmt(cs),yy) if s_[0]-2<=xe<=s_[1]+2]
                    t_=(sp[0][1]-sp[0][0])*math.cos(math.atan(bb)) if sp else 0
                    kk_=k(abs(h),t_)
                    if kk_ is None: continue
                used.add(key)
                ty=tip[1]+h*kk_
                ux=(q[0]-J[0])/(q[1]-J[1]); Jx=J[0]+ux*(ty-J[1])
                dxJ=Jx-J[0]; pts=[]
                for sj in chain:
                    for p in segs[sj][1]:
                        if p is tip or any(p is x for x in pts): continue
                        pts.append(p)
                if not any(J is x for x in pts): pts.append(J)
                for p in pts:
                    fr=(p[1]-tip[1])/h
                    p[0]+=dxJ*fr; p[1]=tip[1]+(p[1]-tip[1])*kk_
                n+=1
    return GD.fmt(cs),n

G89B_CH = 'aàáảãạăằắẳẵặâầấẩẫậäåæ147₫™'      # chân loe dựng từ bản vẽ, không qua FLARE_KY (đo: không đổi khi FLARE_KY × 1.2)
def apply_g89b(O, k):
    n=0
    for key in list(O):
        ch=key.rsplit('-',1)[0]
        if ch in G89B_CH: O[key]=stem_flare_up(O[key],k)[0]; n+=1
    return n

# ---------- G90 chân loe nét mảnh chữ hoa = móc K X Y (designer 29/11 "chân loe A thấp so với Y", "MN nhỏ hơn các chân loe nét mỏng khác") ----------
G90_CH = 'AÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÄÅMNÑVW'
def apply_g90(O, TW, Hr, Hb):
    n=0
    for key in list(O):
        ch,w=key.rsplit('-',1)
        if ch not in G90_CH: continue
        tH = Hr if w=='Regular' else Hb if w=='Bold' else Hr+(Hb-Hr)*TW[w]
        O[key],m = stem_flare_up(O[key], lambda H,t: (tH/H if t<60 and 90<H<tH-0.5 else None))
        n+=m
    return n

# ---------- G91 R: bỏ chân loe nét xéo (designer 29/11 "Bỏ chân loe nét xéo R luôn") — loe ngoài + móc trong chân chéo → nhát cắt thẳng ----------
G91_CH = 'R'
def apply_g91(O, TW):
    """R: loe ngoài chân chéo → thẳng; móc trong = móc nét dày X (designer 29/11 "nét xéo dày của R nên có móc trong như X")"""
    n=0
    for key in list(O):
        ch,w=key.rsplit('-',1)
        if ch not in G91_CH: continue
        d=drop_collinear(straighten_outer(O[key],(0.0,))[0])
        # chân chéo dày bằng chân K (designer 29/11 "độ dày nét xéo dày R … bằng K"): giãn quanh trục nét, thân + bụng đứng yên
        tK=max(_sw(s_,150) for s_ in strokes(GD.parse(O[f'K-{w}'])) if abs(s_['b'])>0.05)
        S0=[s_ for s_ in strokes(GD.parse(d)) if abs(s_['b'])>0.05]
        if S0:
            leg=max(S0,key=_sw)
            def spec(S):
                for s_ in S:
                    if abs(s_['b'])<0.01: fixed(s_); continue
                    setD(s_,0,0,700,0)
                    if abs(s_['b']-leg['b'])<0.02: s_['r']*=tK/_sw(s_,150)
            stR=spans(d,200)[0][1]
            yj=max(p[1] for c_ in GD.parse(d) for _,ps in c_ for p in ps if p[1]<420 and p[0]>stR+20)   # nối chân – bụng
            d=remap(d,spec,keep=lambda p:p[0]<=stR+1 or p[1]>yj+1)[0]
        if w in ('Regular','Bold'): P=_lai(HOOK_REF[w]['X'],LAI_X,LAI_X)
        else:
            t=TW[w]; P={}
            for nm in ('thin','thick'):
                a,b=_lai(HOOK_REF['Regular']['X'],LAI_X,LAI_X)[nm],_lai(HOOK_REF['Bold']['X'],LAI_X,LAI_X)[nm]
                P[nm]={k_:a[k_]+(b[k_]-a[k_])*t for k_ in a}
        O[key]=GD.smooth_nodes_a(set_inner(d,P,(0.0,))[0]); n+=1
    return n

# ---------- G92 độ xoè chân loe nét mảnh chữ hoa = X (designer 29/11 "kiểm tra kích thước độ xoè của chân loe nét mỏng") ----------
def flare_spread(d, tgt, thin_max=60.0, Hmin=90.0):
    """chuỗi cung loe nét mảnh (như stem_flare_up): mũi dời ngang để khoảng mũi ↔ mép nét kéo dài = tgt; điểm trong chuỗi giãn ngang quanh mép nét"""
    cs=GD.parse(d); n=0; ref=GD.fmt(cs)
    for c in cs:
        segs=[(kk,ps) for kk,ps in c if ps]; m=len(segs)
        st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]
        for i in range(m):
            tip=st[i]
            if not any(abs(tip[1]-L)<0.6 for L in FL_LINES): continue
            for dr in (1,-1):
                chain=[]; j=i
                while True:
                    sj=j+1 if dr>0 else j
                    if sj<1 or sj>=m or segs[sj][0]!='C' or len(chain)>=2: break
                    chain.append(sj); j=j+1 if dr>0 else j-1
                if not chain: continue
                nxt=j+1 if dr>0 else j
                if dr<0 and nxt==0 and segs[m-1][0]=='L' and math.dist(st[m-1],st[0])<0.01:
                    J=st[0]; q=st[m-2]                                     # vòng qua điểm đầu đường viền
                else:
                    if nxt<1 or nxt>=m or segs[nxt][0]!='L': continue
                    J=st[j]; q=st[nxt] if dr>0 else st[nxt-1]
                if math.dist(J,q)<40 or not (Hmin<abs(J[1]-tip[1])<260) or abs(J[0]-tip[0])<4: continue
                if (q[1]-J[1])*(J[1]-tip[1])<=0 or abs(q[1]-J[1])<30: continue
                b=(q[0]-J[0])/(q[1]-J[1])
                yy=J[1]+20*(1 if q[1]>J[1] else -1); xe=J[0]+b*(yy-J[1])
                sp=[s_ for s_ in spans(ref,yy) if s_[0]-2<=xe<=s_[1]+2]
                t_=(sp[0][1]-sp[0][0])*math.cos(math.atan(b)) if sp else 0
                if not (0<t_<thin_max): continue
                xe0=J[0]+b*(tip[1]-J[1]); cur=tip[0]-xe0
                if abs(cur)<1: continue
                f=tgt/abs(cur); pts=[tip]
                for sj in chain:
                    for p in segs[sj][1]:
                        if p is J or any(p is x for x in pts): continue
                        pts.append(p)
                for p in pts:
                    xl_=J[0]+b*(p[1]-J[1]); p[0]=xl_+(p[0]-xl_)*f
                n+=1
    return GD.fmt(cs),n
def _chains(cs, ref, Hmin=8.0):
    """mọi chuỗi cung loe: (tip, J, b, điểm trong chuỗi, bề dày nét)"""
    out=[]
    for c in cs:
        segs=[(kk,ps) for kk,ps in c if ps]; m=len(segs)
        st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]
        for i in range(m):
            tip=st[i]
            if not any(abs(tip[1]-L)<0.6 for L in FL_LINES): continue
            for dr in (1,-1):
                chain=[]; j=i
                while True:
                    sj=j+1 if dr>0 else j
                    if sj<1 or sj>=m or segs[sj][0]!='C' or len(chain)>=2: break
                    chain.append(sj); j=j+1 if dr>0 else j-1
                if not chain: continue
                nxt=j+1 if dr>0 else j
                if dr<0 and nxt==0 and segs[m-1][0]=='L' and math.dist(st[m-1],st[0])<0.01:
                    J=st[0]; q=st[m-2]                                     # vòng qua điểm đầu đường viền
                else:
                    if nxt<1 or nxt>=m or segs[nxt][0]!='L': continue
                    J=st[j]; q=st[nxt] if dr>0 else st[nxt-1]
                if math.dist(J,q)<40 or not (Hmin<abs(J[1]-tip[1])<260) or abs(J[0]-tip[0])<4: continue
                if (q[1]-J[1])*(J[1]-tip[1])<=0 or abs(q[1]-J[1])<30: continue
                b=(q[0]-J[0])/(q[1]-J[1])
                yy=J[1]+20*(1 if q[1]>J[1] else -1); xe=J[0]+b*(yy-J[1])
                sp=[s_ for s_ in spans(ref,yy) if s_[0]-2<=xe<=s_[1]+2]
                t_=(sp[0][1]-sp[0][0])*math.cos(math.atan(b)) if sp else 0
                pts=[tip]
                for sj in chain:
                    for p in segs[sj][1]:
                        if p is J or any(p is x for x in pts): continue
                        pts.append(p)
                out.append(dict(tip=tip,J=J,b=b,pts=pts,t=t_))
    return out
def foot_total(d, tgt, thin_max=60.0):
    """G92: chân nét mảnh (đoạn L trên đường kẻ giữa hai mũi) — TỔNG bề ngang = tgt; hai bên loe giãn ngang cùng tỉ lệ quanh mép nét"""
    cs=GD.parse(d); ref=GD.fmt(cs); CH=_chains(cs,ref); n=0
    for c in cs:
        segs=[(k,ps) for k,ps in c if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]; m=len(segs)
        for i in range(1,m+1):
            k,ps=(segs[i] if i<m else ('L',[st[0]]))
            a=st[i-1]; bpt=ps[-1]
            if k!='L' or abs(a[1]-bpt[1])>0.6 or abs(a[0]-bpt[0])<40 or not any(abs(a[1]-L)<0.6 for L in FL_LINES): continue
            att=[ch for ch in CH if (ch['tip'] is a or ch['tip'] is bpt)]
            if not att or not all(0<ch['t']<thin_max for ch in att): continue
            W=abs(a[0]-bpt[0]); sp=[]
            for ch in att:
                J=ch['J']; xe0=J[0]+ch['b']*(ch['tip'][1]-J[1]); sp.append(abs(ch['tip'][0]-xe0))
            S=sum(sp)
            if S<1: continue
            vert=len(att)==2 and all(abs(ch['b'])<0.01 for ch in att)
            for ch,s0 in zip(att,sp):
                f=((tgt-(W-S))/2)/s0 if vert else 1+(tgt-W)/S      # thân đứng mảnh: hai bên xoè BẰNG NHAU
                J=ch['J']
                for p in ch['pts']:
                    xl_=J[0]+ch['b']*(p[1]-J[1]); p[0]=xl_+(p[0]-xl_)*f
            n+=1
    return GD.fmt(cs),n
G92_CH = 'AÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÄÅMNÑVW'
def apply_g92(O, TW, Xr, Xb):
    n=0
    for key in list(O):
        ch,w=key.rsplit('-',1)
        if ch not in G92_CH+'KYÝỲỶỸỴŸ': continue                    # + Y có dấu (đồng bộ chữ ghép)
        t=Xr if w=='Regular' else Xb if w=='Bold' else Xr+(Xb-Xr)*TW[w]
        O[key],m=foot_total(O[key],t); n+=m
    return n

# ---------- G95 số 7: thanh trên + móc về đúng đỉnh 700 như T (designer 29/11 "móc trên của thanh ngang số 7 chưa bằng của T") ----------
def seven_top(d, top=700.0):
    cs=GD.parse(d); P=[p for c in cs for _,ps in c for p in ps]; t0=max(p[1] for p in P); dy=top-t0
    if abs(dy)<0.05: return d,0.0
    seen=set()
    for p in P:
        if id(p) in seen: continue
        seen.add(id(p))
        if p[1]>520: p[1]+=dy                                     # thanh + móc + góc trên nét chéo
    return GD.fmt(cs),dy
def apply_g95(O):
    out={}
    for key in list(O):
        if key.rsplit('-',1)[0]=='7': O[key],out[key.rsplit('-',1)[1]]=seven_top(O[key])
    return {k:round(v,2) for k,v in out.items()}

# ---------- G96 L: thêm móc trong đỉnh thân = móc trong đỉnh thân I cùng weight (designer 29/11 "L loe trên thiếu móc trong") ----------
def l_top_inner(dL, dI, top=700.0):
    cI=GD.parse(dI)[0]; sI=[(k,ps) for k,ps in cI if ps]; stI=[sI[0][1][0]]+[ps[-1] for _,ps in sI[1:]]
    xs=sorted({round(p[0],2) for p in stI}); 
    # móc trong phải: C từ mũi (x lớn nhất trên đỉnh) xuống mép phải thân
    fl=None
    for i in range(1,len(sI)):
        k,ps=sI[i]
        if k=='C' and abs(stI[i-1][1]-top)<0.6 and stI[i-1][0]>ps[2][0]+5 and ps[2][1]<top-20: fl=(stI[i-1],ps); break
    if not fl: return dL,False
    tip,(h1,h2,J)=fl; xs_=J[0]
    cs=GD.parse(dL); c=cs[0]
    for j,(k,ps) in enumerate(c):
        if k=='L' and ps and abs(ps[0][0]-xs_)<0.6 and abs(ps[0][1]-top)<0.6:
            nxt=c[j+1] if j+1<len(c) else None
            if nxt and nxt[0]=='L' and abs(nxt[1][0][0]-xs_)<0.6 and nxt[1][0][1]<J[1]:
                c[j:j+1]=[('L',[[tip[0],tip[1]]]),('C',[[h1[0],h1[1]],[h2[0],h2[1]],[J[0],J[1]]])]
                return GD.fmt(cs),True
    return dL,False
def apply_g96(O):
    n=0
    for key in list(O):
        ch,w=key.rsplit('-',1)
        if ch=='L' and f'I-{w}' in O:
            O[key],ok=l_top_inner(O[key],O[f'I-{w}']); n+=ok
    return n

# ---------- G98 R dựng trên B (designer 29/11 "build lại thử chữ R từ chữ B để thân hẹp lại", "dựng trên B thì bụng trên phải bằng bụng trên B"):
# bụng ngoài + lòng R = bụng trên B (đảo chiều về cấu trúc R), thanh dưới bụng theo đáy lòng B (giữ bề dày thanh),
# chân chéo dời ngang nguyên khối để mép ngoài qua eo B (giữ độ nghiêng, bề dày = K, móc trong) ----------
def r_on_b(dR, dB):
    csR=GD.parse(dR); csB=GD.parse(dB)
    o=max(csR,key=len); cR=[c for c in csR if c is not o][0]
    oB=max(csB,key=len)
    # bụng trên B: hai cung từ đỉnh (M) tới eo
    assert oB[1][0]=='C' and oB[2][0]=='C'
    top=oB[0][1][0]; c1=oB[1][1]; c2=oB[2][1]; waist=c2[2]
    # lòng trên B = contour lòng có y lớn
    cBs=[c for c in csB if c is not oB]; cBu=max(cBs,key=lambda c:min(p[1] for _,ps in c for p in ps if ps))
    segs=[(k,ps) for k,ps in o if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]
    stemR=segs[7][1][0][0]; ybar_old=segs[7][1][0][1]
    # lòng R cũ: đáy lòng (y nhỏ nhất) → bề dày thanh
    ycR=min(p[1] for _,ps in cR for p in ps if ps); barT=ycR-ybar_old
    ycB=min(p[1] for _,ps in cBu for p in ps if ps); ybar=ycB-barT
    # chân: mép ngoài cũ (seg 11 điểm → seg 12 điểm), dời ngang để qua eo B
    F=segs[11][1][0]; J=segs[12][1][0]; b=(J[0]-F[0])/(J[1]-F[1])
    xo=lambda y: F[0]+b*(y-F[1]); D=waist[0]-xo(waist[1])
    seen=set()
    for i in range(8,12):                                      # góc thanh, mép trong, móc, chân
        for p in segs[i][1]:
            if id(p) not in seen: seen.add(id(p)); p[0]+=D
    corner=segs[8][1][0]; H=segs[9][1][0]; bi=(H[0]-corner[0])/(H[1]-corner[1])
    corner[0]=corner[0]+bi*(ybar-corner[1]); corner[1]=ybar
    segs[7][1][0][1]=ybar
    J[0],J[1]=waist[0],waist[1]
    # bụng ngoài = bụng trên B (đảo chiều): eo → … → đỉnh
    segs[13][1][0][:]=c2[1]; segs[13][1][1][:]=c2[0]; segs[13][1][2][:]=c1[2]
    segs[14][1][0][:]=c1[1]; segs[14][1][1][:]=c1[0]; segs[14][1][2][:]=top
    segs[0][1][0][:]=top
    # lòng = lòng trên B (đảo chiều về cấu trúc lòng R: M đáy-trái, L lên, C, C)
    sB=[(k,ps) for k,ps in cBu if ps]; stB=[sB[0][1][0]]+[ps[-1] for _,ps in sB[1:]]
    # B: M(bl) C→(r) C→(tl) L(bl)  |  R: M(bl) L(tl) C→(r) C→(bl)
    bl=sB[0][1][0]; C1=sB[1][1]; C2=sB[2][1]; tl=C2[2]
    sR=[(k,ps) for k,ps in cR if ps]
    sR[0][1][0][:]=bl; sR[1][1][0][:]=tl
    sR[2][1][0][:]=C2[1]; sR[2][1][1][:]=C2[0]; sR[2][1][2][:]=C1[2]
    sR[3][1][0][:]=C1[1]; sR[3][1][1][:]=C1[0]; sR[3][1][2][:]=bl
    return GD.fmt(csR),dict(ybar=round(ybar,2),D=round(D,1),waist=waist)

def apply_g98(O, TW):
    rr={w:r_on_b(O[f'R-{w}'],O[f'B-{w}'])[0] for w in ('Regular','Bold')}
    if not GD.horn_compat(rr['Regular'],rr['Bold']): return False
    for w in ('Regular','Bold'): O[f'R-{w}']=rr[w]
    for w,t in TW.items(): O[f'R-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
    return True

# ---------- G100 W dựng từ w (designer 29/11 "W nên dựng giống w, ở giữa chỉ có 1 thanh", "không nét mảnh dư ở trên"):
# w mới phóng cao chữ hoa (×700/535), ngang về bề ngang W cũ; bề dày nét = nét dày / mảnh X; móc đầu nét trên = X (mặt ngoài thẳng) ----------
def w_to_W(dw, dW_old, dX, PX):
    a,b=ink(dW_old); a2,b2=ink(dw); sy=700.0/535.0; sx=(b-a)/(b2-a2)
    cs=GD.parse(dw); seen=set()
    for c in cs:
        for _,ps in c:
            for p in ps:
                if id(p) not in seen: seen.add(id(p)); p[0]=a+(p[0]-a2)*sx; p[1]=p[1]*sy
    d=GD.fmt(cs); ref=_ref_w(dX)
    def spec(S):
        for s_ in S:
            setD(s_,0,0,700,0); cur=_sw(s_,300); tgt=ref[0] if cur<70 else ref[1]
            s_['r']*=tgt/cur
    d=remap(d,spec)[0]
    xa,xb=ink(d)
    return GD.smooth_nodes_a(set_inner(d,PX,(700.0,),skip=lambda f:abs(f['T'][0]-(xa+xb)/2)<150)[0])
def apply_g100(O, TW):
    rr={}
    for w in ('Regular','Bold'):
        rr[w]=w_to_W(O[f'w-{w}'],O[f'W-{w}'],O[f'X-{w}'],_lai(HOOK_REF[w]['X'],LAI_X,LAI_X))
    if not GD.horn_compat(rr['Regular'],rr['Bold']): return False
    for w in ('Regular','Bold'): O[f'W-{w}']=rr[w]
    for w,t in TW.items(): O[f'W-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
    return True

# ---------- G101 chân móc A V kiểu X (designer 29/11 "chân móc chữ V và A làm giống X", "dựng rồi nối thanh ngang vào"):
# V: mặt ngoài đầu nét thẳng, móc trong = móc X; A: mặt ngoài chân thẳng, móc trong = móc X đủ cao, cắt ở đáy thanh ngang ----------
def _PX(w): return _lai(HOOK_REF[w]['X'],LAI_X,LAI_X)
def v_x(d,w):
    d=drop_collinear(straighten_outer(d,(700.0,))[0])
    return GD.smooth_nodes_a(set_inner(d,_PX(w),(700.0,))[0])
def _bz(p0,p1,p2,p3,t):
    u=1-t; return (u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])
def _split(p0,p1,p2,p3,t):
    L=lambda a,b:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    a=L(p0,p1); b=L(p1,p2); c=L(p2,p3); d=L(a,b); e=L(b,c); f=L(d,e)
    return a,d,f
def _t_at_y(P,y):
    lo,hi=0.0,1.0
    for _ in range(50):
        m=(lo+hi)/2
        if _bz(*P,m)[1]<y: lo=m
        else: hi=m
    return lo
def a_x2(d,w):
    """A: móc trong chân = móc X đủ cao (dựng như chân rời), cắt ở đáy thanh ngang (= nối thanh vào)"""
    d=drop_collinear(straighten_outer(d,(0.0,))[0])
    cs=GD.parse(d); _bb=lambda c:(lambda P:(max(p[0] for p in P)-min(p[0] for p in P))*(max(p[1] for p in P)-min(p[1] for p in P)))(GD.polys([c])[0])
    o=max(cs,key=_bb); cnt=[c for c in cs if c is not o and min(p[1] for p in GD.polys([c])[0])>100 and max(p[1] for p in GD.polys([c])[0])<700][0]   # lòng tam giác A (không phải dấu)
    P=_PX(w)
    cp=[ps[-1] for _,ps in cnt if ps][:3]
    apex=max(cp,key=lambda p:p[1]); base=sorted([p for p in cp if p is not apex],key=lambda p:p[0])
    segs=[(k,ps) for k,ps in o if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]
    # đáy thanh: đoạn L ngang dài trong A
    yb=[st[i-1][1] for i in range(1,len(segs)) if segs[i][0]=='L' and abs(st[i-1][1]-segs[i][1][0][1])<0.3 and st[i-1][1]>50 and abs(st[i-1][0]-segs[i][1][0][0])>100][0]
    for i in range(1,len(segs)):
        k,ps=segs[i]
        if k!='C': continue
        a,b=st[i-1],ps[2]
        if abs(a[1])<0.6 and 100<b[1]<=yb+0.5: T,J,rev=a,b,False
        elif abs(b[1])<0.6 and 100<a[1]<=yb+0.5: T,J,rev=b,a,True
        else: continue
        right=T[0]>apex[0]; bp=base[1] if right else base[0]
        ux,uy=apex[0]-bp[0],apex[1]-bp[1]; L=math.hypot(ux,uy); ux,uy=ux/L,uy/L
        q=P['thick'] if right else P['thin']; H=q['H']
        bx=ux/uy
        # mép trong chân kéo dài (qua bp, hướng u)
        xe=lambda y: bp[0]+bx*(y-bp[1])
        Jf=(xe(H),H); sx=1 if T[0]>=xe(0) else -1
        Tn=(xe(0)+sx*q['off']*H,0.0)
        hJ=(Jf[0]-ux*q['lJ']*H,Jf[1]-uy*q['lJ']*H)
        e=(sx*math.cos(q['ang']),-math.sin(q['ang'])); hT=(Tn[0]-e[0]*q['lT']*H,Tn[1]-e[1]*q['lT']*H)
        yc=J[1]                                   # cắt tại điểm nối hiện có (đáy thanh / sát đáy thanh)
        t=_t_at_y((Tn,hT,hJ,Jf),yc); a1,d1,f1=_split(Tn,hT,hJ,Jf,t)
        T[0],T[1]=Tn; J[0],J[1]=f1
        if not rev: ps[0][:]=a1; ps[1][:]=d1
        else: ps[1][:]=a1; ps[0][:]=d1
        # góc thanh (nếu J không nằm trên đáy thanh): điểm trước/sau J trên đáy thanh dời theo đường móc
        if yc<yb-0.5:
            tb=_t_at_y((Tn,hT,hJ,Jf),yb); pb=_bz(Tn,hT,hJ,Jf,tb)
            nb=st[i-2] if rev else (segs[i+1][1][0] if i+1<len(segs) else None)
            if nb is not None and abs(nb[1]-yb)<0.5: nb[0]=pb[0]
    return GD.smooth_nodes_a(GD.fmt(cs))

G101_A = 'AÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÄÅ'
def apply_g101(O, TW):
    done=[]
    for ch in 'V'+G101_A:
        if f'{ch}-Regular' not in O: continue
        f=v_x if ch=='V' else a_x2
        rr={w:drop_collinear(f(O[f'{ch}-{w}'],w)) for w in ('Regular','Bold')}
        if not GD.horn_compat(rr['Regular'],rr['Bold']): continue
        for w in ('Regular','Bold'): O[f'{ch}-{w}']=rr[w]
        for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
        done.append(ch)
    return ''.join(done)

# ---------- G102 glyph dựng từ o e c p (designer 29/11 "các glyph dựng từ p d q / o e / ae update cùng đợt chỉnh size chưa"):
# ø ð = o, œ = o + e, æ = a + e (chỉ phần e), ¢ = c: dời ngang từng khúc theo lòng (nét đứng hai bên giữ dày, lòng giãn DW); þ = p (widen_bowl) ----------
def _counters(d):
    cs=GD.parse(d); P=GD.polys(cs); bb=[(min(p[0] for p in Q),max(p[0] for p in Q),min(p[1] for p in Q),max(p[1] for p in Q)) for Q in P]
    o=max(range(len(P)),key=lambda i:(bb[i][1]-bb[i][0])*(bb[i][3]-bb[i][2]))
    return [b for i,b in enumerate(bb) if i!=o]
def pw_shift(d, knots):
    """dời ngang: x' = x + nội suy tuyến tính theo knots [(x, dx)…], ngoài khoảng giữ dx đầu / cuối"""
    xs=[k[0] for k in knots]; ds=[k[1] for k in knots]
    def f(x):
        if x<=xs[0]: return ds[0]
        if x>=xs[-1]: return ds[-1]
        for i in range(len(xs)-1):
            if xs[i]<=x<=xs[i+1]: return ds[i]+(ds[i+1]-ds[i])*(x-xs[i])/(xs[i+1]-xs[i])
    cs=GD.parse(d); seen=set()
    for c in cs:
        for _,ps in c:
            for p in ps:
                if id(p) not in seen: seen.add(id(p)); p[0]+=f(p[0])
    return GD.fmt(cs)
def g102_one(ch, d):
    h=DW/2
    if ch=='þ': return widen_bowl(d,DW,1)
    C=sorted(_counters(d),key=lambda b:b[0])
    if ch in 'øð':
        a=min(b[0] for b in C); b_=max(b[1] for b in C); return pw_shift(d,[(a,-h),(b_,h)])
    if ch=='œ':
        o_,e_=C[0],C[-1]; return pw_shift(d,[(o_[0],-h),(max(b[1] for b in C[:-1]),h),(e_[0],h),(e_[1],h+DW)])
    if ch=='æ':
        e_=C[-1]; return pw_shift(d,[(e_[0],0.0),(e_[1],DW)])
    if ch=='¢':
        sp=GD._hspans(d,270.0); xL=sp[0][1]; xR=max(p[0] for Q in GD.polys(GD.parse(d)) for p in Q)
        P0=[p for Q in GD.polys(GD.parse(d)) for p in Q]; xb=sorted({round(p[0],2) for p in P0 if p[1]>560}); w0=xb[-1]-xb[0]
        d=c_term(pw_shift(d,[(xL,-h),(xR-1,h)]))                    # + nhát cắt đầu nét như c (G93)
        # gạch dọc ngay giữa chữ (designer 29/11 "00A2 sao gạch dọc lại không ngay giữa"), giữ bề dày gạch
        cs=GD.parse(d); P1=[p for c in cs for _,ps in c for p in ps]
        top=[p[0] for p in P1 if p[1]>560]; xl,xr=min(top),max(top)
        # trục vòng c: x của điểm đỉnh vòng (điểm cao nhất ngoài gạch, y ≥ 540)
        ring=[p for p in P1 if 530<p[1]<560 and not (xl-0.6<p[0]<xr+0.6)]
        cx=max(ring,key=lambda p:p[1])[0] if ring else (lambda a_,b_:(a_+b_)/2)(*ink(d))
        seen=set()
        for p in P1:
            if id(p) in seen: continue
            seen.add(id(p))
            if abs(p[0]-xl)<0.6: p[0]=cx-w0/2
            elif abs(p[0]-xr)<0.6: p[0]=cx+w0/2
        return GD.fmt(cs)
    return d
def apply_g102(O, TW):
    done=[]
    for ch in 'øðœæ¢þ':
        if f'{ch}-Regular' not in O: continue
        rr={w:GD.smooth_nodes_a(g102_one(ch,O[f'{ch}-{w}'])) for w in ('Regular','Bold')}
        if not GD.horn_compat(rr['Regular'],rr['Bold']): continue
        for w in ('Regular','Bold'): O[f'{ch}-{w}']=rr[w]
        for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
        done.append(ch)
    return ''.join(done)

# ---------- G102b ¢ = c mới ∪ gạch dọc ngay trục vòng c (designer 29/11 "vẫn chưa ngay giữa c"): trục = x đỉnh vòng c; gạch giữ bề dày, đầu trên / dưới như bản vẽ ----------
def cent_from_c(dold, dc):
    P0=[p for Q in GD.polys(GD.parse(dold)) for p in Q]
    xb=sorted({round(p[0],2) for p in P0 if p[1]>560}); w0=xb[-1]-xb[0]
    y1=max(p[1] for p in P0); y0=min(p[1] for p in P0)
    Pc=[p for Q in GD.polys(GD.parse(dc)) for p in Q]; top=max(Pc,key=lambda p:p[1]); cx=top[0]
    bar=GD.pathops.Path(); bar.moveTo(cx-w0/2,y0); bar.lineTo(cx+w0/2,y0); bar.lineTo(cx+w0/2,y1); bar.lineTo(cx-w0/2,y1); bar.close()
    out=GD._op(GD._pp(dc),bar,GD.pathops.PathOp.UNION); out.convertConicsToQuads()
    return GD._pd(out)
def apply_g102b(O, TW):
    rr={w:cent_from_c(O[f'¢-{w}'],O[f'c-{w}']) for w in ('Regular','Bold')}
    if not GD.horn_compat(rr['Regular'],rr['Bold']): return False
    for w in ('Regular','Bold'): O[f'¢-{w}']=rr[w]
    for w,t in TW.items(): O[f'¢-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
    return True

# ---------- G103 Æ theo A (designer 29/11 "kiểm tra các chữ ghép hoa đã đồng bộ với nguyên bản chưa"): chân trái (phần A) mặt ngoài thẳng,
# móc trong = móc nét mảnh X đủ cao cắt ở đáy thanh, tổng bề ngang chân = chân nét mảnh X ----------
def ae_x(d,w):
    P=_lai(HOOK_REF[w]['X'],LAI_X,LAI_X)['thin']
    cs=GD.parse(d); o=cs[0]; segs=[(k,ps) for k,ps in o if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]
    # loe ngoài: L (đỉnh) → J_o, C → mũi ngoài (y=0)
    for i in range(1,len(segs)):
        k,ps=segs[i]
        if k=='C' and abs(ps[2][1])<0.6 and st[i-1][1]>20 and segs[i-1][0]=='L':
            Jo=st[i-1]; top=st[i-2]; b=(Jo[0]-top[0])/(Jo[1]-top[1]); tip=ps[2]
            x0=Jo[0]+b*(0-Jo[1]); tip[0]=x0
            segs[i]=('L',[tip]); o[[j for j,(kk,pp) in enumerate(o) if pp is ps][0]]=('L',[tip]); break
    cs2=GD.parse(drop_collinear(GD.fmt(cs))); o=cs2[0]; segs=[(k,ps) for k,ps in o if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]
    # móc trong: mũi T (y=0) → C → J → L → góc thanh (y = đáy thanh)
    for i in range(1,len(segs)-1):
        k,ps=segs[i]
        if k=='C' and abs(st[i-1][1])<0.6 and 30<ps[2][1]<140 and segs[i+1][0]=='L':
            T=st[i-1]; J=ps[2]; corner=segs[i+1][1][0]; yb=corner[1]
            ux,uy=corner[0]-J[0],corner[1]-J[1]; L=math.hypot(ux,uy); ux,uy=ux/L,uy/L
            bx=ux/uy; xe=lambda y: J[0]+bx*(y-J[1]); H=P['H']
            Jf=(xe(H),H); sx=1 if T[0]>=xe(0) else -1
            Tn=(xe(0)+sx*P['off']*H,0.0)
            hJ=(Jf[0]-ux*P['lJ']*H,Jf[1]-uy*P['lJ']*H)
            e=(sx*math.cos(P['ang']),-math.sin(P['ang'])); hT=(Tn[0]-e[0]*P['lT']*H,Tn[1]-e[1]*P['lT']*H)
            t=_t_at_y((Tn,hT,hJ,Jf),yb-4); a1,d1,f1=_split(Tn,hT,hJ,Jf,t)
            tb=_t_at_y((Tn,hT,hJ,Jf),yb); pb=_bz(Tn,hT,hJ,Jf,tb)
            T[0],T[1]=Tn; ps[0][:]=a1; ps[1][:]=d1; ps[2][:]=f1; corner[0]=pb[0]
            break
    return GD.smooth_nodes_a(GD.fmt(cs2))

def ae_total(d, tgt):
    """tổng bề ngang chân trái Æ = tgt: giãn ngang móc trong (mũi + tay nắm) quanh mép trong"""
    cs=GD.parse(d); o=cs[0]; segs=[(k,ps) for k,ps in o if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]
    for i in range(1,len(segs)-1):
        k,ps=segs[i]
        if k=='C' and abs(st[i-1][1])<0.6 and 100<ps[2][1]<200 and segs[i-1][0]=='L' and abs(segs[i-1][1][0][1])<0.6:
            T=st[i-1]; Lo=st[i-2]                                   # mũi ngoài (điểm trước đoạn đáy)
            J=ps[2]; corner=segs[i+1][1][0]; bx=(corner[0]-J[0])/(corner[1]-J[1]); xe=lambda y: J[0]+bx*(y-J[1])
            W=abs(T[0]-Lo[0]); s=T[0]-xe(0); s2=s+(tgt-W)*(1 if T[0]>Lo[0] else -1); f=s2/s
            for p in (T,ps[0],ps[1]):
                xl=xe(p[1]); p[0]=xl+(p[0]-xl)*f
            break
    return GD.fmt(cs)

def apply_g103(O, TW, tR=150.6, tB=172.8):
    if 'Æ-Regular' not in O: return False
    rr={w:GD.smooth_nodes_a(ae_total(ae_x(ae_shear2(O[f'Æ-{w}'],AE_SLANT),w),tR if w=='Regular' else tB)) for w in ('Regular','Bold')}
    if not GD.horn_compat(rr['Regular'],rr['Bold']): return False
    for w in ('Regular','Bold'): O[f'Æ-{w}']=rr[w]
    for w,t in TW.items(): O[f'Æ-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
    return True

# ---------- G103b tổng bề ngang chân nét mảnh A / Æ (chân trái) = chân nét mảnh X: móc trong nối đáy thanh qua đoạn ngắn → G92 bỏ sót ----------
def left_foot_total(d, tgt):
    cs=GD.parse(d); o=max(cs,key=lambda c:(lambda P:(max(p[0] for p in P)-min(p[0] for p in P))*(max(p[1] for p in P)-min(p[1] for p in P)))(GD.polys([c])[0]))
    segs=[(k,ps) for k,ps in o if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]; m=len(segs)
    feetL=[]
    for i in range(1,m):
        k,ps=segs[i]; a=st[i-1]; b=ps[-1]
        if k=='L' and abs(a[1])<0.6 and abs(b[1])<0.6 and abs(a[0]-b[0])>40: feetL.append((min(a[0],b[0]),i))
    if not feetL: return d
    _,i=min(feetL)                                                   # chân trái nhất
    a=st[i-1]; b=segs[i][1][0]
    # đầu nào nối cung móc (C đi lên tới 100<y<200)?
    hook=None
    if i+1<m and segs[i+1][0]=='C' and 100<segs[i+1][1][2][1]<200: hook=(b,segs[i+1][1],False,a)
    elif segs[i-1][0]=='C' and 100<st[i-2][1]<200: hook=(a,segs[i-1][1],True,b)
    if not hook: return d
    T,ps,rev,Lo=hook
    J=ps[2] if not rev else st[i-2]
    hT,hJ=(ps[0],ps[1]) if not rev else (ps[1],ps[0])
    # mép trong: đoạn kế J (đi lên góc thanh)
    if not rev: nxt=segs[i+2][1][0] if i+2<m else None
    else: nxt=st[i-3] if i>=3 else None
    if nxt is None or abs(nxt[1]-J[1])<1: return d
    bx=(nxt[0]-J[0])/(nxt[1]-J[1]); xe=lambda y: J[0]+bx*(y-J[1])
    W=abs(T[0]-Lo[0]); s=T[0]-xe(0)
    if abs(s)<1: return d
    s2=s+(tgt-W)*(1 if T[0]>Lo[0] else -1); f=s2/s
    for p in (T,hT,hJ):
        xl=xe(p[1]); p[0]=xl+(p[0]-xl)*f
    return GD.fmt(cs)
def apply_g103b(O, TW, tR=150.6, tB=172.8):
    done=[]
    for ch in G101_A+'Æ':
        if f'{ch}-Regular' not in O: continue
        rr={w:GD.smooth_nodes_a(left_foot_total(O[f'{ch}-{w}'],tR if w=='Regular' else tB)) for w in ('Regular','Bold')}
        if not GD.horn_compat(rr['Regular'],rr['Bold']): continue
        for w in ('Regular','Bold'): O[f'{ch}-{w}']=rr[w]
        for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
        done.append(ch)
    return ''.join(done)

# ---------- G104 móc đuôi ç Ç ̧ thay bằng dấu hỏi (designer 29/11 "00E7 móc đuôi thay bằng dấu hỏi", "thay cho các glyph có đuôi tương tự"):
# dấu hỏi (̉ cùng weight) lật dọc — chân nối vào đáy vòng c / C (chồng 14), vòng cong ở dưới ----------
def hook_under(h, base=None, top=None, cx=None, ov=14.0):
    H=[p for Q in GD.polys(GD.parse(h)) for p in Q]; y0=min(p[1] for p in H)
    bot=[p[0] for p in H if abs(p[1]-y0)<0.5]; scx=(min(bot)+max(bot))/2
    if base is not None:
        P=[p for Q in GD.polys(GD.parse(base)) for p in Q]; yb=min(p[1] for p in P)
        cx=min((p for p in P if p[1]<yb+1),key=lambda p:p[1])[0]; ya=yb+ov
    else: ya=top
    cs=GD.parse(h); seen=set()
    for c in cs:
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p)); x,y=p; p[0]=cx+(x-scx); p[1]=ya-(y-y0)
    hk=GD.fmt(cs)
    if base is None:
        out=GD._op(GD._pp(hk),GD.pathops.Path(),GD.pathops.PathOp.UNION)
    else:
        out=GD._op(GD._pp(base),GD._pp(hk),GD.pathops.PathOp.UNION)
    out.convertConicsToQuads(); return GD._pd(out)
def apply_g104(O, TW):
    done=[]
    for ch,b in (('ç','c'),('Ç','C'),('\u0327',None)):
        if f'{ch}-Regular' not in O: continue
        if b: rr={w:hook_under(O[f'\u0309-{w}'],base=O[f'{b}-{w}']) for w in ('Regular','Bold')}
        else:
            rr={}
            for w in ('Regular','Bold'):
                P=[p for Q in GD.polys(GD.parse(O[f'{ch}-{w}'])) for p in Q]; tp=max(p[1] for p in P)
                st=[p[0] for p in P if abs(p[1]-tp)<0.5]; rr[w]=hook_under(O[f'\u0309-{w}'],top=tp,cx=(min(st)+max(st))/2)
        if not GD.horn_compat(rr['Regular'],rr['Bold']): print('G104 lệch R/B:',ch); continue
        for w in ('Regular','Bold'): O[f'{ch}-{w}']=rr[w]
        for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
        done.append(ch)
    return ''.join(done)

# ---------- G105 Œ = D lật ngang ∪ E (designer 29/11 "Œ nên dùng ghép với chữ D lật ngang") · Æ phần A nghiêng thêm AE_SLANT (designer chọn +80; thân E + loe chân thân E đứng yên) ----------
AE_SLANT = 80.0
def _tf(d,f):
    cs=GD.parse(d); seen=set()
    for c in cs:
        for _,ps in c:
            for p in ps:
                if id(p) not in seen: seen.add(id(p)); p[0],p[1]=f(p[0],p[1])
    return cs
def oe_from_D(dD, dE):
    PD=[p for Q in GD.polys(GD.parse(dD)) for p in Q]; xr=max(p[0] for p in PD)
    sp=GD._hspans(dD,350.0); stl,str_=sp[0]
    csD=_tf(dD,lambda x,y:(xr-x,y))
    spE=GD._hspans(dE,500.0); el=spE[0][0]; dx=(xr-str_)-el
    csE=_tf(dE,lambda x,y:(x+dx,y))
    out=GD._op(GD._pp(GD.fmt(csD)),GD._pp(GD.fmt(csE)),GD.pathops.PathOp.UNION); out.convertConicsToQuads()
    return GD._pd(out)
def ae_shear2(d, D):
    # mép trái thân E: nhỏ nhất của mép trên / dưới thanh (trên 333.6, dưới 332.6) − 1 — mọi điểm thân E đứng yên
    xs=[]
    for y in (100.0,500.0):
        sp=GD._hspans(d,y); xs.append([s for s in sp if s[1]-s[0]>60][-1][0])
    xstem=min(xs)-1.0
    cs=GD.parse(d); seen=set(); moved=set()
    for c in cs:
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p))
                if p[0]<xstem-0.5 and not (p[1]<165 and p[0]>xstem-70): p[0]-=D*(1-p[1]/700.0); moved.add(id(p))   # loe chân thân E đứng yên
    # lòng tam giác (contour nhỏ): đỉnh nằm trên thân E (không dời) kề đỉnh đã dời → trượt dọc thân tới giao mép chéo mới
    for c in cs[1:]:
        segs=[(k,ps) for k,ps in c if ps]; st=[ps[-1] for _,ps in segs]; n=len(st)
        for i,p in enumerate(st):
            if id(p) in moved: continue
            a=st[i-1]; b=st[i-2]
            if id(a) in moved and id(b) in moved and abs(a[1]-b[1])>50 and p[1]>a[1]+5:
                k=(a[0]-b[0])/(a[1]-b[1])
                if abs(k)>1e-6: p[1]=a[1]+(p[0]-a[0])/k
    return GD.fmt(cs)

def apply_g105(O, TW):
    rr={w:oe_from_D(O[f'D-{w}'],O[f'E-{w}']) for w in ('Regular','Bold')}
    if not GD.horn_compat(rr['Regular'],rr['Bold']): return False
    for w in ('Regular','Bold'): O[f'Œ-{w}']=rr[w]
    for w,t in TW.items(): O[f'Œ-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
    return True

# ---------- G106 V rộng = A ở mọi weight (designer 29/11 "cứ set V = A ở mọi weight") — xoay hai nét quanh đỉnh dưới (giữ bề dày, móc theo) ----------
def apply_g106(O, TW):
    rr={}
    for w in ('Regular','Bold'):
        a,b=ink(O[f'A-{w}']); d=O[f'V-{w}']
        for _ in range(4):
            va,vb=ink(d); h=((b-a)-(vb-va))/2
            if abs(h)<0.3: break
            d=remap(d,_sp_v(h,700.0))[0]
        rr[w]=GD.smooth_nodes_a(d)
    if not GD.horn_compat(rr['Regular'],rr['Bold']): return False
    for w in ('Regular','Bold'): O[f'V-{w}']=rr[w]
    for w,t in TW.items(): O[f'V-{w}']=GD.lerp_d(rr['Regular'],rr['Bold'],t)
    return {w:round(ink(rr[w])[1]-ink(rr[w])[0]) for w in rr}

# ---------- G107 s š Bold: cung uốn ngược trong 1 đoạn (gợn — designer 29/11 "s thường glyph bị gợn") → tay nắm theo giao tiếp tuyến;
# đoạn kết thúc ở góc nhát cắt lấy hướng cuối theo Regular. Regular giữ, Medium / SemiBold nội suy ----------
def infl(d, minlen=25.0, mag=0.15):
    """cung C có điểm uốn rõ: độ cong đổi dấu, và phần ngược chiều đáng kể"""
    out=[]
    for ci,c in enumerate(GD.parse(d)):
        segs=[(k,ps) for k,ps in c if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]
        for i in range(1,len(segs)):
            k,ps=segs[i]
            if k!='C': continue
            p0=st[i-1]; p1,p2,p3=ps
            L=((p3[0]-p0[0])**2+(p3[1]-p0[1])**2)**.5
            if L<minlen: continue
            sg=[]
            for j in range(1,60):
                t=j/60
                dx=3*(1-t)**2*(p1[0]-p0[0])+6*(1-t)*t*(p2[0]-p1[0])+3*t*t*(p3[0]-p2[0])
                dy=3*(1-t)**2*(p1[1]-p0[1])+6*(1-t)*t*(p2[1]-p1[1])+3*t*t*(p3[1]-p2[1])
                ddx=6*(1-t)*(p2[0]-2*p1[0]+p0[0])+6*t*(p3[0]-2*p2[0]+p1[0])
                ddy=6*(1-t)*(p2[1]-2*p1[1]+p0[1])+6*t*(p3[1]-2*p2[1]+p1[1])
                sp=(dx*dx+dy*dy)**1.5 or 1; sg.append((dx*ddy-dy*ddx)/sp)
            pos=sum(v for v in sg if v>0); neg=-sum(v for v in sg if v<0)
            if pos>0 and neg>0 and min(pos,neg)/max(pos,neg)>mag: out.append((ci,i,[round(v) for v in p0],[round(v) for v in p3],round(min(pos,neg)/max(pos,neg),2)))
    return out

def unfold(d, ci_only=0, mag=0.15, ref=None):
    """cung C có điểm uốn → tay nắm theo giao hai tiếp tuyến đầu / cuối (2/3), tiếp tuyến lấy từ đoạn kề (giữ liền mạch)"""
    bad=[(ci,i) for ci,i,*_ in infl(d,mag=mag) if ci==ci_only]
    cs=GD.parse(d); c=cs[ci_only]; segs=[(k,ps) for k,ps in c if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]; m=len(segs)
    for _,i in bad:
        p0=st[i-1]; h1,h2,p3=segs[i][1]
        t0=(h1[0]-p0[0],h1[1]-p0[1])                                  # hướng ra ở đầu (giữ)
        nk,nps=segs[i+1] if i+1<m else segs[1]
        q=nps[0]; t1=(q[0]-p3[0],q[1]-p3[1])                          # hướng tiếp ở cuối = hướng vào đoạn kế
        corner = nk=='L'
        if corner and ref is not None:                               # kết thúc ở góc (nhát cắt): hướng cuối = đoạn cùng vị trí ở bản ref (Regular)
            cr=GD.parse(ref)[ci_only]; sr=[(k_,p_) for k_,p_ in cr if p_]
            rh2,rp3=sr[i][1][1],sr[i][1][2]; t1=(rp3[0]-rh2[0],rp3[1]-rh2[1])
            L1=math.hypot(*t1); t1=(t1[0]/L1,t1[1]/L1)
            b=math.dist(h2,p3); h2[0],h2[1]=p3[0]-t1[0]*b,p3[1]-t1[1]*b
            continue
        if corner: t1=(nps[0][0]-p3[0],nps[0][1]-p3[1])
        L0=math.hypot(*t0); L1=math.hypot(*t1); t0=(t0[0]/L0,t0[1]/L0); t1=(t1[0]/L1,t1[1]/L1)
        # giao: p0 + a t0 = p3 - b t1
        det=t0[0]*(-t1[1])-t0[1]*(-t1[0])
        ch=math.dist(p0,p3)
        if abs(det)>1e-6:
            rx,ry=p3[0]-p0[0],p3[1]-p0[1]
            a=(rx*(-t1[1])-ry*(-t1[0]))/det; b=(t0[0]*ry-t0[1]*rx)/det
        else: a=b=-1
        if not (0<a<1.5*ch and 0<b<1.5*ch): a=b=0.38*ch
        else: a,b=a*2/3,b*2/3
        h1[0],h1[1]=p0[0]+t0[0]*a,p0[1]+t0[1]*a
        h2[0],h2[1]=p3[0]-t1[0]*b,p3[1]-t1[1]*b
    return GD.fmt(cs),len(bad)

def apply_g107(O, TW):
    done=[]
    for ch in 'sš':
        if f'{ch}-Bold' not in O: continue
        cs=GD.parse(O[f'{ch}-Bold']); P=GD.polys(cs)
        ci=max(range(len(P)),key=lambda i:(max(p[0] for p in P[i])-min(p[0] for p in P[i]))*(max(p[1] for p in P[i])-min(p[1] for p in P[i])))
        d,n=unfold(O[f'{ch}-Bold'],ci_only=ci,mag=0.01,ref=O[f'{ch}-Regular'])
        if not n: continue
        d=GD.smooth_nodes_a(d)
        if not GD.horn_compat(O[f'{ch}-Regular'],d): continue
        O[f'{ch}-Bold']=d
        for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(O[f'{ch}-Regular'],d,t)
        done.append(f'{ch}:{n}')
    return done

# ---------- G109 rút gọn điểm neo 2 S Š s š (designer 29/11 "nên simplify lại nét để giảm gợn", "s cũng bị", "số 2 cũng bị"):
# gộp cặp C–C tại nút trơn (không phải cực trị) khi cả R và B gộp được trong 3 u, tay nắm trong khung đường cũ; số 2: đoạn cong gần thẳng → L ----------
def bzp(p0,p1,p2,p3,t):
    t=np.asarray(t)[:,None]; P=[np.array(p) for p in (p0,p1,p2,p3)]
    return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
def fit2(A,B):
    """A=(p0,h1,h2,p1), B=(p1,h3,h4,p2) → một cubic (p0,q1,q2,p2), tiếp tuyến đầu / cuối giữ; trả (cubic, sai số lớn nhất)"""
    pts=np.vstack([bzp(*A,np.linspace(0,1,40)),bzp(*B,np.linspace(0,1,40))[1:]])
    p0=np.array(A[0]); p2=np.array(B[3])
    t0=np.array(A[1])-p0; t1=np.array(B[2])-p2
    if np.linalg.norm(t0)<1e-6 or np.linalg.norm(t1)<1e-6: return None,1e9
    t0/=np.linalg.norm(t0); t1/=np.linalg.norm(t1)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; u=d/d[-1]
    for _ in range(4):
        b0=(1-u)**3; b1=3*(1-u)**2*u; b2=3*(1-u)*u*u; b3=u**3
        base=np.outer(b0+b1,p0)+np.outer(b2+b3,p2)
        M=np.c_[np.r_[b1*t0[0],b1*t0[1]],np.r_[b2*t1[0],b2*t1[1]]]
        r=np.r_[pts[:,0]-base[:,0],pts[:,1]-base[:,1]]
        (a,b),*_=np.linalg.lstsq(M,r,rcond=None)
        if a<=0 or b<=0: return None,1e9
        q1=p0+t0*a; q2=p2+t1*b
        # chiếu lại tham số
        tt=np.linspace(0,1,400); C=bzp(p0,q1,q2,p2,tt)
        idx=[int(np.argmin(np.linalg.norm(C-p,axis=1))) for p in pts]; u=tt[idx]
    C=bzp(p0,q1,q2,p2,np.linspace(0,1,400))
    err=max(np.min(np.linalg.norm(C-p,axis=1)) for p in pts)
    return (list(q1),list(q2)),err
def simplify_pair(dR,dB,tol=1.5,smooth_deg=3.0):
    """gộp cặp C–C tại nút trơn khi cả R và B gộp được trong tol"""
    out={'R':GD.parse(dR),'B':GD.parse(dB)}; n=0
    for ci in range(len(out['R'])):
        while True:
            cR=out['R'][ci]; cB=out['B'][ci]
            sR=[(j,k,ps) for j,(k,ps) in enumerate(cR) if ps]; sB=[(j,k,ps) for j,(k,ps) in enumerate(cB) if ps]
            stR=[sR[0][2][0]]+[ps[-1] for _,_,ps in sR[1:]]; stB=[sB[0][2][0]]+[ps[-1] for _,_,ps in sB[1:]]
            best=None
            for i in range(1,len(sR)-1):
                if sR[i][1]!='C' or sR[i+1][1]!='C': continue
                ok=True; res={}
                for key,s_,st_ in (('R',sR,stR),('B',sB,stB)):
                    A=(st_[i-1],s_[i][2][0],s_[i][2][1],s_[i][2][2]); B=(s_[i][2][2],s_[i+1][2][0],s_[i+1][2][1],s_[i+1][2][2])
                    a1=math.atan2(A[3][1]-A[2][1],A[3][0]-A[2][0]); a2=math.atan2(B[1][1]-B[0][1],B[1][0]-B[0][0])
                    if abs((math.degrees(a2-a1)+180)%360-180)>smooth_deg: ok=False; break
                    ang=math.degrees(a2)%90
                    if min(ang,90-ang)<2.0: ok=False; break                      # nút cực trị (tiếp tuyến ngang / đứng) — giữ (G77)
                    q,err=fit2(A,B)
                    if q is None or err>tol: ok=False; break
                    pts_=[A[0],A[3],B[3]]+[tuple(v) for v in bzp(*A,np.linspace(0,1,20))]+[tuple(v) for v in bzp(*B,np.linspace(0,1,20))]
                    xs_=[p[0] for p in pts_]; ys_=[p[1] for p in pts_]
                    if any(not (min(xs_)-15<=h[0]<=max(xs_)+15 and min(ys_)-15<=h[1]<=max(ys_)+15) for h in q): ok=False; break   # tay nắm trong khung đường cũ
                    res[key]=(q,err)
                if ok and (best is None or max(res['R'][1],res['B'][1])<best[1]): best=(i,max(res['R'][1],res['B'][1]),res)
            if not best: break
            i,_,res=best
            for key,s_ in (('R',sR),('B',sB)):
                c=out[key][ci]; j1=s_[i][0]; j2=s_[i+1][0]; q=res[key][0]
                c[j1]=('C',[list(q[0]),list(q[1]),s_[i+1][2][2]]); del c[j2]
            n+=1
    return GD.fmt(out['R']),GD.fmt(out['B']),n

def straighten_flat(d, tol=2.0):
    """đoạn C gần như thẳng (cả hai tay nắm cách dây cung < tol) → L"""
    cs=GD.parse(d); n=0
    for c in cs:
        prev=None
        for j,(k,ps) in enumerate(c):
            if k=='C' and prev is not None:
                p0=prev; p3=ps[2]; L=math.dist(p0,p3)
                if L>5:
                    ux,uy=(p3[0]-p0[0])/L,(p3[1]-p0[1])/L
                    dev=max(abs((h[0]-p0[0])*uy-(h[1]-p0[1])*ux) for h in ps[:2])
                    if dev<tol: c[j]=('L',[ps[2]]); n+=1
            if ps: prev=ps[-1]
    return GD.fmt(cs),n

def apply_g109(O, TW):
    done=[]
    for ch in '2SŠsš':
        if f'{ch}-Regular' not in O: continue
        R,B=O[f'{ch}-Regular'],O[f'{ch}-Bold']
        if ch=='2': R=drop_collinear(straighten_flat(R)[0]); B=drop_collinear(straighten_flat(B)[0])
        R2,B2,n=simplify_pair(R,B,tol=3.0,smooth_deg=4)
        R2=GD.smooth_nodes_a(R2); B2=GD.smooth_nodes_a(B2)
        if not GD.horn_compat(R2,B2): continue
        O[f'{ch}-Regular']=R2; O[f'{ch}-Bold']=B2
        for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(R2,B2,t)
        done.append(f'{ch}:{n}')
    return done

# ---------- G110 2 S Š s š: dựng lại đường viền — điểm neo ở cực trị (tiếp tuyến ngang / đứng, tay nắm song song trục), thêm điểm uốn khi cần;
# R và B dựng cùng lúc (cực trị khớp theo thứ tự, hướng chung tại điểm uốn) — designer 29/11 "gợn sóng S và 2 … điểm mà 2 đầu không song song" ----------
def _hbz(P,t):
    t=np.asarray(t)[:,None]; p0,p1,p2,p3=[np.array(p,float) for p in P]
    return (1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3
def _hdbz(P,t):
    t=np.asarray(t)[:,None]; p0,p1,p2,p3=[np.array(p,float) for p in P]
    return 3*(1-t)**2*(p1-p0)+6*(1-t)*t*(p2-p1)+3*t*t*(p3-p2)
def fit_seg(pts,t0,t1):
    """cubic qua pts[0], pts[-1], tiếp tuyến đơn vị t0 (đầu), t1 (cuối — hướng đi tới điểm cuối)"""
    pts=np.asarray(pts); p0=pts[0]; p3=pts[-1]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; u=d/d[-1]
    for _ in range(6):
        b1=3*(1-u)**2*u; b2=3*(1-u)*u*u; b0=(1-u)**3; b3=u**3
        base=np.outer(b0+b1,p0)+np.outer(b2+b3,p3)
        M=np.c_[np.r_[b1*t0[0],b1*t0[1]],np.r_[-b2*t1[0],-b2*t1[1]]]
        r=np.r_[pts[:,0]-base[:,0],pts[:,1]-base[:,1]]
        (a,b),*_=np.linalg.lstsq(M,r,rcond=None)
        L=np.linalg.norm(p3-p0); a=min(max(a,0.05*L),1.2*L); b=min(max(b,0.05*L),1.2*L)
        P=(p0,p0+t0*a,p3-t1*b,p3)
        tt=np.linspace(0,1,600); C=_hbz(P,tt)
        u=tt[[int(np.argmin(np.linalg.norm(C-p,axis=1))) for p in pts]]
    C=_hbz(P,np.linspace(0,1,600)); err=max(np.min(np.linalg.norm(C-p,axis=1)) for p in pts)
    return [list(map(float,q)) for q in P],err
HV_TOL=2.0
def chains(d):
    """mỗi contour → danh sách phần tử ('L', điểm) | ('C', pts, tg) bắt đầu từ một góc"""
    out=[]
    for c in GD.parse(d):
        segs=[(k,ps) for k,ps in c if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]; n=len(segs)
        items=[(segs[i][0],[st[i-1]]+segs[i][1]) for i in range(1,n)]; m=len(items)
        def smooth_at(i):
            a=items[i]; b=items[(i+1)%m]
            if a[0]!='C' or b[0]!='C': return False
            v1=np.array(a[1][3])-np.array(a[1][2]); v2=np.array(b[1][1])-np.array(b[1][0])
            if np.linalg.norm(v1)<1e-6 or np.linalg.norm(v2)<1e-6: return True
            return np.dot(v1,v2)/np.linalg.norm(v1)/np.linalg.norm(v2)>math.cos(math.radians(6))
        starts=[i for i in range(m) if not smooth_at(i)]
        if not starts: return None
        s0=(starts[0]+1)%m; order=[(s0+j)%m for j in range(m)]
        start=list(items[order[0]][1][0]); el=[]; j=0
        while j<m:
            it=items[order[j]]
            if it[0]=='L': el.append(('L',list(it[1][1]))); j+=1; continue
            ch=[it]
            while j+len(ch)<m and smooth_at(order[j+len(ch)-1]): ch.append(items[order[j+len(ch)]])
            j+=len(ch)
            P_=[_hbz(P,np.linspace(0,1,150)[:-1]) for _,P in ch]+[np.array([ch[-1][1][3]],float)]
            pts=np.vstack(P_); keep=[0]+[q for q in range(1,len(pts)) if np.linalg.norm(pts[q]-pts[q-1])>1e-6]
            pts=pts[keep]; el.append(('C',pts,np.gradient(pts,axis=0)))
        out.append((start,el))
    return out
def extrema(pts,tg,end_gap=20.0):
    ex=[]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for q in range(3,len(pts)-3):
        if d[q]<end_gap or d[-1]-d[q]<end_gap: continue                 # cực trị sát đầu chuỗi (góc / nhát cắt) — bỏ
        for ax in (0,1):
            if tg[q-1][ax]*tg[q][ax]<0 and (not ex or q-ex[-1][0]>6): ex.append((q,ax))
    return ex
def align(eR,eB):
    """khớp chuỗi cực trị theo loại (LCS)"""
    a=[k for _,k in eR]; b=[k for _,k in eB]; n,m=len(a),len(b)
    L=[[0]*(m+1) for _ in range(n+1)]
    for i in range(n-1,-1,-1):
        for j in range(m-1,-1,-1):
            L[i][j]=L[i+1][j+1]+1 if a[i]==b[j] else max(L[i+1][j],L[i][j+1])
    i=j=0; res=[]
    while i<n and j<m:
        if a[i]==b[j]: res.append((eR[i],eB[j])); i+=1; j+=1
        elif L[i+1][j]>=L[i][j+1]: i+=1
        else: j+=1
    return res
def unit(v): n=np.linalg.norm(v); return v/n if n>1e-9 else v
def tdir(tg,q,kind):
    if isinstance(kind,tuple): return kind[1]
    v=unit(tg[q])
    if kind==0: return np.array([0.0,math.copysign(1,v[1])])
    if kind==1: return np.array([math.copysign(1,v[0]),0.0])
    return v
def fit_pair(A,B,depth=0):
    """A,B = (pts, tg, qa, qb, ka, kb) cho R, B → danh sách cặp cubic"""
    (pR,gR,aR,bR,kaR,kbR),(pB,gB,aB,bB,kaB,kbB)=A,B
    PR,eR=fit_seg(pR[aR:bR+1],tdir(gR,aR,kaR),tdir(gR,bR,kbR))
    PB,eB=fit_seg(pB[aB:bB+1],tdir(gB,aB,kaB),tdir(gB,bB,kbB))
    if max(eR,eB)<=HV_TOL or depth>=2 or min(bR-aR,bB-aB)<16: return [(PR,PB,max(eR,eB))]
    def mid(p,g,a,b):
        gg=g[a:b+1]; dg=np.gradient(gg,axis=0); cr=gg[:,0]*dg[:,1]-gg[:,1]*dg[:,0]
        sw=[q for q in range(4,len(cr)-4) if cr[q-1]*cr[q]<0]
        return a+(sw[len(sw)//2] if sw else (b-a)//2)
    mR=mid(pR,gR,aR,bR); mB=mid(pB,gB,aB,bB)
    # điểm uốn: một hướng chung cho R và B (trung bình) — nội suy không gãy
    tm=unit(unit(gR[mR])+unit(gB[mB]))
    return fit_pair((pR,gR,aR,mR,kaR,('t',tm)),(pB,gB,aB,mB,kaB,('t',tm)),depth+1)+fit_pair((pR,gR,mR,bR,('t',tm),kbR),(pB,gB,mB,bB,('t',tm),kbB),depth+1)
def refit_pair(dR,dB):
    cR=chains(dR); cB=chains(dB)
    if cR is None or cB is None or len(cR)!=len(cB): return None
    outR=[];outB=[]; maxe=0
    for (sR,eR_),(sB,eB_) in zip(cR,cB):
        if len(eR_)!=len(eB_): return None
        nR=[('M',[sR])]; nB=[('M',[sB])]
        for xR,xB in zip(eR_,eB_):
            if xR[0]!=xB[0]: return None
            if xR[0]=='L': nR.append(('L',[xR[1]])); nB.append(('L',[xB[1]])); continue
            pR,gR=xR[1],xR[2]; pB,gB=xB[1],xB[2]
            pairs=align(extrema(pR,gR),extrema(pB,gB))
            cutsR=[(0,None)]+[a for a,_ in pairs]+[(len(pR)-1,None)]
            cutsB=[(0,None)]+[b for _,b in pairs]+[(len(pB)-1,None)]
            for i in range(len(cutsR)-1):
                for PR,PB,e in fit_pair((pR,gR,cutsR[i][0],cutsR[i+1][0],cutsR[i][1],cutsR[i+1][1]),(pB,gB,cutsB[i][0],cutsB[i+1][0],cutsB[i][1],cutsB[i+1][1])):
                    maxe=max(maxe,e); nR.append(('C',[PR[1],PR[2],PR[3]])); nB.append(('C',[PB[1],PB[2],PB[3]]))
        nR.append(('Z',[])); nB.append(('Z',[])); outR.append(nR); outB.append(nB)
    return GD.fmt(outR),GD.fmt(outB),maxe

def unfold_corner(d, mag=0.05):
    """cung uốn ngược kết thúc / bắt đầu ở góc: tay nắm phía góc đặt lên đường góc → tay nắm kia (đa giác điều khiển lồi, không uốn)"""
    cs=GD.parse(d); n=0
    for ci,c in enumerate(cs):
        bad=[i for cj,i,*_ in infl(GD.fmt(cs),mag=mag) if cj==ci]
        segs=[(k,ps) for k,ps in c if ps]; st=[segs[0][1][0]]+[ps[-1] for _,ps in segs[1:]]; m=len(segs)
        for i in bad:
            p0=st[i-1]; h1,h2,p3=segs[i][1]
            nk=segs[i+1][0] if i+1<m else segs[1][0]; pk=segs[i-1][0] if i>1 else 'L'
            if nk=='L':
                L=math.dist(h2,p3); ux,uy=h1[0]-p3[0],h1[1]-p3[1]; Lu=math.hypot(ux,uy)
                h2[0],h2[1]=p3[0]+ux/Lu*L,p3[1]+uy/Lu*L; n+=1
            elif pk=='L':
                L=math.dist(h1,p0); ux,uy=h2[0]-p0[0],h2[1]-p0[1]; Lu=math.hypot(ux,uy)
                h1[0],h1[1]=p0[0]+ux/Lu*L,p0[1]+uy/Lu*L; n+=1
    return GD.fmt(cs),n

# G110b 2: móc đầu nét trên (đỉnh lòng → góc nhát cắt) = MỘT cubic không uốn (designer 29/11 "chỗ này các số 2 vẫn gãy")
def two_hook(d):
    """2: chuỗi cung từ đỉnh lòng (nút tay nắm ngang) xuống góc nhát cắt → MỘT cubic không uốn"""
    cs=GD.parse(d); c=cs[0]; segs=[(j,k,ps) for j,(k,ps) in enumerate(c) if ps]; st=[segs[0][2][0]]+[ps[-1] for _,_,ps in segs[1:]]
    # đoạn L nhát cắt: L đứng (Δx<2, Δy>100) ở bên trái
    cut=[i for i in range(1,len(segs)) if segs[i][1]=='L' and abs(st[i-1][0]-segs[i][2][0][0])<2 and segs[i][2][0][1]-st[i-1][1]>100 and st[i-1][0]<80][0]
    # lùi các C trước nhát cắt tới nút có tay nắm ngang
    k=cut-1; chain=[]
    while k>=1 and segs[k][1]=='C':
        chain.insert(0,k)
        p0=st[k-1]; h1=segs[k][2][0]
        if abs(h1[1]-p0[1])<0.5 and abs(h1[0]-p0[0])>1: break
        k-=1
    p0=np.array(st[chain[0]-1],float); p3=np.array(st[chain[-1]],float)
    pts=np.vstack([_hbz([st[i-1]]+segs[i][2],np.linspace(0,1,80)[:-1]) for i in chain]+[p3[None]])
    t0=np.array([math.copysign(1,segs[chain[0]][2][0][0]-p0[0]),0.0])
    # hướng cuối: dây cung 25 % cuối
    q=pts[int(len(pts)*0.8)]; t1=(p3-q)/np.linalg.norm(p3-q)
    P,err=fit_seg(pts,t0,t1)
    # bảo đảm lồi: tay nắm cuối trên đường p3 → giao hai tiếp tuyến
    j0=segs[chain[0]][0]
    c[j0]=('C',[list(P[1]),list(P[2]),list(P[3])])
    for i in reversed(chain[1:]): del c[segs[i][0]]
    return GD.fmt(cs),err,len(chain)

def apply_g110(O, TW):
    done=[]
    for ch in '2SŠsš':
        if f'{ch}-Regular' not in O: continue
        R0,B0=O[f'{ch}-Regular'],O[f'{ch}-Bold']
        if ch=='2': R0=drop_collinear(straighten_flat(R0)[0]); B0=drop_collinear(straighten_flat(B0)[0])
        r=refit_pair(R0,B0)
        if r is None: continue
        R,B,e=r
        if ch=='2': R=two_hook(unfold_corner(R)[0])[0]; B=two_hook(unfold_corner(B)[0])[0]
        if not GD.horn_compat(R,B): continue
        O[f'{ch}-Regular']=R; O[f'{ch}-Bold']=B
        for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(R,B,t)
        done.append(f'{ch}:{e:.1f}')
    return done

# ---------- G111 (designer 01/12): gạch nối - – — _ ­ dày = nhóm dấu toán (− + = …); ′ ″ dày = trung vị nhóm dấu nháy ----------
def _ybar(d):
    P=[p for Q in GD.polys(GD.parse(d)) for p in Q]; return min(p[1] for p in P),max(p[1] for p in P)
def _scale(d,fx=1.0,fy=1.0,cx=None,cy=None,per_contour=False):
    cs=GD.parse(d); seen=set()
    for c in cs:
        P=GD.polys([c])[0]
        ccx=(min(p[0] for p in P)+max(p[0] for p in P))/2 if (per_contour or cx is None) else cx
        ccy=(min(p[1] for p in P)+max(p[1] for p in P))/2 if (per_contour or cy is None) else cy
        for _,ps in c:
            for p in ps:
                if id(p) in seen: continue
                seen.add(id(p)); p[0]=ccx+(p[0]-ccx)*fx; p[1]=ccy+(p[1]-ccy)*fy
    return GD.fmt(cs)
PRIME_K = 145.0/127.0
def apply_g111(O, TW):
    done=[]
    for w in ('Regular','Bold'):
        y0,y1=_ybar(O[f'\u2212-{w}']); tgt=y1-y0                     # bề dày dấu trừ
        for ch in '-\u2013\u2014_\u00ad':
            if f'{ch}-{w}' not in O: continue
            a,b=_ybar(O[f'{ch}-{w}']); O[f'{ch}-{w}']=_scale(O[f'{ch}-{w}'],fy=tgt/(b-a)); done.append(ch)
        for ch in '\u2032\u2033':
            if f'{ch}-{w}' in O: O[f'{ch}-{w}']=_scale(O[f'{ch}-{w}'],fx=PRIME_K,per_contour=True); done.append(ch)
    for ch in set(done):
        if GD.horn_compat(O[f'{ch}-Regular'],O[f'{ch}-Bold']):
            for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(O[f'{ch}-Regular'],O[f'{ch}-Bold'],t)
    return ''.join(sorted(set(done)))

# ---------- G113 (designer 08/12 "bụng trên chữ a còn gãy, xử lý như chữ s … giảm bớt điểm để nét chính xác mềm mại hơn"):
# a dựng lại đường viền như G110 — điểm neo ở cực trị (tay nắm ngang / đứng), R và B cùng lúc; chữ có dấu dựng từ a thay contour a tương ứng ----------
def _cpts(c): return [p for _,ps in c for p in ps]
def _same_shift(c, ref):
    """contour c = contour ref dời (dx, dy)? — so khung bao (≤ 1 u) và diện tích (≤ 1 %); ä å có điểm đầu / số đoạn khác a → không so từng điểm"""
    P=GD.polys([c])[0]; Q=GD.polys([ref])[0]
    bp=(min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P))
    bq=(min(p[0] for p in Q),min(p[1] for p in Q),max(p[0] for p in Q),max(p[1] for p in Q))
    dx=bp[0]-bq[0]; dy=bp[1]-bq[1]
    if abs(bp[2]-bq[2]-dx)>1 or abs(bp[3]-bq[3]-dy)>1: return None
    ar=lambda R: abs(sum(R[i][0]*R[i-1][1]-R[i-1][0]*R[i][1] for i in range(len(R))))/2
    return (dx,dy) if abs(ar(P)-ar(Q))<=0.01*ar(Q) else None
A_FAM='aàáảãạăằắẳẵặâầấẩẫậäå'
# G114 (designer 12/12 "nét trên của bụng móc trên chữ a vẫn không smooth"): mép ngoài vòm trên a (thân phải → đỉnh → đầu nét trái)
# — giữ nút thân, nút đầu nét, đỉnh trên y cực đại (tay nắm ngang), chọn lại độ dài tay nắm + vị trí x đỉnh + hướng đầu nét (≤ 10°)
# để độ cong biến thiên đều nhất (min ∫(dκ/ds)², liền độ cong G2 ở đỉnh), đường viền lệch ≤ A_TOP_TOL u
A_TOP_TOL = 4.0
def _kap_t(P,t):
    P=np.asarray(P,float); t=np.asarray(t)[:,None]
    d1=3*(1-t)**2*(P[1]-P[0])+6*(1-t)*t*(P[2]-P[1])+3*t*t*(P[3]-P[2]); d2=6*(1-t)*(P[2]-2*P[1]+P[0])+6*t*(P[3]-2*P[2]+P[1])
    return (d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/np.linalg.norm(d1,axis=1)**3
A_TAIL_DROP = 20.0                                                 # G114b hạ đuôi 20 u (designer 12/12)
def a_top_fair(d, tol=A_TOP_TOL, drop=None):
    drop=A_TAIL_DROP if drop is None else drop
    from scipy.optimize import minimize
    cs=GD.parse(d); c=cs[0]
    idx=[j for j,(k,ps) in enumerate(c) if ps]
    st={j:(c[idx[idx.index(j)-1]][1][-1] if idx.index(j)>0 else None) for j in idx}
    # đỉnh: nút trên-cùng nối hai C
    cand=[j for j in idx[1:-1] if c[j][0]=='C' and c[idx[idx.index(j)+1]][0]=='C']
    jc=max(cand,key=lambda j:c[j][1][2][1]); jn=idx[idx.index(jc)+1]
    p0=np.array(st[jc],float); h1,h2,C=[np.array(q,float) for q in c[jc][1]]; g1,g2,p3=[np.array(q,float) for q in c[jn][1]]
    if drop:                                                       # G114b hạ đuôi (nút đầu nét trên nhát cắt) — designer 12/12 "đuôi curve kéo cao quá"
        P3o=list(c[jn][1][2]); p3=p3-[0,drop]; g2=g2-[0,drop]
        for k_,ps_ in c:
            for q in ps_:
                if abs(q[0]-P3o[0])<1e-6 and abs(q[1]-P3o[1])<1e-6: q[1]-=drop
    if abs(h2[1]-C[1])>0.5 or abs(g1[1]-C[1])>0.5 or abs(h1[0]-p0[0])>0.5: return d,None
    sgn=np.sign(h1[1]-p0[1]); u=p3-g2; ang=math.atan2(u[1],u[0])
    orig=[(p0,h1,h2,C),(C,g1,g2,p3)]
    t=np.linspace(0,1,80); tt=t[:,None]
    bz=lambda P,t_: (1-t_)**3*P[0]+3*(1-t_)**2*t_*P[1]+3*(1-t_)*t_*t_*P[2]+t_**3*P[3]
    O=np.vstack([bz(np.array(P),np.linspace(0,1,300)[:,None]) for P in orig])
    dirc=np.sign(h2[0]-C[0])
    def build(v):
        a,b1,b2,cc,dx,da=v; C2=C+[dx,0]; th=ang+math.radians(da); u3=np.array([math.cos(th),math.sin(th)])
        return (p0,p0+[0,sgn*a],C2+[dirc*b1,0],C2),(C2,C2-[dirc*b2,0],p3-u3*cc,p3)
    def cost(v):
        if abs(v[5])>10 or min(v[:4])<5: return 1e12
        s1,s2=build(v); k=np.r_[_kap_t(s1,t),_kap_t(s2,t)]; pts=np.vstack([bz(np.array(s1),tt),bz(np.array(s2),tt)])
        ds=np.maximum(np.linalg.norm(np.diff(pts,axis=0),axis=1),1e-6); dk=np.diff(k)/ds
        dev=np.array([np.min(np.linalg.norm(O-p,axis=1)) for p in pts[::2]])
        g2=_kap_t(s1,[1.0])[0]-_kap_t(s2,[0.0])[0]
        return 1e6*np.sum(dk**2*ds)+1e9*g2**2+100*np.sum(np.maximum(dev-tol,0)**2)
    v0=[abs(h1[1]-p0[1]),abs(h2[0]-C[0]),abs(C[0]-g1[0]),float(np.linalg.norm(u)),0.0,0.0]
    best=None
    for dx0 in (0.0,-12.0,-24.0):                                  # nhiều điểm xuất phát (Nelder-Mead dễ kẹt cực tiểu cục bộ)
        for k1 in (1.0,1.15):
            st0=[v0[0]*k1,v0[1],v0[2]*0.6,v0[3]*1.2,dx0,0.0]
            r=minimize(cost,st0,method='Nelder-Mead',options={'maxiter':20000,'maxfev':20000,'xatol':1e-4,'fatol':1e-10})
            r=minimize(cost,r.x,method='Powell')
            if best is None or r.fun<best.fun: best=r
    r=best
    s1,s2=build(r.x)
    c[jc]=('C',[list(map(float,q)) for q in s1[1:]]); c[jn]=('C',[list(map(float,q)) for q in s2[1:]])
    pts=np.vstack([bz(np.array(s1),tt),bz(np.array(s2),tt)]); dev=max(np.min(np.linalg.norm(O-p,axis=1)) for p in pts)
    return GD.fmt(cs),dev
def apply_g113(O, TW):
    if 'a-Regular' not in O: return ''
    R0,B0=O['a-Regular'],O['a-Bold']
    r=refit_pair(R0,B0)
    if r is None: return 'refit lỗi'
    R,B,e=r
    R,dvR=a_top_fair(R); B,dvB=a_top_fair(B)                      # G114 mép trên vòm a: độ cong đều
    if not GD.horn_compat(R,B): return 'R/B lệch'
    new={'Regular':GD.parse(R),'Bold':GD.parse(B)}; old={'Regular':GD.parse(R0),'Bold':GD.parse(B0)}
    done=[]
    for ch in A_FAM:
        if f'{ch}-Regular' not in O: continue
        out={}
        for w in ('Regular','Bold'):
            cs=GD.parse(O[f'{ch}-{w}']); n=0
            for i,c in enumerate(cs):
                for ref,nw in zip(old[w],new[w]):
                    s=_same_shift(c,ref)
                    if s: cs[i]=[[k,[[p[0]+s[0],p[1]+s[1]] for p in ps]] for k,ps in nw]; n+=1; break
            out[w]=(GD.fmt(cs),n)
        if out['Regular'][1]!=len(old['Regular']) or out['Bold'][1]!=len(old['Bold']): continue
        if not GD.horn_compat(out['Regular'][0],out['Bold'][0]): continue
        for w in ('Regular','Bold'): O[f'{ch}-{w}']=out[w][0]
        for w,t in TW.items(): O[f'{ch}-{w}']=GD.lerp_d(O[f'{ch}-Regular'],O[f'{ch}-Bold'],t)
        done.append(ch)
    return f'{"".join(done)} (sai số {e:.1f} · G114 mép trên lệch R {dvR or 0:.1f} / B {dvB or 0:.1f})'
