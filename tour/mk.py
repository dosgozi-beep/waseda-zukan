import sys,runpy,json,wave,numpy as np,soundfile as sf,subprocess,os
L=runpy.run_path('/home/claude/waseda-zukan/tour/script_tour.py'); T=L['TRACKS']; L=L['L']
src=sys.argv[1]; dst=sys.argv[2]; only=sys.argv[3:]; os.makedirs(dst,exist_ok=True)
SR=44100
def chime():
    t=np.arange(int(SR*2.2))/SR; s=np.zeros_like(t)
    for f,st,a in [(659.25,0,0.22),(987.77,0.32,0.18)]:
        tt=np.clip(t-st,0,None); env=np.where(t>=st,np.exp(-tt*2.6),0)*(1-np.exp(-tt*200))
        s+=a*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt))
    return (s*0.6).astype(np.float32)
meta=[]
for tid,title,spot,pfx in T:
    if only and tid not in only: continue
    parts=[chime(),np.zeros(int(SR*0.3),np.float32)]; t=len(parts[0])/SR+0.3; lines=[]
    for i,st,txt in [x for x in L if x[0].startswith(pfx)]:
        gap=0.8 if st=='Q' else 0.5
        if lines: parts.append(np.zeros(int(SR*gap),np.float32)); t+=gap
        a,sr=sf.read(f'{src}/{i}.wav',dtype='float32'); assert sr==SR,sr
        lines.append({'t':round(t,2),'text':txt,'q':st=='Q'}); parts.append(a); t+=len(a)/SR
        if st=='Q': parts.append(np.zeros(int(SR*0.3),np.float32)); t+=0.3
    parts.append(np.zeros(int(SR*1.2),np.float32))
    a=np.concatenate(parts); raw=f'/tmp/{tid}_x.wav'; sf.write(raw,a,SR)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',raw,'-af','highpass=f='+os.environ.get('HP','70')+',loudnorm=I=-16:TP=-1.5:LRA=11','-ar','44100','-ac','1','-c:a','libmp3lame','-b:a','96k',f'{dst}/{tid}.mp3'],check=True)
    meta.append({'id':tid,'title':title,'spot':spot,'dur':round(len(a)/SR,1),'lines':lines}); print(tid,round(len(a)/SR,1))
if not only: json.dump(meta,open(f'{dst}/tour.json','w'),ensure_ascii=False)
