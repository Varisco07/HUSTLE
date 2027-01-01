"""La colonna sonora: un solo tema, arrangiato per ogni momento. Suona FluidR3 GM (licenza MIT) con fluidsynth.
Uso: orchestra.py [brano ...]   Serve: apt install fluidsynth fluid-soundfont-gm, pip install mido numpy scipy soundfile"""
import sys,random,subprocess,tempfile,os,pathlib,numpy as np,mido,soundfile as sf
from scipy.signal import butter,sosfilt
SR=44100;OUT=pathlib.Path(__file__).resolve().parents[2]/'Assets/Resources/City/Audio';SF=os.environ.get('SF2','/usr/share/sounds/sf2/FluidR3_GM.sf2')
PIANO,CELESTA,VIBES,ACC,NYLON,STEEL,JAZZG,MUTEG,BASS,PIZZ,STR,TRP,TBN,TUBA,MUTE,BRASS,TENOR,BARI,CLAR,FLUTE,WHISTLE=0,8,11,21,24,25,26,28,32,45,48,56,57,58,59,61,66,67,71,73,78
# ------------------------------------------------------------------ il tema, in re minore
TA=[[(0,74,.5),(.5,77,.5),(1,76,.5),(1.5,74,1),(3,69,.5),(3.5,74,.5)],[(0,77,1.5),(1.5,76,.5),(2,74,1.5)],[(0,79,.5),(.5,82,.5),(1,81,.5),(1.5,79,1),(3,74,.5),(3.5,79,.5)],[(0,76,1.5),(1.5,73,.5),(2,69,1.5)],
    [(0,74,.5),(.5,77,.5),(1,76,.5),(1.5,74,1),(3,69,.5),(3.5,74,.5)],[(0,80,1.5),(1.5,77,.5),(2,74,1.5)],[(0,79,.5),(.5,76,.5),(1,73,.5),(1.5,70,.5),(2,69,.5),(2.5,73,.5),(3,76,.5),(3.5,73,.5)],[(0,74,2.8)]]
TB=[[(0,82,1),(1,81,.5),(1.5,79,1.4),(3,77,.9)],[(0,76,1.5),(2,79,1.6)],[(0,81,1),(1,79,.5),(1.5,77,1.4),(3,76,.9)],[(0,74,2.8)],[(0,79,1),(1,77,.5),(1.5,76,1.4),(3,74,.9)],[(0,73,1.5),(2,76,1.6)],[(0,77,1),(1,76,.5),(1.5,74,1.4)],[(0,73,1),(1.5,69,.5),(2,71,.5),(2.5,73,1.3)]]
CA=['Dm6','Dm6','Gm6','A7','Dm6','Bb7','A7','Dm6'];CB=['Gm7','C7','Fmaj7','F6','Em7b5','A7','Dm6','A7']
# la stessa storia raccontata col sole: fa maggiore
DA=[[(0,77,.5),(.5,81,.5),(1,79,.5),(1.5,77,1),(3,72,.5),(3.5,77,.5)],[(0,81,1.5),(1.5,78,.5),(2,74,1.5)],[(0,82,.5),(.5,86,.5),(1,84,.5),(1.5,82,1),(3,79,.5),(3.5,82,.5)],[(0,79,1.5),(1.5,76,.5),(2,72,1.5)],
    [(0,77,.5),(.5,81,.5),(1,79,.5),(1.5,77,1),(3,72,.5),(3.5,77,.5)],[(0,81,1.5),(1.5,78,.5),(2,74,1.5)],[(0,82,.5),(.5,79,.5),(1,76,.5),(1.5,74,.5),(2,72,.5),(2.5,76,.5),(3,79,.5),(3.5,76,.5)],[(0,77,2.8)]]
