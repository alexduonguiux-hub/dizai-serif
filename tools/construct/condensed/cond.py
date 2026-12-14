import sys,math; import os; _H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_H,os.path.join(_H,'..'),os.path.join(_H,'..','golden')]
import numpy as np, golden as GD
def _bz(P,u):
    P=np.asarray(P,float); return (1-u)**3*P[0]+3*(1-u)**2*u*P[1]+3*(1-u)*u*u*P[2]+u**3*P[3]
def _dbz(P,u):
    P=np.asarray(P,float); return 3*(1-u)**2*(P[1]-P[0])+6*(1-u)*u*(P[2]-P[1])+3*u*u*(P[3]-P[2])
def _ray(E,p,v,maxd=400):
    """khoảng cách từ p theo v tới cạnh gần nhất (E: mảng cạnh Nx4)"""
    a=E[:,:2]; b=E[:,2:]; e=b-a; w=a-p
    den=v[0]*e[:,1]-v[1]*e[:,0]
    with np.errstate(divide='ignore',invalid='ignore'):
        t=(w[:,0]*e[:,1]-w[:,1]*e[:,0])/den; s=(w[:,0]*v[1]-w[:,1]*v[0])/den
    ok=(np.abs(den)>1e-9)&(t>0.8)&(s>=0)&(s<=1)
    return float(t[ok].min()) if ok.any() else None
