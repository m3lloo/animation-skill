"""Reusable Blender kit for the official block style: materials, meshes, rig, faces, walk, umbrella, rain, camera, rendering.
Copy this folder into the story project as kit/ and use it from scene.py (see scene_template.py). Characters are never stored here.
Every mesh is parented to the current target: call into(parent) before building a part."""
import bpy, sys, math, random, os, time
from mathutils import Vector, Matrix, Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; COL=sc.collection; pi=math.pi; ROOT=None; random.seed(4)
# ---------- materials ----------
MC={}
def lin(h): 
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((v/12.92 if v<=.04045 else((v+.055)/1.055)**2.4) for v in c)+(1,)
def mat(name,col,rough=.8,kind='cloth',col2=None,scale=1,sss=0,metal=0,img=None,bump=.35):
    k=(name,img)
    if k in MC: return MC[k]
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF')
    c=lin(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    tc=n.new('ShaderNodeTexCoord'); O=tc.outputs['Object']
    def noise(s,d=3,v=O):
        x=n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=s; x.inputs['Detail'].default_value=d; l.new(v,x.inputs['Vector']); return x.outputs[0]
    def wave(s,ax,v=O,prof='SIN'):
        x=n.new('ShaderNodeTexWave'); x.bands_direction=ax; x.wave_profile=prof; x.inputs['Scale'].default_value=s; l.new(v,x.inputs['Vector']); return x.outputs[1]
    def math_(op,p,q):
        x=n.new('ShaderNodeMath'); x.operation=op
        for i,v in enumerate((p,q)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: l.new(v,x.inputs[i])
        return x.outputs[0]
    def mix(f,p,q):
        x=n.new('ShaderNodeMix'); x.data_type='RGBA'; S=[i for i in x.inputs if i.type=='RGBA']; F=x.inputs[0]
        if isinstance(f,(int,float)): F.default_value=f
        else: l.new(f,F)
        for i,v in zip(S,(p,q)):
            if isinstance(v,tuple): i.default_value=v
            else: l.new(v,i)
        return [o for o in x.outputs if o.type=='RGBA'][0]
    def ramp(v,p,q):
        x=n.new('ShaderNodeMapRange'); x.inputs[1].default_value=p; x.inputs[2].default_value=q; l.new(v,x.inputs[0]); return x.outputs[0]
    dk=tuple(v*.72 for v in c[:3])+(1,); base=mix(0.0,c,c) if kind=='none' else mix(ramp(noise(3.2),.35,.7),c,tuple(v*.88 for v in c[:3])+(1,)); h=None
    if kind in('cloth','floral','plaid','stripe'):
        weave=math_('MULTIPLY',wave(38,'Z'),wave(38,'X')); h=math_('ADD',math_('MULTIPLY',weave,.12),math_('MULTIPLY',noise(5,2),1.0))
        b.inputs['Sheen Weight'].default_value=.12
        if kind=='floral':
            v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=9; l.new(O,v.inputs['Vector']); D=v.outputs['Distance']
            base=mix(math_('LESS_THAN',D,.34),base,lin(col2)); base=mix(math_('LESS_THAN',D,.13),base,lin('#f6d36b'))
        if kind=='plaid':
            f=math_('MULTIPLY',math_('ADD',math_('GREATER_THAN',wave(2.6,'X'),.5),math_('GREATER_THAN',wave(2.6,'Z'),.5)),.42); base=mix(f,base,lin(col2))
    if kind=='denim':
        t=noise(70,2); base=mix(math_('MULTIPLY',t,.30),base,lin('#8fa8c4')); base=mix(ramp(noise(2.4),.5,.78),base,lin('#7f9cbb')); h=math_('ADD',math_('MULTIPLY',t,.15),noise(6,2))
    if kind=='hair':
        # strands run along the V coordinate, vary with U
        uv=tc.outputs['UV']; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(90,2.2,1); l.new(uv,mp.inputs[0]); s=noise(1,3,mp.outputs[0])
        base=mix(ramp(s,.35,.7),dk,lin(col2 or col)); h=s; b.inputs['Coat Weight'].default_value=.12; b.inputs['Coat Roughness'].default_value=.35
    if kind=='skin':
        b.inputs['Subsurface Weight'].default_value=.10; b.inputs['Subsurface Radius'].default_value=(.06,.03,.02); b.inputs['Subsurface Scale'].default_value=.5
        base=mix(ramp(noise(2),.4,.7),c,tuple(v*.95 for v in c[:3])+(1,)); h=noise(60,2); bump=.03
    if kind=='woven':
        A=wave(9*scale,'Z'); B=wave(9*scale,'X'); f=math_('MULTIPLY',A,B); base=mix(f,lin(col2),c); h=f
    if kind=='plain': h=noise(30,2); bump=.06
    if kind=='wood': h=noise(12); base=mix(noise(9),c,dk); 
    if img:
        im=n.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(img,check_existing=True); im.extension='CLIP'; uv=n.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; l.new(uv.outputs[0],im.inputs[0]); base=mix(im.outputs[1],base,im.outputs[0])
    l.new(base,b.inputs['Base Color'])
    if h is not None:
        B=n.new('ShaderNodeBump'); B.inputs['Strength'].default_value=bump; B.inputs['Distance'].default_value=.03; l.new(h,B.inputs['Height']); l.new(B.outputs[0],b.inputs['Normal'])
    MC[k]=m; return m
# ---------- mesh helpers ----------
def obj(name,V,F,m,sub=1,solid=0,uv=None,m2=None,m2test=None,off=1):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(m)
    if uv:
        u=me.uv_layers.new(name='UVMap')
        for lp in me.loops: u.data[lp.index].uv=uv[lp.vertex_index]
    if m2:
        me.materials.append(m2)
        for p in me.polygons:
            if m2test(p.center): p.material_index=1
    me.validate(); me.update(); o=bpy.data.objects.new(name,me); COL.objects.link(o); o.parent=ROOT
    for p in me.polygons: p.use_smooth=True
    if solid: s=o.modifiers.new('t','SOLIDIFY'); s.thickness=solid; s.offset=off
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def sp(v,e): return math.copysign(abs(v)**e,v)
def spt(t,rx,ry,n): return rx*sp(math.cos(t),2/n),ry*sp(math.sin(t),2/n)
def loft(name,R,m,N=56,t0=0,t1=2*pi,cap=(0,0),solid=0,mod=None,sub=1,uv=None,m2=None,m2test=None,off=1):
    """R rows: (z,rx,ry[,cx,cy,n]); mod(theta,row_fraction)->radial multiplier"""
    full=abs(t1-t0-2*pi)<1e-6; C=N if full else N+1; V=[];F=[];U=[]
    for i,r in enumerate(R):
        z,rx,ry=r[:3]; cx,cy,n=(list(r[3:])+[0,0,2.6][len(r)-3:])[:3]
        for j in range(C):
            t=t0+(t1-t0)*j/N; k=mod(t,i/(len(R)-1)) if mod else 1; x,y=spt(t,rx*k,ry*k,n); V.append((cx+x,cy+y,z)); U.append((j/N,i/(len(R)-1)))
    for i in range(len(R)-1):
        for j in range(N): b=(j+1)%C; F.append((i*C+j,i*C+b,(i+1)*C+b,(i+1)*C+j))
    if cap[0]: F.append(tuple(range(C))[::-1])
    if cap[1]: F.append(tuple(range((len(R)-1)*C,len(R)*C)))
    if uv: U=[uv(v) for v in V]
    return obj(name,V,F,m,sub,solid,U,m2,m2test,off)
def crv(P,n):
    P=[Vector(p) for p in P]; 
    if len(P)==2: return [P[0].lerp(P[1],i/n) for i in range(n+1)]
    out=[]; E=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]
    for i in range(n+1):
        t=i/n*(len(P)-1); k=min(int(t),len(P)-2); t-=k; p0,p1,p2,p3=E[k:k+4]
        out.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return out
def tube(name,P,rad,m,n=14,N=16,flat=1,caps=True,solid=0,up=(0,-1,0),sub=1,mod=None):
    """rad: list of radii along the path; flat: thickness ratio along `up`"""
    C=crv(P,n); V=[];F=[];U=[]; r=lambda t:(lambda k,i:rad[i]+(rad[min(i+1,len(rad)-1)]-rad[i])*(k-i))(t*(len(rad)-1),min(int(t*(len(rad)-1)),len(rad)-1))
    up=Vector(up); rows=[]
    for i,c in enumerate(C):
        T=(C[min(i+1,n)]-C[max(i-1,0)]).normalized(); u=up-T*up.dot(T)
        if u.length<.05: u=Vector((1,0,0))-T*T.x
        u.normalize(); s=T.cross(u); up=u; rows.append((c,T,u,s,r(i/n)))
    if caps and caps!='flat':
        c,T,u,s,q=rows[0]; d=q*min(1,flat+.2); rows=[(c-T*d*.88,T,u,s,q*.45),(c-T*d*.55,T,u,s,q*.82)]+rows
        c,T,u,s,q=rows[-1]; d=q*min(1,flat+.2); rows+=[(c+T*d*.55,T,u,s,q*.82),(c+T*d*.88,T,u,s,q*.45)]
    M=len(rows)
    for i,(c,T,u,s,q) in enumerate(rows):
        for j in range(N):
            t=2*pi*j/N; k=mod(t,i/(M-1)) if mod else 1; V.append(c+s*math.cos(t)*q*k+u*math.sin(t)*q*flat*k); U.append((j/N,i/(M-1)))
    for i in range(M-1):
        for j in range(N): b=(j+1)%N; F.append((i*N+j,i*N+b,(i+1)*N+b,(i+1)*N+j))
    if caps: F.append(tuple(range(N))[::-1]); F.append(tuple(range((M-1)*N,M*N)))
    return obj(name,V,F,m,sub,solid,U)
def blob(name,c,r,m,n=2.4,rot=(0,0,0),A=20,B=32,sub=1,**k):
    M=Euler(rot).to_matrix(); V=[];F=[]; c=Vector(c)
    for i in range(A+1):
        p=-pi/2+pi*i/A
        if i in(0,A): p*=.985
        cp,s=sp(math.cos(p),2/n),sp(math.sin(p),2/n)
        for j in range(B):
            t=2*pi*j/B; V.append(c+M@Vector((r[0]*cp*sp(math.cos(t),2/n),r[1]*cp*sp(math.sin(t),2/n),r[2]*s)))
    for i in range(A):
        for j in range(B): b=(j+1)%B; F.append((i*B+j,i*B+b,(i+1)*B+b,(i+1)*B+j))
    F+= [tuple(range(B))[::-1],tuple(range(A*B,(A+1)*B))]
    if 'uv' in k: f=k.pop('uv'); k['uv']=[f(v) for v in V]
    return obj(name,V,F,m,sub,0,**k)
# ---------- body ----------
def smooth(a,b,x): x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
def emp(loc=(0,0,0),rot=(0,0,0),parent=None):
    e=bpy.data.objects.new('e',None); COL.objects.link(e); e.parent=parent; e.location=loc; e.rotation_euler=rot; return e
def box(c,s,m,b=.035,taper=1):
    """beveled block, full sizes s; taper scales the bottom"""
    V=[(c[0]+x*s[0]/2*(taper if z<0 else 1),c[1]+y*s[1]/2*(taper if z<0 else 1),c[2]+z*s[2]/2) for z in(-1,1) for y in(-1,1) for x in(-1,1)]
    o=obj('box',V,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m,0); q=o.modifiers.new('b','BEVEL'); q.width=b; q.segments=5; q.limit_method='NONE'; n=o.modifiers.new('n','WEIGHTED_NORMAL'); n.keep_sharp=False; return o
# arms: one continuous rounded-block limb each, bending smoothly at the elbow
sq=lambda t,k:(abs(math.cos(t))**5+abs(math.sin(t))**5)**(-1/5)
def limb(P,r,m,n=40,a=1,b=1,e=.055):
    """square-section limb; a/b add a softly beveled block end at the start/finish"""
    C=crv(P,n); L=[Vector(p) for p in C]; T0=(L[0]-L[1]).normalized(); T1=(L[-1]-L[-2]).normalized(); R=[r[0]+(r[-1]-r[0])*i/n for i in range(n+1)]
    def end(p,T,q): return [(p+T*e*x,q-e*(1-(1-x*x)**.5)) for x in(.35,.65,.87,.97,1)]
    pre=end(L[0],T0,R[0])[::-1] if a else []; post=end(L[-1],T1,R[-1]) if b else []; Q=pre+list(zip(L,R))+post; V=[];F=[]; N=56; up=Vector((0,-1,0))
    for k,(p,q) in enumerate(Q):
        T=T0*-1 if k<=len(pre) else T1 if k>=len(Q)-len(post)-1 else (L[min(k-len(pre)+1,n)]-L[k-len(pre)-1]).normalized()
        u=(up-T*up.dot(T)).normalized(); w=T.cross(u)
        for h_ in range(N): t=2*pi*h_/N; g=sq(t,0)*q; V.append(p+w*math.cos(t)*g+u*math.sin(t)*g)
    M=len(Q); F=[(k*N+h_,k*N+(h_+1)%N,(k+1)*N+(h_+1)%N,(k+1)*N+h_) for k in range(M-1) for h_ in range(N)]+[tuple(range(N))[::-1],tuple(range((M-1)*N,M*N))]
    return obj('limb',V,F,m,1)

def into(p):
    """new meshes are attached to p (None = world)"""
    global ROOT
    ROOT=p; return p
lerp=lambda a,b,k:a+(b-a)*k
# ---------- rig ----------
def pt(t,r,z): return Vector((r*math.sin(t),-r*math.cos(t),z))      # head-local point: t=0 front, + = character's +x side
def person(nm,loc,skin,faces,scale=1):
    """Head, neck and empty joints. faces: folder painted by paint_faces.py. Dress it with box/loft/tube, arms(), cap(), lock().
    Joints: root, body (slimmer torso space), head, arm[-1/1], leg[-1/1]. Arms and legs turn only at shoulder and hip."""
    r=emp(loc); r.scale=(scale,)*3; b=emp((0,0,0),(0,0,0),r); b.scale=(.87,.94,1)
    c=dict(root=r,body=b,head=emp((0,-.005,2.36),(0,0,0),r),arm={q:emp((q*.606,0,1.80),(0,0,0),r) for q in(-1,1)},leg={q:emp((q*.232,0,.95),(0,0,0),b) for q in(-1,1)},s=mat(nm+'skin',skin,.5,'skin'),nm=nm,dir=faces,cur=None,scale=scale,um=None)
    into(c['head']); R=.345; prof=[(-.315,.20),(-.312,.262),(-.295,.306),(-.262,.333),(-.215,.345),(0,R),(.215,.345),(.262,.333),(.295,.306),(.312,.262),(.315,.20)]
    fm=mat(nm+'face',skin,.5,'skin',img=os.path.join(faces,'neutral.png')); c['tex']=[n for n in fm.node_tree.nodes if n.type=='TEX_IMAGE'][0]; fm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.08   # no glare over the eyes
    loft('head',[(z,r_,r_,0,0,2.15) for z,r_ in prof],fm,N=72,cap=(1,1),uv=lambda v:(v[0]/.70+.5,(v[2]+.035)/.70+.5) if v[1]<.02 else (-1,-1))
    for q in(-1,1): blob('ear',(q*.350,.01,-.015),(.030,.055,.075),c['s'],2.4)
    into(r); tube('nk',[(0,0,1.93),(0,0,2.12)],[.145],c['s']); return c
def arms(c,m,cuff,w=.172):
    """straight solid sleeves with cuffs and hands; leaves the build target on the root"""
    for q in(-1,1):
        into(c['arm'][q]); limb([(0,0,.085),(q*.006,0,-.63)],[w,w-.008],m,b=0,e=.05); limb([(q*.006,0,-.585),(q*.006,0,-.640)],[w+.006]*2,cuff,4,e=.012); limb([(q*.006,0,-.62),(q*.006,0,-.765)],[.143,.146],c['s'],8,a=0,e=.048)
    into(c['root'])
def cap(c,h,hem,lift=.0):
    """hair base; hem(t) gives the hairline height around the head"""
    into(c['head']); R=.345; N_,M_=96,16; V=[];F=[];U=[]
    for j in range(N_):
        t=2*pi*j/N_; t=t if t<=pi else t-2*pi
        for i in range(M_+1):
            k=i/M_
            if k<.45: r=.02+(R-.078)*(k/.45); z=.350+lift-.010*(k/.45)
            elif k<.6: a_=(k-.45)/.15*pi/2; r=R-.072+.09*math.sin(a_); z=.340+lift-(.09+lift)*(1-math.cos(a_))
            else: r=R+.018-.0195*((k-.6)/.4)**4; z=.250+(hem(t)-.250)*(k-.6)/.4
            V.append((r*math.sin(t),-r*math.cos(t),z)); U.append((j/N_,k))
    C=M_+1; F=[(j*C+i,j*C+i+1,((j+1)%N_)*C+i+1,((j+1)%N_)*C+i) for j in range(N_) for i in range(M_)]+[tuple(j*C for j in range(N_))]
    obj('cap',V,F,h,1,.012,U,off=-1)
def lock(P,r,h,fl=.42):
    """one clump of hair along the points P (head space), radii r, material h"""
    f=random.uniform(0,6); u=(Vector(P[0])-Vector((0,0,-.1))).normalized(); tube('lk',P,r,h,n=20,N=24,flat=fl,up=u,mod=lambda t,k:1+.05*math.sin(6*t+f)+.04*math.sin(11*t+2*f))
def umbrella(c,top,rad,col,rim=None,seg=8):
    """open umbrella in the +x hand; top = canopy peak in character space, for example (.70,-.22,3.45)"""
    A=1.31; c['arm'][1].rotation_euler=(-A,0,0); c['holds']=1; hand=Vector((.612,-.70*math.sin(A),1.80-.70*math.cos(A))); tp=Vector(top); ax=(tp-hand).normalized(); u=emp(hand,ax.to_track_quat('Z','Y').to_euler(),c['root']); into(u); Lg=(tp-hand).length
    m=mat(c['nm']+'um',col,.55); mt=mat('umetal','#b9bec6',.25,'plain',metal=1); wd=mat('uwood','#7a4a2b',.45,'wood'); D=rad*.36; Z=lambda k:Lg-D*k**1.8; N=seg*8; M=12; V=[]
    for i in range(M+1):
        k=max(.012,i/M)
        for j in range(N): t=2*pi*j/N; g=abs(math.sin(t*seg/2)); V.append((rad*k*(1-.075*g*k)*math.cos(t),rad*k*(1-.075*g*k)*math.sin(t),Z(k)+.045*g*k*k*rad*.6))
    obj('can',V,[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(M) for j in range(N)]+[tuple(range(N))],m,1,.012,off=-1)
    for j in range(seg):
        t=2*pi*j/seg; cs,sn=math.cos(t),math.sin(t); rb=lambda k:(rad*k*cs,rad*k*sn,Z(k)-.022); tube('rib',[rb(k) for k in(.03,.25,.5,.75,.985)],[.008],mt,n=16,N=8); tube('str',[(.03*cs,.03*sn,Lg-D*1.25),(rad*.5*cs,rad*.5*sn,Z(.5)-.03)],[.0065],mt,n=4,N=8); blob('tip',rb(1.0),(.017,.017,.017),mt,2,A=8,B=12)
    tube('shaft',[(0,0,-.10),(0,0,Lg+.09)],[.017],mt,n=6,N=12); tube('hub',[(0,0,Lg-D*1.31),(0,0,Lg-D*1.19)],[.034],mat('udark','#17191f',.4,'plain'),n=3,N=14)
    tube('hd',[(0,0,.16),(0,0,-.24),(0,-.03,-.33),(0,-.10,-.355),(0,-.155,-.30),(0,-.16,-.24)],[.030],wd,n=36,N=14); c['um']=(tp,rad,D); into(c['root']); return u
# ---------- acting ----------
def show(c,on):
    def f(o):
        for k in o.children: k.hide_render=not on; f(k)
    f(c['root'])
def blinking(t,seed=0):
    """true for about 0.1 s every 2.5-4.5 s, different for each seed"""
    r=random.Random(seed*977+5); x=r.uniform(.8,2.5)
    while x<=t:
        if t<x+.10: return True
        x+=r.uniform(2.5,4.5)
    return False
def show_face(c,expr='neutral',mouth=0,blink=False):
    """expr: neutral happy sad angry surprised tired up left right; mouth 0 = closed, 1-3 = more open while speaking"""
    n=('blink' if blink else expr)+(f'_t{mouth}' if mouth else '')
    if c['cur']!=n: c['tex'].image=bpy.data.images.load(os.path.join(c['dir'],n+'.png'),check_existing=True); c['cur']=n
def idle(c,t,seed=0,turn=0,nod=.03,tilt=0):
    """breathing; turn/nod/tilt set the head direction (radians, + turn = toward +x)"""
    s=seed*1.7; c['head'].rotation_euler=(nod+.012*math.sin(t*2.1+s),tilt,turn+.02*math.sin(t*.8+s)); c['arm'][-1].rotation_euler=(.02*math.sin(t*2.1+s),.02,0)
    if not c.get('holds'): c['arm'][1].rotation_euler=(.02*math.sin(t*1.9+s+1),-.02,0)
    for q in(-1,1): c['leg'][q].rotation_euler=(0,0,0)
def gesture(c,t,t0,t1,side=1,lift=1.2,swing=.10):
    """raise one straight arm forward between t0 and t1, with a small beat"""
    k=smooth(t0,t0+.25,t)*(1-smooth(t1-.3,t1,t))
    if k>0: c['arm'][side].rotation_euler=(-lift*k-swing*k*math.sin((t-t0)*7),0,0)
def walk(c,t,t0,t1,a,b,swing=.30,face=0):
    """walk from a to b (x,y). Steps are tied to the distance, so the feet do not slide; ends turned to `face` (0 = camera).
    Use swing about .24 for long skirts. Call after idle()."""
    a,b=Vector((*a,0)),Vector((*b,0)); d=b-a; w=min(1,max(0,(t-t0)/(t1-t0))); u=1-(1-w)**1.35; go=(1-smooth(.86,1,w)) if 0<w<1 else 0; ph=d.length*u*pi/(2*.95*c['scale']*math.sin(swing)); h=math.atan2(d.x,-d.y)
    p=a+d*u; c['root'].location=(p.x,p.y,.022*go*abs(math.cos(ph))); c['root'].rotation_euler=(0,0,lerp(h,face,smooth(.78,1,w)))
    for q in(-1,1):
        c['leg'][q].rotation_euler=(q*swing*go*math.sin(ph),0,0)
        if go and not(q==1 and c.get('holds')): c['arm'][q].rotation_euler=(-q*swing*1.1*go*math.sin(ph),-q*.03,0)
# ---------- surfaces ----------
def glow(name,col,e):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(col); b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=e; b.inputs['Roughness'].default_value=.25; return m
def wet(name,col,dark):
    """wet ground with glossy puddle patches"""
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.55; ns.inputs['Detail'].default_value=3; l.new(tc.outputs['Object'],ns.inputs['Vector'])
    r=n.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=.46; r.inputs[2].default_value=.56; r.inputs[3].default_value=.42; r.inputs[4].default_value=.05; l.new(ns.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Roughness'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; S=[i for i in mx.inputs if i.type=='RGBA']; f=n.new('ShaderNodeMapRange'); f.inputs[1].default_value=.42; f.inputs[2].default_value=.58; l.new(ns.outputs[0],f.inputs[0]); l.new(f.outputs[0],mx.inputs[0]); S[0].default_value=lin(col); S[1].default_value=lin(dark); l.new([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color']); return m
