"""Raccoglie dal codice ogni scritta che il giocatore puo' leggere. Le frasi composte diventano modelli: "Servono "+x+" in tasca" -> "Servono {0} in tasca"."""
import re,glob,os,json,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/Scripts/')
skip={'Sviluppo.cs','Scorciatoie.cs','Capture.cs','CollaudoGente.cs','Diario.cs','Steam.cs','Puppet.cs','Motion.cs','Weather.cs','Flow.cs','Layout.cs','Navigatore.cs','Adpcm.cs','Sound.cs','Aria.cs','Vicini.cs'}
def tokens(t):
    i=0;o=[];n=len(t)
    while i<n:
        c=t[i]
        if t.startswith('//',i):i=t.find('\n',i) if t.find('\n',i)>0 else n;continue
        if t.startswith('/*',i):i=t.find('*/',i)+2;continue
        if c=="'":
            j=i+1
            while t[j]!="'":j+=2 if t[j]=='\\' else 1
            o.append(('x',t[i:j+1]));i=j+1;continue
        if c=='"' :
            j=i+1;b=''
            while t[j]!='"':
                if t[j]=='\\':b+={'n':'\n','"':'"','\\':'\\','t':'\t'}.get(t[j+1],t[j+1]);j+=2
                else:b+=t[j];j+=1
            o.append(('s',b));i=j+1;continue
        if c.isspace():i+=1;continue
        m=re.match(r'\w+',t[i:])
        if m:o.append(('w',m.group()));i+=m.end();continue
        if t[i:i+2] in('=>','==','!=','<=','>=','&&','||','??','+=','++','--','?.'):o.append(('p',t[i:i+2]));i+=2;continue
        o.append(('p',c));i+=1
    return o
OPEN={'(':')','[':']','{':'}'}
def groups(tk):
    """Separa per profondita': ogni operando fra '+' e' un pezzo; quello che non e' stringa diventa un segnaposto."""
    out=[]
    def run(a,b):
        i=a;parts=[];cur=[];plus=False
        def flush():
            nonlocal parts,cur
            if cur:parts.append(cur)
            lit=[p for p in parts if len(p)==1 and p[0][0]=='s']
            if lit:
                s='';k=0
                for p in parts:
                    if len(p)==1 and p[0][0]=='s':s+=p[0][1]
                    else:s+='{%d}'%k;k+=1
                out.append(s)
            parts=[];cur=[]
        while i<b:
            ty,v=tk[i]
            if ty=='p' and v in OPEN:
                d=1;j=i+1
                while d and j<b:
                    if tk[j][0]=='p':
                        if tk[j][1] in OPEN:d+=1
                        elif tk[j][1] in')]}':d-=1
                    j+=1
                run(i+1,j-1);cur.append(('x',''));i=j;continue
            if ty=='p' and v=='+':parts.append(cur);cur=[];i+=1;continue
            if ty=='p' and v in(',',';','?',':','=','=>','==','!=','&&','||','??','+=','<','>','<=','>=') or ty=='w' and v in('return','case','in','is','yield'):flush();i+=1;continue
            cur.append((ty,v));i+=1
        flush()
    run(0,len(tk));return out
def good(s):
    b=re.sub(r'\{\d+\}','',s)
    if not re.search('[A-Za-zÀ-ÿ]{2}',b):return False
    if re.fullmatch(r'[a-z][A-Za-z0-9_:/@.!=\-]*',b.strip()) and '{' not in s:return False
    if re.fullmatch(r'[a-z_0-9@:/.=\-!~;|#]*',b.replace(' ','x')) and ' ' not in b.strip():return False
    if re.search(r'^[A-Z][a-zA-Z0-9]*[A-Z0-9_][A-Za-z0-9_]*$',b.strip()) and ' ' not in b.strip():return False
    if b.startswith(('City/','_','hustle','-hustle','Food_','steam:','HUSTLE;')):return False
    return True
def collect():
    o={}
    for f in sorted(glob.glob(R+'*.cs')):
        n=os.path.basename(f)
        if n in skip:continue
        for s in groups(tokens(open(f,encoding='utf8').read())):
            if good(s):o.setdefault(s,set()).add(n)
    return o
if __name__=='__main__':
    o=collect();print(len(o),sum(map(len,o)))
    if '-v' in sys.argv:
        for s,f in sorted(o.items(),key=lambda q:(sorted(q[1])[0],q[0])):print(sorted(f)[0][:-3]+'|'+s.replace('\n','\\n'))
