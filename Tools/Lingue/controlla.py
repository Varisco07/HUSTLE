"""Ogni scritta del gioco ha la sua traduzione? controlla.py [lingua ...]. interni.txt elenca le parole che il giocatore non vede mai."""
import sys,os,re,glob
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import testi
S={s.replace('\n','\\n') for s in testi.collect()};I=set(open(H+'/interni.txt',encoding='utf8').read().split('\n'));bad=0
for l in sys.argv[1:] or [os.path.basename(f)[:-4] for f in glob.glob(H+'/??.txt')]:
    T=dict(r.rstrip('\n').split('\t',1) for r in open(f'{H}/{l}.txt',encoding='utf8') if '\t' in r);no=sorted(S-I-set(T));ph=[k for k,v in T.items() if sorted(re.findall(r'\{\d\}',k))!=sorted(re.findall(r'\{\d\}',v))];same=open(f'{H}/{l}.txt',encoding='utf8').read()==open(f'{H}/../../Assets/Resources/Lingue/{l}.txt',encoding='utf8').read()
    print(l,len(T),'senza traduzione',len(no),'segnaposto sbagliati',len(ph),'copia nel gioco','uguale' if same else 'VECCHIA');[print('  -',q) for q in no[:20]+ph[:10]];bad+=len(no)+len(ph)+(not same)
sys.exit(bad>0)
