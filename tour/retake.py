import sys,runpy,numpy as np,soundfile as sf,difflib,re,shutil
sys.argv=[sys.argv[0],'guide','/tmp/rt']+sys.argv[1:]
G=runpy.run_path('sbgen.py',run_name='lib')
import pyopenjtalk
from faster_whisper import WhisperModel
w=WhisperModel("small",device="cpu",compute_type="int8")
K=lambda s: re.sub(r'[^ァ-ヴー]','',pyopenjtalk.g2p(s,kana=True)).replace('ヲ','オ')
L={i:(st,t) for i,st,t in runpy.run_path('/home/claude/waseda-zukan/tour/script_tour.py')['L']}
for i in sys.argv[3:]:
    st,t=L[i]; best=(-1,None)
    for k in range(3):
        sr,a=G['say'](t,st,G['PR']['guide'])
        import scipy.signal as ss
        a16=ss.resample_poly(a,160,441).astype(np.float32)
        h=''.join(s.text for s in w.transcribe(a16,language='ja',beam_size=5)[0])
        r=difflib.SequenceMatcher(None,K(G['yomi'](t)),K(h)).ratio(); print(i,k,round(r,2),h,flush=True)
        if r>best[0]: best=(r,a)
    sf.write(f's_guide/{i}.wav',best[1],44100); print('->',i,round(best[0],2),flush=True)
