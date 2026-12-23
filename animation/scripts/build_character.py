"""Builds and renders the skill's official character style: a block avatar with straight solid arms.

usage: blender -b --factory-startup -P build_character.py -- <output folder> <job> <quality 0.3-1> <threads> [style.json]
jobs : render[:rotation]  full body (default rotation .42)   close[:rotation]  head close-up; 3.14 shows the back
style.json overrides any PAL key below: colors, face image path, wave true/false.
Hair and clothing SHAPES are modeled in hero(): copy and change those parts for each new character.
Writes r_<job>.png. Below quality 1 it uses fewer samples (preview).
"""
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Euler
a=sys.argv[sys.argv.index('--')+1:]; W,JOB,Q=a[0],a[1],float(a[2]); os.makedirs(W,exist_ok=True); ASSETS=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets')
PAL=dict(skin='#c08a64',hair='#1f130d',hair_light='#61402c',top='#d9562f',top_dark='#b23f1f',shirt='#f1ece2',bottom='#2f3b4f',bottom_dark='#243043',shoe='#23262c',sole='#f3efe6',accent='#d9562f',metal='#c9ccd2',backdrop='#e6e1d8',face=os.path.join(ASSETS,'face-smile.png'),wave=True)
if len(a)>4:
    import json; new_=json.load(open(a[4],encoding='utf8')); bad=set(new_)-set(PAL); assert not bad,f'unknown style keys: {bad}'; PAL.update(new_)
 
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
SKN=PAL['skin']
def hero(rot=0):
    global ROOT
    B=emp((0,0,0),(0,0,rot)); ROOT=B; s=mat('skin',SKN,.5,'skin'); hd=mat('hood',PAL['top'],.9); hk=mat('hoodd',PAL['top_dark'],.92); tee=mat('tee',PAL['shirt'],.9); pn=mat('pants',PAL['bottom'],.92); pk=mat('pantsd',PAL['bottom_dark'],.92); wh=mat('white',PAL['sole'],.6,'plain'); dk=mat('dark',PAL['shoe'],.7,'plain'); mt=mat('metal',PAL['metal'],.25,'plain',metal=1)
    BD=emp((0,0,0),(0,0,0),B); BD.scale=(.87,.94,1); ROOT=BD   # slimmer torso and legs
    for q in(-1,1):
        x=q*.253; box((x,0,.615),(.480,.485,.76),pn,.045,.96); box((x,0,.262),(.492,.497,.075),pk,.025)
        box((x+q*.232,0,.70),(.055,.27,.23),pn,.018); box((x+q*.238,0,.80),(.060,.29,.065),pk,.016); blob('sn',(x+q*.270,0,.795),(.010,.016,.016),mt,2,A=8,B=12)
        box((x,-.246,.49),(.30,.022,.17),pk,.009)
        # sneakers
        box((x,-.045,.036),(.50,.62,.072),wh,.028); box((x,.02,.150),(.465,.46,.17),dk,.05); box((x,-.215,.118),(.462,.235,.115),dk,.05); box((x,-.318,.088),(.44,.05,.055),wh,.02); box((x,-.17,.195),(.21,.15,.06),mat('tongue',PAL['accent'],.9),.022)
        for i in range(3): tube('lace',[(x-.12,-.268+.055*i,.178+.022*i),(x,-.275+.055*i,.200+.022*i),(x+.12,-.268+.055*i,.178+.022*i)],[.0125],wh,n=10,N=10)
        box((x+q*.232,-.03,.135),(.018,.17,.045),mat('stripe',PAL['accent'],.6,'plain'),.007)
    # torso
    box((0,0,1.055),(.985,.485,.13),pn,.03); box((0,0,1.55),(1.03,.535,.87),hd,.06); box((0,0,1.115),(1.045,.55,.10),hk,.03)
    box((0,-.262,1.80),(.20,.030,.33),tee,.012)                       # tee shows at the open collar
    for q in(-1,1): box((q*.128,-.273,1.80),(.062,.036,.35),hk,.014)
    tube('zip',[(0,-.283,1.635),(0,-.283,1.18)],[.0085],mt,n=30,N=10); box((0,-.294,1.615),(.026,.012,.055),mt,.005); box((0,-.272,1.63),(.30,.034,.05),hk,.014)
    for q in(-1,1):
        box((q*.255,-.276,1.315),(.31,.030,.25),hd,.013); box((q*.112,-.286,1.315),(.024,.022,.24),hk,.008)
        tube('cord',[(q*.125,-.290,1.93),(q*.135,-.318,1.80),(q*.130,-.312,1.62)],[.0125],wh,n=20,N=10); tube('tip',[(q*.130,-.312,1.625),(q*.130,-.312,1.575)],[.0165],mt,n=4,N=12)
    # hood resting on the back and shoulders
    tube('hd',[(-.17,-.235,1.975),(-.345,-.09,2.02),(-.33,.17,2.05),(0,.30,2.06),(.33,.17,2.05),(.345,-.09,2.02),(.17,-.235,1.975)],[.052,.085,.105,.115,.105,.085,.052],hd,n=44,N=26,flat=.85,up=(0,0,1)); box((0,.31,1.86),(.52,.15,.34),hd,.07)
    tube('nk',[(0,0,1.95),(0,0,2.12)],[.155],s)
    ROOT=B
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
    def arm(P,band=False):
        c=crv(P,60); w=c[-1]; D=(c[-1]-c[-4]).normalized()
        limb(P,[.175,.166],hd,b=0); limb([w-D*.060,w+D*.012],[.183,.183],hk,4,e=.018)
        limb([w-D*.02,w+D*.135],[.150,.152],s,8,a=0,e=.050)
        if band: limb([w+D*.048,w+D*.066],[.160,.160],dk,3,e=.007)
    arm([(-.606,0,1.90),(-.612,0,1.647),(-.618,0,1.393),(-.624,0,1.14)],True)
    an=.70
    if PAL['wave']: arm([(.435+L_*math.cos(an),-.02*L_,1.775+L_*math.sin(an)) for L_ in(0,.28,.56,.84)])
    else: arm([(.606,0,1.90),(.612,0,1.647),(.618,0,1.393),(.624,0,1.14)])
    # head: rounded cylinder
    H=emp((0,-.005,2.36),(0,.07,.05),B); ROOT=H; R=.345
    prof=[(-.315,.20),(-.312,.262),(-.295,.306),(-.262,.333),(-.215,.345),(0,R),(.215,.345),(.262,.333),(.295,.306),(.312,.262),(.315,.20)]
    loft('head',[(z,r,r,0,0,2.15) for z,r in prof],mat('face',SKN,.5,'skin',img=PAL['face']),N=72,cap=(1,1),uv=lambda v:(v[0]/.70+.5,(v[2]+.035)/.70+.5) if v[1]<.02 else (-1,-1))
    for q in(-1,1): blob('ear',(q*.350,.01,-.015),(.030,.055,.075),s,2.4)
    # hair: full cap plus thick swept clumps
    h=mat('hair',PAL['hair'],.50,'hair',PAL['hair_light'],bump=.75); random.seed(12); N_,M_=120,16; V=[];F=[];U=[]
    def hem(t): a_=abs(t); return .238+(-.02-.238)*smooth(.92,1.16,a_)-.20*smooth(1.75,2.2,a_)
    for j in range(N_):
        t=2*pi*j/N_; t=t if t<=pi else t-2*pi
        for i in range(M_+1):
            k=i/M_
            if k<.45: r=.02+(R+.012-.09)*(k/.45); z=.352-.012*(k/.45)
            elif k<.6: a_=(k-.45)/.15*pi/2; r=R+.012-.09+.09*math.sin(a_); z=.340-.09*(1-math.cos(a_))
            else: r=R+.012-.0135*((k-.6)/.4)**4; z=.250+(hem(t)-.250)*(k-.6)/.4
            V.append((r*math.sin(t),-r*math.cos(t),z)); U.append((j/N_,k))
    C=M_+1
    for j in range(N_):
        b=(j+1)%N_
        for i in range(M_): F.append((j*C+i,j*C+i+1,b*C+i+1,b*C+i))
    F.append(tuple(j*C for j in range(N_))); fd=mat('fade',PAL['hair'],.75,'hair',PAL['hair_light'],bump=.35); nt=fd.node_tree; bs=nt.nodes['Principled BSDF']; src=bs.inputs['Base Color'].links[0].from_socket
    tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'],sx.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=.70; mr.inputs[2].default_value=.985; nt.links.new(sx.outputs[1],mr.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; cs=[q for q in mx.inputs if q.type=='RGBA']; nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(src,cs[0]); cs[1].default_value=lin(SKN); nt.links.new([q for q in mx.outputs if q.type=='RGBA'][0],bs.inputs['Base Color'])
    obj('cap',V,F,fd,1,.012,U,off=-1)
    def pt(t,r,z): return Vector((r*math.sin(t),-r*math.cos(t),z))
    def lk(P,r,fl=.5):
        f=random.uniform(0,6); u=(Vector(P[0])-Vector((0,0,-.1))).normalized(); tube('lk',P,r,h,n=22,N=32,flat=fl,up=u,mod=lambda t,k:1+.055*math.sin(6*t+f)+.045*math.sin(11*t+f*2))
    # comb-over: side part on the character's right, faded sides, small lift at the front
    PX=-.235                                             # the part runs front to back at this x
    for ly,(n_,up_) in enumerate(((9,.0),(8,.026))):
        for i in range(n_):
            k=(i+.5*ly)/(n_-1+.5*ly); y=-.285+.56*k; fr_=max(0,1-k*2.6)      # fr_: 1 at the front edge
            x1=(max(.02,.405**2-y*y*1.02))**.5; ze=.170+.012*(i%2)-.02*k
            P=[(PX+.01,y+.02,.335),(PX+.09,y-.035*fr_,.383+up_+.040*fr_),(.03,y-.075*fr_,.392+up_+.046*fr_),(x1*.72,y-.045*fr_,.360+up_*.8+.026*fr_),(x1+.012+up_*.3,y*.93,.262+up_*.3),(x1+.008,y*.90+.03,ze)]
            lk(P,[.040,.074,.080,.078,.066,.005],.42)
    # front edge rolls up and over the forehead
    for i in range(4): k=i/3; lk([(PX+.03+.10*k,-.20,.350),(PX+.06+.13*k,-.330,.352),(PX+.15+.17*k,-.408,.330+.018*(1-k)),(PX+.30+.19*k,-.385+.05*k,.292-.020*k),(PX+.42+.18*k,-.335+.13*k,.232-.018*k)],[.035,.062,.070,.058,.005],.55)
    # short combed-down hair on the part side
    for i in range(8): y=-.215+.46*i/7; x1=(max(.02,.385**2-y*y))**.5; lk([(PX+.035,y*.9,.322),(PX+(-x1-PX)*.45,y*.95,.345),(-x1*.97,y,.292),(-x1-.006,y,.212+.010*(i%2))],[.030,.050,.052,.006],.34)
    # crown and back
    for i in range(8): t=2.30+(2*pi-4.60)*i/7; lk([pt(t,.12,.352),pt(t,.28,.372),pt(t,.392,.270),pt(t+.05,.392,.140+.014*(i%2))],[.05,.082,.082,.006],.36)
    # shaved line following the part
    ln_=mat('line',SKN,.55,'skin'); tube('ln',[pt(-t,R+.0125,z) for t,z in((1.13,.160),(1.28,.168),(1.48,.172),(1.68,.166),(1.88,.150))],[.004,.0085,.0085,.0085,.003],ln_,n=30,N=10,up=(-1,0,0),flat=.6)
    ROOT=B
