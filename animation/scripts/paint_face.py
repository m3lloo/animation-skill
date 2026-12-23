"""Paints the default smiling face. usage: python paint_face.py <output.png>
Copy and change the shapes for other expressions, eye styles or makeup."""
import sys,math
from PIL import Image,ImageDraw
N=2048; im=Image.new('RGBA',(N,N),(60,35,25,0)); d=ImageDraw.Draw(im); U=N/.70
P=lambda x,z:(N/2+x*U,N/2-z*U)
def e(x,z,a,b,f): p=P(x,z); d.ellipse([p[0]-a*U,p[1]-b*U,p[0]+a*U,p[1]+b*U],fill=f)
def st(pts,w,f):
    for i in range(301):
        t=i/300; x=(1-t)**2*pts[0][0]+2*t*(1-t)*pts[1][0]+t*t*pts[2][0]; z=(1-t)**2*pts[0][1]+2*t*(1-t)*pts[1][1]+t*t*pts[2][1]; r=w(t); e(x,z,r,r,f)
k=(26,18,18,255)
for s in(-1,1):
    x=s*.098; e(x,.015,.034,.055,k); e(x,-.008,.024,.027,(92,54,34,255)); e(x,.004,.017,.028,k); e(x-.010,.037,.0125,.015,(255,255,255,255)); e(x+.012,-.012,.006,.007,(255,255,255,220))
    st([(x-s*.036,.098),(x+s*.004,.128),(x+s*.052,.100)],lambda t:.0115-.0065*t,(38,24,20,255))
st([(-.072,-.092),(0,-.158),(.078,-.084)],lambda t:.0068*(.55+.45*math.sin(math.pi*t)),(70,30,28,255))
st([(.070,-.074),(.083,-.080),(.088,-.094)],lambda t:.0045,(70,30,28,255))
im.resize((1024,1024),Image.LANCZOS).save(sys.argv[1])
