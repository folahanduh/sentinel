import numpy as np, zlib, base64, json, sys
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize, split
from shapely import affinity, segmentize, contains_xy
from scipy.spatial import Delaunay
rng=np.random.default_rng(5); PI=np.pi
# ---------- sculpting ----------
def ell(p,c,r):
    q=(p-np.array(c)); r=np.array(r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1)+1e-9
    return k0*(k0-1)/k1
def cap(p,a,b,r,r2=None):
    a=np.array(a,float);b=np.array(b,float); r2=r if r2 is None else r2
    h=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-h[...,None]*(b-a),axis=-1)-(r+(r2-r)*h)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def ssub(a,b,k): return -smin(-a,b,k)
def U(k,*d):
    o=d[0]
    for x in d[1:]: o=smin(o,x,k)
    return o
def sym(p): q=p.copy(); q[...,0]=np.sqrt(q[...,0]**2+1e-5); return q
def smax(a,b,k): return -smin(-a,-b,k)
def pl(p,n,d): n=np.array(n,float);n/=np.linalg.norm(n); return p@n-d
def skull(p): p=sym(p); return U(.1,ell(p,(0,.27,-.15),(.67,.7,.88)),ell(p,(0,-.25,-.35),(.5,.55,.55)))
def head(p):
    p=sym(p)
    d=U(.1,ell(p,(0,.27,-.15),(.67,.7,.88)),ell(p,(0,-.2,.14),(.56,.98,.74)),ell(p,(0,-.25,-.35),(.5,.55,.55)))
    d=smax(d,pl(p,(.86,-.2,.46),.545),.05)              # flat cheek down to the jaw
    d=smax(d,pl(p,(.62,-.72,.30),.735),.05)             # jaw undercut
    d=smax(d,pl(p,(.46,.0,.888),.80),.04)               # keel down the mask
    d=smax(d,pl(p,(0,-.62,.78),1.03),.05)
    d=U(.045,d,cap(p,(.0,.15,.765),(.60,.36,.22),.062,.03))        # brow
    d=U(.09,d,cap(p,(.17,-.2,.66),(.60,.02,.02),.045,.02))           # cheekbone
    d=ssub(d,ell(p,(.275,.035,.86),(.215,.088,.2)),.03)
    d=ssub(d,ell(p,(.47,-.42,.62),(.12,.26,.18)),.06)
    d=U(.05,d,cap(p,(0,-.84,.6),(.16,-.8,.5),.09,.09))
    return d
def torso(p):
    p=sym(p)
    d=U(.22,ell(p,(0,-2.7,-.1),(1.3,1.25,.78)),ell(p,(0,-4.1,-.02),(.82,1.4,.55)),ell(p,(.95,-3.0,-.22),(.4,.95,.48)))
    d=U(.12,d,ell(p,(.6,-2.38,.4),(.68,.46,.42)),cap(p,(.1,-1.5,-.25),(1.35,-1.98,-.2),.27,.3))
    d=ssub(d,cap(p,(0,-1.9,.98),(0,-3.0,1.0),.09),.12)
    for y in(-3.45,-3.95,-4.45): d=smin(d,ell(p,(.26,y,.42),(.23,.22,.17)),.06)
    d=U(.1,d,ell(p,(.72,-3.75,.2),(.2,.6,.3)),cap(p,(.15,-1.72,.42),(1.2,-1.86,.3),.09,.1))
    return d
def neck(p): return np.linalg.norm((p-np.stack([0*p[...,0],p[...,1],-.12+.1*(p[...,1]+1.7)],-1))*np.array([1,0,1/.95]),axis=-1)-(.45+.12*np.clip((-1.2-p[...,1])/.5,0,1)**1.5)
SH=(1.8,-2.2,-.1)
def paul(p): return U(.12,ell(p,SH,(.6,.46,.6)),ell(p,(2.02,-2.5,-.08),(.45,.6,.48)))
A0,A1,A2=np.array((2.02,-2.7,-.12)),np.array((2.26,-3.95,-.16)),np.array((2.42,-5.5,.42))
def uparm(p): return U(.12,cap(p,A0,A1,.36,.29),ell(p,(2.1,-3.25,.12),(.27,.5,.27)),ell(p,(2.14,-3.35,-.38),(.26,.5,.22)))
def fore(p): return U(.12,cap(p,A1+(0,-.35,.05),A2,.3,.24),ell(p,(2.36,-4.75,.12),(.36,.55,.36)))
def frame(d):
    d=d/np.linalg.norm(d); x=np.array((1.,0,0)) if abs(d[0])<.9 else np.array((0,0,1.)); x=x-d*(x@d); x/=np.linalg.norm(x); return d,x,np.cross(x,d)
