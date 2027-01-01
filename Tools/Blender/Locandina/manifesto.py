from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageFont
import numpy as np,math,random
S='/tmp/claude-0/s/551829093411/scratchpad/';W,H=1920,1080;K=2

def tavola(src,pal,cx0=1250,cy0=700,rays=True,rain=False,moon=None,gx0=1235,scale=1.0,arcs=True,sil=False,scena=None,giu=0):
    sky,ray,mt1,mt2,t1,w1,t2,w2,floor=pal;G=Image.open(S+src).convert('RGBA');gw,gh=G.size
    # fondo: sole a raggi, archi, citta' in controluce
    im=Image.new('RGB',(W*K,H*K),sky);d=ImageDraw.Draw(im);cx,cy=int(cx0*K),int(cy0*K)
    for i in range(36):
        if i%2 and rays:a=(i+.5)*math.pi/18;b=a+math.pi/18;R=3600*K;d.polygon([(cx,cy),(cx+R*math.cos(a),cy+R*math.sin(a)),(cx+R*math.cos(b),cy+R*math.sin(b))],fill=ray)
    for r,c in (() if not arcs else ((620,(150,40,38)),(545,(214,104,42)),(470,(246,226,186)),(395,(236,176,58)))):d.ellipse((cx-r*K,cy-r*K,cx+r*K,cy+r*K),fill=c)
    r=random.Random(5)
    def ridge(base,amp,col,seed,step=60,peaks=True):
        q=random.Random(seed);pts=[(-10,H*K)];x=-10
        while x<W*K+step*K:pts.append((x,(base-q.random()*amp)*K));x+=step*K*(.6+q.random()*.8)
        pts.append((W*K+10,H*K));d.polygon(pts,fill=col)
    ridge(640,190,mt1,2,120);ridge(690,110,mt2,7,90)
    # palazzi in sagoma con finestre accese
    def town(base,hmin,hmax,col,win,seed):
        q=random.Random(seed);x=-20
        while x<W:
            w=q.randint(70,150);h=q.randint(hmin,hmax);y=base-h;d.rectangle((x*K,y*K,(x+w)*K,H*K),fill=col)
            k=q.random()
            if k<.45:d.polygon([((x-8)*K,y*K),((x+w/2)*K,(y-w*.32)*K),((x+w+8)*K,y*K)],fill=col)
            elif k<.6:d.pieslice(((x+w*.1)*K,(y-w*.4)*K,(x+w*.9)*K,(y+w*.4)*K),180,360,fill=col);d.rectangle(((x+w*.48)*K,(y-w*.62)*K,(x+w*.52)*K,y*K),fill=col)
            else:d.rectangle(((x+w*.7)*K,(y-26)*K,(x+w*.8)*K,y*K),fill=col)
            for j in range(int(h/40)):
                for i in range(int(w/30)):
                    if q.random()<.42:d.rounded_rectangle(((x+12+i*30)*K,(y+16+j*40)*K,(x+25+i*30)*K,(y+38+j*40)*K),4*K,fill=win)
            x+=w+q.randint(-4,8)
    if scena=='baia':baia(d,K,W,H,t1,w1,t2,w2,town)
    else:
        if scena=='palazzo':palazzo(d,K,t1,w1)
        town(800,90,230,t1,w1,3);town(900,60,190,t2,w2,9)
    d.rectangle((0,930*K,W*K,H*K),fill=floor)
    for i in range(9):d.polygon([(cx+(i-4.5)*26*K,930*K),(cx+(i-4)*26*K,930*K),(cx+(i-4)*150*K,H*K),(cx+(i-4.5)*150*K,H*K)],fill=(52,25,30))
    im=im.resize((W,H),Image.LANCZOS).convert('RGBA')
    if moon:
        d2=ImageDraw.Draw(im);mx,my=moon;d2.ellipse((mx-170,my-170,mx+170,my+170),fill=(240,226,186,255));d2.ellipse((mx-150,my-150,mx+150,my+150),fill=(248,238,208,255));d2.ellipse((mx-70,my-60,mx-20,my-10),fill=(228,212,172,255));d2.ellipse((mx+30,my+20,mx+100,my+90),fill=(228,212,172,255))
    if scena=='grotta':grotta(im)
    # gruppo con contorno d'inchiostro e ombra stampata fuori registro
    s=1.0*H/gh*scale;G=G.resize((int(gw*s),int(gh*s)),Image.LANCZOS);gx,gy=gx0-G.width//2,H-G.height+26+giu
    a=G.split()[3];big=Image.new('L',(W,H),0);big.paste(a,(gx,gy));hard=big.point(lambda v:255 if v>90 else 0);line=hard.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1))
    sh=Image.new('L',(W,H),0);sh.paste(line,(16,10));im.paste((110,34,38,255),(0,0),sh.point(lambda v:int(v*.75)));im.paste((27,18,21,255),(0,0),line)
    g=np.asarray(G.convert('RGB'),float);lum=g.mean(2,keepdims=True);g=(g-128)*1.12+130;g=lum*.0+g;tone=np.array([255,236,206])/255;g=np.clip(g*(.55+.45*tone),0,255)
    P=16;q=np.round(g/P)*P;g=g*.62+q*.38
    im.paste(Image.fromarray(g.astype('uint8')),(gx,gy),a)
    if rain:
        rn=Image.new('RGBA',(W,H),(0,0,0,0));d3=ImageDraw.Draw(rn);q3=random.Random(8)
        for _ in range(520):
            x=q3.randint(-100,W);y=q3.randint(-60,H);l=q3.randint(26,80);d3.line((x,y,x-l*.28,y+l),fill=(206,226,232,q3.randint(50,150)),width=q3.choice((2,2,3)))
        for _ in range(70):
            x=q3.randint(0,W);y=q3.randint(960,H);d3.ellipse((x,y,x+q3.randint(14,40),y+q3.randint(4,9)),outline=(206,226,232,120),width=2)
        im.alpha_composite(rn)
    # carta: grana, retino nelle ombre, vignetta e sinistra scura per il menu
    A=np.asarray(im.convert('RGB'),float);rr=np.random.default_rng(2);yy,xx=np.mgrid[0:H,0:W]
    blot=np.asarray(Image.fromarray((rr.random((14,24))*255).astype('uint8')).resize((W,H),Image.BICUBIC),float)/255;A*=(.94+.12*blot)[...,None];A+=rr.normal(0,5.5,(H,W,1))
    L=A.mean(2);dot=((xx+yy)%8-3.5)**2+((xx-yy)%8-3.5)**2;A-=((dot<(9*np.clip(1.05-L/150,0,1)))*(10))[...,None]
    v=1-.38*np.clip(np.hypot((xx-1200)/1250,(yy-540)/760)-.45,0,1);A*=v[...,None]
    return Image.fromarray(A.clip(0,255).astype('uint8'))


