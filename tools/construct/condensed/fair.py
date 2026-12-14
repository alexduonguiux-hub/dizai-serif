"""C4: làm đều độ cong các chuỗi đường cong liền (nút trơn) sau khi co — giữ vị trí cực trị (chỉ trượt theo tiếp tuyến),
hướng tiếp tuyến cố định, tối ưu độ dài tay nắm: min ∫(dκ/ds)² + G2 tại nút trơn + lệch hình > tol"""
import sys,math; import os; _H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_H,os.path.join(_H,'..'),os.path.join(_H,'..','golden')]
import numpy as np, golden as GD
from scipy.optimize import minimize
from scipy.spatial import cKDTree
def _kap(P,t):
    P=np.asarray(P,float); t=np.asarray(t)[:,None]
    d1=3*(1-t)**2*(P[1]-P[0])+6*(1-t)*t*(P[2]-P[1])+3*t*t*(P[3]-P[2]); d2=6*(1-t)*(P[2]-2*P[1]+P[0])+6*t*(P[3]-2*P[2]+P[1])
    return (d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/np.maximum(np.linalg.norm(d1,axis=1),1e-9)**3
def _bz(P,t):
    P=np.asarray(P,float); t=np.asarray(t)[:,None]; return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
def _unit(v):
    n=np.linalg.norm(v); return v/n if n>1e-9 else None
def runs(c):
    """chuỗi đoạn C liên tiếp nối bằng nút trơn (lệch tiếp tuyến < 3°)"""
    idx=[j for j,(k,ps) in enumerate(c) if ps and k!='M']; st={}
    prev=c[0][1][0]
    for j in idx: st[j]=prev; prev=c[j][1][-1]
    def smooth(j,jn):
        if c[j][0]!='C' or c[jn][0]!='C': return False
        a=_unit(np.subtract(c[j][1][2],c[j][1][1])); b=_unit(np.subtract(c[jn][1][0],c[j][1][2]))
        if a is None or b is None: return False
        return float(np.dot(a,b))>math.cos(math.radians(3))
    R=[]; cur=[]
    n=len(idx)
    # bắt đầu từ một nút góc (nếu có)
    s0=next((m for m in range(n) if not smooth(idx[m-1],idx[m])),None)
    order=[idx[(s0+m)%n] for m in range(n)] if s0 is not None else idx
    for m,j in enumerate(order):
        if c[j][0]!='C':
            if cur: R.append(cur); cur=[]
            continue
        if cur and not smooth(cur[-1],j): R.append(cur); cur=[]
        cur.append(j)
    if cur: R.append(cur)
    closed = s0 is None
    return R,st,closed
def fair_run(c,run,st,tol=5.0,slide=25.0):
    segs=[[np.array(st[j],float)]+[np.array(q,float) for q in c[j][1]] for j in run]
    m=len(segs)
    if m<1: return 0.0
    O=np.vstack([_bz(S,np.linspace(0,1,120)) for S in segs]); KT=cKDTree(O)
    # tham số: độ dài 2 tay mỗi đoạn + trượt nút trong (theo tiếp tuyến)
    t0=[_unit(S[1]-S[0]) if _unit(S[1]-S[0]) is not None else _unit(S[3]-S[0]) for S in segs]
    t1=[_unit(S[3]-S[2]) if _unit(S[3]-S[2]) is not None else _unit(S[3]-S[0]) for S in segs]
    L0=[[np.linalg.norm(S[1]-S[0]),np.linalg.norm(S[3]-S[2])] for S in segs]
    def build(v):
        out=[]; A=[segs[0][0]]+[S[3] for S in segs]
        A=[a.copy() for a in A]
        for q in range(1,m):           # nút trong
            A[q]=A[q]+t1[q-1]*v[2*m+q-1]
        for q,S in enumerate(segs):
            out.append((A[q],A[q]+t0[q]*v[2*q],A[q+1]-t1[q]*v[2*q+1],A[q+1]))
        return out
    tt=np.linspace(0,1,24)
    def cost(v):
        if min(v[:2*m])<2 or (m>1 and max(abs(v[2*m:]))>slide): return 1e12
        B=build(v); ks=[]; P=[]
        for S in B: ks.append(_kap(S,tt)); P.append(_bz(S,tt))
        k=np.concatenate(ks); pts=np.vstack(P)
        ds=np.maximum(np.linalg.norm(np.diff(pts,axis=0),axis=1),1e-6); dk=np.diff(k)/ds
        # bỏ bước nhảy giữa đoạn (đã tính bằng G2 riêng)
        mask=np.ones(len(dk),bool); mask[[24*q-1 for q in range(1,m)]]=False
        g2=sum((ks[q][-1]-ks[q+1][0])**2 for q in range(m-1))
        d=KT.query(pts[::2])[0]
        return 1e6*np.sum((dk**2*ds)[mask])+1e9*g2+100*np.sum(np.maximum(d-tol,0)**2)
    v0=np.array([x for l in L0 for x in l]+[0.0]*(m-1))
    r=minimize(cost,v0,method='Powell',options={'maxiter':6000,'xtol':1e-3,'ftol':1e-9})
    if r.fun>cost(v0): return 0.0
    B=build(r.x)
    pts=np.vstack([_bz(S,np.linspace(0,1,100)) for S in B])
    if float(KT.query(pts)[0].max())>tol*1.6: return 0.0        # lệch hình quá → giữ bản chưa làm đều
    for q,j in enumerate(run):
        c[j]=('C',[list(map(float,x)) for x in B[q][1:]])
    # cập nhật nút trong (điểm cuối đoạn trước = đầu đoạn sau) đã nằm trong B
    pts=np.vstack([_bz(S,np.linspace(0,1,100)) for S in B])
    return float(KT.query(pts)[0].max())
def fair(d,tol=5.0,minlen=2):
    cs=GD.parse(d); dev=0.0
    for c in cs:
        c[:]=[(k,[list(p) for p in ps]) for k,ps in c]
        R,st,closed=runs(c)
        for run in R:
            if len(run)>=minlen: dev=max(dev,fair_run(c,run,st,tol))
        # M = điểm cuối
        last=[j for j,(k,ps) in enumerate(c) if ps and k!='M'][-1]; c[0]=('M',[list(c[last][1][-1])])
    return GD.fmt(cs),dev
