"""Places every recorded line on one timeline, writes captions and the mouth movement.
usage: python voice_track.py <project folder>      reads <project>/script/timing.json:
{"lead":0.15,"tail":1.2,"fps":24,"captions":true,"width":1080,"height":1920,
 "lines":[{"speaker":"maya","file":"audio/source/maya.mp3","start":0.00,"end":1.84,"pause":0.4,"phrases":[["Everyone's umbrella",0.0],["keeps the rain out.",0.9]]}]}
start/end and phrase times are seconds inside that recording (from align_words.py and silencedetect); pause = silence after the line.
Only silence between lines changes; speed, pitch and words stay as recorded.
writes audio/work/voice.wav, audio/work/timeline.json (line times and mouth levels 0-3 per frame), audio/work/captions.ass, exports/captions.srt"""
import sys,os,json,subprocess,wave,numpy as np
P=os.path.abspath(sys.argv[1]); C=json.load(open(os.path.join(P,'script','timing.json'),encoding='utf8')); SR=48000; fps=C.get('fps',24); W=os.path.join(P,'audio','work'); os.makedirs(W,exist_ok=True); os.makedirs(os.path.join(P,'exports'),exist_ok=True); S={}
def load(f):
    if f not in S: S[f]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',os.path.join(P,f),'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout,np.int16).astype(np.float32)/32768
    return S[f]
L=C['lines']; t=C.get('lead',.15); T=[]
for l in L: assert 0<=l['start']<l['end']<=len(load(l['file']))/SR+.05,f"bad times: {l}"; T.append(t); t+=l['end']-l['start']+l.get('pause',.35)
dur=t-L[-1].get('pause',.35)+C.get('tail',1.2); out=np.zeros(int(dur*SR)+1,np.float32); res=[]; cap=[]
# neighbours in the same file limit how much of each breath can be kept around a line
def room(i):
    l=L[i]; s=[m for m in L if m is not l and m['file']==l['file']]; a=max([m['end'] for m in s if m['end']<=l['start']+.001],default=0); b=min([m['start'] for m in s if m['start']>=l['end']-.001],default=len(load(l['file']))/SR); return min(.06,(l['start']-a)/2),min(.10,(b-l['end'])/2)
for i,l in enumerate(L):
    x=load(l['file']); pa,pb=room(i); pa=min(pa,T[i]); s=x[int((l['start']-pa)*SR):int((l['end']+pb)*SR)].copy(); f=min(int(.012*SR),len(s)//2); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); o=int((T[i]-pa)*SR); s=s[:len(out)-o]; out[o:o+len(s)]+=s
    a,b=T[i],T[i]+l['end']-l['start']; ph=l.get('phrases') or []; res.append(dict(speaker=l['speaker'],start=round(a,3),end=round(b,3)))
    for j,(w,q) in enumerate(ph): cap.append((a+q-l['start'],a+ph[j+1][1]-l['start'] if j+1<len(ph) else min(b+.12,T[i+1] if i+1<len(L) else dur),w))
# mouth: loudness of each speaker's own lines, held for two frames so it does not flicker
n=int(dur*fps)+1; mouth={}
for sp in {l['speaker'] for l in L}:
    e=np.zeros(n)
    for r in res:
        if r['speaker']==sp:
            for k in range(int(r['start']*fps),min(n,int(r['end']*fps)+1)):
                if r['start']<=k/fps<=r['end']: g=out[int(k/fps*SR):int((k+1.5)/fps*SR)]; e[k]=np.sqrt((g**2).mean()) if len(g) else 0
    ref=np.percentile(e[e>0],85) if (e>0).any() else 1; v=[0 if q<.10*ref else 1 if q<.42*ref else 2 if q<.85*ref else 3 for q in e]; mouth[sp]=[v[k-k%2] if v[k] else 0 for k in range(n)]
pk=np.abs(out).max(); out=out/max(1,pk/.97); w=wave.open(os.path.join(W,'voice.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
json.dump(dict(duration=round(dur,3),fps=fps,lines=res,mouth=mouth),open(os.path.join(W,'timeline.json'),'w'))
def ts(t,s): m=int(round(t*1000)); return f'{m//3600000:02d}:{m//60000%60:02d}:{m//1000%60:02d}{s}{m%1000:03d}'
open(os.path.join(P,'exports','captions.srt'),'w',encoding='utf8').write('\n'.join(f'{i+1}\n{ts(a,",")} --> {ts(b,",")}\n{x}\n' for i,(a,b,x) in enumerate(cap)))
X,Y=C.get('width',1080),C.get('height',1920); g=lambda t:ts(t,'.')[1:-1]; k=min(X,Y)/1080
open(os.path.join(W,'captions.ass'),'w',encoding='utf8').write(f'[Script Info]\nScriptType: v4.00+\nPlayResX: {X}\nPlayResY: {Y}\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: C,{C.get("font","Segoe UI Black")},{82*k:.0f},&H00FFFFFF,&H00181410,&H80000000,0,1,{7*k:.0f},2,2,{90*k:.0f},{90*k:.0f},{(.224 if Y>X else .08)*Y:.0f}\n\n[Events]\nFormat: Layer,Start,End,Style,Text\n'+(''.join(f'Dialogue: 0,{g(a)},{g(b)},C,{x}\n' for a,b,x in cap) if C.get('captions',True) else ''))
print('duration',round(dur,2),'s'); [print(f"{r['start']:7.2f}-{r['end']:7.2f} {r['speaker']}") for r in res]
