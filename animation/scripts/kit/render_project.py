"""Times, previews or renders a project. Run from anywhere:
python render_project.py <project> time    <frames to time, e.g. 40,41,150,151> [WxH] [samples]     quality list with estimated hours
python render_project.py <project> preview [WxH=324x576] [fps=8]                                    small moving preview with sound
python render_project.py <project> final   <WxH> <fps> [samples=6]                                  resumable final render, then the video
Finished frames are skipped, so an interrupted render continues when the same command is run again. BLENDER = path to blender if it is not found."""
import sys,os,glob,json,re,shutil,subprocess
P=os.path.abspath(sys.argv[1]); M=sys.argv[2]; A=sys.argv[3:]; T=json.load(open(os.path.join(P,'audio/work/timeline.json'))); D=T['duration']
B=os.environ.get('BLENDER') or shutil.which('blender') or next(iter(sorted(glob.glob(r'C:\Program Files\Blender Foundation\Blender*\blender.exe'),reverse=True)+glob.glob('/Applications/Blender.app/Contents/MacOS/Blender')),None); assert B,'Blender not found: set BLENDER'
TH=max(1,(os.cpu_count() or 4)-2)
def blender(out,fr,size,fps,sm):
    awake=None
    if os.name=='nt': import ctypes; awake=ctypes.windll.kernel32.SetThreadExecutionState; awake(0x80000001)   # stay awake only while rendering
    os.makedirs(os.path.join(P,'renders'),exist_ok=True); log=os.path.join(P,'renders','render.log'); p=os.path.getsize(log) if os.path.exists(log) else 0
    with open(log,'a') as f: r=subprocess.run([B,'-b','--factory-startup','-P',os.path.join(P,'scene.py'),'--',out,fr,size,str(fps),str(TH),str(sm)],stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0))
    if awake: awake(0x80000000)
    s=open(log,errors='replace').read()[p:]; e=[l for l in s.splitlines() if 'Error' in l]
    if e and 'DONE' not in s: sys.exit('Blender failed: '+e[-1]+'  (see '+log+')')
    return [(int(a),float(b)) for a,b in re.findall(r'DONE (\d+) ([\d.]+)',s)]
def video(folder,fps,size,out):
    n=int(D*fps); m=[i for i in range(n) if not os.path.exists(f'{folder}/f_{i:05d}.png')]
    if m: sys.exit(f'{len(m)} of {n} frames missing: run the same command again to continue')
    mix='audio/work/mix.wav' if os.path.exists(P+'/audio/work/mix.wav') else 'audio/work/voice.wav'; os.makedirs(os.path.dirname(os.path.join(P,out)),exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-i',os.path.join(folder,'f_%05d.png'),'-i',mix,'-vf','ass=audio/work/captions.ass','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',out],cwd=P,check=True); print('saved',os.path.join(P,out))
def free(base):
    i=1
    while os.path.exists(os.path.join(P,f'{base}_v{i}.mp4')): i+=1
    return f'{base}_v{i}.mp4'
if M=='time':
    size=A[1] if len(A)>1 else '1080x1920'; sm=A[2] if len(A)>2 else 6; w,h=map(int,size.split('x')); o=os.path.join(P,'renders','timing'); shutil.rmtree(o,ignore_errors=True); r=blender(o,A[0],size,24,sm); print('seconds per frame:',r); assert len(r)>1,'time at least 2 frames; the first is a warm-up'
    if sum(x for _,x in r)<60: print('WARNING: timed for less than a minute. Computers slow down when hot, so the real render can take several times longer. Time more frames, or a larger size.')
    s=sum(x for _,x in r[1:])/len(r[1:]); print(f'average {s:.1f} s at {size}, {sm} samples, without the first frame\n| Quality | Size | Frames per second | Estimated time |\n|---|---|---|---|')
    L=max(w,h)/1920
    for q,k,f in(('High',1,30),('Standard',1,24),('Fast',2/3,24),('Draft',.5,24)): a,b=(int(round(x/L*k/2)*2) for x in(w,h)); print(f'| {q} | {a}x{b} | {f} | {D*f*s*a*b/(w*h)/3600*1.15:.1f} h |')
elif M=='preview':
    size=A[0] if A else '324x576'; fps=int(A[1]) if len(A)>1 else 8; o=os.path.join(P,'renders',f'preview_frames_{size}_{fps}'); shutil.rmtree(o,ignore_errors=True); r=blender(o,f'0-{int(D*fps)-1}',size,fps,4); video(o,fps,size,free('renders/preview'))
elif M=='final':
    size,fps=A[0],int(A[1]); sm=A[2] if len(A)>2 else 6; o=os.path.join(P,'shots',f'final_{size}_{fps}'); r=blender(o,f'0-{int(D*fps)-1}',size,fps,sm); video(o,fps,size,free('exports/'+os.path.basename(P)))
else: sys.exit(__doc__)
