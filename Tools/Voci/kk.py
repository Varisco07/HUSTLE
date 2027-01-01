import numpy as np,onnxruntime as ort,re
from phonemizer.backend import EspeakBackend
import os
D=os.environ['KOKORO'].rstrip('/')+'/'
tok={}
for l in open(D+'tokens.txt',encoding='utf8'):
    l=l.rstrip('\n');a=l.rsplit(' ',1);tok[a[0] if a[0] else ' ']=int(a[1])
V=np.fromfile(D+'voices.bin',dtype=np.float32).reshape(-1,510,256)
names='af_alloy af_aoede af_bella af_heart af_jessica af_kore af_nicole af_nova af_river af_sarah af_sky am_adam am_echo am_eric am_fenrir am_liam am_michael am_onyx am_puck am_santa bf_alice bf_emma bf_isabella bf_lily bm_daniel bm_fable bm_george bm_lewis ef_dora em_alex ff_siwis hf_alpha hf_beta hm_omega hm_psi if_sara im_nicola jf_alpha jf_gongitsune jf_nezumi jf_tebukuro jm_kumo pf_dora pm_alex pm_santa zf_xiaobei zf_xiaoni zf_xiaoxiao zf_xiaoyi zm_yunjian zm_yunxi zm_yunxia zm_yunyang'.split()
assert names[35]=='if_sara' and names[42]=='pf_dora'   # 53 voci, senza em_santa: un posto in piu' e uomini e donne si scambiano
ix={n:i for i,n in enumerate(names)}
E2M=[('a^ɪ','I'),('a^ʊ','W'),('d^z','ʣ'),('d^ʒ','ʤ'),('e^ɪ','A'),('o^ʊ','O'),('ə^ʊ','Q'),('s^s','S'),('t^s','ʦ'),('t^ʃ','ʧ'),('ɔ^ɪ','Y')]
B={}
def phon(text,lang):
    if lang not in B:B[lang]=EspeakBackend({'it':'it','en':'en-us','es':'es','fr':'fr-fr','pt':'pt-br'}[lang],preserve_punctuation=True,with_stress=True,tie='^',language_switch='remove-flags')
    p=B[lang].phonemize([text])[0].strip()
    for a,b in E2M:p=p.replace(a,b)
    p=p.replace('^','').replace('-','')
    if lang=='en':p=p.replace('ɚ','əɹ').replace('r','ɹ')
    return p
so=ort.SessionOptions();so.intra_op_num_threads=1;so.inter_op_num_threads=1
S=None
def style(mix):
    s=0
    for n,w in mix.items():s=s+V[ix[n]]*w
    return s/sum(mix.values())
def say(text,mix,lang='it',speed=1.0):
    global S
    if S is None:S=ort.InferenceSession(D+'model.onnx',so,providers=['CPUExecutionProvider'])
    text=text.replace('…',',').replace('«','').replace('»','').replace('’',"'")
    ids=[tok[c] for c in phon(text,lang) if c in tok][:500]
    st=style(mix)[min(len(ids),509)][None].astype(np.float32)
    f={i.name:i for i in S.get_inputs()};k=list(f)
    o=S.run(None,{k[0]:np.array([[0]+ids+[0]],dtype=np.int64),k[1]:st,k[2]:np.array([speed],dtype=np.float32)})[0]
    return np.asarray(o).ravel()
if __name__=='__main__':
    import soundfile as sf,time
    print(V.shape,len(names))
    for n,m,s in (('rosa',{'if_sara':1},"Eccolo qua. Vent'anni di ritardo, ma il caffè è ancora caldo. Più o meno."),('gino',{'im_nicola':1},"Gino. Detto il Lesto, perché quando arriva Bruni io non ci sono già più.")):
        a=time.time();print(phon(s,'it'));x=say(s,m);print(n,len(x)/24000,round(time.time()-a,1),abs(x).max());sf.write(n+'.wav',x,24000)
