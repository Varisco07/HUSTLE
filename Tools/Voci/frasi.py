"""Raccoglie dal codice tutte le frasi che qualcuno dice a voce: chi parla, testo. Nessuna lista da tenere a mano."""
import re,glob,os,json,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/Scripts/')
src={os.path.basename(f):open(f,encoding='utf8').read() for f in sorted(glob.glob(R+'*.cs'))}
LIT=re.compile(r'(?<![@$\w])"((?:[^"\\]|\\.)*)"')
def clean(s):return s.replace('\\"','"').replace('\\n',' ')
def call(t,i):
    """Testo fra le parentesi che si aprono in i, saltando le stringhe."""
    d=0;j=i;q=False
    while j<len(t):
        c=t[j]
        if q:
            if c=='\\':j+=1
            elif c=='"':q=False
        elif c=='"':q=True
        elif c in '([{':d+=1
        elif c in ')]}':
            d-=1
            if d==0:return t[i+1:j]
        j+=1
    return ''
def lits(b):
    o=[]
    for m in LIT.finditer(b):
        a=b[:m.start()].rstrip()[-1:];z=b[m.end():].lstrip()[:1]
        if a=='+' or z=='+' or b[m.end():].lstrip()[:2]=='=>':continue
        s=clean(m.group(1))
        if re.search('[a-zàèéìòù]',s.lower()) and not re.fullmatch(r'[a-z0-9_]+',s):o.append(s)
    return o
def array(t,name):
    o=[]
    for m in re.finditer(r'(?<!\w)'+name+r'\s*=\s*(new[^{;]*)?\{',t):o+=lits(call(t,m.end()-1))
    return o
who={'Rosa':'rosa','Gino':'gino','Baron':'barone','Bruni':'bruni','Tano':'tano','Uncle':'zio','Nives':'nives'}
out={}
def add(k,s):
    s=s.strip()
    if len(s)>1:out.setdefault(s,set()).add(k)
for f,t in src.items():
    for m in re.finditer(r'(?<!\w)L\((Tale\.(\w+)|anon),',t):
        k='anonimo' if m.group(1)=='anon' else who.get(m.group(2),'gente')
        for s in lits(call(t,m.start()+t[m.start():].index('('))):add(k,s)
    for m in re.finditer(r'(?<![\w])(crowd\.Say|crowd\.Speak|Say|Speak|Speak1|Voice)\(',t):
        if f in('Sim.cs','Barone.cs','Ingaggi.cs','Festa.cs','Serata.cs','Insieme.cs') and m.group(1)=='Say':continue
        if m.group(1)=='Speak' and f in('Dialoghi.cs','Insieme.cs','Crowd.cs'):continue
        b=call(t,m.end()-1)
        if 'void ' in t[max(0,m.start()-6):m.start()]:continue
        k='croupier' if f in('Casino.cs','Croupier.cs','Felt.cs') and m.group(1)=='Speak' else 'gente'
        if 'uncle' in b[:20]:k='zio'
        if 'tano' in b[:20]:k='tano'
        if 'boss' in b[:24].lower():k='barone'
        for s in lits(b):add(k,s)
        for n in re.findall(r'(?<![\w.])([a-zA-Z]\w*)\s*\[',b)+re.findall(r'\?\s*([a-zA-Z]\w*)\s*:\s*([a-zA-Z]\w*)\)\[',b):
            for q in (n if isinstance(n,tuple) else (n,)):
                kk={'rosaSays':'rosa','ginoSays':'gino','scoops':'zio','baronEcho':'barone'}.get(q,k)
                for s in array(t,q) or [x for u in src.values() for x in array(u,q)]:add(kk,s)
T=src['Serate.cs'];b=array(T,'scenes')
for i,s in enumerate(b):
    if i%3==0:add('barone',s)
for s in array(T,'decoys'):add('gente',s) if ' ' in s else None
for s in array(src['Insieme.cs'],'baronEcho'):add('barone',s)
C=src['Crowd.cs']
for n in('street','wetTalk','night','royal','cheers','boos'):
    for s in array(C,n):add('gente',s)
for n in range(4,27):add('croupier',f'Il banco ha {n}')
# chi ha un nome non presta la battuta ai passanti; narrazione e scelte non si dicono a voce
via=('giorn','Siete il banco','Servono contanti','Tutto versato','Trucco scoperto','Falso allarme','Il numero non','Zia Rosa non','Il registro brucia','La poltrona','Il Barone posa','Zia Rosa','Zio Ottavio','Il Barone, uscendo','La città resta')
for s in list(out):
    if len(out[s])>1 and 'gente' in out[s]:out[s].discard('gente')
    if s[0] in '(«,' or 'gente' in out[s] and s.startswith(via):del out[s]
if __name__=='__main__':
    L=[(k,s) for s,ks in sorted(out.items()) for k in sorted(ks)]
    if '-v' in sys.argv:
        for k,s in L:print(k,'|',s)
    print(len(L),sum(len(s) for _,s in L))