def sph(c,ax=(0,1,0)):
    up,x,z=frame(np.array(ax,float)); c=np.array(c,float); z=np.cross(x,up)
    def f(u,v): return np.broadcast_to(c,(len(u),3)),(np.sin(v)*np.sin(u))[:,None]*x+np.cos(v)[:,None]*up+(np.sin(v)*np.cos(u))[:,None]*z
    return f
def cyl(a,b):
    a=np.array(a,float);b=np.array(b,float); d=b-a; up,x,z=frame(-d); z=np.cross(x,up)
    def f(u,v): return a+v[:,None]*d,np.sin(u)[:,None]*x+np.cos(u)[:,None]*z
    return f
def tor(u,v):
    a=np.clip(1-v/.28,0,1)**1.1*1.12; y=np.where(v<.28,-2.05-.15*v/.28,-2.2-(v-.28)/.72*2.75)
    o=np.stack([0*u,y,0*u-.05],-1); return o,np.stack([np.cos(a)*np.sin(u),np.sin(a),np.cos(a)*np.cos(u)],-1)
def lifts(LF,uv):
    o=np.zeros(len(uv));i=0
    for f,m in LF:
        if f is not None: o[i:i+m]=f(uv[i:i+m,0],uv[i:i+m,1])
        i+=m
    return o
def ALL(p):
    q=sym(p); return np.minimum.reduce([head(p),neck(p),torso(p),paul(q),uparm(q),fore(q)])
class Surf:
    def __init__(s,sdf,ray,far): s.sdf,s.ray,s.far=sdf,ray,far
    def pos(s,u,v):
        o,d=s.ray(u,v); t=np.full(len(u),s.far)
        for _ in range(70): t=t-np.clip(s.sdf(o+d*t[:,None]),-.3,.3)*.8; 
        return o+d*np.maximum(t,.01)[:,None]
    def nor(s,p):
        e=.004; g=np.stack([s.sdf(p+e*np.eye(3)[i])-s.sdf(p-e*np.eye(3)[i]) for i in range(3)],-1); return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
# ---------- mesh sink ----------
V=[];I=[];L=[];nv=0; REPORT={}
def polys(g):
    if g.is_empty: return []
    return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>2e-5]
def tri(poly,step,ax):
    P=affinity.scale(poly,ax,1,origin=(0,0)); P=segmentize(P,step*1.35); pts=[np.array(P.exterior.coords)[:-1]]+[np.array(r.coords)[:-1] for r in P.interiors]
    x0,y0,x1,y1=P.bounds; gx,gy=np.meshgrid(np.arange(x0+step/2,x1,step*1.3),np.arange(y0+step/2,y1,step*1.3)); g=np.stack([gx.ravel(),gy.ravel()],-1)
    if len(g):
        inn=P.buffer(-step*.45); g=g[contains_xy(inn,g[:,0],g[:,1])] if not inn.is_empty else g[:0]
    A=np.concatenate(pts+[g])
    if len(A)<3: return None
    try: T=Delaunay(A).simplices
    except Exception: return None
    c=A[T].mean(1); T=T[contains_xy(P,c[:,0],c[:,1])]
    a,b,cc=A[T[:,0]],A[T[:,1]],A[T[:,2]]; ar=(b[:,0]-a[:,0])*(cc[:,1]-a[:,1])-(b[:,1]-a[:,1])*(cc[:,0]-a[:,0]); T=T[np.abs(ar)>1e-9]; ar=ar[np.abs(ar)>1e-9]; T[ar<0]=T[ar<0][:,::-1]
    A=A/np.array([ax,1]); return A,T
