import os,sys,runpy,numpy as np,subprocess,difflib,re,soundfile as sf
import pyopenjtalk
from faster_whisper import WhisperModel
who=os.environ['WHO']; os.environ['VOICE']='Chikumagawa_Sakaki' if who=='S' else 'Tobu_Yunomaru'
g=runpy.run_path('/home/claude/voices/sbgen.py',run_name='lib')
d=runpy.run_path('/home/claude/waseda-zukan/tour/script_deep.py'); g['YOMI'][:0]=d['DY']
pr=dict(g['PR']['guide']) if who=='S' else dict(g['PR']['narr'],L=1.05)
w=WhisperModel("small",device="cpu",compute_type="int8")
K=lambda s: re.sub(r'[^ァ-ヴー]','',pyopenjtalk.g2p(s,kana=True)).replace('ヲ','オ')
for i in sys.argv[1:]:
    spot,n=i.rsplit('_',1); t=d['D'][spot][int(n)][1]; best=None
    for k in range(3):
        sr,a,_=g['say_fixed'](t,'N',pr)
        x=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-f","f32le","-ar",str(sr),"-ac","1","-i","-","-f","f32le","-ar","16000","-ac","1","-"],input=a.astype(np.float32).tobytes(),capture_output=True).stdout,np.float32)
        h=''.join(s.text for s in w.transcribe(x,language='ja',beam_size=5)[0])
        r=difflib.SequenceMatcher(None,K(g['yomi'](t)),K(h)).ratio()
        if not best or r>best[0]: best=(r,a,sr,h)
    sf.write(f's_deep/{i}.wav',best[1],best[2]); print(i,round(best[0],2),best[3],flush=True)
