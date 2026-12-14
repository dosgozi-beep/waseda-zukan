import runpy,sys,numpy as np,soundfile as sf,difflib,re,scipy.signal as ss
import os
ids=os.environ['IDS'].split(); sys.argv=['x']
G=runpy.run_path('sbgen.py',run_name='lib')
import pyopenjtalk
from faster_whisper import WhisperModel
w=WhisperModel("small",device="cpu",compute_type="int8")
K=lambda s: re.sub(r'[^ァ-ヴー]','',pyopenjtalk.g2p(s,kana=True)).replace('ヲ','オ')
L={i:(st,t) for i,st,t in runpy.run_path('/home/claude/waseda-zukan/tour/script_tour.py')['L']}
for i in ids:
    st,t=L[i]; best=(-1,None)
    for k in range(3):
        sr,a,hit=G['say_fixed'](t,st,G['PR'][os.environ.get('PRK','guide')])
        h=''.join(s.text for s in w.transcribe(ss.resample_poly(a,160,441).astype(np.float32),language='ja',beam_size=5)[0])
        r=difflib.SequenceMatcher(None,K(G['yomi'](t)),K(h)).ratio(); print(i,k,'hit',hit,round(r,2),h,flush=True)
        if r>best[0]: best=(r,a)
    sf.write(os.environ.get('OUT','s_guide')+f'/{i}.wav',best[1],44100)
