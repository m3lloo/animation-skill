"""Runs the kit's face, voice and sound tools on generated audio in a temporary folder. Needs ffmpeg, pillow and numpy; Blender is not used."""
import json,os,subprocess,sys,tempfile,wave
import numpy as np
K=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'animation','scripts','kit'); SR=48000; sys.dont_write_bytecode=True; sys.path.insert(0,K)
run=lambda *a:subprocess.run([sys.executable,'-B',*a],check=True)
with tempfile.TemporaryDirectory() as P:
    os.makedirs(P+'/script'); os.makedirs(P+'/audio/source')
    for name,f in (('ana',220),('ben',150)):                    # silence, one second of tone, silence
        t=np.arange(2*SR)/SR; x=np.sin(2*np.pi*f*t)*.3*((t>.5)&(t<1.5)); w=wave.open(f'{P}/audio/source/{name}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
    L=[dict(speaker=n,file=f'audio/source/{n}.wav',start=.5,end=1.5,pause=.4,phrases=[['Hello',.5],['there.',1.0]]) for n in ('ana','ben')]
    json.dump(dict(lead=.2,tail=.6,fps=24,lines=L),open(P+'/script/timing.json','w')); run(K+'/voice_track.py',P); T=json.load(open(P+'/audio/work/timeline.json'))
    assert abs(T['duration']-3.2)<.01,T['duration']; assert [(l['start'],l['end']) for l in T['lines']]==[(.2,1.2),(1.6,2.6)],T['lines']
    m=T['mouth']; assert max(m['ana'][6:28])>0 and max(m['ana'][32:])==0,'ana must be silent during ben'; assert max(m['ben'][:36])==0 and max(m['ben'][42:60])>0,'ben must be silent during ana'
    assert open(P+'/exports/captions.srt',encoding='utf8').read().count('-->')==4
    from sound import Mix
    s=Mix(P); s.rain(0,1.5,muffle_after=.8); s.wind(0,2); s.steps([.3,.6]); s.drop(2.7); s.chime([(2.6,440)]); s.save(); w=wave.open(P+'/audio/work/mix.wav'); assert w.getnchannels()==2 and abs(w.getnframes()/w.getframerate()-3.2)<.05; w.close()
    run(K+'/paint_faces.py',P+'/faces'); assert len(os.listdir(P+'/faces'))==40
print('smoke test passed')
