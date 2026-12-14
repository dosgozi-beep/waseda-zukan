import sys,os,json,runpy,numpy as np,soundfile as sf,time
from style_bert_vits2.nlp import bert_models
from style_bert_vits2.constants import Languages
from style_bert_vits2.tts_model import TTSModel
B="/home/claude/voices/bert"
bert_models.load_model(Languages.JP,B).float(); bert_models.load_tokenizer(Languages.JP,B)
VN=os.environ.get("VOICE","Chikumagawa_Sakaki")
p=f"/home/claude/voices/itools/{VN}/"
M=TTSModel(model_path=p+VN+".safetensors",config_path=p+"config.json",style_vec_path=p+"style_vectors.npy",device="cpu")
YOMI=[('會津八一','あいづやいち'),('會津','あいづ'),('「八一」','「やいち」'),('飛田穂洲','とびたすいしゅう'),('浮田和民','うきたかずたみ'),('大西祝','おおにしはじめ'),('小野梓','おのあずさ'),
 ('新島襄','にいじまじょう'),('杉原千畝','すぎはらちうね'),('坪内逍遥','つぼうちしょうよう'),('逍遥','しょうよう'),('下村観山','しもむらかんざん'),('横山大観','よこやまたいかん'),
 ('都の西北','みやこのせいほく'),('早慶戦','そうけいせん'),('一球入魂','いっきゅうにゅうこん'),('民を','たみを'),('市島謙吉','いちしまけんきち'),('安部磯雄','あべいそお'),
 ('百二十五尺','ひゃくにじゅうごしゃく'),('高田早苗','たかたさなえ'),('大隈重信','おおくましげのぶ'),('伊藤七雄','いとうななお'),('安部球場','あべきゅうじょう'),('安部さん','あべさん'),('安部は','あべは'),('安部。','あべ。'),('大西と安部','おおにしとあべ'),
 ('十一号館','じゅういちごうかん'),('十四号館','じゅうよんごうかん'),('二号館','にごうかん'),('一号館','いちごうかん'),('壇上','だんじょう'),('怒号','どごう'),('片足','かたあし'),('壇に','だんに'),('ド図鑑ラボ','どずかんラボ'),('早稲田へ、ようこそ','わせだへ、ようこそ'),('五番','ごばん'),('すごい人','すごいひと'),('人物さんぽ','じんぶつさんぽ'),('一円','いちえん'),('五十銭','ごじっせん')]
def yomi(t):
    for a,b in YOMI: t=t.replace(a,b)
    return t
PR={'lib':dict(L=1.08,V=1.12,S=0.35,K=dict(intonation_scale=0.92,pitch_scale=0.9,assist_text='図書館へようこそ。こちらは、子どもの本のコーナーです。読みたい本が見つからないときは、どうぞお気軽にお声がけください。',use_assist_text=True,assist_text_weight=0.7)),
    'narr':dict(L=1.1,V=1.16,S=0.4,K=dict(intonation_scale=1.08,pitch_scale=1.0,assist_text='その夜、男は、静かに語りはじめた。長い旅の話を。だれも知らない、ひとつの約束の話を。',use_assist_text=True,assist_text_weight=0.6)),
    'guide':dict(L=1.04,V=1.1,S=0.3,K=dict(intonation_scale=1.02,pitch_scale=0.95,assist_text='キャンパスツアーへようこそ。こちらが、大学のシンボルの講堂です。どうぞ、ゆっくり見ていってくださいね。',use_assist_text=True,assist_text_weight=0.6))}
def say(t,st,pr):
    sr,a=M.infer(text=yomi(t),length=pr['V'] if st=='Q' else pr['L'],sdp_ratio=pr['S'],noise=0.6,noise_w=0.8,style="Neutral",**pr['K'])
    return sr,a.astype(np.float32)/32768
if __name__=="__main__":
    mode=sys.argv[1]; out=sys.argv[2]; ids=set(sys.argv[3:]); os.makedirs(out,exist_ok=True)
    L=runpy.run_path('/home/claude/waseda-zukan/tour/script_tour.py')['L']; pr=PR[mode]
    meta=json.load(open(out+'/durations.json')) if os.path.exists(out+'/durations.json') else {}
    for i,st,t in L:
        if ids and not any(i.startswith(x) for x in ids): continue
        if not ids and os.path.exists(f'{out}/{i}.wav'): continue
        t0=time.time(); sr,a=say(t,st,pr); sf.write(f'{out}/{i}.wav',a,sr); meta[i]=round(len(a)/sr,2)
        json.dump(meta,open(out+'/durations.json','w')); print(i,round(len(a)/sr,1),round(time.time()-t0,1),flush=True)

# --- アクセントの直接指定（音素とトーン） ---
from style_bert_vits2.nlp.japanese.g2p import g2p as _g2p
from style_bert_vits2.nlp.japanese.normalizer import normalize_text as _norm
TONEFIX=[(['n','i','j','u','u','n','a','n','a','g','o','o','k','a','N'],[0,0,1,1,1,1,1,1,1,1,1,0,0,0,0]),  # ニジューナナゴ↓ーカン
 (['n','i','g','o','o','k','a','N'],[0,0,1,1,0,0,0,0]),  # ニゴ↓ーカン
 ([',','i','ch','i','g','o','o','k','a','N'],[0,0,1,1,1,1,0,0,0,0])]  # イチゴ↓ーカン
def say_fixed(t,st,pr):
    txt=yomi(t); ph,tn,_=_g2p(_norm(txt),use_jp_extra=True); tn=list(tn); hit=0
    for seq,tone in TONEFIX:
        for k in range(len(ph)-len(seq)+1):
            if ph[k:k+len(seq)]==seq: tn[k:k+len(seq)]=tone; hit+=1
    sr,a=M.infer(text=txt,length=pr['V'] if st=='Q' else pr['L'],sdp_ratio=pr['S'],noise=0.6,noise_w=0.8,style="Neutral",given_phone=ph,given_tone=tn,line_split=False,**pr['K'])
    return sr,a.astype(np.float32)/32768,hit
