using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Schermate senza stato di gioco proprio: ricevono dati, disegnano, restituiscono la scelta.</summary>
public static class Screens {
 public static readonly string[] Week={"Lunedì","Martedì","Mercoledì","Giovedì","Venerdì","Sabato","Domenica"};
 static readonly string[] mood={"Tranquillo","Qualche sguardo","Osservati","Sotto tiro","Ricercati"};
 // ---------------------------------------------------------------- HUD
 static float needle;
 /// <summary>Cassa in alto a sinistra e, sotto, l'occhio della città: più vi notano, più si apre.</summary>
 public static void Purse(float shown,int delta,float age,float heat,int loot){
  Ui.Veil(-190,-150,740,430,.62f);Ui.Bow(-6,-6,92,.95f,90);float pulse=Mathf.Clamp01(1-age*2);var tone=delta>=0?Ui.Mint:Ui.Loss;string cash=Ui.Money(Mathf.RoundToInt(shown));int size=52+(int)(8*pulse);float w=Ui.Measure(cash,size,true);
  Ui.Stamp(74,12-pulse*5,cash,size,Color.Lerp(Ui.Ivory,tone,pulse),TextAnchor.MiddleLeft,600);
  if(age<2.2f&&delta!=0){float a=Mathf.Clamp01((2.2f-age)*2),pop=1-Mathf.Pow(1-Mathf.Clamp01(age*5),3);Ui.Stamp(94+w,24-age*11+14*(1-pop),(delta>0?"+":"−")+Ui.Money(Mathf.Abs(delta)),30,Ui.A(tone,a));}
  if(delta>=5&&age<1.3f){int n=Mathf.Clamp(3+delta/40,3,12);for(int i=0;i<n;i++){float u=Mathf.Clamp01((age-i*.045f)*1.55f);if(u<=0||u>=1)continue;float e=u*u*(3-2*u),x=Mathf.Lerp(Ui.W*.5f+(i%5-2)*34,96+w*.4f,e),y=Mathf.Lerp(Ui.H*.62f,40,e)-Mathf.Sin(u*Mathf.PI)*(90+i%3*40),d=22*(1-.35f*u),turn=Mathf.Abs(Mathf.Cos(age*9+i));Ui.Panel(x-d/2*turn-2,y-d/2-2,d*turn+4,d+4,Ui.Night,d/2+2);Ui.Panel(x-d/2*turn,y-d/2,d*turn,d,i%3==0?Ui.Orange:Ui.Gold,d/2);}}
  int level=Mathf.Min(4,(int)(heat*5));var c=level>=3?Ui.Loss:level==2?Ui.Amber:Ui.Ivory;float t=Time.unscaledTime;needle=Mathf.MoveTowards(needle,heat,Time.unscaledDeltaTime*.6f);
  // la guardia nel tondo: dorme, sbircia, guarda, fissa. L'anello si riempie col sospetto; ricercati, lampeggia
  float cx=104,cy=112,r=33,shake=level==4?Mathf.Sin(t*42)*1.4f:0;bool beat=(int)(t*4)%2==0;Ui.Panel(cx-r-3,cy-r,(r+3)*2,(r+3)*2,Ui.A(Ui.Night,.55f),r+3);Ui.Panel(cx-r-2,cy-r-2,(r+2)*2,(r+2)*2,Ui.Night,r+2);Ui.Panel(cx-r+5,cy-r+5,(r-5)*2,(r-5)*2,level==4?(beat?new Color32(176,40,44,255):new Color32(40,74,150,255)):level==0?new Color32(62,74,92,255):Color.Lerp(new Color32(74,104,112,255),new Color32(150,62,44,255),heat),r-5);
  Ui.Ring(cx,cy,r-1.5f,1,Ui.A(Ui.Ivory,.13f),110,5);Ui.Ring(cx,cy,r-1.5f,needle,level==4?(beat?Ui.Loss:new Color32(96,148,255,255)):c,110,5);Ui.Picture(cx-29+shake,cy-33+(level==0?Mathf.Sin(t*1.6f)*1.2f:0),58,58,"face_mood"+level);
  if(level==0)for(int i=0;i<2;i++){float u=Mathf.Repeat(t*.45f+i*.5f,1);Ui.Text(cx+18+u*12,cy-34-u*20,"z",13+(int)(u*5),Ui.A(Ui.Ivory,Mathf.Sin(u*Mathf.PI)*.85f),true);}
  Ui.Text(150,98,mood[level],19,level==0?Ui.Soft:c,true);if(loot>0){float lx=164+Ui.Measure(mood[level],19,true);Ui.Picture(lx,94,34,34,"loot");Ui.Text(lx+38,98,Ui.Money(loot),18,Ui.Amber,true);}
 }
 /// <summary>Ora e giorno, col sole o la luna accanto.</summary>
 public static void Clock(int day,float minute,string sky,bool night,string online){
  Ui.Veil(Ui.W-470,-160,680,400,.6f);string time=((int)minute/60).ToString("00")+":"+((int)minute/10%6)+"0";float cx=Ui.W-50,cy=42;
  if(night){Ui.Panel(cx-21,cy-21,42,42,Ui.Night,21);Ui.Panel(cx-18,cy-18,36,36,new Color32(228,226,214,255),18);Ui.Panel(cx-7,cy-22,32,32,Ui.Night,16);}
  else{for(int i=0;i<10;i++){float a=(i*36+Time.unscaledTime*6)*Mathf.Deg2Rad;Ui.Diamond(cx+24*Mathf.Cos(a),cy+24*Mathf.Sin(a),4.5f,i%2==0?Ui.Gold:Ui.Orange);}Ui.Panel(cx-18,cy-18,36,36,Ui.Night,18);Ui.Panel(cx-15.5f,cy-15.5f,31,31,Ui.Gold,15.5f);Ui.Panel(cx-9,cy-11,11,6,new Color(1,1,1,.35f),3);}
  Ui.Stamp(Ui.W-520,12,time,44,Ui.Ivory,TextAnchor.MiddleRight,436);Ui.Text(Ui.W-520,64,(Week[(day-1)%7]+" "+day+"  ·  "+sky).ToUpperInvariant(),14,Ui.Soft,true,TextAnchor.MiddleRight,434);
  Ui.Bar(Ui.W-236,91,150,4,minute/1440,night?new Color32(168,176,214,255):Ui.Gold);if(!string.IsNullOrEmpty(online))Ui.Text(Ui.W-520,99,online,14,Ui.Mint,true,TextAnchor.MiddleRight,434);
 }
 /// <summary>In alto a destra: la missione principale, poi le secondarie con la loro ricompensa.</summary>
 public static void Task(Mission m,int progress,List<(int index,Mission quest)> sides,Sim sim){
  float r=Ui.W-32,y=132;string N(int v)=>v.ToString("N0",System.Globalization.CultureInfo.InvariantCulture).Replace(',','.');
  if(m!=null){Ui.Veil(Ui.W-450,y-60,640,260,.55f);Ui.Stamp(r-420,y-4,m.Title,28,Ui.Gold,TextAnchor.MiddleRight,420);Ui.Text(r-520,y+36,m.Task,17,Ui.Ivory,true,TextAnchor.MiddleRight,520);y+=68;
   if(m.Need>1){Ui.Bar(r-170,y+2,170,9,progress/(float)m.Need,Ui.Gold);Ui.Text(r-350,y-11,N(progress)+" / "+N(m.Need),16,Ui.Ivory,true,TextAnchor.MiddleRight,168);y+=22;}y+=10;}
  if(sides==null)return;foreach(var (_,q) in sides){int p=q.Progress(sim);string s=q.Task+(q.Need>1?"  "+N(p)+"/"+N(q.Need):""),win="+"+Ui.Money(q.Reward);float w=Ui.Measure(win,14,true)+14;Ui.Panel(r-w,y+3,w,22,new Color(.05f,.1f,.06f,.72f),11);Ui.Text(r-w,y,win,14,Ui.Mint,true,TextAnchor.MiddleCenter,w,false);Ui.Text(r-540-w,y,s,15,Ui.A(Ui.Ivory,.9f),false,TextAnchor.MiddleRight,530);y+=28;}
 }
 public static void Errand(string text,float part){var c=(Color)new Color32(96,214,232,255);Ui.Diamond(84,152,6,c);Ui.Text(102,136,text,18,c,true);if(part<1)Ui.Bar(102,168,190,6,part,part<.25f?Ui.Loss:c);}
 /// <summary>Livello ed esperienza, sotto la barra oggetti.</summary>
 public static void Growth(Sim sim,float age){
  float w=417,x=Ui.W/2-w/2,y=Ui.H-14;int l=sim.Level;float a=Sim.Need(l),b=Sim.Need(l+1);Ui.Bar(x,y-1,w,6,(sim.Xp-a)/(b-a),Ui.Gold);Ui.Label(x-50,y-19,36,28,Ui.Gold,3,14,2);Ui.Text(x-50,y-22,l.ToString(),17,Ui.Night,true,TextAnchor.MiddleCenter,36,false);
  if(sim.Points>0)Ui.Text(x+w+12,y-15,sim.Points+(sim.Points>1?" talenti":" talento")+" da scegliere",14,Ui.Gold,true);
  if(age<3.4f){float k=Mathf.Clamp01(age*4)*Mathf.Clamp01((3.4f-age)*2);Ui.Veil(Ui.W/2-360,Ui.H*.56f,720,240,.7f*k);Ui.Stripes(Ui.W/2-170,Ui.H*.62f-22,340,6,k);Ui.Stamp(Ui.W/2-400,Ui.H*.62f,"Livello "+l,54,Ui.A(Ui.Gold,k),TextAnchor.MiddleCenter,800);Ui.Text(Ui.W/2-400,Ui.H*.62f+66,sim.Title,20,Ui.A(Ui.Ivory,k),true,TextAnchor.MiddleCenter,800);}
 }
 /// <summary>Titoli di coda della storia, poi si continua a giocare.</summary>
 public static void Finale(Sim s,float age){
  float a=Mathf.Clamp01(age*.7f)*Mathf.Clamp01((22-age)*.8f);Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.03f,.05f,.93f*a),0);float c=Ui.W/2-500;
  void Say(float at,float y,string t,int size,Color tone,bool strong=true){float k=Mathf.Clamp01((age-at)*.9f)*a;if(t.Length>110)Ui.Block(c+40,y,t,size,Ui.A(tone,k),920,strong,true);else Ui.Text(c,y,t,size,Ui.A(tone,k),strong,TextAnchor.MiddleCenter,1000);}
  int end=s.Done("end");Ui.Cover(end==1?"intro2":end==3?"keyart":"intro0",.3f*a,.08f);Ui.Bow(-10,-10,240,.8f*a,90);Ui.Bow(Ui.W+10,Ui.H+10,240,.8f*a,-90);
  Say(1,Ui.H*.2f,end==1?"Viva il Barone":end==3?"Di nuovo in tre":"Siete il banco",74,Ui.Ivory);Say(3,Ui.H*.2f+104,end==1?"La poltrona è comoda, il cappello un po' largo. In strada abbassano la voce quando passi. Il silenzio, scopri, ha un prezzo e adesso lo riscuoti tu.":end==2?"Il registro brucia per un'ora. Qualcuno porta le castagne. Il vecchio Barone guarda da lontano e, per la prima volta, perde sorridendo.":end==3?"Zia Rosa non dice una parola: gli mette davanti un piatto. Lui rimescola i tre bicchieri, piano. Il dado, come sempre, è dove non guardavi.":"Il Barone posa le chiavi del Royal sul tavolo dello zio e, per la prima volta, perde sorridendo.",19,Ui.Soft);
  Say(6,Ui.H*.46f,s.Day+(s.Day==1?" giorno   ·":" giorni   ·")+"    "+s.Done("won")+" mani vinte   ·   "+Ui.Money(s.Earned)+" incassati",24,Ui.Gold);Say(8,Ui.H*.46f+44,s.Done("can")+" lattine raccolte, "+s.Done("coffee")+" caffè, "+s.Done("caught")+" figuracce",18,Ui.Soft);
  Say(11,Ui.H*.66f,end==1?"«Bravo. Adesso tocca a lei non dormire.»":end==3?"«Pistacchio. Ti avevo detto pistacchio.»":"«Te l'avevo detto che gocciolava.»",24,Ui.Ivory);Say(11.6f,Ui.H*.66f+40,end==1?"Il Barone, uscendo":end==3?"Zio Ottavio":"Zia Rosa",16,Ui.Soft);Say(15,Ui.H*.84f,"La città resta aperta. Buon divertimento.",18,Ui.Gold);
 }
 /// <summary>Fine della storia: 1, 2 o 3 la scelta, 4 ci si pensa ancora.</summary>
 public static int Fork(bool found){
  int r=0;Ui.Panel(0,0,Ui.W,Ui.H,Ui.Night,0);Ui.Cover("intro2",.55f,.06f);Ui.FootShade(Ui.H,.8f);Ui.Stripes(Ui.W/2-150,44,300,6);Ui.Stamp(Ui.W/2-600,60,"Che banco vuoi essere?",58,Ui.Ivory,TextAnchor.MiddleCenter,1200);Ui.Text(Ui.W/2-600,138,"Le chiavi del Royal sono sul tavolo. Quello che scegli adesso, la città se lo ricorda.",18,Ui.Soft,true,TextAnchor.MiddleCenter,1200);
  const float w=392,h=520;float x=Ui.W/2-(w*3+48)/2,y=196;
  void Way(int n,string face,Color tone,string title,string text,string gain,bool on){float cx=x+(n-1)*(w+24);bool over=on&&Ui.Hover(cx,y,w,h);float q=y-(over?7:0);Ui.Sheet(cx,q,w,h);Ui.Panel(cx+w/2-80,q+36,160,160,Ui.Night,80);Ui.Panel(cx+w/2-76,q+40,152,152,on?tone:Ui.A(tone,.3f),76);Ui.Picture(cx+w/2-70,q+44,140,140,face,on?1:.12f);Ui.Text(cx,q+214,on?title:"? ? ?",30,on?Ui.Ivory:Ui.Soft,true,TextAnchor.MiddleCenter,w);Ui.Block(cx+36,q+266,on?text:"Manca qualcuno all'appello. I suoi biglietti sono ancora in giro per la città.",16,Ui.Soft,w-72,false,true);if(on)Ui.Text(cx,q+398,gain,16,Ui.Gold,true,TextAnchor.MiddleCenter,w);if(Ui.Primary(cx+36,q+h-80,w-72,50,"Scelgo questo",on))r=n;}
  Way(1,"face_barone",new Color32(124,62,84,255),"Il nuovo Barone","Tieni il Royal, i debiti e la paura che si portano dietro. Domani Tano lavora per te. È quello che volevi, no?","+$50.000  ·  La città vi teme",true);
  Way(2,"face_rosa",new Color32(200,104,112,255),"Falò in piazza","Si bruciano i debiti di tutti, davanti a tutti. Il Royal resta aperto, ma si entra per giocare e non per obbligo.","La città vi vuole bene",true);
  Way(3,"face_ottavio",new Color32(74,122,96,255),"Una sedia per lo zio","Il registro al fuoco e lui al suo vecchio tavolo, col grembiule da gelataio. La famiglia, finalmente, al completo.","Il finale di chi ha cercato bene",found);
  if(Ui.Button(Ui.W/2-90,y+h+26,180,40,"Ci penso ancora",true,null,16))r=4;return r;
 }
 static readonly Dictionary<string,string> items=new Dictionary<string,string>{{"cups","Kit del banco"},{"skate","Skateboard"},{"crowbar","Piede di porco"},{"cutter","Tagliavetro"},{"loot","Refurtiva"},{"key","Garage"},{"kit","Kit di pronto soccorso"}};
 public static string ItemName(string id)=>items.TryGetValue(id,out var s)?s:Shelves.Find(id)?.Name??id;
 /// <summary>Barra oggetti in basso al centro: bottoni tondi, quello scelto si alza.</summary>
 static readonly float[] hop=new float[9];
 public static void Belt(Sim sim,int selected,float age){
  var own=sim.Belt;int n=Mathf.Min(9,own.Count);if(n==0)return;const float d=56,gap=12;float x=Ui.W/2-(n*d+(n-1)*gap)/2,y=Ui.H-d-34;Ui.Veil(x-130,y-60,n*(d+gap)+260,d+190,.45f);
  for(int i=0;i<n;i++){
   string id=own[i];int held=sim.Held(id);float q=x+i*(d+gap);bool on=i==selected&&age<2.4f;hop[i]=Mathf.Lerp(hop[i],on?1:0,Mathf.Clamp01(Time.unscaledDeltaTime*14));float up=12*hop[i];
   Ui.Label(q,y-up,d,d,Color.Lerp(new Color32(58,42,45,240),Ui.Gold,hop[i]),4+up*.3f,17,2.5f);bool deck=id=="skate";Ui.Picture(q+(deck?-10:5),y-up+(deck?-10:4),deck?d+20:d-10,deck?d+20:d-10,deck?"Skateboard":id);
   Ui.Panel(q-7,y-up-8,20,20,Ui.Night,10);Ui.Text(q-7,y-up-11,(i+1).ToString(),13,Ui.Ivory,true,TextAnchor.MiddleCenter,20,false);if(held>1){float w=Ui.Measure("×"+held,14,true)+12;Ui.Panel(q+d-w+6,y-up+d-17,w,21,Ui.Ivory,10);Ui.Text(q+d-w+6,y-up+d-19,"×"+held,14,Ui.Night,true,TextAnchor.MiddleCenter,w,false);}
  }
  if(selected>=0&&selected<n&&age<2.4f)Ui.Stamp(Ui.W/2-300,y-62,ItemName(own[selected]),26,Ui.A(Ui.Ivory,Mathf.Clamp01((2.4f-age)*3)),TextAnchor.MiddleCenter,600);
 }
 public static void Prompt(string key,string text,float lift=0){float w=Ui.Measure(text,20,true)+Mathf.Max(26,16+key.Length*9)+46,y=Ui.H-200-lift,x=Ui.W/2-w/2;Ui.Label(x,y,w,46,new Color32(48,33,37,246),4,14,2.5f);Ui.Frame(x,y,w,46,Ui.A(Ui.Gold,.85f),14,2);Ui.Cap(x+13,y+9,key);Ui.Text(x+Mathf.Max(26,16+key.Length*9)+25,y+8,text,20,Ui.Ivory,true);}
 /// <summary>Avviso: un adesivo panna che si appiccica un po' storto.</summary>
 public static void Toast(string text,float age){
  float k=Mathf.Clamp01(age*5),pop=1+.16f*Mathf.Sin(k*Mathf.PI)*(1-k*.3f),a=Mathf.Clamp01((4.8f-age)*3),w=Ui.Measure(text,20,true)+58;if(a<=0)return;var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(Ui.W/2,158,0),Quaternion.Euler(0,0,-1.1f+4*(1-k)),Vector3.one*Mathf.Lerp(.7f,1,k)*pop);
  Ui.Label(-w/2,-23,w,46,Ui.A(Ui.Ivory,a),5,13,3);Ui.Panel(-w/2+10,18,w-20,2.5f,Ui.A(Ui.Orange,a),1);Ui.Text(-w/2,-17,text,20,Ui.A(Ui.Night,a),true,TextAnchor.MiddleCenter,w,false);GUI.matrix=old;
 }
 public static readonly Dictionary<string,Color> Faces=new Dictionary<string,Color>{{Tale.Rosa,new Color32(200,104,112,255)},{Tale.Bruni,new Color32(86,122,150,255)},{Tale.Baron,new Color32(124,62,84,255)},{Tale.Gino,new Color32(206,138,52,255)},{Tale.Nives,new Color32(52,152,142,255)},{Tale.Tano,new Color32(120,52,46,255)},{Tale.Uncle,new Color32(74,122,96,255)}};
 public static void Avatar(float x,float y,float d,string who,string role=null){
  Ui.Panel(x-3,y+1,d+6,d+6,Ui.Night,d/2+3);Ui.Panel(x-3,y-3,d+6,d+6,Ui.Night,d/2+3);Ui.Panel(x,y,d,d,Faces.TryGetValue(who,out var c)?c:role!=null?(Color)new Color32(74,88,124,255):Ui.Gold,d/2);string key="face_"+(who==Tale.Rosa?"rosa":who==Tale.Bruni?"bruni":who==Tale.Baron?"barone":who==Tale.Gino?"gino":who==Tale.Nives?"nives":who==Tale.Tano?"tano":who==Tale.Uncle?"ottavio":role!=null?role.ToLowerInvariant():"rosa");
  Ui.Picture(x+d*.04f,y+d*.02f,d*.92f,d*.92f,key);Ui.Frame(x,y,d,d,Ui.Ivory,d/2,2.5f);
 }
 /// <summary>Messaggio in arrivo: una vignetta con chi parla che sbuca dal bordo.</summary>
 public static void Incoming(string who,string text,float age,bool phone=true){
  float k=1-Mathf.Pow(1-Mathf.Clamp01(age*3),3),a=Mathf.Clamp01((8-age)*2);if(a*k<=0)return;const float w=560;float x=Ui.W/2-w/2+24,y=30-150*(1-k);string cut=text.Length>112?text.Substring(0,text.LastIndexOf(' ',109))+"…":text;var tone=Faces.TryGetValue(who,out var f)?f:Ui.Gold;
  Ui.Label(x,y,w,92,Ui.A(new Color32(46,31,35,250),a),6,18,3);Ui.Panel(x+54,y+34,w-80,2,Ui.A(tone,.7f*a),1);var old=GUI.color;GUI.color=new Color(1,1,1,a*old.a);float bob=Mathf.Sin(age*3)*1.5f;Avatar(x-46,y-6+bob,100,who);GUI.color=old;
  Ui.Text(x+68,y+1,who,24,Ui.A(Color.Lerp(tone,Ui.Ivory,.45f),a),true);if(phone)Ui.Cap(x+w-42,y+8,"T",22);Ui.Block(x+68,y+41,cut,15,Ui.A(Ui.Ivory,a),w-92);
 }
 public static void Curtain(string big,string small,float age){
  // tre strisce attraversano lo schermo, il titolo entra dal lato opposto
  float a=1-Mathf.Clamp01((age-3.5f)*2.4f);if(a<=0)return;float o=Mathf.Clamp01((age-3.5f)*2.4f),y=Ui.H*.31f;float In(float d)=>1-Mathf.Pow(1-Mathf.Clamp01((age-d)*2.4f),4);
  float w=Ui.W+200;Color[] tone={Ui.Gold,Ui.Orange,Ui.Blood};for(int i=0;i<3;i++){float k=In(i*.07f);Ui.Panel(-100-w*(1-k)+w*o*o,y-34+i*13,w,10,tone[i],0);Ui.Panel(-100+w*(1-k)-w*o*o,y+156+i*13,w,10,tone[2-i],0);}
  float b=In(.12f);Ui.Panel(-100,y+8+70*(1-b),w,142*b*(1-o),new Color(.115f,.075f,.088f,.97f),0);Ui.Wash(0,y+8,Ui.W,142,.06f*b*a);for(int i=0;i<4;i++)Ui.SuitAt(Ui.W-320+i*66+400*(1-b),y+50,54,i,Ui.A(Ui.Ivory,.08f*a));
  float q=Ui.W/2-700+500*(1-b)-600*o*o;Ui.Text(q,y+16,"Missione compiuta",24,Ui.A(Ui.Gold,a*b),true,TextAnchor.MiddleCenter,1400);Ui.Stamp(q,y+46,big,72,Ui.A(Ui.Ivory,a*b),TextAnchor.MiddleCenter,1400);
  if(small!=""){float s=Mathf.Clamp01((age-.55f)*5);var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(Ui.W/2,y+226,0),Quaternion.Euler(0,0,-3),Vector3.one*(1+.6f*(1-s)));float z=Ui.Measure(small,38,true)+56;Ui.Label(-z/2,-29,z,58,Ui.A(new Color32(63,122,78,255),s*a),6,16,3);Ui.Text(-z/2,-25,small,38,Ui.A(Ui.Ivory,s*a),true,TextAnchor.MiddleCenter,z);GUI.matrix=old;}
 }
 /// <summary>La vita: un filo sotto la barra degli oggetti. A posto quasi sparisce, ferito si fa vedere.</summary>
 public static void Life(float v,float age,bool fight){
  bool worry=v<99.5f||fight;float a=age<3||fight?1:worry?.75f:.3f,x=Ui.W/2-352,y=Ui.H-14;var c=v>60?Ui.Ivory:v>30?Ui.Amber:Ui.Loss;if(v<=30)a*=.72f+.28f*Mathf.Sin(Time.unscaledTime*6);
  Ui.SuitAt(x-19,y-5.5f,14,0,Ui.A(v<=30?Ui.Loss:c,a));Ui.Panel(x-1,y-1,78,6,Ui.A(Ui.Night,.6f*a),3);Ui.Panel(x,y,76,4,Ui.A(Ui.Ivory,.18f*a),2);if(v>1)Ui.Panel(x,y,76*v/100,4,Ui.A(c,a),2);if(age<3||fight)Ui.Text(x+118,y-11,Mathf.CeilToInt(v).ToString(),13,Ui.A(c,a),true);
 }
 /// <summary>Colpo subito: un lampo rosso solo ai bordi.</summary>
 public static void Ouch(float k){var c=Ui.A(Ui.Blood,.5f*k);Ui.Panel(0,0,Ui.W,10*k,c,0);Ui.Panel(0,Ui.H-10*k,Ui.W,10*k,c,0);Ui.Panel(0,0,10*k,Ui.H,c,0);Ui.Panel(Ui.W-10*k,0,10*k,Ui.H,c,0);}
 public static void Curtain2(string s,string tip){Ui.Panel(0,0,Ui.W,Ui.H,new Color(.35f,.05f,.04f,.28f),0);Ui.Text(Ui.W/2-500,Ui.H*.4f,s,46,Ui.Ivory,true,TextAnchor.MiddleCenter,1000);Ui.Text(Ui.W/2-500,Ui.H*.4f+62,tip,17,Ui.Soft,true,TextAnchor.MiddleCenter,1000);}
 // ---------------------------------------------------------------- creazione dell'omino
 static void Title(float x,float y,float k=1){
  if(Ui.Icon("logo")){Ui.Picture(x-12*k,y-34*k,620*k,232*k,"logo");return;}
  Ui.Stamp(x,y-6*k,"HUSTLE",(int)(118*k),Ui.Ivory,TextAnchor.MiddleLeft,900);Ui.Stripes(x,y+128*k,Ui.Measure("HUSTLE",(int)(118*k),true),8*k);
 }
 static readonly string[] tabs={"Viso","Testa","Vestiti","Scarpe","Dettagli"};
 /// <summary>Dove deve guardare la camera: 0 figura intera, 1 volto, 2 busto, 3 gambe e scarpe.</summary>
 public static int Focus;static readonly Dictionary<string,float> reel=new Dictionary<string,float>();static readonly float[] swell=new float[5];
 /// <summary>
 /// L'omino è la vetrina: niente pannello pieno di faccine. A destra una giostra per ogni cosa, con la scelta grande al centro,
 /// e i colori in fila per sfumatura. Restituisce 1 per proseguire, 2 per un aspetto a caso.
 /// </summary>
 public static int Wardrobe(ref Look look,ref string nick,ref int tab,Func<Rect,string,int,string> field,out bool changed){
  int result=0;bool diff=false;const float w=640;float x=Ui.W-w-58,cx=x+w/2,dt=Event.current.type==EventType.Repaint?Time.unscaledDeltaTime:0;int focus=tab switch{0=>1,1=>1,2=>0,3=>3,_=>2};
  Ui.SideShade(Ui.W-w*1.7f,0,w*1.7f,Ui.H,.95f,true);Ui.SideShade(0,0,Ui.W*.4f,Ui.H,.5f,false);Ui.Bow(Ui.W+10,-10,190,.9f,90);Title(64,46,.8f);
  // nome e dado, sotto l'omino
  float ny=Ui.H-134;Ui.Panel(64,ny,330,58,Ui.Night,12);Ui.Text(84,ny+4,"Come ti chiami",12,Ui.Soft,true);nick=field(new Rect(82,ny+24,290,30),nick,14);if(Ui.Button(410,ny,132,58,"A caso",true,Ui.Gold,17))result=2;Ui.Text(66,ny+72,"Trascina per girare il personaggio",14,Ui.Soft);
  // le cinque sezioni: parole grandi, quella aperta è un adesivo
  float cy=Mathf.Max(34,Ui.H*.045f),tx=x;for(int i=0;i<tabs.Length;i++){float tw=w/tabs.Length;bool on=tab==i,hot=Ui.Hover(tx,cy,tw,54);swell[i]=Mathf.MoveTowards(swell[i],on?1:hot?.35f:0,dt*7);if(on){Ui.Label(tx+3,cy+5,tw-6,44,Ui.Gold,3,10,2);Ui.Text(tx,cy+8,tabs[i],21,Ui.Night,true,TextAnchor.MiddleCenter,tw,false);}else{Ui.Text(tx,cy+8-3*swell[i],tabs[i],21,Color.Lerp(Ui.Soft,Ui.Ivory,swell[i]*2),true,TextAnchor.MiddleCenter,tw);if(Ui.Tap(tx,cy,tw,54)){tab=i;Ui.tick?.Invoke();}}tx+=tw;}
  Ui.Stripes(x,cy+62,w,4);cy+=104;
  void Name(string label,string value){Ui.Text(x+4,cy-4,label,17,Ui.Soft,true);if(value!=null)Ui.Text(x,cy-9,value,25,Ui.Ivory,true,TextAnchor.MiddleRight,w-4);}
  void Colors(string label,string[] set,ref int v,int aim,float big=66){
   var o=Look.Ordered(set);Name(label,null);cy+=30;int per=Mathf.Min(set.Length,set.Length>10?9:10);float step=Mathf.Min(big,w/per),d=step-12;
   for(int i=0;i<o.Length;i++){float px=x+4+i%per*step,py=cy+i/per*(step-2);if(Ui.Hover(px,py,d,d))focus=aim;if(Ui.Swatch(px,py,d,Look.Tone(set[o[i]]),v==o[i])){v=o[i];diff=true;}}
   cy+=(step-2)*((o.Length-1)/per+1)+16;}
  // giostra: la scelta al centro, le vicine più piccole; frecce, rotella o clic
  void Carousel(string label,string kind,string[] set,ref int v,int aim,float d=148,int locked=-1,int shut=-1){
   int n=set.Length;bool Shut(int k)=>(k==locked||k==shut);Name(label,set[Mathf.Clamp(v,0,n-1)]);cy+=30;float at=reel.TryGetValue(kind,out var r)?r:v;float gap=Mathf.Repeat(v-at+n*.5f,n)-n*.5f;at=Mathf.Repeat(at+gap*(1-Mathf.Exp(-13*dt)),n);reel[kind]=at;
   bool inside=Ui.Hover(x,cy,w,d);if(inside)focus=aim;int move=0;Ui.Panel(x,cy+d*.12f,w,d*.76f,Ui.A(Ui.Night,.72f),18);Ui.Label(cx-d/2+6,cy+4,d-12,d-8,Ui.Ivory,4,16,3);
   for(int q=5;q>=0;q--)for(int s=-1;s<=1;s+=2){if(q==0&&s>0)continue;int k=(int)Mathf.Floor(at+.5f)+q*s;float off=k-at,far=Mathf.Abs(off);if(far>Mathf.Min(2.6f,n*.5f))continue;int m=(k%n+n)%n;float e=Mathf.Lerp(d-14,d*.62f,Mathf.Clamp01(far)),mx=cx+Mathf.Sign(off)*(Mathf.Min(far,1)*d*.86f+Mathf.Max(0,far-1)*d*.66f),alpha=(Shut(m)?.3f:1)*Mathf.Clamp01(3-far*1.02f);
    if(far>.6f&&(mx-e/2<x+38||mx+e/2>x+w-38))continue;Ui.Picture(mx-e/2,cy+d/2-e/2,e,e,"t_"+kind+m,alpha);if(Shut(m))Ui.Text(mx-40,cy+d/2-17,"$",27,Ui.Gold,true,TextAnchor.MiddleCenter,80);
    if(far>.5f&&Ui.Tap(mx-e/2,cy+d/2-e/2,e,e))move=Mathf.RoundToInt(off);}
   for(int s=-1;s<=1;s+=2){float ax=s<0?x-6:x+w-40,ay=cy+d/2-25;bool hot=Ui.Hover(ax,ay,46,50);Ui.Label(ax,ay,46,50,hot?Ui.Gold:Ui.Lift,3,12,2);Ui.Text(ax,ay+6,s<0?"‹":"›",28,hot?Ui.Night:Ui.Ivory,true,TextAnchor.MiddleCenter,46,false);if(Ui.Tap(ax,ay,46,50))move=s;}
   if(inside&&Event.current.type==EventType.ScrollWheel){move=Event.current.delta.y>0?1:-1;Event.current.Use();}
   if(move!=0){int to=((v+move)%n+n)%n,dir=move>0?1:-1;while(Shut(to))to=((to+dir)%n+n)%n;v=to;diff=true;Ui.tick?.Invoke();}
   cy+=d+8;if(n<=30){float dot=Mathf.Min(14,(w-20)/n);for(int i=0;i<n;i++)Ui.Panel(cx-n*dot/2+i*dot+dot/2-(i==v?5:2),cy+(i==v?0:3),i==v?10:4,i==v?10:4,i==v?Ui.Gold:Ui.A(Ui.Ivory,Shut(i)?.18f:.42f),5);}cy+=30;}
  switch(tab){
   case 0:Colors("Carnagione",Look.Skins,ref look.skin,1);
    Name("Corporatura",null);cy+=26;for(int i=0;i<2;i++){float bw=w/2-6,bx=x+i*(bw+12);bool on=look.sex==i;if(on)Ui.Label(bx,cy,bw,54,Ui.Ivory,3,12,2);else Ui.Panel(bx,cy,bw,54,Ui.A(Ui.Night,.8f),12);Ui.Text(bx,cy+10,Look.Sexes[i],24,on?Ui.Night:Ui.Hover(bx,cy,bw,54)?Ui.Ivory:Ui.Soft,true,TextAnchor.MiddleCenter,bw,false);if(!on&&Ui.Tap(bx,cy,bw,54)){look.sex=i;if(i==1)look.face=0;diff=true;Ui.tick?.Invoke();}}cy+=84;
    if(look.sex==0){Carousel("Barba e baffi","face",Look.Faces,ref look.face,1,176);Colors("Colore di barba e capelli",Look.Shades,ref look.shade,1);}break;
   case 1:Carousel("Taglio o cappello","hair",Look.HairNames,ref look.hair,1,196);Colors("Colore dei capelli",Look.Shades,ref look.shade,1);{int v=look.tone-1;if(look.tone>0&&Ui.Button(x+w-150,cy-8,146,32,"Come il vestito",true,null,14)){look.tone=v=0;v=-1;diff=true;}Colors("Colore del cappello e degli accenti",Look.Tops,ref v,1);if(v!=look.tone-1)look.tone=v+1;}break;
   case 2:Carousel("Capo","style",Look.Styles,ref look.style,0,190,look.style==2?-1:2,look.style==7?-1:7);Colors("Sopra",Look.Tops,ref look.top,2);Colors("Sotto",Look.Bottoms,ref look.pants,3);break;
   case 3:Colors("Scarpe",Look.Shoes,ref look.shoe,3,91);Colors("Pantaloni o gonna",Look.Bottoms,ref look.pants,3);Ui.Block(x+4,cy,"Con i vestiti lunghi si vede solo la punta: per ammirarle bene scegli un capo corto.",16,Ui.Soft,w-8);break;
   default:Carousel("Collo","neck",Look.Necks,ref look.neck,2,128,look.neck==7?-1:7);Carousel("Disegno della stoffa","cloth",Look.Cloths,ref look.cloth,2,128);Carousel("Tocco finale","extra",Look.Extras,ref look.extra,look.extra is 3 or 4 or 8 or 10 or 12?2:1,128);break;
  }
  if(Ui.Primary(x,Ui.H-98,w,60,"Avanti",true,24))result=1;Focus=focus;changed=diff;return result;
 }
 static int door;
 /// <summary>1 continua, 2 nuova, 3 ospita, 4 entra, 5 inizia, 6 lascia, 7 indietro, 8 esci, 9 apri Steam, 10 entra con indirizzo.</summary>
 public static int Doorway(string nick,string save,bool online,bool guest,bool ready,string label,string own,List<string> names,ref string address,ref string room,string error,Func<Rect,string,int,string> field,string code=null,bool steam=false){
  int r=0;if(!Ui.Cover("keyart",1,.05f))Ui.Panel(0,0,Ui.W,Ui.H,new Color(.05f,.03f,.04f,.45f),0);Ui.SideShade(0,0,Ui.W*.62f,Ui.H,.82f,false);Ui.FootShade(200,.55f);Title(70,64);
  float x=76,y=Mathf.Max(290,Ui.H*.35f),ch=430;
  if(!online){
   bool has=save!=null;
   if(door==0){
    float q=y;bool Line(string s,bool on,string sub=null){bool hit=Ui.Entry(x,q,360,s,on,40);if(sub!=null){Ui.Text(x+2,q+54,sub,15,Ui.Soft,true,TextAnchor.MiddleLeft,520);q+=26;}q+=66;return hit;}
    if(has&&Line("Continua",false,save))r=1;if(Line("Nuova partita",false)){if(has)door=2;else r=2;}if(Line("In compagnia",false))door=1;if(Line("Cambia aspetto",false))r=7;if(Line("Esci",false))r=8;
   }else if(door==2){
    Ui.Sheet(x,y,560,236);Ui.Text(x+36,y+28,"Si ricomincia da zero?",32,Ui.Ivory,true);Ui.Block(x+37,y+80,"La partita salvata viene sostituita: soldi, locali, auto. La grotta che gocciola invece è sempre lì.",17,Ui.Soft,486);
    if(Ui.Primary(x+36,y+160,240,48,"Ricomincia")){door=0;r=2;}if(Ui.Button(x+296,y+160,160,48,"Meglio di no",true,null,17))door=0;
   }else{
    const float w=600;Ui.Sheet(x,y,w,ch);Ui.Text(x+36,y+26,"In compagnia",32,Ui.Ivory,true);if(Ui.Button(x+w-140,y+28,104,36,"Indietro",true,null,14))door=0;
    Ui.Block(x+37,y+76,steam?"Fino a quattro via Internet. Chi ospita detta il codice, gli altri lo scrivono qui.":"Steam è chiuso. Aprilo: il gioco lo riconosce da solo in pochi secondi.",16,Ui.Soft,w-76);
    if(steam){if(Ui.Primary(x+36,y+132,240,52,"Ospita"))r=3;}else if(Ui.Primary(x+36,y+132,240,52,"Apri Steam"))r=9;
    Ui.Over(x+310,y+122,"Codice stanza",steam?Ui.Gold:Ui.Soft);Ui.Panel(x+308,y+142,148,46,new Color(1,.93f,.8f,steam?.14f:.05f),11);Ui.Frame(x+308,y+142,148,46,Ui.A(steam?Ui.Gold:Ui.Ivory,steam?.7f:.14f),11,2);room=field(new Rect(x+324,y+150,120,30),room,5).ToUpperInvariant();if(room=="")Ui.Text(x+324,y+147,"es. K7QFM",18,Ui.A(Ui.Ivory,.3f));if(Ui.Button(x+466,y+142,98,46,"Entra",steam&&room.Length==5,Ui.Gold,16))r=4;
    Ui.Stripes(x+36,y+224,w-72,2,.5f);Ui.Text(x+36,y+246,"Stessa rete, senza Steam",18,Ui.Ivory,true);Ui.Text(x+36,y+274,"Uno ospita, gli altri scrivono il suo indirizzo",14,Ui.Soft);
    Ui.Panel(x+36,y+312,240,44,new Color(1,.93f,.8f,.1f),11);address=field(new Rect(x+50,y+319,214,30),address,40);if(Ui.Button(x+288,y+312,110,44,"Entra",true,null,16))r=10;if(Ui.Button(x+410,y+312,154,44,"Ospita",true,Ui.Mint,16))r=3;
   }
  }else{
   const float w=620;door=0;Ui.Sheet(x,y,w,ch,26);Ui.Text(x+36,y+26,guest?"In arrivo da un amico":"La tua banda",28,Ui.Ivory,true);Ui.Text(x+36,y+68,label,16,Ui.Mint,true);float q=y+116;
   for(int i=0;i<4;i++){bool on=i<names.Count;Ui.Panel(x+36,q,w-72,46,on?Ui.Lift:new Color(1,1,1,.02f),14);if(on)Ui.Panel(x+48,q+13,20,20,Ui.Gold,10);Ui.Text(x+82,q+10,on?names[i]:"Posto libero",17,on?Ui.Ivory:Ui.A(Ui.Ivory,.3f),on);q+=54;}
   if(!string.IsNullOrEmpty(code)){Ui.Panel(x+w-226,y+22,190,72,new Color(1,1,1,.06f),12);Ui.Text(x+w-226,y+28,"CODICE STANZA",12,Ui.Soft,true,TextAnchor.MiddleCenter,190);Ui.Text(x+w-226,y+46,code,34,Ui.Gold,true,TextAnchor.MiddleCenter,190);}else if(!guest)Ui.Text(x+36,y+ch-96,"Indirizzo, sulla stessa rete:  "+own,16,Ui.Soft);if(Ui.Primary(x+36,y+ch-66,330,48,guest?"Entra in città":"Inizia",!guest||ready))r=5;if(Ui.Button(x+382,y+ch-66,202,48,"Lascia",true,Ui.Loss,16))r=6;
  }
  if(error!=null)Ui.Text(x,y+ch+20,error,17,Ui.Loss,true,TextAnchor.MiddleLeft,900);
  if(online&&Ui.Button(76,Ui.H-76,170,44,"Cambia aspetto"))r=7;if(!online)Ui.Text(x+2,Ui.H-60,"Giochi come "+nick,15,Ui.Soft,true,TextAnchor.MiddleLeft,400);return r;
 }
 // ---------------------------------------------------------------- pausa
 public static int PauseMenu(int page,float fade,Sim sim){
  var before=GUI.color;GUI.color=new Color(1,1,1,fade);Ui.Panel(0,0,Ui.W,Ui.H,new Color(.06f,.03f,.04f,.4f),0);Ui.Bow(Ui.W+4,Ui.H+4,210,.85f,-90);Ui.SideShade(0,0,Ui.W*.62f,Ui.H,.8f,false);float slide=26*(1-fade);
  float x=92-slide,y=Mathf.Max(40,Ui.H*.12f);int r=-1;Title(x-2,y,.8f);y+=212;
  string[] items={"Riprendi","Impostazioni","Comandi","Salva ed esci"};for(int i=0;i<4;i++)if(Ui.Entry(x,y+i*64,330,items[i],page==i&&i>0,42))r=i;
  Ui.Key(x,Ui.H-64,"Esc",page==0?"Torna in città":"Indietro");
  if(page==0&&sim!=null){
   // stesso stile delle missioni: testo allineato a destra su un velo
   Ui.SideShade(Ui.W*.55f,0,Ui.W*.45f,Ui.H,.62f,true);float e=Ui.W-76+slide,q=Mathf.Max(60,Ui.H*.16f);void Row(string label,string value,Color c){Ui.Text(e-420,q,value,30,c,true,TextAnchor.MiddleRight,420);Ui.Text(e-420,q+36,label,14,Ui.Soft,true,TextAnchor.MiddleRight,420);q+=70;}
   Row("in cassa",Ui.Money(sim.Cash),Ui.Ivory);Row("all'ora",Ui.Money(Mathf.RoundToInt(sim.Rate())),Ui.Mint);Row(sim.Title,"Livello "+sim.Level,Ui.Gold);Row("mani vinte",sim.Done("won")+" su "+sim.Done("hand"),Ui.Ivory);Row("sospetto",Mathf.RoundToInt(sim.Heat*100)+"%",sim.Heat>.6f?Ui.Loss:Ui.Ivory);
   var m=sim.Current;q+=18;Ui.Diamond(e-7,q+17,7,Ui.Gold);Ui.Text(e-500,q,m!=null?m.Title:"Siete il banco",22,Ui.Gold,true,TextAnchor.MiddleRight,478);Ui.Text(e-600,q+32,m!=null?m.Task:"La città è vostra.",17,Ui.Ivory,true,TextAnchor.MiddleRight,600);if(m!=null&&m.Need>1){Ui.Bar(e-190,q+68,190,5,m.Progress(sim)/(float)m.Need,Ui.Gold);Ui.Text(e-360,q+56,m.Progress(sim)+" / "+m.Need,14,Ui.Soft,true,TextAnchor.MiddleRight,158);}
  }
  GUI.color=before;return r;
 }
 public static float Slider(float x,float y,float w,string label,string value,float u){
  Ui.Text(x,y,label,18,Ui.Ivory,true);Ui.Text(x,y,value,17,Ui.Gold,true,TextAnchor.MiddleRight,w);Ui.Bar(x,y+38,w,7,u,Ui.Gold);Ui.Panel(x+w*u-11,y+30.5f,22,22,Ui.Ivory,11);
  var ev=Event.current;if((ev.type==EventType.MouseDown||ev.type==EventType.MouseDrag)&&Ui.Hover(x-12,y+22,w+24,36)){u=Mathf.Clamp01((ev.mousePosition.x-x)/w);ev.Use();}return u;
 }
 public static void Controls(float x,float y){
  var keys=new (string,string)[]{("WASD","Muoviti"),("Shift","Corri"),("Spazio","Salta, o termina il giro"),("Ctrl","Abbassati"),("E","Interagisci"),("SX","Pugno, quando sei a mani libere"),("DX","Guardia"),("1-9","Usa, mangia o bevi"),("T","Telefono"),("M","Mappa"),("V","Prima o terza persona"),("SX","Trascina un bicchiere"),("DX","Sollevalo"),("Q","Prepara il trucco"),("F","Eseguilo sul verde"),("A / D","Abbassa o alza la puntata"),("Esc","Pausa")};
  for(int i=0;i<keys.Length;i++)Ui.Key(x+i/8*330,y+i%8*48,keys[i].Item1,keys[i].Item2);
 }
}
}
