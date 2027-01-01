"""Mugugni a bocca chiusa: nessuna parola, solo il tono. Uso: KOKORO=<modello> mugugni.py [parte/parti]
Una voce vera (Kokoro-82M, Apache 2.0) dice una frase qualsiasi; il vocoder WORLD le chiude la bocca e ne muove l'altezza secondo l'umore.
Valgono per tutte le lingue: Assets/Resources/City/Mugugni/<chi>_<umore><0..2>.ogg"""
import sys,os,numpy as np,soundfile as sf,pyworld as pw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kk
from scipy.ndimage import gaussian_filter1d
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/Resources/City/Mugugni/')
F,M='if_sara','im_nicola'
# chi: (timbro, altezza media in Hz, passo). Le donne partono sempre da una voce di donna
WHO={'rosa':({F:.6,'bf_isabella':.4},188,.94),'nives':({F:.6,'af_bella':.4},214,1.04),'bruni':({F:.5,'af_kore':.5},196,1.0),'gino':({M:.6,'am_puck':.4},142,1.1),'barone':({M:.4,'am_onyx':.6},88,.86),
 'zio':({M:.5,'bm_george':.5},104,.9),'tano':({M:.4,'am_fenrir':.6},98,.94),'guardia':({'am_onyx':.6,'am_fenrir':.4},82,.95),
 'm0':({M:1},124,1.02),'m1':({M:.4,'am_eric':.6},108,1.0),'m2':({'am_liam':.7,M:.3},138,1.06),'f0':({F:1},206,1.02),'f1':({F:.4,'af_nova':.6},226,1.05),'f2':({'af_sarah':.6,F:.4},184,.98)}
# umore: semitoni, ampiezza della melodia, passo, scivolata finale, forza, frasi
MOOD={'calmo':(0,.8,1.0,-1.5,1.0,("Ma non ne vale nemmeno la pena.","Mi domando dove andiamo domani.","Un momento, meno male.")),
 'allegro':(2.4,1.5,1.12,1.5,1.08,("Ma che bella mano, mamma mia!","Bene, benone, andiamo!","Un numero meraviglioso, ma no!")),
 'rabbia':(-1,1.55,1.2,-3,1.3,("Ma insomma, dammi, domani niente!","No, no, non mi muovo!","Vergogna, ma guarda un momento!")),
 'triste':(-2.4,.5,.8,-3.5,.8,("Non mi rimane niente.","Ma lo so, lo so, domani.","Eh, mannaggia, nemmeno una.")),
 'domanda':(.6,1.0,1.02,6,1.0,("Ma dove andiamo domani?","Ne vale la pena?","Ma davvero, nemmeno uno?")),
 'sorpresa':(3.6,1.7,1.08,2.5,1.1,("Ma no! Non mi dire!","Oh! Ma guarda!","Mamma mia, ma davvero!"))}
SR=24000
def shut(x,hz,mood):
    semi,wide,_,end,force,_=MOOD[mood];x=x.astype(np.float64);on=np.where(np.abs(x)>.012)[0];x=x[max(0,on[0]-600):on[-1]+1500]
    f0,t=pw.harvest(x,SR,f0_floor=55,f0_ceil=480);sp=pw.cheaptrick(x,f0,t,SR);ap=pw.d4c(x,f0,t,SR);v=f0>0;n=len(f0)
    if v.sum()<12:raise ValueError('muto')
    lf=np.log2(f0[v]);mean=np.median(lf);k=np.arange(n)/max(1,n-1)
    line=np.interp(np.arange(n),np.where(v)[0],lf-mean);line=np.clip(gaussian_filter1d(line,4),-.6,.6)
    slide=end*np.clip((k-.6)/.4,0,1)**1.5 if mood=='domanda' else end*(k-.5)
    new=hz*2**(line*wide+(semi+slide)/12)
    # si mugugna quasi sempre: gli stacchi corti diventano nasali anche loro
    gap=~v;run=0;keep=v.copy()
    for i in range(n+1):
        if i<n and gap[i]:run+=1
        else:
            if 0<run<14 and i-run>0 and i<n:keep[i-run:i]=True
            run=0
    f=np.linspace(0,SR/2,sp.shape[1]);L=np.log(sp+1e-12);avg=np.log(sp[v].mean(0)+1e-12);e=L[:,4:60].mean(1,keepdims=True);ea=avg[4:60].mean()
    # labbra chiuse: resta il basso, un buco a 800, un filo di naso a 1100 e 2300
    g=-np.log1p((f/430)**2.6)*1.15-1.5*np.exp(-((f-800)/170)**2)+.9*np.exp(-((f-1100)/180)**2)+.8*np.exp(-((f-2300)/300)**2)-.0009*np.maximum(0,f-2600)
    body=.42*(L-e)+.58*(avg-ea)+np.clip(gaussian_filter1d(e[:,0],3),ea-4,ea+1)[:,None]*1.0
    body=body+g[None]-np.where(v,0,1.6)[:,None]
    a2=np.clip(ap*.75+.02,0,1);a2[~keep]=np.clip(ap[~keep]+.3,0,1)
    y=pw.synthesize(np.where(keep,new,0.),np.exp(gaussian_filter1d(body,1.2,axis=0)).copy(order='C'),a2.copy(order='C'),SR)
    y=y/(np.sqrt(np.mean(y[np.abs(y)>np.abs(y).max()*.05]**2))+1e-9)*.17*force;y=np.tanh(y*(1.9 if mood=='rabbia' else 1.2))/(1.5 if mood=='rabbia' else 1.2)
    on=np.where(np.abs(y)>.008)[0];y=y[max(0,on[0]-300):on[-1]+900];m=min(len(y)//4,1100);y[:300]*=np.linspace(0,1,300);y[-m:]*=np.linspace(1,0,m)
    return y/max(1,np.abs(y).max()/.9)
if __name__=='__main__':
    k,n=map(int,(sys.argv[1] if len(sys.argv)>1 else '0/1').split('/'));os.makedirs(OUT,exist_ok=True)
    for i,(w,m,q) in enumerate([(w,m,q) for w in WHO for m in MOOD for q in range(3)]):
        p=OUT+f'{w}_{m}{q}.ogg'
        if i%n!=k or os.path.exists(p) and '--force' not in sys.argv:continue
        mix,hz,step=WHO[w];y=shut(kk.say(MOOD[m][5][q],mix,'it',step*MOOD[m][2]),hz,m);sf.write(p,y.astype(np.float32),SR,format='OGG',subtype='VORBIS',compression_level=.5)
