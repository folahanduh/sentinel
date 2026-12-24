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
def head(p):
    p=sym(p)
    d=U(.16,ell(p,(0,.34,-.14),(.69,.72,.88)),ell(p,(0,-.05,.2),(.55,.72,.6)),ell(p,(0,-.62,.22),(.4,.42,.5)))
    d=U(.09,d,ell(p,(0,-.93,.55),(.25,.15,.2)),ell(p,(.41,-.55,.02),(.13,.27,.27)))
    d=U(.07,d,cap(p,(.2,-.21,.66),(.55,-.03,.3),.05,.06),cap(p,(.05,.16,.76),(.5,.36,.5),.075,.05))
    d=ssub(d,ell(p,(.27,.05,.93),(.21,.115,.2)),.05)
    d=ssub(d,ell(p,(.52,-.42,.6),(.17,.24,.26)),.1)
    d=ssub(d,ell(p,(.84,.22,.28),(.16,.26,.3)),.1)
    d=U(.05,d,cap(p,(0,.17,.76),(0,-.24,.82),.05,.055),ell(p,(0,-.58,.66),(.26,.2,.14)))
    d=U(.05,d,cap(p,(0,.55,.72),(0,1.0,-.1),.07,.07))
    return d
def torso(p):
    p=sym(p)
    d=U(.22,ell(p,(0,-2.7,-.1),(1.3,1.25,.78)),ell(p,(0,-4.1,-.02),(.82,1.4,.55)),ell(p,(.95,-3.0,-.22),(.4,.95,.48)))
    d=U(.12,d,ell(p,(.6,-2.38,.4),(.68,.46,.42)),cap(p,(.1,-1.5,-.25),(1.35,-1.98,-.2),.27,.3))
    d=ssub(d,cap(p,(0,-1.9,.98),(0,-3.0,1.0),.09),.12)
    for y in(-3.45,-3.95,-4.45): d=smin(d,ell(p,(.26,y,.42),(.23,.22,.17)),.06)
    d=U(.1,d,ell(p,(.72,-3.75,.2),(.2,.6,.3)),cap(p,(.15,-1.72,.42),(1.2,-1.86,.3),.09,.1))
    return d