def grotta(im):
    """Bocca della grotta: roccia scura tutt'intorno, la citta' all'alba nel varco."""
    k=2;q=random.Random(11)
    def varco(cx,cy,rx,ry,jag):
        return [((cx+(rx+q.uniform(-jag,jag))*math.cos(a))*k,(cy+(ry+q.uniform(-jag,jag))*math.sin(a))*k) for a in [i*2*math.pi/46 for i in range(46)]]
    for g,c in ((1.0,(78,42,48)),(1.10,(50,27,35)),(1.24,(31,17,24))):
        m=Image.new('L',(W*k,H*k),0);ImageDraw.Draw(m).polygon(varco(1235,590,860*g,640*g,40),fill=255);im.paste(c+(255,),(0,0),ImageChops.invert(m.resize((W,H),Image.LANCZOS)))
    d=ImageDraw.Draw(im)
    for x,l,w in ((560,170,34),(690,96,22),(905,120,26),(1180,70,20),(1420,140,30),(1650,104,24),(1790,190,38)):d.polygon([(x-w,-4),(x+w,-4),(x+q.randint(-6,6),l)],fill=(31,17,24,255))


def baia(d,K,W,H,t1,w1,t2,w2,town):
    """La baia col ponte rosso: citta' alta sull'altra riva, luci che si allungano sull'acqua."""
    town(730,70,210,t1,w1,21);d.rectangle((0,730*K,W*K,H*K),fill=(44,74,92));q=random.Random(4)
    for _ in range(170):
        x,y=q.randint(0,W),q.randint(742,930);l=q.randint(20,110)*(y-690)/160;d.rounded_rectangle((x*K,y*K,(x+l)*K,(y+3)*K),2*K,fill=q.choice(((236,176,92),(222,120,72),(70,108,124),(70,108,124))))
    # ponte ad arco: due archi, tiranti, impalcato
    red,dark=(178,44,38),(112,28,32);x0,x1,y0,top=120,1800,716,330
    for dx,dy,c in ((26,-14,dark),(0,0,red)):
        arc=lambda u:(x0+dx+(x1-x0)*u,y0+dy-(y0-top)*4*u*(1-u))
        for i in range(1,24):
            a=arc(i/24);d.line((a[0]*K,a[1]*K,a[0]*K,(y0+dy)*K),fill=c,width=5*K)
        for off,wd in ((0,20),(46,9)):
            pts=[((lambda p:(p[0]*K,min(y0+dy,p[1]+off)*K))(arc(i/80))) for i in range(81)];d.line(pts,fill=c,width=wd*K,joint='curve')
        for i in range(0,24):
            a,b=arc(i/24),arc((i+1)/24)
            if min(a[1],b[1])<y0-90:d.line((a[0]*K,a[1]*K,b[0]*K,(b[1]+46)*K),fill=c,width=5*K)
        d.rectangle((-10,(y0+dy-4)*K,W*K,(y0+dy+22)*K),fill=c)
    for x in (150,1770):d.rectangle(((x-34)*K,690*K,(x+34)*K,800*K),fill=(70,36,44))
    for i in range(19):x=60+i*100;d.ellipse(((x-6)*K,700*K,(x+6)*K,712*K),fill=(252,214,130))