class Comp:
    def __init__(s,name,surf,group,uvs,explode_c,flip): s.n,s.s,s.g,s.uvs,s.ec,s.flip=name,surf,group,uvs,np.array(explode_c,float),flip; s.jobs=[]
    def plate(s,poly,h,th,bev,tone,step=.06,flag=0,line=1,k=None,mir=True,ek=1,eid=None,lift=None):
        """poly in uv; h outer height; th thickness; flag 1 jaw 2 slat"""
        for P in polys(poly):
            c=P.representative_point(); ax=s.aniso(c.y)
            s.jobs.append((P,h,th,bev,tone,step,flag,line,(eid if eid is not None else (c.x,c.y)),k if k is not None else .55+.75*rng.random(),mir,ax,lift))
    def aniso(s,v): return 1
    def bake(s):
        global nv
        U_=[];H=[];OUT=[];W=[];META=[];TR=[];LN=[];n=0;ln=0
        LF=[]
        for P,h,th,bev,tone,step,flag,line,ec,k,mir,ax,lift in s.jobs:
            top=affinity.scale(affinity.scale(P,ax,1,origin=(0,0)).buffer(-bev,join_style=2),1/ax,1,origin=(0,0)) if bev else P
            for Q in polys(top):
                r=tri(Q,step,ax)
                if r is None: continue
                A,T=r; m=len(A); U_.append(A);H.append(np.full(m,h));OUT.append(np.zeros((m,2)));LF.append((lift,m));W.append(np.zeros(m));META.append((m,ec,k,tone,flag,mir)); TR.append((T+n,mir)); n+=m
                rings=[np.array(segmentize(affinity.scale(Q,ax,1,origin=(0,0)),step*1.35).exterior.coords)]+[np.array(i.coords) for i in segmentize(affinity.scale(Q,ax,1,origin=(0,0)),step*1.35).interiors]
                for R in rings:
                    e=np.diff(R,axis=0); q=len(e); ln_=np.linalg.norm(e,axis=1); 
                    if q<3: continue
                    sg=1 if np.sum(R[:-1,0]*R[1:,1]-R[1:,0]*R[:-1,1])>0 else -1
                    o=np.stack([e[:,1],-e[:,0]],-1)/(ln_[:,None]+1e-12)*sg
                    # hard-edged quads: bevel then wall
                    a=R[:-1];b=R[1:]; bo=o*bev
                    for (h0,h1,f0,f1,w0,w) in (((h,h-bev*.134,0,.5,0.,.58),(h-bev*.134,h-bev*.5,.5,.866,.58,1.73),(h-bev*.5,h-bev,.866,1,1.73,6.)) if bev>.007 else ((h,h-bev*.8,0,1,.4,1.6),) if bev>.003 else ())+((h-bev,h-th,1,1,6.,6.),):
                        quad=np.stack([a+bo*f0,b+bo*f0,b+bo*f1,a+bo*f1],1).reshape(-1,2)
                        hh=np.tile([h0,h0,h1,h1],q); U_.append(quad/np.array([ax,1]));LF.append((lift,4*q));H.append(hh);OUT.append(np.repeat(o,4,0)/np.array([ax,1]));W.append(np.tile([w0,w0,w,w],q)+1e-4);META.append((4*q,ec,k,tone,flag,mir))
                        b0=n+4*np.arange(q); t=np.concatenate([np.stack([b0,b0+3,b0+2],-1),np.stack([b0,b0+2,b0+1],-1)]); t=t if sg>0 else t[:,::-1]; TR.append((t,mir)); n+=4*q
                    if line: LN.append((np.stack([a,b],1).reshape(-1,2)/np.array([ax,1]),h+.004,ec,k,flag,mir,line,lift))
        uv=np.concatenate(U_);H=np.concatenate(H);H=H+lifts(LF,uv);OUT=np.concatenate(OUT);W=np.concatenate(W)
        p=s.s.pos(uv[:,0],uv[:,1]);N=s.s.nor(p)
        e=.004;q=p.copy();mk=W>0;uv2=uv[mk]+OUT[mk]*e/np.maximum(np.linalg.norm(OUT[mk],axis=1,keepdims=True),1e-9);dq=s.s.pos(uv2[:,0],uv2[:,1])-p[mk];dq-=N[mk]*np.sum(dq*N[mk],1,keepdims=True);dq/=np.linalg.norm(dq,axis=1,keepdims=True)+1e-9
        nn=N.copy();nn[mk]=N[mk]+dq*W[mk][:,None];nn/=np.linalg.norm(nn,axis=1,keepdims=True)
        pos=p+N*H[:,None]
        ao=np.ones(len(pos))
        for dd,ww in((.04,.3),(.1,.32),(.22,.3),(.45,.22)): ao-=ww*np.clip((dd-ALL(p+N*dd))/dd,0,1)*1.35
        ao=np.clip(ao,.06,1)*np.where(H<-.02,.45,1)
        ecs=np.array([m[1] for m in META]);cp=s.s.pos(ecs[:,0],ecs[:,1]);cn=s.s.nor(cp);cd=cn*.7+(cp-s.ec)/np.linalg.norm(cp-s.ec,axis=1,keepdims=True)*.6;cd/=np.linalg.norm(cd,axis=1,keepdims=True)
        rep=np.array([m[0] for m in META]);D=np.repeat(cd,rep,0);K=np.repeat([m[2] for m in META],rep);TN=np.repeat([m[3] for m in META],rep);FL=np.repeat([m[4] for m in META],rep);MI=np.repeat([m[5] for m in META],rep)
        T=np.concatenate([t for t,_ in TR]);TM=np.concatenate([np.full(len(t),m) for t,m in TR])
        if s.flip: T=T[:,::-1]
        # orient by normals
        f=np.cross(pos[T[:,1]]-pos[T[:,0]],pos[T[:,2]]-pos[T[:,0]]);bad=np.sum(f*nn[T].mean(1),1)<0;T[bad]=T[bad][:,::-1]
        rec=np.concatenate([pos,nn,uv*np.array(s.uvs),D,K[:,None],TN[:,None]+16*FL[:,None],ao[:,None]*255,np.full((len(pos),1),s.g)],1)
        V.append(rec);I.append(T+nv);nv+=len(rec)
        if TM.any():
            t=T[TM.astype(bool)];used=np.unique(t);rec[used,14]+=16
        if LN:
            lu=np.concatenate([l[0] for l in LN]);lr=np.array([len(l[0]) for l in LN]);lp=s.s.pos(lu[:,0],lu[:,1]);lp=lp+s.s.nor(lp)*(np.repeat([l[1] for l in LN],lr)+lifts([(l[7],len(l[0])) for l in LN],lu))[:,None]
            le=np.array([l[2] for l in LN]);c=s.s.pos(le[:,0],le[:,1]);cn=s.s.nor(c);cd=cn*.7+(c-s.ec)/np.linalg.norm(c-s.ec,axis=1,keepdims=True)*.6;cd/=np.linalg.norm(cd,axis=1,keepdims=True)
            q=np.concatenate([lp,np.repeat(cd,lr,0),np.repeat([l[3] for l in LN],lr)[:,None],np.repeat([l[4] for l in LN],lr)[:,None],np.full((len(lp),1),s.g),np.repeat([l[6] for l in LN],lr)[:,None]],1);L.append(q)
            mm=np.repeat([l[5] for l in LN],lr).astype(bool)
            if mm.any(): q[mm,8]+=16
        REPORT[s.n]=(len(s.jobs),len(rec))
