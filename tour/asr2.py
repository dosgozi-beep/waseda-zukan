import sys,runpy,numpy as np,subprocess,difflib,re,json
import pyopenjtalk
from faster_whisper import WhisperModel
sys.argv=[sys.argv[0]]+sys.argv[1:]
d=sys.argv[1]; ids=set(sys.argv[2:])
g=runpy.run_path('sbgen.py',run_name='x') if False else None
exec(open('sbgen.py').read().split('def yomi')[0].split('YOMI=')[1].join(['YOMI=',''])) if False else None
src=open('sbgen.py').read(); YOMI=eval(src[src.index('YOMI=')+5:src.index('\ndef yomi')])
def yomi(t):
    for a,b in YOMI: t=t.replace(a,b)
    return t
L=runpy.run_path('/home/claude/waseda-zukan/tour/script_tour.py')['L']
w=WhisperModel("small",device="cpu",compute_type="int8")
K=lambda s: re.sub(r'[^ァ-ヴー]','',pyopenjtalk.g2p(s,kana=True)).replace('ヲ','オ')
res={}
for i,st,t in L:
    if ids and i not in ids: continue
    a=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",f"{d}/{i}.wav","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,np.float32)
    h=''.join(s.text for s in w.transcribe(a,language='ja',beam_size=5)[0])
    r=difflib.SequenceMatcher(None,K(yomi(t)),K(h)).ratio(); res[i]=r
    print(f'{i} {r:.2f} {"*" if r<0.88 else " "} {t} ⇒ {h}',flush=True)
json.dump(res,open(f'{d}/asr.json','w'))
