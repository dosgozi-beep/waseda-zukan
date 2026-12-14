import sys,runpy,json,numpy as np,soundfile as sf,subprocess,os
d=runpy.run_path('/home/claude/waseda-zukan/tour/script_deep.py'); D=d['D']; TITLE=d['TITLE']
src='s_deep'; dst='/home/claude/waseda-zukan/audio/deep'; os.makedirs(dst,exist_ok=True)
SR=44100
def chime():
    t=np.arange(int(SR*1.6))/SR; s=np.zeros_like(t)
    for f,st,a in [(783.99,0,0.18),(1046.5,0.16,0.16),(1318.5,0.32,0.14)]:
        tt=np.clip(t-st,0,None); env=np.where(t>=st,np.exp(-tt*3.2),0)*(1-np.exp(-tt*200))
        s+=a*env*(np.sin(2*np.pi*f*tt)+0.25*np.sin(2*np.pi*2*f*tt))
    return (s*0.6).astype(np.float32)
def tick(f=1400):
    t=np.arange(int(SR*0.09))/SR; return (0.16*np.exp(-t*60)*np.sin(2*np.pi*f*t)).astype(np.float32)
def think(sec=4.0):
    a=np.zeros(int(SR*sec),np.float32)
    for k in range(int(sec)):
        tk=tick(1500 if k%2==0 else 1200); o=int(SR*(0.25+k)); a[o:o+len(tk)]+=tk
    return a
def norm(a):
    r=np.sqrt(np.mean(a**2))+1e-9; return (a*(0.075/r)).astype(np.float32)
meta={}
lips={}
for spot,L in D.items():
    parts=[chime(),np.zeros(int(SR*0.25),np.float32)]; t=sum(len(p) for p in parts)/SR; lines=[]; prev=None
    for n,(w,txt) in enumerate(L):
        sp='S' if w=='Z' else w
        if lines: gap=0.32 if sp==prev else 0.5; parts.append(np.zeros(int(SR*gap),np.float32)); t+=gap
        a,sr=sf.read(f'{src}/{spot}_{n:02d}.wav',dtype='float32'); assert sr==SR
        a=norm(a); lines.append({'t':round(t,2),'who':sp,'text':txt,'z':w=='Z'}); parts.append(a); t+=len(a)/SR; prev=sp
        if w=='Z':
            parts.append(np.zeros(int(SR*0.3),np.float32)); t+=0.3
            lines.append({'t':round(t,2),'who':'-','text':'（考えてみよう…）','z':False}); th=think(4.0); parts.append(th); t+=len(th)/SR
    parts.append(np.zeros(int(SR*1.0),np.float32))
    a=np.concatenate(parts); raw=f'/tmp/d_{spot}.wav'; sf.write(raw,a,SR)
    out=f'{dst}/{spot}.mp3'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',raw,'-af','highpass=f=50,loudnorm=I=-16:TP=-1.5:LRA=11','-ar','44100','-ac','1','-c:a','libmp3lame','-b:a','96k',out],check=True)
    meta[spot]={'id':'d_'+spot,'title':TITLE[spot],'dur':round(len(a)/SR,1),'lines':lines}; print(spot,round(len(a)/SR,1))
    # lips from final mp3
    x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',out,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    hop=640; m=len(x)//hop; r=np.sqrt((x[:m*hop].reshape(m,hop)**2).mean(1)); db=20*np.log10(r+1e-6)
    lips['d_'+spot]=''.join(map(str,np.round(np.clip((db+38)/24,0,1)*9).astype(int)))
open('/home/claude/waseda-zukan/deep-data.js','w').write('window.DEEP = '+json.dumps(meta,ensure_ascii=False)+';\nwindow.DEEPLIPS = '+json.dumps(lips)+';\n')