# ---------- panelling ----------
def mirror(ls): return [np.array(l,float)*[-1,1] for l in ls]
def cells(lines,dom,symm=True):
    ls=[LineString(l) for l in lines]+([LineString(l) for l in mirror(lines)] if symm else [])
    return list(polygonize(unary_union(ls+[dom.exterior])))
def jogcut(P,ax):
    Q=affinity.scale(P,ax,1,origin=(0,0));r=np.array(Q.minimum_rotated_rectangle.exterior.coords);e0,e1=r[1]-r[0],r[2]-r[1]
    if np.linalg.norm(e0)<np.linalg.norm(e1): r=np.roll(r[:-1],-1,0);r=np.vstack([r,r[:1]]);e0,e1=r[1]-r[0],r[2]-r[1]
    f=.36+.28*rng.random();j=(rng.random()-.5)*.3;a=r[0]+e0*f-e1*.1;b=r[0]+e0*f+e1*.42;c=r[0]+e0*(f+j)+e1*.58;d=r[0]+e0*(f+j)+e1*1.1
    g=split(Q,LineString([a,b,c,d]));return [affinity.scale(x,1/ax,1,origin=(0,0)) for x in g.geoms]
def subdivide(P,A,axf):
    ax=axf(P.centroid.y)
    if P.area*ax<A: return [P]
    o=jogcut(P,ax)
    return [P] if len(o)<2 else [y for x in o for y in subdivide(x,A*(.8+.5*rng.random()),axf)]
