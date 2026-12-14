import sys,runpy,numpy as np,subprocess,difflib,re,json,os
import pyopenjtalk
from faster_whisper import WhisperModel
src=open('sbgen.py').read(); YOMI=eval(src[src.index('YOMI=')+5:src.index('\ndef yomi')])
d=runpy.run_path('/home/claude/waseda-zukan/tour/script_deep.py'); YOMI=d['DY']+YOMI
def yomi(t):
    for a,b in YOMI: t=t.replace(a,b)
    return t
w=WhisperModel("small",device="cpu",compute_type="int8")
K=lambda s: re.sub(r'[^ァ-ヴー]','',pyopenjtalk.g2p(s,kana=True)).replace('ヲ','オ')
only=set(sys.argv[1:]); res={}
for spot,L in d['D'].items():
    for n,(wh,t) in enumerate(L):
        i=f'{spot}_{n:02d}'
        if only and i not in only: continue
        f=f's_deep/{i}.wav'
        if not os.path.exists(f): continue
        a=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,np.float32)
        h=''.join(s.text for s in w.transcribe(a,language='ja',beam_size=5)[0])
        r=difflib.SequenceMatcher(None,K(yomi(t)),K(h)).ratio(); res[i]=r
        print(f'{i} {wh} {r:.2f} {"*" if r<0.88 else " "} {t} ⇒ {h}',flush=True)
json.dump(res,open('s_deep/asr.json','w'))
