import json,os
f=json.load(open('/home/claude/voices/out_guide/tour.json'))
m=json.load(open('/home/claude/voices/out_narr/tour.json')) if os.path.exists('/home/claude/voices/out_narr/tour.json') else f
for a,b in zip(f,m):
    assert a['id']==b['id'] and len(a['lines'])==len(b['lines'])
    a['durm']=b['dur']
    for la,lb in zip(a['lines'],b['lines']): la['tm']=lb['t']
open('/home/claude/waseda-zukan/tour-data.js','w').write('window.TOUR = '+json.dumps(f,ensure_ascii=False)+';\n')
print('ok', m is f)