def ibuf(P,d,ax,j=2): return affinity.scale(affinity.scale(P,ax,1,origin=(0,0)).buffer(d,join_style=j),1/ax,1,origin=(0,0))
def armour(C,cs,axf,A,gap,skip,flagf=lambda c:0,tonef=None,sym_=True,greeb=.25,maxh=.02,step=.05,scale=1.,bev=.014,lift=None):
    C.aniso=axf
    for P in cs:
        c0=P.centroid
        if sym_ and c0.x<-1e-3: continue
        cen=sym_ and abs(c0.x)<1e-3
        if skip(P.representative_point()): continue
        for Q in ([P] if cen else subdivide(P,A,axf)):
            c=Q.representative_point();ax=axf(c.y);q=ibuf(ibuf(Q,-gap-.014*scale,ax),.014*scale,ax,1)
            if q.is_empty: continue
            a=Q.area*ax;h=rng.random()*maxh;tone=tonef(c) if tonef else rng.choice([0,1,1,2]);k=.5+.8*rng.random()
            kw=dict(flag=flagf(c),k=k,mir=sym_ and not cen,eid=(c.x,c.y),lift=lift)
            C.plate(q,h,.08*scale,bev*scale,tone,step=step,**kw)
            if rng.random()>greeb or a<.012*scale**2: continue
            inn=ibuf(ibuf(q,-.05*scale,ax),.012*scale,ax,1)
            if inn.is_empty: continue
            if rng.random()<.6: C.plate(inn,h+.012*scale,.03*scale,.008*scale,tone,step=step,line=2,**kw)
            else:
                R=affinity.scale(inn,ax,1,origin=(0,0));w=.02*scale;an=rng.choice([20,-20,0]);o0=R.bounds[:2];R0=affinity.rotate(R,-an,origin=o0);bx=R0.bounds;y=bx[1]+w
                while y<bx[3]-w*.5: C.plate(affinity.scale(affinity.rotate(R0.intersection(box(bx[0],y,bx[2],y+w)),an,origin=o0),1/ax,1,origin=(0,0)),h+.012*scale,.02*scale,.004*scale,2,line=0,step=step,**kw);y+=w*1.9
def guts(C,dom,axf,du,dv,h0,skip=lambda c:False,flagf=lambda c:0,mir_=False):
    v=dom[1]
    while v<dom[3]:
        ax=max(axf(v),.15);u=dom[0]+rng.random()*du/ax
        while u<dom[2]:
            w=du/ax*rng.choice([.5,.8,1.4]);c=Point(u+w/2,v+dv/2)
            if not skip(c): C.plate(box(u+.008/ax,v+.008,min(u+w-.008/ax,dom[2]),v+dv-.008),h0-rng.choice([0,.015,.03,.05]),.06,0,4,step=.16,line=3 if rng.random()<.18 else 0,k=.05,mir=mir_,flag=flagf(c))
            u+=w
        v+=dv
sinax=lambda v:max(.22,np.sin(np.clip(v,.02,3.12)))
only=sys.argv[1:] 
# HEAD
H=Comp('head',Surf(head,sph((0,-.05,0)),2.2),0,(11,14),(0,.05,-.1),0);H.aniso=sinax
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
hl=[[(0,.8),(0,3.0)],[(0,1.215),(.4,1.07),(.95,.93),(1.8,.9)],[(0,1.43),(.1,1.43),(.2,1.475),(.5,1.36),(.74,1.255),(1.2,1.2),(1.8,1.16)],
 [(.1,1.43),(.14,1.535),(.3,1.575),(.53,1.51),(.74,1.255)],[(.14,1.535),(.21,1.80),(.62,1.80),(1.1,1.665),(1.8,1.50)],
 [(.21,1.80),(.15,2.0),(0,2.10)],[(.15,2.0),(.36,2.03),(.70,2.12),(1.15,2.03),(1.8,1.88)],[(.62,1.80),(.70,2.12),(.60,2.42),(.5,2.95)],
 [(0,2.42),(.24,2.36),(.60,2.42)],[(.60,2.42),(1.1,2.33),(1.8,2.02)],[(1.15,1.2),(1.1,1.665),(1.15,2.03),(1.1,2.33),(1.0,2.7)]]
dom=Polygon([(-1.75,.8),(1.75,.8),(1.75,2.2),(1.1,2.62),(.5,2.9),(0,2.95),(-.5,2.9),(-1.1,2.62),(-1.75,2.2)])
eyeP=Polygon([(.1,1.43),(.2,1.475),(.5,1.36),(.74,1.255),(.53,1.51),(.3,1.575),(.14,1.535)])
gill=Polygon([(.70,2.12),(1.15,2.03),(1.1,2.33),(.60,2.42)])
jaw=lambda c:1 if abs(c.x)<.66 and c.y>2.06 and not(abs(c.x)<.15 and c.y<2.08) else 0
def ftone(c):
    if c.y<1.25: return 1
    if c.y<1.8 and c.x>.2: return 0
    return 1 if c.y>2.36 else 2 if c.x<.3 else 1
