"""Prepara le battute parlate di una lingua dalla tabella dei testi: voci.py en"""
import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../Voci');import frasi
l=sys.argv[1];T=dict(r.rstrip('\n').split('\t',1) for r in open(f'{H}/{l}.txt',encoding='utf8') if '\t' in r);o={};no=[]
for s in frasi.out:
    t=T.get(s) or T.get(s.replace('\n','\\n'))
    if not t:
        for k,v in T.items():
            if '{0}' in k:
                m=re.fullmatch(re.escape(k).replace(r'\{0\}','(.+)'),s)
                if m and '{1}' not in k and len(k)>6:t=v.replace('{0}',m.group(1));break
    if t:o[s]=t
    else:no.append(s)
json.dump(o,open(f'{H}/voci_{l}.json','w',encoding='utf8'),ensure_ascii=False,indent=0,sort_keys=True);print(l,len(o),'senza testo',no)