def flat(x0,x1,y0,y1,z,m): return obj('fl',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m,0)
# ---------- rain ----------
def bead(V,F,x,y,z,r,st=1.4):
    k=len(V); n=8; V.append((x,y,z-r))
    for zz,q in((-.6,.8),(0,1),(.55,.72),(1.0,.36)): V+=[(x+r*q*math.cos(2*pi*a/n),y+r*q*math.sin(2*pi*a/n),z+r*zz*st) for a in range(n)]
    V.append((x,y,z+r*st*1.5)); F+=[(k,k+1+(a+1)%n,k+1+a) for a in range(n)]
    for j in range(3): F+=[(k+1+j*n+a,k+1+j*n+(a+1)%n,k+1+(j+1)*n+(a+1)%n,k+1+(j+1)*n+a) for a in range(n)]
    F+=[(k+25+a,k+25+(a+1)%n,k+33) for a in range(n)]
class Rain:
    """Rain that falls down, stops on people and umbrellas, splashes on the ground and never repeats its pattern.
    area=(x0,x1,y0,y1); call update(t,camera_position) for every frame. stop = time when new drops end."""
    def __init__(s,people,area=(-8,8,-6,3),n=700,top=6.4,speed=9.0,seed=11):
        s.P=people; s.top=top; s.v=speed; s.T=top/speed+.18; g=random.Random(seed); s.pts=[(g.uniform(*area[:2]),g.uniform(*area[2:]),g.random()) for _ in range(n)]; s.objs=[]
        def rm(nm,col,al,ro,em):
            m=glow(nm,col,em); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value=al; b.inputs['Roughness'].default_value=ro; return m
        s.m=(rm('rain','#dbe9f2',.42,.2,.25),rm('drop','#d6e9f2',.85,.03,.12),rm('ring','#e8f2f6',.40,.1,.15))
    def hit(s,x,y):
        z=0
        for px,py,k,um in s.C:
            dx,dy=(x-px)/k,(y-py)/k
            if dx*dx+dy*dy<.39**2: z=max(z,2.735*k)
            elif abs(dx)<.79 and abs(dy)<.27: z=max(z,1.95*k)
            if um:
                p,r,D=um; q=((x-p.x)**2+(y-p.y)**2)**.5/r
                if q<1: z=max(z,p.z-D*q**1.8+.01)
        return z
    def update(s,t,cam,stop=1e9,near=1.5):
        for o in s.objs: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        s.objs=[]; bpy.context.view_layer.update(); s.C=[]
        for c in s.P: p=c['root'].matrix_world.translation; k=c['scale']; s.C.append((p.x,p.y,k,(c['root'].matrix_world@c['um'][0],c['um'][1]*k,c['um'][2]*k) if c['um'] else None))
        V,F,Vd,Fd,Vr,Fr=[[] for _ in range(6)]
        for i,(_,_,ph) in enumerate(s.pts):
            tau=(t+ph*s.T)%s.T; n=int((t+ph*s.T)//s.T); born=t-tau
            if born>stop: tau+=s.T; n-=1; born-=s.T
            if born>stop: continue
            x,y=s.pts[(i*7+n*131)%len(s.pts)][:2]
            if math.hypot(x-cam[0],y-cam[1])<near: continue
            h=s.hit(x,y); z=s.top-tau*s.v; late=tau-(s.top-h)/s.v
            if z>h:
                k=len(V); z1=min(z+.34,s.top); V+=[(x+.0042*math.cos(a),y+.0042*math.sin(a),zz) for zz in(z,z1) for a in(0,2.094,4.189)]; F+=[(k,k+1,k+4,k+3),(k+1,k+2,k+5,k+4),(k+2,k,k+3,k+5)]
            elif 0<late<.17 and h<2:
                a=late/.17
                if h<=0: k=len(Vr); R,w=.02+.11*a,.010*(1-a)+.002; Vr+=[(x+q*math.cos(2*pi*j/18),y+q*math.sin(2*pi*j/18),.006) for q in(R,R+w) for j in range(18)]; Fr+=[(k+j,k+(j+1)%18,k+18+(j+1)%18,k+18+j) for j in range(18)]
                for q in range(3): an=q*2.1+i; bead(Vd,Fd,x+.09*a*math.cos(an),y+.09*a*math.sin(an),h+.03+.42*a*(1-a),.006*(1-.6*a),1)
        for nm,v,f,m in(('rain',V,F,s.m[0]),('drop',Vd,Fd,s.m[1]),('ring',Vr,Fr,s.m[2])):
            if v: me=bpy.data.meshes.new(nm); me.from_pydata(v,[],f); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(nm,me); COL.objects.link(o); o.visible_shadow=False; s.objs.append(o)
# ---------- light and camera ----------
def area_light(loc,tgt,size,E,col=(1,1,1)):
    L=bpy.data.lights.new('a','AREA'); L.size=size; L.energy=E; L.color=col; o=bpy.data.objects.new('a',L); COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_glossy=False; return L
def sky(col,strength):
    w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=strength
CAM=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera=CAM
def look(p,t,lens,focus=None,fstop=2.8):
    """camera at p aimed at t; focus = distance for a soft background, None = all sharp"""
    CAM.location=p; CAM.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c=CAM.data; c.lens=lens; c.dof.use_dof=focus is not None
    if focus: c.dof.focus_distance=focus; c.dof.aperture_fstop=fstop
# ---------- rendering ----------
def run(state):
    """Renders the frames named on the command line. state(t) must pose everything for time t in seconds.
    blender -b --factory-startup -P scene.py -- <folder> <frames 0-99,120> <width>x<height> <fps> <threads> <samples>"""
    a=sys.argv[sys.argv.index('--')+1:]; out=os.path.abspath(a[0]); os.makedirs(out,exist_ok=True); w,h=map(int,a[2].split('x')); fps=float(a[3]); r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100; r.image_settings.file_format='PNG'; r.engine='CYCLES'; r.use_persistent_data=True; r.threads_mode='FIXED'; r.threads=int(a[4])
    cy=sc.cycles; cy.samples=int(a[5]); cy.use_denoising=True; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.max_bounces=4; cy.diffuse_bounces=cy.glossy_bounces=2; cy.transparent_max_bounces=12; cy.caustics_reflective=cy.caustics_refractive=False; sc.view_settings.view_transform='Khronos PBR Neutral'
    pr=bpy.context.preferences.addons['cycles'].preferences
    for d in('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:
            pr.compute_device_type=d; pr.get_devices(); g=[x for x in pr.devices if x.type==d]
            if g:
                for x in pr.devices: x.use=x.type==d
                cy.device='GPU'; print('DEVICE',d,g[0].name,flush=True); break
        except Exception: pass
    fr=[]
    for p in a[1].split(','): x,_,y=p.partition('-'); fr+=range(int(x),int(y or x)+1)
    for n in fr:
        fp=os.path.join(out,f'f_{n:05d}.png')
        if os.path.exists(fp): continue
        t0=time.time(); state(n/fps); r.filepath=fp[:-4]+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(r.filepath,fp); print('DONE',n,round(time.time()-t0,1),flush=True)