armour(H,cells(hl,dom),sinax,9,.0055,lambda c:eyeP.contains(c) or gill.contains(c),jaw,ftone,step=.03,greeb=0,maxh=.004,bev=.013)
guts(H,(-1.7,.85,1.7,2.6),sinax,.11,.09,-.085,lambda c:eyeP.buffer(.06).contains(Point(abs(c.x),c.y)))
# raised brow blade and cheekbone blade, both sweep back off the head
sw=lambda u,v:.16*ss(.75,1.9,u)
H.plate(Polygon([(.035,1.33),(.2,1.375),(.5,1.265),(.8,1.15),(1.3,1.06),(1.95,.98),(1.4,.95),(.9,.985),(.42,1.12),(.05,1.245)]),.038,.06,.014,0,step=.03,k=.9,lift=lambda u,v:.6*sw(u,v))
H.plate(Polygon([(.27,1.635),(.56,1.585),(.85,1.47),(1.3,1.36),(2.15,1.22),(1.6,1.45),(1.15,1.60),(.68,1.735),(.3,1.745)]),.03,.06,.014,0,step=.03,k=1.0,lift=sw)
# jaw blade
H.plate(Polygon([(.66,2.47),(1.1,2.385),(1.95,1.99),(1.5,2.36),(1.05,2.56),(.64,2.68)]),.03,.05,.012,1,step=.03,k=1.05,lift=lambda u,v:.12*ss(1.0,1.9,u))
# gills: slanted louvres over ember light
H.plate(gill.buffer(-.012),-.05,.02,0,6,line=0)
for i in range(6):
    f0,f1=i/6+.02,(i+1)/6-.035;A=lambda f,g:(np.interp(f,[0,1],[.70+(.60-.70)*g,1.15+(1.1-1.15)*g]),np.interp(f,[0,1],[2.12+(2.42-2.12)*g,2.03+(2.33-2.03)*g]))
    H.plate(Polygon([A(f0+.05,.04),A(f1+.05,.04),A(f1-.05,.96),A(f0-.05,.96)]).intersection(gill.buffer(-.008)),.012,.055,.010,1,step=.03,k=.8)
H.plate(Polygon([(.0,2.0),(.6,2.02),(.6,2.3),(0,2.3)]),-.055,.02,0,6,line=0)
# eyes: one glass lens each, iris is painted in the shader
H.plate(eyeP.buffer(-.004),-.03,.03,0,5,line=0,step=.02)
H.plate(eyeP.buffer(.004).difference(eyeP.buffer(-.016)),-.008,.05,.006,3,line=0,step=.03)
H.bake()
# CROWN: long overlapping blades running from the brow to points behind the skull (u: 1.57 front, 0 top; v: 1.57 midline, 0 ear)
K=Comp('crown',Surf(skull,sph((0,-.02,-.05),(1,0,0)),2.2),0,(11,14),(0,.0,-.1),0);K.aniso=lambda v:max(.3,np.sin(v))
guts(K,(-2.3,.25,1.2,1.56),K.aniso,.12,.1,-.03,mir_=True)
fr=[1.23,1.17,1.02,.80,.52];bk=[-1.62,-1.74,-1.78,-1.74,-1.62];n=5
for i in range(n):
    c0=1.565-i*.235;w=.262
    lo=lambda u,i=i:0
    us=np.linspace(fr[i],bk[i],26);t=(fr[i]-us)/(fr[i]-bk[i]);prof=np.minimum(1,(t/.16)**.6)*np.where(t>.55,1-((t-.55)/.45)**1.7,1)
    top=c0-.006+0*us;bot=c0-w*prof-.10*t**1.5*(i>0)-.004;top2=top-(.10*t**1.5+.12*np.clip((t-.6)/.4,0,1)**1.5)*(i>0)
    P=Polygon(list(zip(us,top2))+list(zip(us[::-1],np.minimum(bot,top2-.002)[::-1]))).buffer(0)
    K.plate(P,.052-.006*i+.02*(n-i)/n,.045,.013,[1,0,1,0,1][i],step=.035,k=.75+.1*i,eid=(us[12],float((top2[12]+bot[12])/2)),lift=lambda u,v,i=i:(.30-.03*i)*ss(.1,-2.2,u)**1.3 if False else (.40-.035*i)*(np.clip((-.2-u)/1.5,0,1)**1.7))
    if i in(1,3): # one inlaid channel on alternate blades
        q=[(u,(a+b)/2) for u,a,b in zip(us[5:17],top2[5:17],bot[5:17])];K.plate(LineString(q).buffer(.018,cap_style=2),.056-.006*i+.02*(n-i)/n+.006,.012,.004,2,step=.05,line=2,k=.75+.1*i,eid=(us[12],float((top2[12]+bot[12])/2)),lift=lambda u,v,i=i:(.40-.035*i)*(np.clip((-.2-u)/1.5,0,1)**1.7))