def neck(p): return np.linalg.norm((p-np.stack([0*p[...,0],p[...,1],-.12+.1*(p[...,1]+1.7)],-1))*np.array([1,0,1/.95]),axis=-1)-(.4+.1*np.clip((-1.25-p[...,1])/.5,0,1)**2)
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
    def plate(s,poly,h,th,bev,tone,step=.06,flag=0,line=1,k=None,mir=True,ek=1,eid=None):
        """poly in uv; h outer height; th thickness; flag 1 jaw 2 slat"""
        for P in polys(poly):
            c=P.representative_point(); ax=s.aniso(c.y)
            s.jobs.append((P,h,th,bev,tone,step,flag,line,(eid if eid is not None else (c.x,c.y)),k if k is not None else .55+.75*rng.random(),mir,ax))
    def aniso(s,v): return 1
    def bake(s):
        global nv
        U_=[];H=[];OUT=[];W=[];META=[];TR=[];LN=[];n=0;ln=0
        for P,h,th,bev,tone,step,flag,line,ec,k,mir,ax in s.jobs:
            top=affinity.scale(affinity.scale(P,ax,1,origin=(0,0)).buffer(-bev,join_style=2),1/ax,1,origin=(0,0)) if bev else P
            for Q in polys(top):
                r=tri(Q,step,ax)
                if r is None: continue
                A,T=r; m=len(A); U_.append(A);H.append(np.full(m,h));OUT.append(np.zeros((m,2)));W.append(np.zeros(m));META.append((m,ec,k,tone,flag,mir)); TR.append((T+n,mir)); n+=m
                rings=[np.array(segmentize(affinity.scale(Q,ax,1,origin=(0,0)),step*1.35).exterior.coords)]+[np.array(i.coords) for i in segmentize(affinity.scale(Q,ax,1,origin=(0,0)),step*1.35).interiors]
                for R in rings:
                    e=np.diff(R,axis=0); q=len(e); ln_=np.linalg.norm(e,axis=1); 
                    if q<3: continue
                    sg=1 if np.sum(R[:-1,0]*R[1:,1]-R[1:,0]*R[:-1,1])>0 else -1
                    o=np.stack([e[:,1],-e[:,0]],-1)/(ln_[:,None]+1e-12)*sg
                    # hard-edged quads: bevel then wall
                    a=R[:-1];b=R[1:]; bo=o*bev
                    for (h0,h1,f0,f1,w) in (((h,h-bev*.8,0,1,.75),) if bev>.003 else ())+((h-bev*.8,h-th,1,1,2.5),):
                        quad=np.stack([a+bo*f0,b+bo*f0,b+bo*f1,a+bo*f1],1).reshape(-1,2)
                        hh=np.tile([h0,h0,h1,h1],q); U_.append(quad/np.array([ax,1]));H.append(hh);OUT.append(np.repeat(o,4,0)/np.array([ax,1]));W.append(np.full(4*q,w));META.append((4*q,ec,k,tone,flag,mir))
                        b0=n+4*np.arange(q); t=np.concatenate([np.stack([b0,b0+3,b0+2],-1),np.stack([b0,b0+2,b0+1],-1)]); t=t if sg>0 else t[:,::-1]; TR.append((t,mir)); n+=4*q
                    if line: LN.append((np.stack([a,b],1).reshape(-1,2)/np.array([ax,1]),h+.004,ec,k,flag,mir,line))
        uv=np.concatenate(U_);H=np.concatenate(H);OUT=np.concatenate(OUT);W=np.concatenate(W)
        p=s.s.pos(uv[:,0],uv[:,1]);N=s.s.nor(p)
        e=.004;q=p.copy();mk=W>0;uv2=uv[mk]+OUT[mk]*e/np.maximum(np.linalg.norm(OUT[mk],axis=1,keepdims=True),1e-9);dq=s.s.pos(uv2[:,0],uv2[:,1])-p[mk];dq-=N[mk]*np.sum(dq*N[mk],1,keepdims=True);dq/=np.linalg.norm(dq,axis=1,keepdims=True)+1e-9
        nn=N.copy();nn[mk]=N[mk]+dq*W[mk][:,None];nn/=np.linalg.norm(nn,axis=1,keepdims=True)
        pos=p+N*H[:,None]
        ecs=np.array([m[1] for m in META]);cp=s.s.pos(ecs[:,0],ecs[:,1]);cn=s.s.nor(cp);cd=cn*.7+(cp-s.ec)/np.linalg.norm(cp-s.ec,axis=1,keepdims=True)*.6;cd/=np.linalg.norm(cd,axis=1,keepdims=True)
        rep=np.array([m[0] for m in META]);D=np.repeat(cd,rep,0);K=np.repeat([m[2] for m in META],rep);TN=np.repeat([m[3] for m in META],rep);FL=np.repeat([m[4] for m in META],rep);MI=np.repeat([m[5] for m in META],rep)
        T=np.concatenate([t for t,_ in TR]);TM=np.concatenate([np.full(len(t),m) for t,m in TR])
        if s.flip: T=T[:,::-1]
        # orient by normals
        f=np.cross(pos[T[:,1]]-pos[T[:,0]],pos[T[:,2]]-pos[T[:,0]]);bad=np.sum(f*nn[T].mean(1),1)<0;T[bad]=T[bad][:,::-1]
        rec=np.concatenate([pos,nn,uv*np.array(s.uvs),D,K[:,None],TN[:,None],FL[:,None],np.full((len(pos),1),s.g)],1)
        V.append(rec);I.append(T+nv);nv+=len(rec)
        if TM.any():
            t=T[TM.astype(bool)];used=np.unique(t);rec[used,14]+=16
        if LN:
            lu=np.concatenate([l[0] for l in LN]);lr=np.array([len(l[0]) for l in LN]);lp=s.s.pos(lu[:,0],lu[:,1]);lp=lp+s.s.nor(lp)*np.repeat([l[1] for l in LN],lr)[:,None]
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
def armour(C,cs,axf,A,gap,skip,flagf=lambda c:0,tonef=None,sym_=True,greeb=1,maxh=.05,step=.06,scale=1.):
    C.aniso=axf
    for P in cs:
        c0=P.centroid
        if sym_ and c0.x<-1e-3: continue
        cen=sym_ and abs(c0.x)<1e-3
        if skip(P.representative_point()): continue
        for Q in ([P] if cen else subdivide(P,A,axf)):
            c=Q.representative_point();ax=axf(c.y);q=ibuf(ibuf(Q,-gap-.008*scale,ax),.008*scale,ax,1)
            if q.is_empty: continue
            a=Q.area*ax;h=rng.choice([0,.012,.024,.04])*maxh/.05;tone=tonef(c) if tonef else rng.choice([0,1,1,2]);fl=flagf(c);k=.5+.8*rng.random();ec=(c.x,c.y);m=sym_ and not cen
            kw=dict(flag=fl,k=k,mir=m,eid=ec);x=rng.random()
            C.plate(q,h,.07*scale,.009*scale,tone,step=step,**kw)
            if a<.012*scale**2 or not greeb: continue
            inn=ibuf(q,-.028*scale,ax)
            if x<.42: # layered plate
                C.plate(inn,h+.016*scale,.02*scale,.006*scale,rng.choice([0,1,2]),step=step,line=2,**kw)
                i2=ibuf(q,-.062*scale,ax)
                if rng.random()<.45 and not i2.is_empty: C.plate(i2,h+.026*scale,.014*scale,.004*scale,rng.choice([2,3]),step=step,line=2,**kw)
            elif x<.62: # vent slats
                R=affinity.scale(inn,ax,1,origin=(0,0));x0,y0,x1,y1=R.bounds;w=.026*scale;an=rng.choice([0,24,-24,90]);R0=affinity.rotate(R,-an,origin=(x0,y0));bx=R0.bounds;y=bx[1]+w
                while y<bx[3]-w*.5: C.plate(affinity.scale(affinity.rotate(R0.intersection(box(bx[0],y,bx[2],y+w)),an,origin=(x0,y0)),1/ax,1,origin=(0,0)),h+.017*scale,.02*scale,.005*scale,rng.choice([2,3]),line=0,step=step,**kw);y+=w*1.75
            else: # edge blocks
                R=ibuf(q,-.018*scale,ax)
                for _ in range(rng.integers(2,5)):
                    bx=R.bounds if not R.is_empty else None
                    if not bx: break
                    x_=rng.uniform(bx[0],bx[2]);y_=rng.uniform(bx[1],bx[3]);w,hh=rng.choice([.03,.05,.09])*scale/ax,rng.choice([.02,.03,.06])*scale
                    C.plate(R.intersection(box(x_-w,y_-hh,x_+w,y_+hh)),h+rng.choice([.012,.02])*scale,.02*scale,.005*scale,rng.choice([0,2,3]),line=2,step=step,**kw)
            # bolts
            co=np.array(ibuf(q,-.017*scale,ax).exterior.coords) if polys(ibuf(q,-.017*scale,ax)) and ibuf(q,-.017*scale,ax).geom_type=='Polygon' else []
            for i in range(0,max(0,len(co)-1),2):
                if rng.random()<.6: C.plate(affinity.scale(Point(0,0).buffer(.0085*scale,2),1/ax,1,origin=(0,0)).buffer(0) if 0 else affinity.translate(affinity.scale(HEX(.0095*scale),1/ax,1),co[i][0],co[i][1]),h+.026*scale,.02*scale,.002*scale,3,line=0,step=.1,**kw)