DB=[[(0,86,1),(1,84,.5),(1.5,82,1.4),(3,81,.9)],[(0,80,1.5),(2,77,1.6)],[(0,81,1),(1,79,.5),(1.5,77,1.4),(3,72,.9)],[(0,78,2.8)],[(0,82,1),(1,81,.5),(1.5,79,1.4),(3,77,.9)],[(0,76,1.5),(2,79,1.6)],[(0,81,1),(1,79,.5),(1.5,77,1.4)],[(0,76,1),(1.5,72,.5),(2,74,.5),(2.5,76,1.3)]]
EA=['F6','D7','Gm7','C7','F6','D7','Gm7','F6'];EB=['Bbmaj7','Bdim7','F6','D7','Gm7','C7','F6','C7']
ROOT={'C':0,'C#':1,'Db':1,'D':2,'Eb':3,'E':4,'F':5,'F#':6,'G':7,'Ab':8,'A':9,'Bb':10,'B':11}
KIND={'m6':(0,3,7,9),'m7':(0,3,7,10),'7':(0,4,7,10),'maj7':(0,4,7,11),'6':(0,4,7,9),'m7b5':(0,3,6,10),'dim7':(0,3,6,9),'m':(0,3,7,12)}
def chord(s):
    r=s[:2] if s[1:2] in '#b' and s[1:2] else s[:1];return ROOT[r],KIND[s[len(r):]]
def voice(s,low=55,rootless=True):
    r,k=chord(s);o=[]
    for i in (k[1:] if rootless else k):
        n=r+i
        while n<low:n+=12
        while n>=low+12:n-=12
        o.append(n)
    if rootless:
        n=r+14
        while n<low+5:n+=12
        while n>=low+17:n-=12
        o.append(n)
    return sorted(set(o))