K.bake()
# NECK
N=Comp('neck',Surf(neck,cyl((0,-.75,-.03),(0,-1.75,-.13)),1.5),1,(8,9),(0,-1.2,-.2),0)
one=lambda v:.42
nl=[[(.16,.1),(.2,1)],[(.5,.1),(.62,1)],[(1.0,0),(1.1,1)],[(1.6,0),(1.6,1)],[(2.3,0),(2.2,1)]]+[[(0,y),(.5,y+.04),(1.6,y-.02),(PI,y)] for y in(.3,.44,.58,.72,.86)]
armour(N,cells(nl,box(-PI,0,PI,1)),one,.5,.010,lambda c:abs(c.x)<.16 and c.y<.3,scale=.7,step=.05,greeb=0,tonef=lambda c:[2,3,2,1][int(c.y*7)%4])
guts(N,(-PI,0,PI,1),one,.12,.07,-.07);N.bake()
# TORSO
T=Comp('torso',Surf(torso,tor,3.4),1,(20,30),(0,-3,-.2),0)
tl=[[(.075,0),(.075,1)],[(0,.05),(.5,.06),(1.2,.05),(PI,.05)],[(.075,.2),(.45,.18),(1.0,.155),(1.5,.13)],[(.075,.45),(.32,.5),(.78,.48),(1.12,.41),(1.38,.29),(1.5,.13)],[(.45,.18),(.52,.32),(.78,.48)],[(.075,.33),(.52,.32),(1.38,.29)],[(.52,.32),(.32,.5)],
 [(.075,.56),(.42,.575),(.92,.56),(1.5,.52),(2.2,.52),(PI,.52)],[(.075,.68),(.38,.69),(.78,.7),(1.5,.67),(2.2,.67),(PI,.67)],[(.075,.8),(.38,.81),(.8,.83),(1.5,.82),(PI,.82)],[(.075,.92),(.4,.93),(.8,.94),(PI,.94)],
 [(.32,.5),(.42,.575),(.38,.69),(.38,.81),(.4,1)],[(.98,.45),(.92,.56),(.78,.7),(.8,.83),(.85,1)],[(1.5,0),(1.5,1)],[(2.2,0),(2.2,1)],[(1.5,.26),(2.2,.28),(PI,.28)],[(1.5,.4),(2.2,.4),(PI,.4)],[(1.5,.13),(2.2,.14),(PI,.14)]]
tax=lambda v:.42
armour(T,cells(tl,box(-PI,0,PI,1)),tax,.05,.0032,lambda c:False,scale=.36,step=.022,maxh=.02,greeb=.22,bev=.05,tonef=lambda c:2 if .55<c.y and c.x<.9 else rng.choice([0,1,1]))
# collar: three standing lames round the neck
G=Comp('gorget',Surf(lambda p:np.linalg.norm(p*[1,0,1.05]+[0,0,.13],axis=-1)-(.60+.55*np.clip((-1.30-p[...,1])/.55,0,1)**1.4),cyl((0,-1.18,-.13),(0,-1.86,-.13)),1.9),1,(9,9),(0,-1.6,-.2),0);G.aniso=lambda v:.75
for a,b,t0,tn in((.10,1.15,.34,0),(1.19,2.2,.12,1),(2.24,3.1,.0,0)):
    G.plate(Polygon([(a,t0+(.3 if a<.2 else 0)),(b,max(0,t0-.2)),(b,.72),(a,.86 if a<.2 else .72)]),.03,.06,.016,tn,step=.05,k=1.0)
    G.plate(Polygon([(a+.05,.9 if a<.2 else .78),(b,.78),(b,1),(a+.05,1.0)]),.0,.06,.014,2,step=.05,k=.8)
G.bake()
guts(T,(-PI,.02,PI,1),tax,.05,.03,-.09);T.bake()
def limb(name,surf,ec,lines,dom,ax,A,sc,uvs,g=1,st=.05,gd=(.1,.08),mh=.02,gb=.2,lift=None):
    C=Comp(name,surf,g,uvs,ec,0);C_m=[]
    armour(C,cells(lines,dom,False),ax,A,.011*sc/.7,lambda c:False,sym_=False,scale=sc,step=st,maxh=mh,greeb=gb,lift=lift,tonef=lambda c:rng.choice([0,1,1,2]))
    guts(C,dom.bounds,ax,*gd,-.08)
    C.jobs=[j[:10]+(True,)+j[11:] for j in C.jobs];C.bake()