# ---------- studio ----------
ROOT=None; bg=mat('bg',PAL['backdrop'],.95,'none'); V=[];F=[]; prof=[(-9,0),(1.6,0)]+[(1.6+2*math.sin(a),2-2*math.cos(a)) for a in[pi/2*i/12 for i in range(1,13)]]+[(3.6,14)]
prof=[(y+(5 if y>0 else 0),z) for y,z in prof]
for y,z in prof: V+=[(-22,y,z),(22,y,z)]
obj('cyc',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)],bg,0)
def area(loc,tgt,size,E,col):
    L=bpy.data.lights.new('a','AREA'); L.size=size; L.energy=E; L.color=col; o=bpy.data.objects.new('a',L); COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.80,.87,1,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.32
area((-4.5,-6.5,6.5),(0,0,1.6),2.6,600,(1,.94,.86)); area((6,-5,3.2),(0,0,1.6),4,170,(.80,.89,1)); area((3.5,2.2,6),(1.6,-4,.5),2.5,330,(1,.92,.82)); area((-5,2.0,4.5),(-2.6,-4,.8),2,190,(.85,.92,1))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); sc.camera=co
def look(p,t,lens): co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens
kind,_,arg=JOB.partition(':'); assert kind in('render','close'),'job must be render[:rotation] or close[:rotation]'
hero(float(arg or .42)); look((0,-13,2.25),(.13,0,1.36),118); res=(1200,1400)
if kind=='close': look((0,-9,2.7),(0,0,2.42),165); res=(900,800)
r=sc.render; r.resolution_x,r.resolution_y=res; r.resolution_percentage=int(100*Q); r.image_settings.file_format='PNG'; r.filepath=f'{W}/r_{JOB.replace(":","_").replace(",","_")}.png'
r.engine='CYCLES'; cy=sc.cycles; cy.samples=10 if Q<1 else 40; cy.use_denoising=True; cy.max_bounces=4; r.threads_mode='FIXED'; r.threads=max(1,int(a[3]) if len(a)>3 else os.cpu_count()-2)
dev='CPU'; pr=bpy.context.preferences.addons['cycles'].preferences
for t in('OPTIX','CUDA','HIP','ONEAPI'):
    try:
        pr.compute_device_type=t; pr.get_devices(); g=[d for d in pr.devices if d.type==t]
        if g: 
            for d in pr.devices: d.use=d.type==t
            cy.device='GPU'; dev=t+' '+g[0].name; break
    except Exception: pass
for v in('Khronos PBR Neutral','AgX','Standard'):
    try: sc.view_settings.view_transform=v; break
    except TypeError: pass
import time; t=time.time(); bpy.ops.render.render(write_still=True); print('DONE',JOB,dev,sc.view_settings.view_transform,round(time.time()-t,1),'s')