CAP=700
FLARE_DX=60.0; FLARE_DY=170.0                     # C3 nhận diện chân loe (C nối đường kẻ, |dx|, |dy|)
FLARE_UP=40.0                                      # C3b (designer 14/12 "vị trí bắt đầu chân loe cao lên")
DBG=False
def condense1(d, k, gain=4.0, Tmax=260, corr=None, segTs=None, keep_flare=True, segMid=None, add=None):
    """co ngang × k, giữ độ dày VUÔNG GÓC của từng nét: mỗi đoạn đo T (tia pháp tuyến vào mực, trung vị 3 điểm);
    tại neo, mép dời δ = s·T·(1/sinθ' − k/sinθ)/2 (θ góc mép–trục ngang trước co, θ' sau co; s = tanh(gain·nx) phía ra khỏi mực)"""
    cs=GD.parse(d); P=GD.polys(cs)
    E=np.array([[*pl[i-1],*pl[i]] for pl in P for i in range(len(pl))],float)
    out=[]
    for ci,c in enumerate(cs):
        pl=P[ci]; A=sum(pl[i-1][0]*pl[i][1]-pl[i][0]*pl[i-1][1] for i in range(len(pl)))/2
        px,py=pl[0]; inside=0
        for cj,ql in enumerate(P):
            if cj==ci: continue
            cnt=False
            for i in range(len(ql)):
                (x0,y0),(x1,y1)=ql[i-1],ql[i]
                if (y0>py)!=(y1>py) and px<x0+(py-y0)*(x1-x0)/(y1-y0): cnt=not cnt
            inside+=cnt
        sg=(1 if A>0 else -1)*(-1 if inside%2 else 1)
        segs=[[k_,[list(p) for p in ps]] for k_,ps in c]
        st=None; geo={}
        for i,(k_,ps) in enumerate(segs):
            if k_=='M': st=ps[0]; continue
            if not ps: continue
            Pc=[st]+ps if k_=='C' else [st,st,ps[0],ps[0]]
            if k_=='L': Pc=[st,[st[0]+(ps[0][0]-st[0])/3,st[1]+(ps[0][1]-st[1])/3],[st[0]+2*(ps[0][0]-st[0])/3,st[1]+2*(ps[0][1]-st[1])/3],ps[0]]
            Ts=[]
            for u in (0.25,0.5,0.75):
                p=_bz(Pc,u); t=_dbz(Pc,u); n=np.linalg.norm(t)
                if n<1e-9: continue
                t=t/n; nin=-np.array([t[1],-t[0]])*sg
                r=_ray(E,p+nin*0.3,nin)
                if r is not None and r<Tmax: Ts.append(r)
            T=float(np.median(Ts)) if Ts else None
            if segTs is not None: segTs[(ci,i)]=T
            if segMid is not None: segMid[(ci,i)]=(_bz(Pc,0.5),_dbz(Pc,0.5))
            if T is not None and corr and (ci,i) in corr: T*=corr[(ci,i)]
            t0=_dbz(Pc,0.0); t0=t0 if np.linalg.norm(t0)>1e-9 else _dbz(Pc,0.02)
            t1=_dbz(Pc,1.0); t1=t1 if np.linalg.norm(t1)>1e-9 else _dbz(Pc,0.98)
            geo[i]=(T,t0/np.linalg.norm(t0),t1/np.linalg.norm(t1),(add or {}).get((ci,i),0.0)); st=ps[-1]
        def val(T,t,ad=0.0):
            if T is None: return 0.0
            n=np.array([t[1],-t[0]])*sg; s=math.tanh(gain*n[0])
            th=math.atan2(abs(t[1]),abs(t[0]))
            if th<1e-3 or abs(s)<0.02: return 0.0
            thp=math.atan2(abs(t[1]),abs(t[0])*k)
            return s*T*(1/math.sin(thp)-k/math.sin(th))/2 + (ad/math.sin(thp) if s>0.3 else 0.0)   # C5: dày thêm về phía phải (giữ mối nối với thân)
        idx=[i for i in geo]
        orig={i:[list(p) for p in segs[i][1]] for i in idx}
        prevA={}
        for n_,i in enumerate(idx): prevA[i]=orig[idx[n_-1]][-1]
        def _st(P):
            P=np.array(P,float); v=P[3]-P[0]; L=np.linalg.norm(v)
            if L<1.0: return None
            nn=np.array([-v[1],v[0]])/L
            if all(abs(float(np.dot(q-P[0],nn)))<0.6 for q in P[1:3]): return [float(np.dot(q-P[0],v))/L/L for q in P[1:3]]
            return None
        STR={}                                             # C13: đoạn C thẳng hàng (tay nắm trên dây cung) xử lý như đoạn L
        for i in idx:
            if segs[i][0]=='C':
                r_=_st([prevA[i]]+orig[i])
                if r_ is not None: STR[i]=r_
        isL=lambda i: segs[i][0]=='L' or i in STR
        newA={}
        for n_,i in enumerate(idx):
            j=idx[(n_+1)%len(idx)]
            p=np.array(orig[i][-1],float); t1=geo[i][2]; t2=geo[j][1]
            a=val(geo[i][0],t1,geo[i][3]); b=val(geo[j][0],t2,geo[j][3])
            ps_=np.array([k*p[0],p[1]]); u1=np.array([k*t1[0],t1[1]]); u2=np.array([k*t2[0],t2[1]])
            u1/=np.linalg.norm(u1); u2/=np.linalg.norm(u2)
            cr=u1[0]*u2[1]-u1[1]*u2[0]
            pp=np.array(orig[idx[n_-1]][-1],float); pn=np.array(orig[j][-1],float)
            Lin=np.linalg.norm([k*(p[0]-pp[0]),p[1]-pp[1]]); Lout=np.linalg.norm([k*(pn[0]-p[0]),pn[1]-p[1]])
            fb=ps_+[(a if abs(a)>=abs(b) else b) if a*b>=0 else (a+b)/2,0]
            if abs(cr)>math.sin(math.radians(4)):              # góc: giao hai mép đã dời (mỗi mép dời theo nét của nó)
                q1=ps_+[a,0]; q2=ps_+[b,0]; dq=q2-q1
                t1s=(dq[0]*u2[1]-dq[1]*u2[0])/cr; X=q1+u1*t1s
                t2s=float(np.dot(X-q2,u2))
                conc = cr*sg<0
                if DBG: print("corner",np.round(p),round(t1s,1),round(t2s,1),"conc" if conc else "cvx")
                inward = (conc and (geo[i][3]>0 or geo[j][3]>0)) or (t1s<=2 and t2s>=-2)                     # trượt VÀO trong hai mép (chỗ nối) — không kéo dài ra (đỉnh / mũi)
                if not (inward and abs(t1s)<0.45*Lin and abs(t2s)<0.45*Lout): X=fb
            else: X=ps_+[(a+b)/2,0]
            newA[i]=X
        for n_,i in enumerate(idx):                           # nét dọc (L) vẫn dọc: hai đầu dời cùng một lượng (của chính nét đó)
            if isL(i) and abs(orig[i][-1][0]-prevA[i][0])<0.5 and abs(orig[i][-1][1]-prevA[i][1])>1:
                ip=idx[n_-1]; av=val(geo[i][0],geo[i][1],geo[i][3]); mx=k*orig[i][-1][0]+av
                newA[i]=np.array([mx,newA[i][1]]); newA[ip]=np.array([mx,newA[ip][1]])
        # C2b: lượng dời ngang Δ = x' − k·x chỉ xác định ở nét đứng / chéo; neo nằm giữa hai nét ngang (hoặc đỉnh cung tiếp tuyến ngang)
        # nhận Δ nội suy theo độ dài viền từ hai neo xác định gần nhất → nét ngang được mang theo thân, không đảo chiều / gãy
        nI=len(idx)
        und=[abs(geo[i][2][1])<0.15 and abs(geo[idx[(n_+1)%nI]][1][1])<0.15 for n_,i in enumerate(idx)]
        if any(und) and not all(und):
            P_=[np.array(orig[i][-1],float) for i in idx]
            cum=[0.0]
            for m in range(1,nI): cum.append(cum[-1]+np.linalg.norm(P_[m]-P_[m-1]))
            per=cum[-1]+np.linalg.norm(P_[0]-P_[-1])
            D=[newA[i][0]-k*P_[m][0] for m,i in enumerate(idx)]
            dm=[m for m in range(nI) if not und[m]]
            for m in range(nI):
                if not und[m]: continue
                pv=max([q for q in dm if q<m],default=None); nx_=min([q for q in dm if q>m],default=None)
                if pv is None: pv=dm[-1]
                if nx_ is None: nx_=dm[0]
                sp=(cum[m]-cum[pv])%per; sn=(cum[nx_]-cum[m])%per
                w=sp/(sp+sn) if sp+sn>1e-9 else 0.5
                dd=D[pv]*(1-w)+D[nx_]*w
                newA[idx[m]]=np.array([k*P_[m][0]+dd,newA[idx[m]][1]])
            for m in range(nI):                            # neo trên nét ngang thẳng nối neo xác định: theo neo đó, độ dài Golden × k
                if not und[m]: continue
                i=idx[m]; inext=idx[(m+1)%nI]
                hz=lambda a,b: abs(a[1]-b[1])<1.0 and abs(a[0]-b[0])>1.0
                if segs[i][0]=='L' and not und[m-1] and hz(P_[m-1],P_[m]):
                    newA[i]=np.array([newA[idx[m-1]][0]+k*(P_[m][0]-P_[m-1][0]),newA[i][1]])
                elif segs[inext][0]=='L' and not und[(m+1)%nI] and hz(P_[m],P_[(m+1)%nI]):
                    newA[i]=np.array([newA[inext][0]-k*(P_[(m+1)%nI][0]-P_[m][0]),newA[i][1]])
        for n_,i in enumerate(idx):                       # C2c: đoạn thẳng ngắn (< 25 u) giữ hướng Golden co ngang (chân móc Ư)
            if segs[i][0]!='L': continue
            P0=np.array(prevA[i],float); p=np.array(orig[i][-1],float)
            j_=idx[(n_+1)%len(idx)]; pj=np.array(orig[j_][-1],float)
            vert_next = segs[j_][0]=='L' and abs(pj[0]-p[0])<0.5 and abs(pj[1]-p[1])>1      # đoạn sau là mép thân đứng
            flat = abs(p[1]-P0[1])<1.0
            if vert_next and 1e-6<np.linalg.norm(p-P0)<(40 if flat else 25) and abs(p[0]-P0[0])>0.5:
                newA[idx[n_-1]]=newA[i]-np.array([k*(p[0]-P0[0]),p[1]-P0[1]])                 # C2c': neo phía thân đứng (đỉnh phẳng số 1)
            elif 1e-6<np.linalg.norm(p-P0)<25 and abs(p[0]-P0[0])>0.5:
                newA[i]=newA[idx[n_-1]]+np.array([k*(p[0]-P0[0]),p[1]-P0[1]])
            elif vert_next and abs(p[0]-P0[0])>0.5 and abs(p[1]-P0[1])>1:             # C12b khe nách đoạn thẳng – thân đứng không bít
                ag=lambda a,b: math.degrees(math.acos(max(-1.0,min(1.0,float(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b))))))
                gK=ag(np.array([k*(P0[0]-p[0]),P0[1]-p[1]]),np.array([0.0,pj[1]-p[1]]))
                nw=ag(newA[idx[n_-1]]-newA[i],np.array([0.0,pj[1]-p[1]]))
                if gK<60 and nw<0.6*gK: newA[idx[n_-1]]=newA[i]-np.array([k*(p[0]-P0[0]),p[1]-P0[1]])
        for n_,i in enumerate(idx):                       # C2d: nét ngang thẳng không teo / đảo chiều: dài ≥ 0.5·k·Golden (đáy bụng R)
            if segs[i][0]!='L': continue
            ia=idx[n_-1]; P0=np.array(prevA[i],float); p=np.array(orig[i][-1],float); dx0=p[0]-P0[0]
            if abs(p[1]-P0[1])>1.0 or abs(dx0)<5: continue
            ln=(newA[i][0]-newA[ia][0])*np.sign(dx0); mn=0.5*k*abs(dx0)
            if ln>=mn: continue
            tA=geo[ia][1]                                   # nét trước điểm đầu: đứng → giữ điểm đầu, dời điểm cuối
            if abs(tA[1])>0.9: newA[i]=np.array([newA[ia][0]+np.sign(dx0)*mn,newA[i][1]])
            else: newA[ia]=np.array([newA[i][0]-np.sign(dx0)*mn,newA[ia][1]])
        flare=set()                                        # C3: chân loe giữ nguyên cỡ Golden (dời theo mép thân)
        if keep_flare:
            for n_,i in enumerate(idx):
                if segs[i][0]!='C': continue
                P0=np.array(prevA[i],float); p=np.array(orig[i][-1],float); dx,dy=p-P0
                onl=lambda q: abs(q[1])<1.5 or abs(q[1]-CAP)<1.5
                if abs(dx)<=FLARE_DX and 12<=abs(dy)<=FLARE_DY and onl(p)!=onl(P0):
                    adj=segs[idx[(n_+1)%len(idx)]][0] if onl(P0) else segs[idx[n_-1]][0]
                    if (abs(dx)>55 or abs(dy)>110) and adj!='L': continue   # C3c loe cao (A) phải mọc từ nét thẳng; đáy chéo cong số 2, † ‡ không phải loe
                    flare.add(i); ip=idx[n_-1]
                    if onl(p): newA[i]=newA[ip]+(p-P0)
                    else: newA[ip]=newA[i]+(P0-p)
        FX={}                                              # C3b: điểm bắt đầu loe dời lên theo mép thân FLARE_UP u (loe xòe hơn)
        if keep_flare and FLARE_UP>0:
            for n_,i in enumerate(idx):
                if i not in flare: continue
                ip=idx[n_-1]; P0=np.array(prevA[i],float); p=np.array(orig[i][-1],float)
                nearEnd = abs(P0[1])<1.5 or abs(P0[1]-CAP)<1.5       # đầu đoạn nằm trên đường kẻ → điểm cuối là điểm bắt đầu loe
                nk = i if nearEnd else ip; fk = ip if nearEnd else i
                other = idx[(n_+1)%nI] if nearEnd else idx[n_-2]     # nét thân kề điểm bắt đầu loe
                N0=newA[nk].copy(); F0=newA[fk]; Q=newA[other]; v=Q-N0; L=np.linalg.norm(v)
                if L<30 or abs(v[1])/L<0.5: continue           # nét thân kề quá ngắn (Æ, chân trong A) → không dời
                u=v/L; step=min(FLARE_UP/abs(u[1]), 0.4*L)
                newA[nk]=N0+u*step; FX[i]=(N0,newA[nk].copy(),F0.copy())
        for n_,i in enumerate(idx):
            k_,ps=segs[i]; X=newA[i]; P0=np.array(prevA[i],float); X0=newA[idx[n_-1]]
            if i in FX:                                    # dựng đoạn loe theo neo cũ rồi biến đổi affine: neo cũ → neo mới, đầu loe đứng yên
                N0,N1,F0=FX[i]
                if np.linalg.norm(X-N1)<1e-6: X=N0
                else: X0=N0
            if k_=='C' and i in STR:
                r1,r2=STR[i]; ps[0]=list(X0+(X-X0)*r1); ps[1]=list(X0+(X-X0)*r2)
            elif k_=='C':
                kk=1.0 if i in flare else k
                h1=np.array(orig[i][0],float); h2=np.array(orig[i][1],float); p=np.array(orig[i][2],float)
                ps[0]=list(X0+[kk*(h1[0]-P0[0]),h1[1]-P0[1]]); ps[1]=list(X+[kk*(h2[0]-p[0]),h2[1]-p[1]])
            if i in FX:
                N0,N1,F0=FX[i]; d0=N0-F0; d1=N1-F0
                if abs(d0[1])>1e-6:
                    f=d1[1]/d0[1]; sh=(d1[0]-d0[0])/d0[1]
                    mp=lambda q: list(F0+np.array([(q[0]-F0[0])+sh*(q[1]-F0[1]), f*(q[1]-F0[1])]))
                    if k_=='C': ps[0]=mp(ps[0]); ps[1]=mp(ps[1])
                X=newA[i]
            ps[-1]=list(X)
        if segs[0][0]=='M': segs[0][1][0]=list(segs[idx[-1]][1][-1])
        out.append(segs)
    return GD.fmt(out)

