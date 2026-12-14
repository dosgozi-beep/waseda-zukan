import os,sys,json,runpy,time,soundfile as sf
os.environ.setdefault("VOICE","Tobu_Yunomaru")
g=runpy.run_path('/home/claude/voices/sbgen.py',run_name='lib')
L=runpy.run_path('/home/claude/waseda-zukan/tour/script_tour.py')['L']
out=sys.argv[1]; ids=set(sys.argv[2:]); os.makedirs(out,exist_ok=True)
for i,st,t in L:
    if ids and i not in ids: continue
    if not ids and os.path.exists(f'{out}/{i}.wav'): continue
    t0=time.time(); sr,a,h=g['say_fixed'](t,st,g['PR']['narr']); sf.write(f'{out}/{i}.wav',a,sr)
    print(i,round(len(a)/sr,1),round(time.time()-t0,1),flush=True)
