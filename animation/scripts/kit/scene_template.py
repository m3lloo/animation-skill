"""Starting point for a story's scene.py. Copy it to the project root next to kit/, then replace the plain stand-ins:
dress every character for their role, build the real set, and plan real shots. This file shows how the kit is used; it is not a finished look."""
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'kit')); from kit import *
TL=json.load(open(os.path.join(H,'audio/work/timeline.json'))); mouth=lambda who,t:(TL['mouth'].get(who) or [0])[min(int(t*TL['fps']),len(TL['mouth'].get(who) or [0])-1)]
def stand_in(nm,loc,skin,top,bottom,hair,sc_=1):
    c=person(nm,loc,skin,os.path.join(H,'assets/characters',nm,'faces'),sc_); tp=mat(nm+'t',top,.9); td=mat(nm+'d',top,.95); bt=mat(nm+'b',bottom,.9); sh=mat(nm+'s','#26282e',.6,'plain'); wh=mat('sole','#ece7dc',.6,'plain')
    for q in(-1,1): into(c['leg'][q]); box((0,0,-.43),(.42,.43,.84),bt,.045); box((0,-.03,-.915),(.44,.58,.07),wh,.026); box((0,-.07,-.83),(.42,.46,.13),sh,.05)
    into(c['body']); box((0,0,1.0),(.90,.45,.16),bt,.03); box((0,0,1.52),(1.0,.52,.92),tp,.06); box((0,0,1.08),(1.02,.54,.06),td,.02); arms(c,tp,td)
    random.seed(nm); h=mat(nm+'h',hair,.45,'hair','#6a4a38',bump=.5); cap(c,h,lambda t:.225+(-.03-.225)*smooth(.92,1.16,abs(t))-.17*smooth(1.75,2.2,abs(t)))
    for i in range(9): k=i/8; t=-.8+1.6*k; lock([(-.06+.10*k,-.03,.352),pt(t*.7,.24,.380),pt(t*.95,.376,.295),pt(t+.05,.372,.165)],[.042,.074,.070,.006],h)
    return c
A=stand_in('ana',(-.85,0,0),'#c98f6a','#3f7d68','#39404a','#2a1c14'); B=stand_in('ben',(3.4,0,0),'#8a5a3c','#c65a35','#2f3b4f','#17110f',.97); umbrella(A,(.55,-.22,3.45),1.3,'#a2483b')
into(None); flat(-20,20,-12,10,0,wet('ground','#8d8a88','#6b6a6c')); flat_wall=box((0,5,4),(40,.3,8),mat('wall','#8fa9a5',.9,'plain'),.02); R=Rain([A,B]); sky((.55,.62,.72),.8); area_light((-3,-11,6.5),(0,0,1.6),6,560); area_light((5,-8,2.2),(0,0,2),5,210)
def state(t):
    """pose, face, camera and weather for time t"""
    idle(A,t,1,turn=.35*smooth(.6,1.1,t)); idle(B,t,2,turn=-.3); walk(B,t,0,1.4,(3.4,0),(.95,0)); gesture(B,t,1.7,2.8,-1)
    show_face(A,'neutral',mouth('ana',t),blinking(t,1)); show_face(B,'happy',mouth('ben',t),blinking(t,2)); look((0,-9.0,2.1),(0,0,1.95),48); R.update(t,CAM.location)
run(state)
