import os,sys,runpy,time,soundfile as sf
who=os.environ['WHO']  # S or T
os.environ['VOICE']='Chikumagawa_Sakaki' if who=='S' else 'Tobu_Yunomaru'
g=runpy.run_path('/home/claude/voices/sbgen.py',run_name='lib')
d=runpy.run_path('/home/claude/waseda-zukan/tour/script_deep.py')
g['YOMI'][:0]=d['DY']   # deep readings first
pr=dict(g['PR']['guide']) if who=='S' else dict(g['PR']['narr'],L=1.05)
out='s_deep'; os.makedirs(out,exist_ok=True)
only=set(sys.argv[1:])
for spot,L in d['D'].items():
    for n,(w,t) in enumerate(L):
        sp='S' if w=='Z' else w
        if sp!=who: continue
        fn=f'{out}/{spot}_{n:02d}.wav'
        if only and f'{spot}_{n:02d}' not in only: continue
        if not only and os.path.exists(fn): continue
        t0=time.time(); sr,a,h=g['say_fixed'](t,'N',pr); sf.write(fn,a,sr); print(spot,n,round(len(a)/sr,1),round(time.time()-t0,1),flush=True)
