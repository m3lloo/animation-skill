"""Synthesized sound effects and soft music (no licenses needed), mixed under the voice.
from sound import Mix
m=Mix(project); m.rain(0,8.5,muffle_after=2.3); m.steps([6.4,6.7,7.0]); m.drop(9.4); m.wind(0,5); m.chime([(9.7,349.2),(10.1,440)]); m.save()"""
import numpy as np,wave,os,json,subprocess
SR=48000
class Mix:
    def __init__(s,project,seed=4):
        s.W=os.path.join(project,'audio','work'); w=wave.open(os.path.join(s.W,'voice.wav')); s.v=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768; s.N=len(s.v); s.t=np.arange(s.N)/SR; s.g=np.random.default_rng(seed); s.L=np.zeros(s.N); s.R=np.zeros(s.N); s.lines=json.load(open(os.path.join(s.W,'timeline.json')))['lines']
    def band(s,n,lo,hi):
        X=np.fft.rfft(s.g.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); x=np.fft.irfft(X/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),n); return x/(np.sqrt((x**2).mean())+1e-9)
    def add(s,x,at,g,pan=0):
        i=int(at*SR); x=x[:max(0,s.N-i)]; s.L[i:i+len(x)]+=x*g*(1-pan)**.5; s.R[i:i+len(x)]+=x*g*(1+pan)**.5
    def gate(s,a,b,fi=.12,fo=.27): return np.interp(s.t,[a-1e-3,a+fi,max(a+fi,b),b+fo],[0,1,1,0])
    def rain(s,a,b,level=1,muffle_after=None,taps=70):
        """muffle_after: time when the camera goes under a cover"""
        g=s.gate(a,b)*level; w=np.ones(s.N) if muffle_after is None else np.interp(s.t,[muffle_after,muffle_after+.2],[1,.45])
        for c in(s.L,s.R): c+=g*(.030*w*s.band(s.N,500,7000)+.026*(1-w)*s.band(s.N,150,1500)+.008*s.band(s.N,60,300))
        for _ in range(int(taps*(b-a))): q=np.arange(int(.03*SR))/SR; s.add(np.sin(2*np.pi*s.g.uniform(700,2600)*q)*np.exp(-q*s.g.uniform(160,320)),s.g.uniform(a,b),level*s.g.uniform(.003,.018),s.g.uniform(-.7,.7))
    def wind(s,a,b,level=1):
        e=s.gate(a,b,.8,.8)*(.6+.4*np.sin(s.t*.9))
        for c in(s.L,s.R): c+=e*level*.020*s.band(s.N,120,700)
    def steps(s,times,level=1,wet=True,pan=0):
        for a in times: q=np.arange(int(.16*SR))/SR; s.add(s.band(len(q),180 if wet else 70,2600 if wet else 700)*np.exp(-q*34)*(1-np.exp(-q*600)),a,.030*level,pan)
    def drop(s,at,level=1): q=np.arange(int(.5*SR))/SR; s.add(np.sin(2*np.pi*(820*q+620*q*q))*np.exp(-q*15),at,.11*level)
    def chime(s,notes,level=1,length=2.8):
        """notes: (time, frequency in Hz)"""
        for a,f in notes: q=np.arange(int(length*SR))/SR; s.add(sum(np.sin(2*np.pi*f*k*q)*np.exp(-q*(1.3+.9*k))/k**1.7 for k in range(1,6))*(1-np.exp(-q*220))*np.minimum(1,(length-q)/.3),a,.036*level,float(np.clip((f-400)/900,-.6,.6)))
    def save(s,loud=-15):
        d=np.convolve((np.abs(s.v)>.02).astype(float),np.ones(4800)/4800,'same'); d=1-.35*np.clip(d*2,0,1); e=s.N/SR; fade=np.interp(s.t,[0,e-.4,e],[1,1,0]); o=np.stack([(c*d+s.v)*fade for c in(s.L,s.R)],1); o/=max(1,np.abs(o).max()/.89)
        w=wave.open(s.W+'/mix_raw.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o*32767).astype(np.int16).tobytes()); w.close(); subprocess.run(['ffmpeg','-v','error','-y','-i',s.W+'/mix_raw.wav','-af',f'loudnorm=I={loud}:TP=-1.5:LRA=11','-ar','48000',s.W+'/mix.wav'],check=True)
        for l in s.lines:
            i,j=int(l['start']*SR),int(l['end']*SR); r=lambda x:np.sqrt((x[i:j]**2).mean())+1e-9; q=20*np.log10(r(s.v)/r(s.L*d)); print(f"{l['start']:6.2f} {l['speaker']}: voice {q:.0f} dB above background"+('  TOO CLOSE, lower the effects' if q<10 else ''))