HEX=lambda q:Polygon([(q*np.cos(a*PI/3),q*np.sin(a*PI/3)) for a in range(6)])
def guts(C,dom,axf,du,dv,h0,skip=lambda c:False,flagf=lambda c:0):
    v=dom[1]
    while v<dom[3]:
        ax=max(axf(v),.15);u=dom[0]+rng.random()*du/ax
        while u<dom[2]:
            w=du/ax*rng.choice([.5,.8,1.4]);c=Point(u+w/2,v+dv/2)
            if not skip(c): C.plate(box(u+.008/ax,v+.008,min(u+w-.008/ax,dom[2]),v+dv-.008),h0-rng.choice([0,.015,.03,.05]),.06,0,4,step=.16,line=3 if rng.random()<.18 else 0,k=.05,mir=False,flag=flagf(c))
            u+=w
        v+=dv
sinax=lambda v:max(.22,np.sin(np.clip(v,.02,3.12)))
only=sys.argv[1:] 
# HEAD
H=Comp('head',Surf(head,sph((0,-.05,0)),2.2),0,(11,14),(0,.05,-.1),0)
hl=[[(.1,0),(.1,.62),(.085,1.0),(.13,1.22),(.1,1.4)],[(0,1.24),(.13,1.22),(.42,1.1),(.72,1.02),(1.02,1.1)],[(0,1.4),(.1,1.4),(.2,1.45),(.46,1.33),(.68,1.24),(1.02,1.24)],
 [(.1,1.4),(.12,1.56),(.27,1.63),(.52,1.57),(.68,1.24)],[(.12,1.56),(.16,1.84),(.1,1.97),(0,1.97)],[(.27,1.63),(.3,1.78),(.16,1.84)],[(.52,1.57),(.85,1.5),(1.18,1.42)],[(1.02,1.1),(1.02,1.24),(1.18,1.42),(1.22,1.75),(1.08,2.08),(.82,2.32)],
 [(.3,1.78),(.58,1.76),(.86,1.86),(1.08,2.08)],[(0,2.04),(.22,2.08),(.44,2.2),(.4,2.42),(.2,2.35),(0,2.33)],[(.1,1.97),(.34,1.95),(.58,2.0),(.82,2.32),(.75,2.62),(.6,2.9)],[(.58,1.76),(.58,2.0),(.44,2.2)],[(.4,2.42),(.56,2.56),(.75,2.62)],[(0,2.66),(.34,2.7),(.56,2.56)],[(0,2.48),(.2,2.5),(.42,2.55),(.56,2.56)],[(.13,2.33),(.15,2.49),(.2,2.7),(.22,3.0)],
 [(.1,.34),(.6,.38),(1.4,.42),(2.4,.42),(PI,.4)],[(.1,.74),(.5,.76),(.98,.72),(1.5,.8),(2.1,.86),(2.7,.84),(PI,.84)],[(.6,.38),(.5,.76),(.42,1.1)],[(1.4,.42),(1.5,.8),(1.46,1.12),(1.02,1.1)],[(.98,.72),(1.02,1.1)],[(2.1,.86),(2.05,1.3),(2.12,1.75),(1.9,2.1)],[(2.4,.42),(2.7,.84),(2.66,1.3),(2.7,2.1)],[(1.46,1.12),(2.05,1.3)],[(2.05,1.3),(2.66,1.3),(PI,1.3)],[(2.12,1.75),(2.7,1.72),(PI,1.72)],
 [(1.18,1.42),(1.36,1.36),(1.8,1.4),(1.86,1.62),(1.76,1.86),(1.4,1.88),(1.22,1.75)],[(1.46,1.12),(1.36,1.36)],[(1.8,1.4),(2.05,1.3)],[(1.76,1.86),(1.9,2.1),(1.5,2.3),(1.1,2.55),(.75,2.62)],[(1.4,1.88),(1.45,2.05),(1.08,2.08)],[(1.45,2.05),(1.5,2.3)]]