def k_arm_target(d,T0):
    """C5: K — tay trên dày bằng chân dưới (nét chéo, giữa thân phải và mép phải)"""
    M={}; condense1(d,1.0,segTs={},segMid=M)
    xs=[p[0] for (p,t) in M.values()]; stemR=None
    diag=lambda t: 0.25<abs(t[1])/max(np.linalg.norm(t),1e-9)<0.97
    leg=[T0[key] for key,(p,t) in M.items() if diag(t) and 120<p[1]<330 and T0.get(key) and T0[key]<200]
    if not leg: return T0
    tl=float(np.median(leg)); T=dict(T0)
    for key,(p,t) in M.items():
        if diag(t) and 420<p[1]<640 and T0.get(key) and T0[key]<tl: T[key]=tl
    return T
def condense(d, k, iters=4, glyph=None, **kw):
    """co + bù lặp: đo độ dày từng đoạn sau co, nhân hệ số cho đoạn lệch (0.6–1.8) để bằng Golden"""
    T0={}; condense1(d,1.0,segTs=T0)               # k=1 → chỉ đo
    add=None
    if glyph in ('K','Ķ','Ǩ'):
        Tt=k_arm_target(d,T0); add={key:Tt[key]-T0[key] for key in Tt if T0.get(key) and Tt[key]>T0[key]}; kw['add']=add
        T0=Tt
    corr={}; out=condense1(d,k,corr=corr,**kw)
    for _ in range(iters):
        T1={}; condense1(out,1.0,segTs=T1)
        ch=False
        for key,t0 in T0.items():
            t1=T1.get(key)
            if t0 and t1 and t0<200 and abs(t1-t0)>1.0:
                if add and key in add: add[key]=max(0.0,add[key]+0.8*(t0-t1))
                else: corr[key]=min(1.8,max(0.6,corr.get(key,1.0)*(1+ (t0/t1-1)*1.6)))
                ch=True
        if not ch: break
        out=condense1(d,k,corr=corr,**kw)
    return out

