"""Paints a character's whole face set: every expression with a closed mouth and three talking mouths.
usage: python paint_faces.py <output folder> [style.json]
style.json keys (all optional): iris, brow, lip [r,g,b], lashes, bags, blush (true/false)"""
import math,os,sys,json
from PIL import Image,ImageDraw,ImageChops
N=1536; U=N/.70; P=lambda x,z:(N/2+x*U,N/2-z*U); K=(24,17,18,255)
def E(d,x,z,a,b,f): p=P(x,z); d.ellipse([p[0]-a*U,p[1]-b*U,p[0]+a*U,p[1]+b*U],fill=f)
def st(d,p,w,f):
    for i in range(241):
        t=i/240; q=[(1-t)**2*p[0][c]+2*t*(1-t)*p[1][c]+t*t*p[2][c] for c in(0,1)]; E(d,*q,w(t),w(t),f)
EXPR=dict(neutral=dict(m='flat'),happy=dict(m='smile',brow=(.012,0)),sad=dict(m='down',brow=(.002,.024),lid=.22),angry=dict(m='down',brow=(-.012,-.022),lid=.15),surprised=dict(m='o',brow=(.024,.006),wide=1.12),tired=dict(m='flat',lid=.42,brow=(-.008,.010)),up=dict(m='small',look=(0,.018),brow=(.012,.004)),left=dict(m='small',look=(-.014,0)),right=dict(m='small',look=(.014,0)),blink=dict(m='small',blink=1))
def face(fp,S,m='flat',talk=0,lid=0,look=(0,0),blink=0,wide=1,brow=(0,0)):
    im=Image.new('RGBA',(N,N),(70,40,35,0)); lip=(*S['lip'],255); bc=(*S['brow'],255)
    if S['blush']:
        for s in(-1,1): L=Image.new('RGBA',(N,N),(226,120,110,0)); E(ImageDraw.Draw(L),s*.165,-.062,.036,.022,(226,120,110,70)); im.alpha_composite(L)
    d=ImageDraw.Draw(im)
    for s in(-1,1):
        x=s*.098
        if blink: st(d,[(x-.036,.004),(x,-.016),(x+.036,.004)],lambda t:.0066,K)
        else:
            L=Image.new('RGBA',(N,N),(0,0,0,0)); q=ImageDraw.Draw(L); a,b=.034*(1+.3*(wide-1)),.055*wide; lx,lz=look
            E(q,x+lx*.35,.015+lz*.35,a,b,K); E(q,x+lx,-.008+lz,.024,.027,(*S['iris'],255)); E(q,x+lx,.004+lz,.017,.028,K); E(q,x-.010+lx,.037-.024*lid+lz,.0125,.014,(255,)*4); E(q,x+.012+lx,-.012+lz,.006,.007,(255,255,255,220))
            C=Image.new('L',(N,N),0); E(ImageDraw.Draw(C),x+lx*.35,.015+lz*.35,a,b,255); L.putalpha(ImageChops.multiply(L.getchannel('A'),C))   # nothing spills outside the eye
            if lid:
                top=.015+b-b*lid; M=Image.new('L',(N,N),255); ImageDraw.Draw(M).rectangle([0,0,N,P(0,top)[1]],fill=0); L.putalpha(ImageChops.multiply(L.getchannel('A'),M))
            im.alpha_composite(L); d=ImageDraw.Draw(im)
            if lid: st(d,[(x-.039,top-.003),(x,top+.008),(x+.039,top-.003)],lambda t:.0062,K)
            if S['lashes']:
                for o in(0,1): st(d,[(x+s*.024,.052-.016*o),(x+s*.038,.056-.016*o),(x+s*.050,.066-.020*o)],lambda t:.0052*(1-t)+.0014,K)
            if S['bags']: st(d,[(x-.028,-.052),(x,-.064),(x+.028,-.052)],lambda t:.0030,(120,78,70,170))
        l,n=brow; st(d,[(x-s*.040,.100+l+n),(x+s*.004,.124+l+n*.3),(x+s*.050,.098+l-n*.4)],lambda t:.0105-.006*t,bc)
    if talk:                                   # open mouth: dark inside, teeth, tongue; corners follow the mood
        w,h=((.026,.010),(.034,.020),(.032,.032))[talk-1]; cz=-.120; c={'smile':.012,'down':-.010}.get(m,0); L=Image.new('RGBA',(N,N),(0,0,0,0)); q=ImageDraw.Draw(L); up,lo=[],[]
        for i in range(61): t=-1+i/30; e=(1-t*t)**.5; up.append(P(t*w,cz+h*.55*e+c*t*t)); lo.append(P(t*w,cz-h*1.0*e+c*t*t))
        poly=up+lo[::-1]; M=Image.new('L',(N,N),0); ImageDraw.Draw(M).polygon(poly,fill=255); q.rectangle([0,0,N,N],fill=(74,28,32,255))
        if talk>1: E(q,0,cz+h*.55,w*.80,h*.30,(246,240,232,255)); E(q,0,cz-h*1.0,w*.70,h*.50,(196,92,90,255))
        L.putalpha(M); im.alpha_composite(L); d=ImageDraw.Draw(im); d.line(poly+poly[:2],fill=lip,width=int(.006*U),joint='curve')
    elif m=='o': E(d,0,-.122,.017,.020,(74,30,32,255)); E(d,0,-.131,.010,.008,(176,84,84,255))
    else: st(d,dict(flat=[(-.040,-.118),(0,-.116),(.040,-.120)],small=[(-.038,-.112),(0,-.132),(.040,-.108)],smile=[(-.060,-.096),(0,-.150),(.062,-.092)],down=[(-.042,-.130),(0,-.104),(.044,-.132)])[m],lambda t:.0064*(.55+.45*math.sin(math.pi*t)),lip)
    im.resize((1024,1024),Image.LANCZOS).save(fp)
if __name__=='__main__':
    S=dict(iris=(92,62,40),brow=(34,24,22),lip=(110,46,46),lashes=False,bags=False,blush=False)
    if len(sys.argv)>2: n=json.load(open(sys.argv[2],encoding='utf8')); assert not set(n)-set(S),f'unknown keys: {set(n)-set(S)}'; S.update(n)
    os.makedirs(sys.argv[1],exist_ok=True)
    for e,k in EXPR.items():
        for t in range(4): face(os.path.join(sys.argv[1],e+(f'_t{t}' if t else '')+'.png'),S,talk=t,**k)
    print('painted',4*len(EXPR),'faces')