class Band:
    def __init__(s,bpm,bars,swing=.5,seed=1,num=4):
        s.bpm,s.bars,s.swing,s.num=bpm,bars,swing,num;s.ev=[];s.ch={};s.r=random.Random(seed)
    def part(s,name,prog,vol=100,pan=64,rev=40,drums=False,kit=0):
        c=9 if drums else [i for i in range(16) if i!=9][len([q for q in s.ch.values() if q!=9])];s.ch[name]=c
        s.ev.append((0,0,mido.Message('program_change',channel=c,program=kit if drums else prog)))
        for k,v in((7,vol),(10,pan),(91,rev),(93,0 if drums else 8)):s.ev.append((0,1,mido.Message('control_change',channel=c,control=k,value=v)))
    def n(s,name,bar,beat,note,dur,vel=80,loose=.012):
        b,f=divmod(beat,1);f=s.swing if abs(f-.5)<.01 else f*s.swing*2 if f<.5 else s.swing+(f-.5)*(1-s.swing)*2
        t=max(0,(bar*s.num+b+f)+s.r.gauss(0,loose)*.8);v=max(8,min(127,int(vel+s.r.gauss(0,5))));c=s.ch[name]
        s.ev.append((t,3,mido.Message('note_on',channel=c,note=int(note),velocity=v)));s.ev.append((t+max(.06,dur),2,mido.Message('note_off',channel=c,note=int(note),velocity=0)))
    def line(s,name,bar,phrase,tr=0,vel=84,legato=.95,harm=None):
        for i,m in enumerate(phrase):
            for p,n,l in m:
                s.n(name,bar+i,p,n+tr,l*legato,vel+(7 if p==0 else 0))
                if harm:s.n(harm[0],bar+i,p,n+tr+harm[1],l*legato,vel-14)
    def walk(s,name,bar,chords,vel=88,two=False):
        last=38
        for i,c in enumerate(chords):
            r,k=chord(c);nx=chord(chords[(i+1)%len(chords)])[0]
            def near(pc,ref):
                o=[x for x in range(28,51) if x%12==pc%12];return min(o,key=lambda x:(abs(x-ref),s.r.random()))
            if two:
                a=near(r,last);s.n(name,bar+i,0,a,1.6,vel);f=near(r+k[2],a-3);s.n(name,bar+i,2,f,1.5,vel-8);last=f
                if s.r.random()<.35:s.n(name,bar+i,3.5,near(nx,f)+s.r.choice((-1,1)),.4,vel-18)
            else:
                a=near(r,last);b1=near(r+k[1],a);c1=near(r+k[2],b1);d=near(nx,c1)+s.r.choice((-1,1,-2))
                for q,x in enumerate((a,b1,c1,d)):s.n(name,bar+i,q,x,.88,vel-(4 if q%2 else 0))
                last=d
    def comp(s,name,bar,chords,style,vel=66,low=55):
        pat={'pompe':[(0,.18,-12),(1,.24,6),(2,.18,-12),(3,.24,6)],'charleston':[(0,1.1,0),(1.5,.4,4)],'sparse':[(.5,.3,0),(2.5,.9,2)],'four':[(0,.5,-4),(1,.5,2),(2,.5,-4),(3,.5,2)],'waltz':[(1,.5,0),(2,.5,-4)],'stab':[(1.5,.25,6),(3.5,.25,10)]}[style]
        for i,c in enumerate(chords):
            v=voice(c,low)
            for p,l,d in pat:
                if style in('charleston','sparse') and s.r.random()<.18:continue
                for j,x in enumerate(v):s.n(name,bar+i,p+j*.008,x,l,vel+d-j*2,.006)
    def solo(s,name,bar,chords,lo=65,hi=84,vel=82,dens=.72):
        at=s.r.randint(lo+4,hi-6)
        for i,c in enumerate(chords):
            r,k=chord(c);tones=[x for x in range(lo,hi+1) if (x-r)%12 in k];p=0.
            if i%4==3 and s.r.random()<.7:end=1.5
            else:end=4
            while p<end:
                l=s.r.choice((.5,.5,.5,1,.5))
                if s.r.random()<dens:
                    if p%1==0:at=min(tones,key=lambda x:abs(x-at-s.r.choice((-4,-2,2,4))))
                    else:at=max(lo,min(hi,at+s.r.choice((-2,-1,1,2))))
                    s.n(name,bar+i,p,at,l*.9,vel+s.r.randint(-8,6))
                p+=l
    def brush(s,name,bar,bars,level=1.,fill=True):
        for i in range(bars):
            for p,n,v in((0,51,58),(1,51,70),(1.5,51,48),(2,51,58),(3,51,70),(3.5,51,48),(1,44,60),(3,44,60),(0,38,30),(1,38,52),(2,38,30),(3,38,54)):s.n(name,bar+i,p,n,.3,v*level)
            if i%2==0:s.n(name,bar+i,0,36,.3,46*level)
            if fill and i%8==7:
                for q,x in enumerate((38,38,45,43)):s.n(name,bar+i,2+q*.5,x,.3,(54+q*7)*level)
    def write(s,path):
        m=mido.MidiFile(ticks_per_beat=960);t=mido.MidiTrack();m.tracks.append(t);t.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(s.bpm)))
        L=s.bars*s.num;ev=[e for e in s.ev if e[1]<2]+[(t0+k*L,o,msg) for k in range(3) for t0,o,msg in s.ev if o>=2];ev.sort(key=lambda e:(e[0],e[1]));last=0
        for t0,o,msg in ev:
            k=int(t0*960);t.append(msg.copy(time=k-last));last=k
        m.save(path)
    def render(s,low=45,bright=0,width=1.0,peak=.84):
        """Si suona tre volte di fila e si tiene la seconda: le code rientrano e il giro non ha cuciture."""
        with tempfile.TemporaryDirectory() as d:
            s.write(d+'/a.mid');subprocess.run(['fluidsynth','-ni','-q','-g','.55','-r',str(SR),'-o','synth.reverb.room-size=0.55','-o','synth.reverb.damp=0.35','-o','synth.reverb.level=0.75','-o','synth.reverb.width=0.9','-F',d+'/a.wav',SF,d+'/a.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);x,_=sf.read(d+'/a.wav')
        n=int(round(s.bars*s.num*60/s.bpm*SR));k=int(.05*SR);f=np.linspace(0,1,k)[:,None];pre=x[n-k:n].copy();x=x[n:2*n].copy();x[-k:]=x[-k:]*(1-f)+pre*f;x=x.T;x=sosfilt(butter(2,low,'hp',fs=SR,output='sos'),np.hstack([x[:,-SR:],x]))[:,SR:]
        if bright:y=np.hstack([x[:,-SR:],x]);x=x+bright*sosfilt(butter(1,3500,'hp',fs=SR,output='sos'),y)[:,SR:]
        mid=x.mean(0);side=(x[0]-x[1])/2*width;x=np.stack([mid+side,mid-side]);x=x/np.percentile(np.abs(x),99.7);x=np.tanh(x*.95)/np.tanh(.95);return x/np.abs(x).max()*peak
# ------------------------------------------------------------------ gli arrangiamenti
def giorno():
    """Mattina al borgo: swing da passeggio, chitarra alla zingara, fisarmonica e clarinetto che si passano il tema."""
    B=Band(112,56,.64,3);B.part('b',BASS,104,60,28);B.part('g',NYLON,78,88,30);B.part('a',ACC,74,44,42);B.part('c',CLAR,84,78,48);B.part('v',VIBES,70,36,50);B.part('d',0,84,64,34,True,40);B.part('p',PIANO,62,98,40)
    form=EA+EA+EB+EA+EA+EB+EA;B.walk('b',0,form[:16],84,True);B.walk('b',16,form[16:40],86);B.walk('b',40,form[40:],84,True);B.comp('g',0,form,'pompe',60);B.brush('d',0,56,.82)
    B.line('a',0,DA,-12,78);B.line('c',8,DA,0,74);B.line('v',16,DB,-12,76);B.line('a',24,DA,-12,80,.95,('c',16));B.solo('g',32,EA,64,83,88);B.comp('p',32,EA+EB,'sparse',54);B.line('c',40,DB,-12,78);B.line('v',48,DA,-12,70);B.line('a',48,DA,-12,74)
    return B.render(45,.12)
def notte():
    """Notte noir: tromba con la sordina, contrabbasso che cammina piano, spazzole."""
    B=Band(74,40,.66,5);B.part('b',BASS,106,60,40);B.part('p',PIANO,72,84,62);B.part('t',MUTE,74,56,74);B.part('s',TENOR,74,72,70);B.part('v',VIBES,62,36,80);B.part('d',0,74,64,48,True,40)
    form=CA+CA+CB+CA+CA;B.walk('b',0,form,78);B.comp('p',0,form,'sparse',48,54);B.brush('d',0,40,.68,False)
    B.line('t',0,TA,-12,68,1.02);B.solo('v',8,CA,62,80,56,.42);B.line('s',16,TB,-12,76,1.04);B.line('t',24,TA,-12,72,1.02);B.solo('p',32,CA,67,86,58,.5)
    return B.render(40,.05)
def casino():
    """Il Royal: orchestra, sezione di ottoni e pianoforte."""
    B=Band(132,64,.65,8);B.part('b',BASS,104,62,26);B.part('p',PIANO,76,86,34);B.part('o',BRASS,72,52,44);B.part('t',TRP,70,74,44);B.part('x',TENOR,74,46,40);B.part('j',JAZZG,58,96,30);B.part('d',0,90,64,32,True,32)
    form=(CA+CA+CB+CA)*2;B.walk('b',0,form,90);B.comp('p',0,form,'charleston',62,57);B.comp('j',0,form,'four',44,52);B.brush('d',0,64,1.05)
    for k in range(64):
        for p in(0,1,1.5,2,3,3.5):B.n('d',k,p,51,.3,64 if p in(1,3) else 50)
    B.line('t',0,TA,-12,84,.8,('o',-5));B.line('t',8,TA,-12,88,.8,('o',-3));B.line('x',16,TB,-12,86);B.line('t',24,TA,-12,92,.8,('o',-5));B.solo('p',32,CA,67,91,80);B.solo('x',40,CA,57,77,86);B.comp('o',32,CA+CA,'stab',66,57);B.line('o',48,TB,-12,80);B.line('t',56,TA,-12,94,.8,('o',-3))
    return B.render(45,.14)
def tema():
    """Il manifesto: il tema per intero, chitarra col tremolo, baritono e archi."""
    B=Band(108,40,.6,2);B.part('b',BASS,106,62,26);B.part('e',27,84,52,52);B.part('a',ACC,70,80,42);B.part('y',BARI,68,44,34);B.part('s',STR,54,64,70);B.part('t',TRP,66,76,46);B.part('d',0,86,64,34,True,40);B.part('z',PIZZ,70,92,50)
    form=CA+CA+CB+CA+CA;B.walk('b',0,form[:8],88,True);B.walk('b',8,form[8:],90);B.brush('d',0,40,.95);B.comp('z',0,form,'pompe',58,62)
    for i,c in enumerate(form):
        if i>=8:
            for x in voice(c,57):B.n('s',i,0,x,3.9,46)
        r=chord(c)[0];
        if i%2==1:
            for p in(2.5,3,3.5):B.n('y',i,p,36+r if r>1 else 48+r,.3,78)
    B.line('e',0,TA,-12,86);B.line('a',8,TA,-12,84,.95);B.line('e',16,TB,-12,84);B.line('s',16,TB,0,50);B.line('t',24,TA,-12,84,.9,('a',-12));B.line('e',32,TA,-12,86,.95,('a',12))
    return B.render(42,.14)
def fuga():
    """La pattuglia: il tema di corsa, pizzicati, bonghi e ottoni."""
    B=Band(168,32,.5,7);B.part('b',BASS,108,62,18);B.part('z',PIZZ,90,44,30);B.part('o',BRASS,72,76,34);B.part('m',MUTEG,70,90,20);B.part('d',0,88,64,22,True,0);B.part('c',CLAR,74,54,34)
    form=CA+CA+CB+CA
    for i,c in enumerate(form):
        r,k=chord(c);a=38+(r-2)%12-(12 if (r-2)%12>7 else 0)
        for q in range(8):
            x=(0,0,7,0,10 if k[3]==10 else 9,7,3 if k[1]==3 else 4,0)[q];B.n('b',i,q*.5,a+x,.4,92 if q%2==0 else 78);B.n('m',i,q*.5,a+12+x,.2,56)
        for q,n,v in((0,60,70),(.5,61,48),(1,60,62),(1.5,61,80),(2,60,70),(2.5,60,50),(3,61,84),(3.5,61,62),(1,38,56),(3,38,60),(0,36,80),(2,36,70),(2.5,36,58)):B.n('d',i,q,n,.2,v)
        for q in range(8):B.n('d',i,q*.5,42,.1,54 if q%2==0 else 38)
        if i%4==3:
            for p in(0,.5,1.5):
                for x in voice(c,57):B.n('o',i,p,x,.3,92)
    B.line('z',0,TA,0,92,.5);B.line('c',8,TA,-12,86,.7);B.line('z',8,TA,0,70,.5);B.line('o',16,TB,-12,84,.8);B.line('z',24,TA,0,92,.5);B.line('c',24,TA,-12,84,.7)
    return B.render(45,.15)
def grotta():
    """Casa, per così dire: chitarra sola, celesta e un filo di archi."""
    B=Band(76,24,.5,4);B.part('g',NYLON,98,54,66);B.part('k',CELESTA,60,84,90);B.part('s',STR,40,64,90);B.part('b',BASS,70,62,50);form=CA+CB+CA
    for i,c in enumerate(form):
        r,k=chord(c);v=voice(c,52);a=40+(r-4)%12;B.n('b',i,0,a-12 if a>43 else a,3.2,58)
        for q,x in enumerate((a,v[0],v[1],v[2],v[-1],v[2],v[1],v[0])):B.n('g',i,q*.5,x,1.3,62-(q%2)*9)
        if i>=8:
            for x in v[:3]:B.n('s',i,0,x,4,34)
    B.line('k',0,[m if i%2==0 else m[:2] for i,m in enumerate(TA)],0,50);B.line('g',8,TB,-12,72);B.line('k',16,TA,0,52)
    return B.render(45,.05)
def festa():
    """La Rotonda: tarantella, fisarmonica, clarinetto, tuba e tamburello."""
    B=Band(150,48,.62,9);B.part('u',TUBA,92,60,30);B.part('a',ACC,92,48,34);B.part('c',CLAR,84,82,34);B.part('m',STEEL,70,92,28);B.part('d',0,90,64,24,True,0);B.part('t',TRP,66,70,34)
    form=EA+EA+EB+CA+CB+EA
    for i,c in enumerate(form):
        r,k=chord(c);a=29+(r-5)%12
        B.n('u',i,0,a,.7,94);B.n('u',i,2,a+k[2] if a+k[2]<43 else a+k[2]-12,.7,84)
        for p in(1,3):
            for x in voice(c,57):B.n('a',i,p,x,.3,58);B.n('m',i,p,x+12,.25,54)
        for q in range(8):B.n('d',i,q*.5,54,.2,82 if q in(0,4) else 50+(q%2)*12)
        for p,n in((0,36),(2,36),(1,38),(3,38)):B.n('d',i,p,n,.2,60)
    B.line('a',0,DA,0,92,.85);B.line('c',8,DA,0,88,.85,('a',-5));B.line('t',16,DB,-12,82,.85);B.line('c',24,TA,0,88,.8);B.line('a',32,TB,0,92,.9);B.line('a',40,DA,0,94,.85,('c',-3))
    return B.render(45,.12)
def fisarmonica():
    """Il musicista all'angolo: il tema in valzer, da solo."""
    B=Band(138,48,.5,6,3);B.part('a',ACC,104,64,52);form=CA+CB+CA
    def w(m):return [(p*.75,n,l*.75) for p,n,l in m if p*.75<3]
    for i,c in enumerate(form):
        for k in range(2):
            r,q=chord(c);B.n('a',i*2+k,0,45+(r-9)%12 if k==0 else 45+(r+q[2]-9)%12,.8,62)
            for p in(1,2):
                for x in voice(c,57)[:3]:B.n('a',i*2+k,p,x,.35,44)
    for i,m in enumerate(TA+TB+TA):
        for p,n,l in m:
            P=p*1.5;B.n('a',i*2+int(P//3),P%3,n,l*1.45,88,.02)
    return B.render(60,.05)
T=dict(giorno=('musica_giorno',.84),notte=('musica_notte',.8),casino=('musica_casino',.84),tema=('musica_tema',.84),fuga=('musica_fuga',.84),grotta=('musica_grotta',.76),festa=('giro_festa',.6),fisarmonica=('giro_fisarmonica',.6))
if __name__=='__main__':
    for k in sys.argv[1:] or T:
        n,p=T[k];x=globals()[k]();x=x/np.abs(x).max()*p;q=(np.clip(x.T,-1,1)*32767).astype('<i2').tobytes();subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-c:a','libvorbis','-q:a','4.5',str(OUT/(n+'.ogg'))],input=q,check=True)
        s=np.abs(x).mean(0);print(k,'%.0fs'%(x.shape[1]/SR),'rms %.3f'%np.sqrt((x**2).mean()),'cucitura %.4f'%np.abs(x[:,0]-x[:,-1]).max(),flush=True)
