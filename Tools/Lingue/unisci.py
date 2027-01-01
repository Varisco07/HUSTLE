"""Da fogli numerati alla tabella di una lingua. Chi manca dal foglio resta com'e' in italiano (nomi propri)."""
import json,re,sys,glob,os
S,l=sys.argv[1:3];H=os.path.dirname(os.path.abspath(__file__));L=[s for _,s in json.load(open(S+'/it.json'))];E=[r.rstrip('\n').split('\t',1) for r in open(H+'/en.txt',encoding='utf8') if '\t' in r];T={}
for f in sorted(glob.glob(f'{S}/tr/{l}[0-9].txt')):
    for r in open(f,encoding='utf8'):
        r=r.rstrip('\n')
        if r.startswith('+'):k,v=r[1:].split('|',1);T[k]=v
        elif r:i,v=r.split('|',1);T[L[int(i)].replace('\n','\\n')]=v
same=[k for k,_ in E if k not in T];bad=[(k,v) for k,v in T.items() if sorted(re.findall(r'\{\d\}',k))!=sorted(re.findall(r'\{\d\}',v))]
t=''.join(k+'\t'+T.get(k,k)+'\n' for k,_ in E)
for p in(H,H+'/../../Assets/Resources/Lingue'):open(f'{p}/{l}.txt','w',encoding='utf8').write(t)
print(l,len(T),'uguali all\'italiano',len(same),'segnaposto sbagliati',bad);print([k for k in same if ' ' in k][:60])