def palazzo(d,K,c,w):
    """Il Fortuna Palace in cima al viale: tre piani di finestre accese e l'insegna."""
    x0,x1,y=820,1800,250;d.rectangle((x0*K,y*K,x1*K,1000*K),fill=c);d.rectangle(((x0-24)*K,(y-16)*K,(x1+24)*K,(y+12)*K),fill=(96,46,40))
    for j in range(4):
        d.rectangle(((x0-10)*K,(y+150+j*150)*K,(x1+10)*K,(y+160+j*150)*K),fill=(150,84,44))
        for i in range(9):
            x=x0+34+i*106;yy=y+44+j*150;d.pieslice((x*K,(yy-26)*K,(x+66)*K,(yy+40)*K),180,360,fill=w);d.rectangle((x*K,(yy+7)*K,(x+66)*K,(yy+88)*K),fill=w);d.rectangle(((x+30)*K,(yy-24)*K,(x+36)*K,(yy+88)*K),fill=c);d.rectangle((x*K,(yy+34)*K,(x+66)*K,(yy+39)*K),fill=c)
    d.rectangle(((x0+30)*K,(y-150)*K,(x0+500)*K,(y-16)*K),fill=(96,26,34));d.rectangle(((x0+40)*K,(y-140)*K,(x0+490)*K,(y-26)*K),outline=(236,176,58),width=5*K);d.text(((x0+262)*K,(y-84)*K),'FORTUNA',font=ImageFont.truetype('/home/user/HUSTLE/Assets/Resources/Locandina.ttf',104*K),fill=(255,214,120),anchor='mm')
    for i in range(41):x=x0-16+i*(x1-x0+32)/40;d.ellipse(((x-6)*K,(y-8)*K,(x+6)*K,(y+4)*K),fill=(255,226,150))


if __name__=='__main__':
    A=dict(sky=(226,150,52))
    R='/home/user/HUSTLE/Assets/Resources/City/Icons/'
    caldo=((226,150,52),(236,176,72),(176,88,58),(128,52,50),(92,34,42),(230,160,70),(58,24,32),(236,176,72),(38,18,24))
    pioggia=((58,82,96),(66,92,106),(48,66,82),(42,54,70),(36,42,58),(240,190,96),(26,30,44),(246,204,112),(24,26,38))
    notte=((44,42,82),(52,50,94),(40,34,70),(34,28,58),(28,22,46),(238,180,84),(18,15,32),(246,200,104),(20,16,30))
    rosso=((150,38,34),(176,54,40),(104,26,32),(84,20,28),(58,14,24),(240,150,60),(34,10,18),(246,170,70),(24,8,14))
    tavola('gruppo.png',caldo).save(R+'keyart.jpg',quality=93)
    tavola('intro0.png',pioggia,1100,400,False,True,None,1060,1.0,False).save(R+'intro0.jpg',quality=92)
    tavola('capz.png',notte,1330,330,True,False,(1330,300),1100,1.0,False).save(R+'intro1.jpg',quality=92)
    tavola('intro2.png',rosso,1150,560,True,False,None,1150,1.06,False).save(R+'intro2.jpg',quality=92)
    alba=((244,170,96),(250,190,112),(206,112,78),(168,78,66),(126,54,56),(250,200,120),(84,38,46),(252,214,130),(44,24,30))
    smalto=((36,104,104),(46,122,118),(28,82,86),(24,66,72),(20,50,58),(246,204,112),(16,36,44),(250,214,130),(16,28,34))
    tramonto=((226,104,66),(238,130,76),(150,60,72),(112,46,66),(84,36,58),(250,190,104),(50,26,44),(250,200,112),(36,22,32))
    gala=((40,26,66),(58,34,84),(44,28,62),(36,22,52),(44,22,38),(250,196,98),(22,12,28),(250,206,112),(20,12,22))
    tavola('cap1.png',alba,1250,640,True,False,None,1230,1.2,False,False,'grotta',188).save(R+'capitolo1.jpg',quality=92)
    tavola('cap2.png',smalto,1210,620,True,False,None,1215,1.1,False,False,None,150).save(R+'capitolo2.jpg',quality=92)
    tavola('cap3.png',tramonto,1220,640,True,False,None,1300,1.1,False,False,'baia',150).save(R+'capitolo3.jpg',quality=92)
    tavola('cap4.png',gala,1290,250,True,False,None,1225,1.04,False,False,'palazzo',34).save(R+'capitolo4.jpg',quality=92)