ring=lambda vs,o=.0:[[(-PI,v+o*np.cos(-PI)),(-1.5,v),(0,v-o),(1.5,v),(PI,v+o*np.cos(PI))] for v in vs]
vert=lambda us,a,b:[[(u,a),(u+.06,(a+b)/2),(u,b)] for u in us]
PB=[(.95,1.36),(1.30,1.70),(1.64,2.04),(1.98,2.42)]
P_=Comp('pauldron',Surf(paul,sph((1.86,-2.3,-.1),(-1,.42,0)),1.7),1,(9,11),(1.4,-2.3,-.2),0);P_.aniso=sinax
guts(P_,(-PI,.7,PI,2.5),sinax,.14,.12,-.06,mir_=True)
PF=np.pi/2 # in this frame +y is front, pi/2 is up; found by test below
_o,_d=sph((0,0,0),(-1,.42,0))(np.array([0,PI/2,PI,-PI/2]),np.full(4,PI/2));PU=[0,PI/2,PI,-PI/2][int(np.argmax(_d[:,1]))]
for i,(a,b) in enumerate(PB): # overlapping lames draped over the shoulder
    us=np.linspace(-1.95,1.95,40);f=(np.abs(us)/1.95)
    P=Polygon([(u+PU,a+.10*g**2) for u,g in zip(us,f)]+[(u+PU,b-.05+.12*np.exp(-(u/.35)**2)-.16*g**3) for u,g in zip(us[::-1],f[::-1])]).buffer(-.01)
    P_.plate(P,.12-.022*i,.05,.016,[0,1,0,1][i],step=.05,k=.7+.14*i,lift=lambda u,v,a=a,b=b:.045*np.clip((v-a)/(b-a),0,1))
P_.bake()
limb('uparm',Surf(uparm,cyl(A0+(0,.1,0),A1),1.1),(2.1,-3.2,-.15),ring((.16,.5,.86),.04)+vert((-2.3,-.7,.75,2.3),.0,1),box(-PI,0,PI,1),lambda v:.33,.5,.62,(7,14),st=.045)
limb('fore',Surf(fore,cyl(A1+(0,-.3,.04),A2),1.1),(2.3,-4.7,.1),ring((.1,.42,.8),-.04)+vert((-2.2,-.6,.8,2.4),.0,1),box(-PI,0,PI,1),lambda v:.28,.5,.6,(7,16),st=.045)
elb=lambda p:np.maximum(np.linalg.norm((p-(2.28,-4.12,-.13))[...,1:],axis=-1)-.27,np.abs(p[...,0]-2.28)-.3)
limb('elbow',Surf(lambda p:elb(p)-.03,sph((2.28,-4.12,-.13),(1,0,0)),.9),(2.2,-4.1,-.2),ring((.5,.9,1.4,2.1,2.6)),box(-PI,0,PI,PI),sinax,.6,1.2,(8,10),st=.12,gd=(.3,.25))
# ---------- pack ----------
V=np.concatenate(V).astype(np.float32);I=np.concatenate(I);L=np.concatenate(L).astype(np.float32)
print(REPORT,'verts',len(V),'tris',len(I),'linepts',len(L),V[:,:3].min(0),V[:,:3].max(0))
q=lambda a,s,t:np.round(np.clip(a*s,np.iinfo(t).min,np.iinfo(t).max)).astype(t)
parts=[q(V[:,:3],5000,np.int16),q(V[:,3:6],127,np.int8),q(V[:,6:8]*300,1,np.int16),q(V[:,8:11],127,np.int8),q(np.stack([V[:,11]*100,V[:,12],V[:,13],V[:,14]],1),1,np.uint8),I.astype(np.uint32),q(L[:,:3],5000,np.int16),q(L[:,3:6],127,np.int8),q(np.stack([L[:,6]*100,L[:,9],L[:,7],L[:,8]],1),1,np.uint8)]
# delta-code indices per triangle stream for compression
I2=I.astype(np.int64);d=np.diff(I2.ravel(),prepend=0);zz=((d<<1)^(d>>63)).astype(np.uint32);parts[5]=zz
raw=b''.join(np.stack([p.ravel().view(np.uint8).reshape(-1,p.itemsize)[:,b] for b in range(p.itemsize)]).tobytes() if p.itemsize>1 else np.ascontiguousarray(p.T if p.ndim>1 else p).tobytes() for p in parts)
c=zlib.compressobj(9,zlib.DEFLATED,-15);z=c.compress(raw)+c.flush()
open('body.json','w').write('{"v":%d,"t":%d,"l":%d,"d":"%s"}'%(len(V),len(I),len(L),base64.b64encode(z).decode()))
print('raw',len(raw)/1e6,'packed',len(z)/1e6)
