"""Hair kit: surface, lock builders, triangle budgeting, atlas, shadow bake, painting, export, preview.
Studs, Z up, face toward -Y. a = azimuth in degrees (0 face, +90 image right, 180 back).
s = 0 crown .. 1 temple height, above 1 = studs below temple height."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector as V
PH=2.4; PZ=2.6
class Cfg: pass
C=Cfg(); LOCKS=[]
def start(seed=1,RX=.82,RY0=.82,RY1=.86,ZT=1.0,taper=.10,back=-.45,side=-.25,front=.36,open=(34,60),tight=0,jag=.12,cols=None,fill=0):
    LOCKS.clear(); C.__dict__.update(RX=RX,RY0=RY0,RY1=RY1,ZT=ZT,taper=taper,back=back,side=side,front=front,open=open,tight=tight,jag=jag,fill=fill,cols=cols or {}); C.r=random.Random(seed)
def j(a): return C.r.uniform(-a,a)
def smooth(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def rad(a):
    a=math.radians(a); s,c=math.sin(a),-math.cos(a); ry=C.RY1 if c>0 else C.RY0
    return (abs(s/C.RX)**PH+abs(c/ry)**PH)**(-1/PH),s,c
def dome(z): return max(.0,1-min(1,max(0,z)/C.ZT)**PZ)**(1/PZ)
def nrm(s,c,u): return V((s,c,1.6*u**2.2)).normalized()
def surf(a,s,o=0):
    r,sa,ca=rad(a)
    if s<=1: t=max(0,s)*math.pi/2; k=math.sin(t)**(2/PZ); z=C.ZT*max(0,math.cos(t))**(2/PZ)
    else: z=-(s-1); k=max(.45,1-C.taper*(s-1))
    n=nrm(sa*min(1,k*1.3),ca*min(1,k*1.3),max(0,z)/C.ZT); return V((r*k*sa,r*k*ca,z))+n*o,n
def proj(x,y,o=0):
    ry=C.RY1 if y>0 else C.RY0; q=min(.985,(abs(x/C.RX)**PH+abs(y/ry)**PH)**(1/PH)); z=C.ZT*(1-q**PZ)**(1/PZ)
    n=nrm(x/C.RX*1.1,y/ry*1.1,z/C.ZT); return V((x,y,z))+n*o,n
def F(x,z,o=0,dy=0):
    """front-plane point: x, z in studs, depth taken from the hair surface"""
    g=max(.05,dome(z)); q=abs(x)/(C.RX*g); h=float(np.interp(q,[0,.3,.6,.8,.95,1.1,1.3,1.5],[1,.97,.86,.72,.56,.40,.22,.10])); u=max(0,z)/C.ZT
    if z<-.6: h=max(h,.55*smooth((-.6-z)/.6))
    n=V((x*.62/C.RX,-max(.45,h),1.5*u**3)).normalized(); return V((x,-C.RY0*g*h+dy,z))+n*o,n
def spline(P,n=22):
    P=[P[0]*2-P[1]]+list(P)+[P[-1]*2-P[-2]]; out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for k in range(n): t=k/n; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[P[-2]]
SHAPE={'flick':lambda u:(.40+.60*smooth(u/.50))*max(0,1-max(0,(u-.56)/.44)**1.45),
 'loop':lambda u:(.35+.65*smooth(u/.4))*max(0,1-max(0,(u-.45)/.55)**1.6),
 'panel':lambda u:(.62+.38*smooth(u/.25))*max(0,1-max(0,(u-.62)/.38)**1.6),
 'blunt':lambda u:(.62+.38*smooth(u/.25))*max(0,1-max(0,(u-.90)/.10)**3*.75),
 'streak':lambda u:(.45+.55*smooth(u/.22))*max(0,1-max(0,(u-.55)/.45)**1.7),
 'spike':lambda u:(.80+.20*smooth(u/.25))*max(0,1-u**1.5),
 'fang':lambda u:(.70+.30*smooth(u/.35))*max(0,1-max(0,(u-.42)/.58)**1.25),
 'cres':lambda u:max(0,math.sin(math.pi*min(1,max(0,u))**.85))**.75,
 'ball':lambda u:max(0,1-(2*u-1)**2)**.5,'rope':lambda u:(.75+.25*smooth(u/.1))*max(0,1-max(0,(u-.72)/.28)**2.2),
 'tube':lambda u:max(0,1-abs(2*u-1)**8)**.5,'thin':lambda u:max(0,1-abs(2*u-1)**4)}
def add(E,w,shape='flick',prof='tri',gloss=0,mat='h',thick=None,tip=None,gv=None,imp=1,acc=0,nowrap=0):
    pts=spline([e[0] for e in E]); nr=[n.normalized() if n.length>1e-6 else V((0,-1,0)) for n in spline([e[1] for e in E])]; ln=[0]
    for a,b in zip(pts,pts[1:]): ln.append(ln[-1]+(b-a).length)
    LOCKS.append(dict(pts=pts,nr=nr,ln=ln,L=ln[-1],w=w/2,shape=shape,prof=prof,gloss=gloss,mat=mat,h=thick if thick is not None else .16*w+.022,tip=tip,gv=gv,imp=imp,acc=acc,nowrap=nowrap))
def B(P,w,o=.03,sd=1,dy=0,root=None,**k):
    """bang / face lock traced in the front plane"""
    m=len(P)-1; f=lambda v,i:v if not isinstance(v,tuple) else v[0]+(v[1]-v[0])*i/m
    add(([proj(sd*root[0],root[1],f(o,0)*.6)] if root else [])+[F(sd*x,z,f(o,i),f(dy,i)) for i,(x,z) in enumerate(P)],w,**k)
def crown(x0,y0,a,se,w,o=0,da=0,out=.05,up=0,drift=0,sm=.72,bias=0,**k):
    """sheet lock from a root on top of the head, over the dome, down to s=se, with a flicked tip"""
    k={**dict(shape='panel',prof='flat',gloss=1,thick=.04),**k}; m=surf(a-drift,sm)[0]
    E=[proj(x0,y0,o),proj(x0+(m.x-x0)*.45,y0+(m.y-y0)*.45,o)]; n=max(1,round((se-sm)/.45))
    for i in range(n+1): E.append(surf(a-drift*(1-i/n),sm+(se-sm)*i/n-(.10 if i==n else 0),o))
    E+=[surf(a+da*.5,se+.03,o+out*.45),surf(a+da,se+.06-up,o+out)]
    add([(p,(q+V((0,-bias*i/len(E),0))).normalized()) for i,(p,q) in enumerate(E)],w,**k)
def lay(a,s0,s1,w,lead=0,da=20,out=.2,up=.1,o=.03,fb=None,soft=1,**k):
    """short layered lock that emerges between others and flicks out"""
    A=abs((a+180)%360-180); q=min(1,max(0,(A-88)/50))*(1 if s1>1.0 else .4)*soft; out*=1-.55*q; up=up*(1-.85*q)-.04*q
    E=[surf(a,s0,-.05),surf(a+lead*.4,(s0+s1)/2,o+.02),surf(a+lead*.8,s1-.08,o+.05),surf(a+lead+da*.55,s1+.02,o+.05+out*.45),surf(a+lead+da,s1-up,o+.05+out)]
    fb=(.6 if 35<abs(a)<112 else 0) if fb is None else fb
    add([(p,(n+V((0,-fb*i/4,0))).normalized()) for i,(p,n) in enumerate(E)],w,**k)
def cover(azs,se,w,px=0,whorl=None,sides=(-1,1),yf=-.58,yb=.34,da=8,out=.06,up=0,drift=10,js=.05,o2=.04,**k):
    """main sheets from a parting line (px) or a whorl point"""
    for sd in sides:
        for i,a in enumerate(azs):
            if whorl: x0,y0=whorl[0]+.07*math.sin(math.radians(sd*a)),whorl[1]-.07*math.cos(math.radians(a))
            else: t=min(1,max(0,(a-45)/135)); x0,y0=px-.05*sd,(yf+(yb-yf)*t)*(C.RY0 if yf+(yb-yf)*t<0 else C.RY1)
            e=se(a) if callable(se) else se; crown(x0,y0,sd*(a+j(2)),e+j(js),w,o=o2*(i%2),da=sd*da,out=out,up=up,drift=sd*drift*min(1,(180-a)/75),**k)
def slickside(sd,items,a0=54,w=.24,o=.02,**k):
    """side hair combed back: items = (z at the temple, s at the end, end azimuth)"""
    for i,(z,s1,ae) in enumerate(items):
        s0=1-z/C.ZT*.82 if z>0 else 1-z; q=o+.022*(i%2); m=lambda u:(sd*(a0+(ae-a0)*u),s0+(s1-s0)*u**1.3)
        add([surf(*m(0),-.05),surf(*m(.14),q),surf(*m(.42),q+.015),surf(*m(.72),q+.015),surf(*m(.93),q+.02),surf(*m(1.06),q+.055)],w,**{**dict(shape='panel',prof='flat',gloss=.8,gv=.38,thick=.032),**k})
def frame(P,i):
    t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); return t
def tail(path,R,n,w,mat='h',tip=None,flare=.35,pinch=.35,ends=(.80,1.0),twist=20,shape='panel',gv=.26,wave=0,waves=2,thick=.05,imp=1,**k):
    """round bundle of locks along a path (ponytail, pigtail)"""
    P=spline([V(p) for p in path],20); N=len(P)-1; n0=None
    fr=[]
    for i in range(N+1):
        t=frame(P,i); n0=(V((0,1,0)) if abs(t.y)<.9 else V((1,0,0))) if n0 is None else n0; n0=(n0-t*n0.dot(t)).normalized(); fr.append((t,n0.copy(),t.cross(n0)))
    for q in range(n):
        e=C.r.uniform(*ends) if n>1 else 1; E=[]; ph=2*math.pi*q/n+j(.12); m=6
        for i in range(m+1):
            u=i/m*e; k0=min(N,int(u*N)); t,a,b=fr[k0]; f=ph+math.radians(twist)*u*3
            r=R*(pinch+(1-pinch)*smooth(u/.28))*(1-.62*smooth((u-.45)/.55))+(flare*R*(1 if i==m else 0))
            d=a*math.cos(f)+b*math.sin(f); E.append((P[k0]+d*r+(a*math.sin(ph*3)+b*math.cos(ph*3))*0+V((1,0,0))*wave*math.sin(u*math.pi*2*waves+ph*.3),d))
        add(E,w,shape=shape,prof='tri' if n>5 else 'lens',mat=mat,tip=tip,gloss=.8,gv=gv,thick=thick,imp=imp,**k)
def braid(path,R,n,mat='h',tip=None,side=V((1,0,0))):
    P=spline([V(p) for p in path],30); N=len(P)-1; at=lambda u:P[max(0,min(N,int(u*N)))]
    d=1/(n+1.2)
    for i in range(n):
        for sd in (-1,1):
            u=(i+.55+(.5 if sd>0 else 0))*d; r=R*(1-.35*u); t=(at(u+.03)-at(u-.03)).normalized(); s=(side-t*side.dot(t)).normalized(); f=t.cross(s); f=f if f.y<0 else -f
            E=[(at(u-1.0*d)+s*sd*r*.25,f),(at(u-.35*d)+s*sd*r*.92,(f+s*sd).normalized()),(at(u+.35*d)+s*sd*r*.62,f),(at(u+1.0*d)-s*sd*r*.15,f)]
            add(E,r*1.15,shape='cres',prof='lens',thick=r*.62,mat=mat,tip=tip if i>n*.6 else None,imp=.8)
def tie(p,d,r,l=.12,mat='x'): p,d=V(p),V(d).normalized(); add([(p-d*l/2,V((0,1,.01))),(p,V((0,1,.01))),(p+d*l/2,V((0,1,.01)))],2*r,shape='tube',prof='round',thick=r,mat=mat,acc=1,imp=.35)
def ball(p,r,d=(0,0,1),mat='h'): p,d=V(p),V(d).normalized(); q=V((0,1,.01)) if abs(d.y)<.8 else V((1,0,0)); add([(p-d*r,q),(p,q),(p+d*r,q)],2*r,shape='ball',prof='round',thick=r,mat=mat,imp=.5)
def bun(p,r,d,n=7,mat='h',swirl=150):
    """ball wrapped in spiralling locks"""
    p,d=V(p),V(d).normalized(); ball(p,r*.90,d,mat); a=d.orthogonal().normalized(); b=d.cross(a)
    for q in range(n):
        E=[]
        for i in range(6):
            t=math.radians(-62+i*27.5); f=2*math.pi*q/n+math.radians(swirl)*i/5+j(.05); v=(a*math.cos(f)+b*math.sin(f))*math.cos(t)+d*math.sin(t); E.append((p+v*r*(1+.05*(q%2)),v))
        add(E,r*.92,shape='cres',thick=r*.17,mat=mat,gloss=.8,gv=.55)
def bow(p,nrmv,size,mat='x',tails=1,up=V((0,0,1))):
    p,n=V(p),V(nrmv).normalized(); u=(up-n*up.dot(n)).normalized(); r=u.cross(n)
    for sd in (-1,1):
        add([(p+r*sd*size*.05,n),(p+r*sd*size*.45+u*size*.22+n*.05,n),(p+r*sd*size*.92+u*size*.20+n*.02,n),(p+r*sd*size*1.05-u*size*.12,n)],size*.72,shape='cres',prof='lens',thick=size*.17,mat=mat,acc=1)
        if tails: add([(p,n),(p+r*sd*size*.22-u*size*.38+n*.05,n),(p+r*sd*size*.42-u*size*.95+n*.03,n)],size*.30,shape='streak',prof='lens',thick=size*.06,mat=mat,acc=1)
    add([(p-u*size*.17+n*.05,n),(p+n*.07,n),(p+u*size*.17+n*.05,n)],size*.30,shape='ball',prof='round',thick=size*.13,mat=mat,acc=1,imp=.4)
# ---------------------------------------------------------------- mesh
def ropts(k): return [(-math.cos(2*math.pi*i/k),math.sin(2*math.pi*i/k)) for i in range(k)]
PRO={('tri',0):[(-1,0),(0,1),(1,0)],('flat',0):[(-1,0),(-.38,.9),(.42,.9),(1,0)],('tri',1):[(-1,0),(-.72,.42),(-.30,.86),(0,1),(.30,.86),(.72,.42),(1,0)],
 ('flat',1):[(-1,0),(-.8,.5),(-.42,.88),(0,1),(.42,.88),(.8,.5),(1,0)],('lens',0):[(-1,0),(0,1),(1,0),(0,-1)],('lens',1):[(-1,0),(-.55,.72),(0,1),(.55,.72),(1,0),(.55,-.72),(0,-1),(-.55,-.72)],('round',0):ropts(8),('round',1):ropts(12)}
SHELL=((18,5),(30,9))
def shell(bm,uv,hd,dark):
    seg,rows=SHELL[hd]; x0,y0,rw,rh=C.srect
    def hr(a,z): s,c=math.sin(math.radians(a)),math.cos(math.radians(a)); z=min(.58,abs(z)); return .6*max(.02,1-(z/.6)**4.5)**(1/4.5)*(abs(s)**2.7+abs(c)**2.7)**(-1/2.7)
    def end(a,i):
        d=abs(((a+180)%360)-180); lo=C.side+(C.back-C.side)*smooth((d-80)/50); f=smooth((d-C.open[0])/(C.open[1]-C.open[0])); return C.front+(lo-C.front)*f-(C.jag*(i%2) if d>C.open[1] else 0)
    top=C.ZT*(C.fill or (.93 if not C.tight else .86)); O=[]
    for q in range(1,rows+1):
        r=[]
        for i in range(seg):
            a=360*i/seg; t=q/rows; zt=top*.68; z=top*(1-(t/.5)**2.6*.32)*(.975 if q==1 else 1) if t<=.5 else zt+(end(a,i)-zt)*(t-.5)/.5
            R,s,c=rad(a); R*=dome(z)*(1-C.taper*max(0,-z))*(C.fill or .90)
            if C.tight and z<C.tight: R=R+(hr(a,z)*1.055+.018-R)*smooth((C.tight-z)/.14)
            if z<.55: R=max(R,hr(a,z)*1.045+.012)
            r.append((bm.verts.new((R*s,R*c,z)),t))
        O.append(r)
    b=[v for v,_ in O[-1]]; I0=[bm.verts.new((v.co.x*.88,v.co.y*.88,v.co.z+.01)) for v in b]; I1=[bm.verts.new((v.co.x*.80,v.co.y*.80,.58)) for v in b]
    tp=bm.verts.new((0,0,C.ZT*(C.fill*1.012 if C.fill else (.945 if not C.tight else .87)))); ti=bm.verts.new((0,0,.61))
    def face(q,c=None):
        f=bm.faces.new(q); f.smooth=True
        for l,k in zip(f.loops,c or [None]*len(q)): l[uv].uv=dark['h'] if k is None else (x0+rw*k[0],y0+rh*k[1])
    for i in range(seg):
        k=(i+1)%seg; u0,u1=i/seg,(i+1)/seg; face((tp,O[0][i][0],O[0][k][0]),((u0,0),(u0,1/rows),(u1,1/rows))); face((ti,I1[k],I1[i]))
        for A,D in zip(O,O[1:]): face((A[i][0],D[i][0],D[k][0],A[k][0]),((u0,A[i][1]),(u0,D[i][1]),(u1,D[i][1]),(u1,A[i][1])))
        face((b[i],I0[i],I0[k],b[k])); face((I0[i],I1[i],I1[k],I0[k]))
def mesh(name,hd,dark):
    bm=bmesh.new(); uv=bm.loops.layers.uv.new('UVMap'); shell(bm,uv,hd,dark)
    for L in LOCKS:
        pts,nr,ln=L['pts'],L['nr'],L['ln']; N=len(pts); seg=L['seg%d'%hd]; cu=[0]
        for i in range(1,N): cu.append(cu[-1]+(pts[i]-pts[i-1]).length+(.13*L['L']**.5*(pts[i]-pts[i-1]).angle(pts[i-1]-pts[i-2],0) if i>1 else 0))
        idx=[min(range(N),key=lambda i:abs(cu[i]-cu[-1]*q/seg)) for q in range(seg+1)]
        P=PRO[(L['prof'],hd)]; m=len(P); closed=L['prof'] in('lens','round'); rg=[]; x0,y0,rw,rh=L['rect']; bk=dark[L['mat']]
        for q,i in enumerate(idx):
            t=(pts[min(i+1,N-1)]-pts[max(i-1,0)]).normalized(); n=nr[i]-t*nr[i].dot(t); n=n.normalized() if n.length>1e-4 else t.orthogonal().normalized(); b=t.cross(n); u=ln[i]/ln[-1]
            if q in(0,seg): rg.append((bm.verts.new(pts[i]),u)); continue
            k=max(.03,SHAPE[L['shape']](u)); kh=k if closed else k**.75; wr=0 if closed or L['nowrap'] else .62; rg.append(([bm.verts.new(pts[i]+b*L['w']*k*x+n*(L['h']*kh*y-wr*(L['w']*k*x)**2)) for x,y in P],u))
        def face(q,c,back=False):
            f=bm.faces.new(q); f.smooth=True
            for l,(a,v) in zip(f.loops,c): l[uv].uv=bk if back else (x0+rw*a,y0+rh*v)
        us=[(x+1)/2 for x,_ in P] if not closed else [((x+1)/4 if (y>0 or (y==0 and x<=0) or i==m//2) else 1-(x+1)/4) for i,(x,y) in enumerate(P)]; us=[0]+us[1:]; uk=lambda k:us[k] if k else (1.0 if closed else us[0])
        def sharp(a,b):
            e=bm.edges.get((a,b))
            if e: e.smooth=False
        last=m if closed else m-1
        for (A,u0),(D,u1) in zip(rg[1:-1],rg[2:-1]):
            for i in range(last): k=(i+1)%m; face((A[i],A[k],D[k],D[i]),((us[i],u0),(uk(k),u0),(uk(k),u1),(us[i],u1)))
            if not closed: face((A[-1],A[0],D[0],D[-1]),[(0,0)]*4,True)
            if L['prof']!='round': h=m//2 if closed else m-1; sharp(A[0],D[0]); sharp(A[h],D[h])
        a,ua=rg[1]; z,uz=rg[-2]; r,t=rg[0][0],rg[-1][0]
        for i in range(last): k=(i+1)%m; face((a[k],a[i],r),((uk(k),ua),(us[i],ua),((us[i]+uk(k))/2 if closed else .5,0))); face((z[i],z[k],t),((us[i],uz),(uk(k),uz),((us[i]+uk(k))/2 if closed else .5,1)))
        if not closed: face((a[0],a[-1],r),[(0,0)]*3,True); face((z[-1],z[0],t),[(0,0)]*3,True)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.triangulate(bm,faces=bm.faces)
    bad=sum(not e.is_manifold for e in bm.edges); me=bpy.data.meshes.new(name); bm.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); z=[v.co.z for v in me.vertices]
    d=o.dimensions; flag='' if d.x<=3 and d.y<=3.5 and d.z<=5 and not bad and len(me.polygons)<=(20000 if hd else 4000) else '  <<< PROBLEM'
    print(f'INFO {name} {"HD" if hd else "MP"} tris {len(me.polygons)} open {bad} WHD {d.x:.2f} {d.z:.2f} {d.y:.2f} z {min(z):.2f}..{max(z):.2f} locks {len(LOCKS)}{flag}'); return o
COST={0:{'tri':6,'flat':8,'lens':8,'round':16},1:{'tri':14,'flat':14,'lens':16,'round':24}}
def budget(limit,hd):
    seg,rows=SHELL[hd]; key='seg%d'%hd; tot=seg*2*(rows+3); c=lambda L:COST[hd][L['prof']]
    for L in LOCKS: st=L['pts'][::6]+[L['pts'][-1]]; L['bend']=sum((c2-b).angle(b-a,0) for a,b,c2 in zip(st,st[1:],st[2:]) if (b-a).length>1e-5 and (c2-b).length>1e-5); L[key]=4
    tot+=sum(c(L)*(L[key]-1) for L in LOCKS); assert tot<limit,(tot,limit,'too many locks')
    while True:
        L=max(LOCKS,key=lambda L:L['imp']*L['L']*(L['bend']+.25)/L[key]**2/c(L)**.5)
        if tot+c(L)>limit: break
        L[key]+=1; tot+=c(L)
def pack(n=2048,pad=7):
    keys=['h']+sorted({L['mat'] for L in LOCKS}-{'h'}); C.patch={k:(8+i*24,8) for i,k in enumerate(keys)}
    C.srect=None
    def tr(R,write=False):
        sw,sh=900,int(150+R*.35); x,y,rowh=pad+sw+2*pad,40,sh
        if write: C.spx=(pad,40,sw,sh); C.srect=(pad/n,40/n,sw/n,sh/n)
        for L in sorted(LOCKS,key=lambda L:-L['L']):
            w=max(14,2*L['w']*R*(2 if L['prof'] in('round','lens') else 1)); h=max(16,L['L']*R)
            if x+w+pad>n: x=pad; y+=rowh+2*pad; rowh=0
            if h>n-60 or y+h+pad>n or w+2*pad>n: return False
            if write: L['px']=(x,y,w,h); L['rect']=(x/n,y/n,w/n,h/n)
            x+=w+2*pad; rowh=max(rowh,h)
        return True
    lo,hi=30,900
    for _ in range(22):
        m=(lo+hi)/2
        if tr(m): lo=m
        else: hi=m
    tr(lo,True); return {k:((x+8)/n,(y+8)/n) for k,(x,y) in C.patch.items()}
def ramp(c):
    c=np.array(c,float); s0=.5*c*.34+.5*(c/255)**2*180; s1=.5*c*.60+.5*(c/255)**1.5*230; s3=np.minimum(c*1.25+14,c+(255-c)*.35); s4=np.minimum(c*1.6+55,c+(255-c)*.72); return np.array([s0,s1,c,s3,s4])/255
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def look(P,t): t=np.clip(t,0,3.999); i=t.astype(int); f=(t-i)[...,None]; Q=np.vstack([P,P[-1:]]); return Q[i]*(1-f)+Q[i+1]*f
def paint(ao,n=2048,pad=6):
    r=np.random.default_rng(8); R={k:ramp(c) for k,c in C.cols.items()}; img=np.zeros((n,n,3)); img[:]=R['h'][0]
    for k,(x,y) in C.patch.items(): img[y-6:y+22,x-6:x+22]=R[k][0]*.55+R[k][1]*.45
    lum=lambda k:float(np.mean(C.cols[k]))/255; fl=lambda k:.30+.32*lum(k)
    x0,y0,w,h=C.spx; u=np.linspace(0,1,w+2*pad)[None,:]; v=np.linspace(0,1,h+2*pad)[:,None]; t=np.full((h+2*pad,w+2*pad),1.5 if not C.tight else 1.25)
    for _ in range(260): q=r.uniform(0,1); t=t+r.normal(0,.16)*np.exp(-((u-q-r.uniform(-.004,.004)*v)/r.uniform(.0012,.005))**2)
    if C.tight: t=t+r.normal(0,.10,t.shape)+.35*ss((v-.72)/.28)
    A=ao[y0-pad:y0+h+pad,x0-pad:x0+w+pad]; f=fl('h'); img[y0-pad:y0+h+pad,x0-pad:x0+w+pad]=look(R['h'],t)*(f+(1-f)*np.clip((A-.08)/.62,0,1))[...,None]
    for L in LOCKS:
        x0,y0,w,h=L['px']; X0,Y0,X1,Y1=max(int(x0-pad),0),max(int(y0-pad),0),min(n,int(x0+w+pad)+1),min(n,int(y0+h+pad)+1)
        u=np.clip((np.arange(X0,X1)+.5-x0)/w,0,1)[None,:]; v=np.clip((np.arange(Y0,Y1)+.5-y0)/h,0,1)[:,None]; x=2*u-1 if L['prof'] not in('round','lens') else np.where(u<.5,4*u-1,3-4*u); W2=L['w']; t=np.full((Y1-Y0,X1-X0),1.62)
        if not L['acc']:
            c=r.uniform(-.25,.15); t+=.70*ss((x-c+.55)/.30)*(1-ss((x-c-.12)/.22)); t-=.55*ss((x-.45-.1*np.sin(v*4+c*9))/.25)
            for _ in range(int(3+W2*34)):
                q=r.uniform(-.9,.9); wd=r.uniform(.02,.10)*min(1,.10/W2+.3); a,b=sorted(r.uniform(0,1,2)); b=max(b,a+.35)
                t+=r.choice((-1,-1,1))*r.uniform(.10,.36)*np.exp(-((x-q-r.uniform(-.12,.12)*np.sin(v*3))/wd)**2)*ss((v-a)/.15)*(1-ss((v-b+.15)/.15))
            t-=.75*(1-ss(v/.30))*(0 if L['gloss']>=.8 else 1); t-=.55*(1-ss(v/.10))*(1 if L['gloss'] else 0); t+=.28*ss((v-.35)/.3)*(1-ss((v-.75)/.25)); t-=1.0*ss((np.abs(x)-.78)/.22)
            if L['gloss']:
                jag=np.zeros_like(x)
                for f in (3,7,15): jag+=np.abs(((x*f/2+r.uniform(0,1))%1)*2-1)/f**.6
                jag=jag-jag.mean()
                if L['gv'] is not None: d=-(v-L['gv'])*L['L']
                else: d=np.interp(v[:,0],np.array(L['ln'])/L['L'],[p.z for p in L['pts']])[:,None]-(.47 if L['prof']=='flat' else .41)*C.ZT
                g=ss((.12+.18*jag-d)/.05)*ss((d+.10-.15*jag+.05*np.sin(x*17))/.05)*(1-ss((np.abs(x)-.62)/.25)); t+=1.0*L['gloss']*g*(.75+.25*np.sin(x*9+c*20))
        else: t=t+.35+.75*ss((.35-x)/.5)-.75*ss((x-.35)/.4)-.5*ss((np.abs(x)-.82)/.18)
        col=look(R[L['mat']],t)
        if L['tip']: m=ss((v+.05*np.sin(x*9+W2*50)-.52)/.26)[...,None]; col=col*(1-m)+look(R[L['tip']],t)*m
        f=fl(L['mat']); A=f+(1-f)*np.clip((ao[Y0:Y1,X0:X1]-.10)/.62,0,1)**.8; img[Y0:Y1,X0:X1]=col*A[...,None]
    return np.clip(img,0,1)
# ---------------------------------------------------------------- output
def matl(name,c=(1,1,1),img=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.75; b.inputs['Specular IOR Level'].default_value=.12
    if img: t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.links.new(t.outputs[0],b.inputs['Base Color'])
    return m
def headobj():
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=20,use_grid_fill=True)
    for v in bm.verts: v.co=v.co/((abs(v.co.x/.6)**2.7+abs(v.co.y/.6)**2.7)**(4.5/2.7)+abs(v.co.z/.6)**4.5)**(1/4.5)
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new('head'); bm.to_mesh(me); o=bpy.data.objects.new('head',me); bpy.context.collection.objects.link(o); me.materials.append(matl('head',(.62,.60,.63))); return o
def save(arr,path): n=arr.shape[0]; im=bpy.data.images.new(os.path.basename(path),n,n); im.pixels.foreach_set(np.dstack([arr,np.ones((n,n))]).astype('f').ravel()); im.filepath_raw=path; im.file_format='PNG'; im.save(); return im
def build(name,design,out,export=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); design(); dark=pack(); budget(3984,0); budget(19600,1); sc=bpy.context.scene
    hd=mesh(name+'_HD',1,dark); lo=mesh(name,0,dark); headobj(); lo.hide_render=True
    sc.render.engine='CYCLES'; sc.render.threads_mode='FIXED'; sc.render.threads=1; sc.cycles.samples=8; w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.55
    m=matl('bake'); hd.data.materials.append(m); im=bpy.data.images.new('ao',1024,1024); t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t
    bpy.ops.object.select_all(action='DESELECT'); hd.select_set(True); bpy.context.view_layer.objects.active=hd; bpy.ops.object.bake(type='AO',margin=4)
    a=np.empty(1024*1024*4,'f'); im.pixels.foreach_get(a); a=a.reshape(1024,1024,4)[...,0]
    for _ in range(4): p=np.pad(a,1,'edge'); a=(p[1:-1,1:-1]*2+p[:-2,1:-1]*1.5+p[2:,1:-1]*1.5+p[1:-1,:-2]*.5+p[1:-1,2:]*.5)/6
    tex=paint(a.repeat(2,0).repeat(2,1)); half=tex.reshape(1024,2,1024,2,3).mean((1,3)); os.makedirs(out,exist_ok=True)
    for o,arr,nm in ((hd,tex,name+'_HD'),(lo,half,name)):
        i=save(arr,f'{out}/{nm}_texture.png'); o.data.materials.clear(); o.data.materials.append(matl(nm,img=i)); o.hide_render=False
        if export: bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.export_scene.fbx(filepath=f'{out}/{nm}.fbx',use_selection=True,path_mode='COPY',embed_textures=True)
    return hd,lo
def render(hd,lo,which,views,prefix,size=360,spp=12):
    sc=bpy.context.scene; hd.hide_render=which!='hd'; lo.hide_render=which=='hd'; w=sc.world; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(.86,.86,.90,1); b.inputs[1].default_value=.85
    ot=next((x for x in w.node_tree.nodes if x.type=='OUTPUT_WORLD'),None) or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0],ot.inputs[0])
    sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.render.resolution_x=sc.render.resolution_y=size; sc.view_settings.view_transform='Standard'
    ob=hd if which=='hd' else lo; zs=[v.co.z for v in ob.data.vertices]; mx=max(max(abs(v.co.x),abs(v.co.y)) for v in ob.data.vertices); z0,z1=min(min(zs),-.75),max(zs); c=V((0,0,(z0+z1)/2)); scale=max(z1-z0,2*mx)*1.12
    cam=bpy.data.objects.get('cam') or bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); cam.data.type='ORTHO'; cam.data.ortho_scale=scale; ls=[]
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera=cam
    for e,sz in ((150,3),(60,3)): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); ls.append(o)
    def put(o,q,d,z): o.location=c+V((math.sin(q)*d,-math.cos(q)*d,z)); o.rotation_euler=(c-o.location).to_track_quat('-Z','Y').to_euler()
    for v in views:
        q=math.radians({'front':0,'threequarter':38,'side':90,'back':180,'left':-38}[v]); put(cam,q,10,1.0); put(ls[0],q-.5,4.5,4); put(ls[1],q+.9,4.5,1.5); sc.render.filepath=f'{prefix}_{v}.png'; bpy.ops.render.render(write_still=True)