def _u(v):
    v=np.asarray(v,float); n=np.linalg.norm(v); return v/n if n>1e-9 else None
def g1_restore(od, nd, tol=0.5):
    """nút trơn ở Golden (lệch tiếp tuyến < tol°) phải trơn sau khi co: L–L thẳng hàng → chiếu nút lên đường nối;
    L–C → tay C theo hướng L; C–C → hai tay theo hướng trung bình (giữ độ dài)"""
    oc=GD.parse(od); nc=GD.parse(nd)
    for co,cn in zip(oc,nc):
        cn[:]=[[k,[list(p) for p in ps]] for k,ps in cn]
        idx=[j for j,(k,ps) in enumerate(co) if ps and k!='M']; n=len(idx)
        def st(c,m): return c[idx[m-1]][1][-1]
        def tin(c,m):   # tiếp tuyến vào nút cuối đoạn m
            k,ps=c[idx[m]]; p=ps[-1]
            q=ps[1] if k=='C' and math.dist(ps[1],p)>1e-6 else (ps[0] if k=='C' and math.dist(ps[0],p)>1e-6 else st(c,m))
            return _u(np.subtract(p,q))
        def tout(c,m):
            m2=(m+1)%n; k,ps=c[idx[m2]]; p=c[idx[m]][1][-1]
            q=ps[0] if k=='C' and math.dist(ps[0],p)>1e-6 else (ps[1] if k=='C' and math.dist(ps[1],p)>1e-6 else ps[-1])
            return _u(np.subtract(q,p))
        for m in range(n):
            a,b=tin(co,m),tout(co,m)
            if a is None or b is None or float(np.dot(a,b))<math.cos(math.radians(tol)): continue
            m2=(m+1)%n; ka=cn[idx[m]][0]; kb=cn[idx[m2]][0]; P=np.array(cn[idx[m]][1][-1],float)
            if ka=='L' and kb=='L':
                A=np.array(st(cn,m),float); B=np.array(cn[idx[m2]][1][-1],float); u=_u(B-A)
                if u is None: continue
                Q=A+u*np.dot(P-A,u); cn[idx[m]][1][-1]=list(Q)
                if m2==0 or idx[m2]==idx[0]: pass
            elif ka=='L' and kb=='C':
                u=_u(P-np.array(st(cn,m),float)); h=np.array(cn[idx[m2]][1][0],float); L=np.linalg.norm(h-P)
                if u is not None and L>1e-6: cn[idx[m2]][1][0]=list(P+u*L)
            elif ka=='C' and kb=='L':
                u=_u(np.array(cn[idx[m2]][1][-1],float)-P); h=np.array(cn[idx[m]][1][1],float); L=np.linalg.norm(P-h)
                if u is not None and L>1e-6: cn[idx[m]][1][1]=list(P-u*L)
            else:
                h1=np.array(cn[idx[m]][1][1],float); h2=np.array(cn[idx[m2]][1][0],float)
                u1=_u(P-h1); u2=_u(h2-P)
                if u1 is None or u2 is None: continue
                u=_u(u1+u2); cn[idx[m]][1][1]=list(P-u*np.linalg.norm(P-h1)); cn[idx[m2]][1][0]=list(P+u*np.linalg.norm(h2-P))
        if cn[0][0]=='M': cn[0][1][0]=list(cn[idx[-1]][1][-1])
    return GD.fmt(nc)
_condense_raw=condense
def condense(d,k,**kw):
    return g1_restore(d,_condense_raw(d,k,**kw))