dom=Polygon([(-PI,0),(PI,0),(PI,2.1),(1.9,2.12),(1.2,2.75),(0,3.0),(-1.2,2.75),(-1.9,2.12),(-PI,2.1)])
eyeP=Polygon([(.1,1.4),(.2,1.45),(.46,1.33),(.68,1.24),(.52,1.57),(.27,1.63),(.12,1.56)]);mouth=Polygon([(0,2.04),(.22,2.08),(.44,2.2),(.4,2.42),(.2,2.35),(0,2.33),(-.2,2.35),(-.4,2.42),(-.44,2.2),(-.22,2.08)])
jaw=lambda c:1 if (abs(c.x)<1.12 and c.y>2.24+.0*abs(c.x)) or (abs(c.x)<.82 and c.y>2.42) else 0
armour(H,cells(hl,dom),sinax,.075,.011,lambda c:eyeP.contains(c) or mouth.contains(c),jaw,scale=.85,step=.05)
guts(H,(-PI,.1,PI,2.2),sinax,.11,.09,-.075,lambda c:eyeP.buffer(.05).contains(Point(abs(c.x),c.y)))
mt=lambda u:np.interp(abs(u),[0,.22,.44],[2.04,2.08,2.2]);mb=lambda u:np.interp(abs(u),[0,.2,.4,.44],[2.33,2.35,2.42,2.43])
for i in range(5): # louvred mask instead of a mouth
    us=np.linspace(-.42,.42,15);t0,t1=i/5+.035,(i+1)/5-.045
    for lo,hi in((0,7),(7,15)): pass
    for A,B in((-.42,-.03),(-.018,.018),(.03,.42)):
        us=np.linspace(A,B,7);H.plate(Polygon([(u,mt(u)+(mb(u)-mt(u))*t0) for u in us]+[(u,mt(u)+(mb(u)-mt(u))*t1) for u in us[::-1]]).intersection(mouth.buffer(-.012)),.022-.004*i,.06,.008,[1,2,1,2,1][i],flag=2 if i<3 else 1,mir=False,line=1,eid=((A+B)/2,2.2),k=.6)
