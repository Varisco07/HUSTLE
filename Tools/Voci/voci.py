"""Voci parlate del gioco, generate con Kokoro-82M (pesi Apache 2.0). Uso: voci.py <lingua> <cartella modello> [parte/parti] [--force]
Ogni battuta diventa un file col nome preso dal testo italiano: lo stesso in tutte le lingue."""
import sys,os,json,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.environ.get('KOKORO',''))
from scipy.signal import resample_poly,butter,sosfilt
import frasi,kk
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../')
def fnv(s):
    h=2166136261
    for b in s.encode('utf-16-le'):h=((h^b)*16777619)&0xffffffff
    return '%08x'%h
F={'it':'if_sara','en':'bf_emma','es':'ef_dora','fr':'ff_siwis','pt':'pf_dora'};M={'it':'im_nicola','en':'bm_george','es':'em_alex','fr':'am_michael','pt':'pm_alex'}
def cast(l):
    f,m=F[l],M[l];e=l=='en'
    C={ # timbro, altezza, passo
     'rosa':({f:.62,'bf_isabella':.38},.90,.93),'gino':({m:.7,'am_puck':.3},1.07,1.1),'barone':({m:.55,'am_onyx':.45},.84,.88),'zio':({m:.6,'am_santa':.4},.94,.95),
     'bruni':({f:.6,'af_kore':.4},.95,1.02),'nives':({f:.7,'af_bella':.3},1.03,1.05),'tano':({m:.6,'am_fenrir':.4},.90,.94),'anonimo':({m:.6,'am_santa':.4},.90,.88),
     'croupierm':({m:.75,'am_michael':.25},.97,1.0),'croupierf':({f:.75,'af_sarah':.25},1.0,1.0),
     'm0':({m:1},1,1.02),'m1':({m:.65,'am_eric':.35},.93,1.0),'m2':({m:.65,'am_liam':.35},1.07,1.06),
     'f0':({f:1},1,1.02),'f1':({f:.65,'af_nova':.35},1.06,1.05),'f2':({f:.65,'bf_alice':.35},.93,.98)}
    if l=='fr': # Kokoro ha una sola voce francese, di donna: gli uomini prendono da lei la pronuncia e scendono di altezza
        for k,(mix,p,v) in C.items():
            if m in mix:g=.58 if k=='barone' else .45;C[k]=({f:g,**{n:w*(1-g) for n,w in mix.items()}},max(.68,p*.8),v)
        for k,(mix,p,v) in C.items():C[k]=(mix,p,v*.9) # più lenta si capisce meglio
    return C
def finish(x,pitch):
    if pitch!=1:x=resample_poly(x,1000,int(1000*pitch))
    a=np.abs(x);on=np.where(a>.012)[0]
    if len(on)==0:return x
    x=x[max(0,on[0]-500):on[-1]+1900]
    x=sosfilt(butter(2,85,'hp',fs=24000,output='sos'),x)
    x=x/(np.sqrt(np.mean(x[np.abs(x)>.02]**2))+1e-6)*.16;x=np.tanh(x*1.35)/1.35;n=min(len(x),900);x[-n:]*=np.linspace(1,0,n);return (x*.9/max(.9,abs(x).max())).astype(np.float32)
def jobs(lang):
    tr={} if lang=='it' else json.load(open(ROOT+f'Tools/Lingue/voci_{lang}.json',encoding='utf8'));o=[]
    for s in sorted(frasi.out):
        for who in sorted(frasi.out[s]):
            i=int(fnv(s),16)%3;tags={'gente':['m%d'%i,'f%d'%i],'croupier':['croupierm','croupierf']}.get(who,[who])
            for t in tags:
                name=fnv(s)+'_'+(t[0] if who=='gente' else t[-1] if who=='croupier' else 'x')
                o.append((name,t,s if lang=='it' else tr.get(s)))
    return [q for q in o if q[2]]
if __name__=='__main__':
    lang=sys.argv[1];k,n=map(int,(sys.argv[2] if len(sys.argv)>2 else '0/1').split('/'));out=ROOT+f'Assets/Resources/City/Voci/{lang}/';os.makedirs(out,exist_ok=True);C=cast(lang);J=jobs(lang)
    if k==0:
        good={q[0]+'.ogg' for q in J}
        for f in os.listdir(out):
            if f.endswith('.ogg') and f not in good:os.remove(out+f)
    for i,(name,t,s) in enumerate(J):
        if i%n!=k or os.path.exists(out+name+'.ogg') and '--force' not in sys.argv:continue
        mix,p,v=C[t];x=finish(kk.say(s,mix,lang,v/p),p);sf.write(out+name+'.ogg',x,24000,format='OGG',subtype='VORBIS',compression_level=.55)
    print(lang,k,len(J))