H.plate(mouth,-.045,.02,0,6,line=0,mir=False,flag=0)
# eyes: recessed glass, iris rings, lids
H.plate(eyeP.buffer(-.01),-.045,.03,0,4,line=0)
e0=(.375,1.455);
def disc(r0,r1,n=20): d=affinity.translate(affinity.scale(Point(0,0).buffer(r1,n//4),1,1),*e0); return d.difference(affinity.translate(Point(0,0).buffer(r0,n//4),*e0)) if r0 else d
clip=eyeP.buffer(-.018)
H.plate(disc(.088,.105).intersection(clip),-.022,.02,.003,2,line=0,step=.03)
H.plate(disc(.056,.074).intersection(clip),-.024,.01,0,5,line=0,step=.02,flag=3);H.plate(disc(0,.03),-.018,.01,0,7,line=0,step=.02,flag=3)
for i in range(12):
    a=i*PI/6;H.plate(LineString([(e0[0]+.034*np.cos(a),e0[1]+.034*np.sin(a)),(e0[0]+.047*np.cos(a),e0[1]+.047*np.sin(a))]).buffer(.004),-.02,.01,0,5,line=0,flag=3)
H.plate(clip.difference(clip.buffer(-.006)),-.028,.01,0,5,line=0,step=.03,flag=4)
H.bake()
# NECK
N=Comp('neck',Surf(neck,cyl((0,-.75,-.03),(0,-1.75,-.13)),1.5),1,(8,9),(0,-1.2,-.2),0)
one=lambda v:.42
nl=[[(.16,.1),(.2,1)],[(.5,.1),(.62,1)],[(1.0,0),(1.1,1)],[(1.6,0),(1.6,1)],[(2.3,0),(2.2,1)]]+[[(0,y),(.5,y+.04),(1.6,y-.02),(PI,y)] for y in(.3,.44,.58,.72,.86)]
armour(N,cells(nl,box(-PI,0,PI,1)),one,.05,.012,lambda c:abs(c.x)<.16 and c.y<.3,scale=.7,step=.05)
guts(N,(-PI,0,PI,1),one,.12,.07,-.07);N.bake()
# TORSO
T=Comp('torso',Surf(torso,tor,3.4),1,(20,30),(0,-3,-.2),0)
tl=[[(.075,0),(.075,1)],[(0,.05),(.5,.06),(1.2,.05),(PI,.05)],[(.075,.2),(.45,.18),(1.0,.155),(1.5,.13)],[(.075,.45),(.32,.5),(.78,.48),(1.12,.41),(1.38,.29),(1.5,.13)],[(.45,.18),(.52,.32),(.78,.48)],[(.075,.33),(.52,.32),(1.38,.29)],[(.52,.32),(.32,.5)],
 [(.075,.56),(.42,.575),(.92,.56),(1.5,.52),(2.2,.52),(PI,.52)],[(.075,.68),(.38,.69),(.78,.7),(1.5,.67),(2.2,.67),(PI,.67)],[(.075,.8),(.38,.81),(.8,.83),(1.5,.82),(PI,.82)],[(.075,.92),(.4,.93),(.8,.94),(PI,.94)],
 [(.32,.5),(.42,.575),(.38,.69),(.38,.81),(.4,1)],[(.98,.45),(.92,.56),(.78,.7),(.8,.83),(.85,1)],[(1.5,0),(1.5,1)],[(2.2,0),(2.2,1)],[(1.5,.26),(2.2,.28),(PI,.28)],[(1.5,.4),(2.2,.4),(PI,.4)],[(1.5,.13),(2.2,.14),(PI,.14)]]
tax=lambda v:.42
armour(T,cells(tl,box(-PI,0,PI,1)),tax,.009,.0052,lambda c:False,scale=.36,step=.026,maxh=.13)
guts(T,(-PI,.02,PI,1),tax,.05,.03,-.09);T.bake()
def limb(name,surf,ec,lines,dom,ax,A,sc,uvs,g=1,st=.05,gd=(.1,.08),mh=.05):
    C=Comp(name,surf,g,uvs,ec,0);C_m=[]
    armour(C,cells(lines,dom,False),ax,A,.011*sc/.7,lambda c:False,sym_=False,scale=sc,step=st,maxh=mh)
    guts(C,dom.bounds,ax,*gd,-.08)
    C.jobs=[j[:10]+(True,)+j[11:] for j in C.jobs];C.bake()
ring=lambda vs,o=.0:[[(-PI,v+o*np.cos(-PI)),(-1.5,v),(0,v-o),(1.5,v),(PI,v+o*np.cos(PI))] for v in vs]
vert=lambda us,a,b:[[(u,a),(u+.06,(a+b)/2),(u,b)] for u in us]
limb('pauldron',Surf(paul,sph((1.9,-2.25,-.1),(.5,1,.05)),1.6),(1.4,-2.3,-.2),ring((.32,.78,1.22,1.62))+vert((-2.4,-1.3,-.35,.55,1.4,2.4),.32,2),box(-PI,0,PI,2.0),sinax,.16,.95,(10,12),st=.07,mh=.06)
limb('uparm',Surf(uparm,cyl(A0+(0,.1,0),A1),1.1),(2.1,-3.2,-.15),ring((.14,.36,.6,.84),.03)+vert((-2.3,-1.2,-.3,.7,1.7,2.6),.0,1),box(-PI,0,PI,1),lambda v:.33,.04,.62,(7,14),st=.05)
limb('fore',Surf(fore,cyl(A1+(0,-.3,.04),A2),1.1),(2.3,-4.7,.1),ring((.1,.3,.55,.8),-.03)+vert((-2.3,-1.2,-.2,.8,1.7,2.6),.0,1),box(-PI,0,PI,1),lambda v:.28,.04,.6,(7,16),st=.05)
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
