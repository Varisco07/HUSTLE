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
 static float needle,notice=9;static int moodSeen=-1;
 /// <summary>I soldi, sempre. La faccia della guardia compare solo quando c'è da stare attenti.</summary>
 static int xpSeen=-1,xpUp;static float xpAge=9;
 public static void Purse(float shown,int delta,float age,float heat,int loot,int rank=0,float climb=0,int xp=0){
  float pulse=Mathf.Clamp01(1-age*2);var tone=delta>=0?Ui.Mint:Ui.Loss;string cash=Ui.Money(Mathf.RoundToInt(shown));const int size=34;float w=Ui.Measure(cash,size,true);
  Ui.Text(30,20,cash,size,Color.Lerp(Ui.Ivory,tone,pulse),true,TextAnchor.MiddleLeft,600);if(age<2.2f&&delta!=0)Ui.Text(44+w,27,(delta>0?"+":"−")+Ui.Money(Mathf.Abs(delta)),20,Ui.A(tone,Mathf.Clamp01((2.2f-age)*2)),true);
  int level=Mathf.Min(4,(int)(heat*5));if(level!=moodSeen){if(moodSeen>=0)notice=0;moodSeen=level;}notice+=Event.current.type==EventType.Repaint?Time.unscaledDeltaTime:0;needle=Mathf.MoveTowards(needle,heat,Time.unscaledDeltaTime*.6f);float x=30;
  {var c=level>=3?Ui.Loss:level==2?Ui.Amber:level==1?Ui.Ivory:Ui.Soft;float a=level>1||notice<4?1:.82f,r=17,cx=x+r,cy=84,t=Time.unscaledTime;bool beat=(int)(t*4)%2==0;Ui.Panel(cx-r,cy-r,r*2,r*2,Ui.A(Ui.Night,.8f*a),r);Ui.Ring(cx,cy,r,needle,Ui.A(level==4&&!beat?new Color32(96,148,255,255):c,a),60,3);Ui.Picture(cx-14+(level==4?Mathf.Sin(t*42):0),cy-16,28,28,"face_mood"+level,a);Ui.Text(cx+26,cy-13,mood[level],16,Ui.A(c,a),true);x+=60+Ui.Measure(mood[level],16,true);}
  if(loot>0){Ui.Picture(x,68,30,30,"loot");Ui.Text(x+34,71,Ui.Money(loot),16,Ui.Amber,true);x+=48+Ui.Measure(Ui.Money(loot),16,true);}
  if(rank>0){float r=15,cx=x+r;Ui.Panel(cx-r,84-r,r*2,r*2,Ui.A(Ui.Night,.8f),r);Ui.Ring(cx,84,r,climb,Ui.Gold,48,2.5f);Ui.Text(cx-r,84-13,rank.ToString(),14,Ui.Ivory,true,TextAnchor.MiddleCenter,r*2,false);
   // l'esperienza appena presa, accanto al cerchio, per un attimo
   if(xpSeen<0||xp<xpSeen||xp-xpSeen>400)xpSeen=xp;else if(xp>xpSeen){xpUp=(xpAge<1.2f?xpUp:0)+xp-xpSeen;xpSeen=xp;xpAge=0;}if(Event.current.type==EventType.Repaint)xpAge+=Time.unscaledDeltaTime;if(xpAge<2&&xpUp>0){float q=Mathf.Clamp01((2-xpAge)*2.5f);Ui.Text(cx+r+8,84-12-5*Mathf.Clamp01(1-xpAge*4),"+"+xpUp+" esp.",14,Ui.A(Ui.Gold,q),true);}}
 }
 /// <summary>L'ora, e sotto il giorno. Niente altro.</summary>
 public static void Clock(int day,float minute,string sky,bool night,string online){
  string time=((int)minute/60).ToString("00")+":"+((int)minute/10%6)+"0";float r=Ui.W-30;Ui.Text(r-300,20,time,30,Ui.Ivory,true,TextAnchor.MiddleRight,300);Ui.Text(r-400,58,Week[(day-1)%7]+", giorno "+day+(string.IsNullOrEmpty(online)?"":"  ·  "+online),14,Ui.Soft,false,TextAnchor.MiddleRight,400);
 }
 /// <summary>Una missione sola. Le altre stanno sulla mappa.</summary>
 public static void Task(Mission m,int progress){
  if(m==null)return;float r=Ui.W-30;Ui.Text(r-520,92,m.Title,18,Ui.Gold,true,TextAnchor.MiddleRight,520);Ui.Text(r-560,118,m.Task+(m.Need>1?"  "+progress.ToString("N0",System.Globalization.CultureInfo.InvariantCulture).Replace(',','.')+"/"+m.Need:""),15,Ui.Ivory,false,TextAnchor.MiddleRight,560);
 }
 /// <summary>Un colore per ogni secondaria: lo stesso accanto al testo, sulla minimappa e nella legenda.</summary>
 public static readonly Color[] Tones={new Color32(72,196,186,255),new Color32(236,120,150,255),new Color32(150,196,84,255)};
 /// <summary>La striscia degli avvisi: sempre questa, sempre lì. Con titolo, con faccia o solo una riga.</summary>
 public static void Strip(string over,string big,string small,float age,float life,Color tone,string icon,string who,bool phone,float y){
  float k=1-Mathf.Pow(1-Mathf.Clamp01(age*5),3),a=k*Mathf.Clamp01((life-age)*4);if(a<=0)return;bool title=!string.IsNullOrEmpty(big),sub=!string.IsNullOrEmpty(small),head=!string.IsNullOrEmpty(over);float left=who!=null?68:icon!=null?66:22,body=sub?Mathf.Min(480,Ui.Measure(small,16,!title)):0,w=Mathf.Max(body,Mathf.Max(title?Ui.Measure(big,20,true):0,head?Ui.Measure(over,13,true):0))+left+24+(phone?34:0);
  float tall=sub?Ui.Block(-9999,-9999,small,16,Color.clear,481,!title):0,h=18+(head?19:0)+(title?28:0)+tall,x=Ui.W/2-w/2;if(who!=null)h=Mathf.Max(h,68);y-=14*(1-k);Ui.Panel(x,y+3,w,h,new Color(0,0,0,.25f*a),16);Ui.Panel(x,y,w,h,new Color(.106f,.082f,.09f,.95f*a),16);Ui.Frame(x,y,w,h,Ui.A(Ui.Ivory,.13f*a),16,1);if(title&&icon==null&&who==null)Ui.Panel(x+10,y+14,3,h-28,Ui.A(tone,a),1.5f);Ui.Panel(x+16,y+h-3.5f,(w-32)*Mathf.Clamp01(1-age/life),2,Ui.A(tone,.7f*a),1);
  if(who!=null){var old=GUI.color;GUI.color=new Color(1,1,1,a*old.a);Avatar(x+20,y+h/2-18,36,who);GUI.color=old;}else if(icon!=null){Ui.Panel(x+12,y+h/2-21,42,42,Ui.A(tone,.2f*a),21);Ui.Picture(x+16,y+h/2-17,34,34,icon,a);}
  float q=y+8;if(head){Ui.Text(x+left,q-2,over,13,Ui.A(tone,a),true,TextAnchor.MiddleLeft,w,false);q+=19;}if(title){Ui.Text(x+left,q-1,big,20,Ui.A(Ui.Ivory,a),true,TextAnchor.MiddleLeft,w,false);q+=28;}if(sub)Ui.Block(x+left,q,small,16,Ui.A(title?Ui.Soft:Ui.Ivory,a),481,!title);if(phone)Ui.Cap(x+w-38,y+h/2-14,"T",22);
 }
 public static void Errand(string text,float part){var c=(Color)new Color32(96,214,232,255);Ui.Diamond(36,206,5,c);Ui.Text(52,190,text,18,c,true);if(part<1)Ui.Bar(52,222,190,6,part,part<.25f?Ui.Loss:c);}
 /// <summary>Titoli di coda della storia, poi si continua a giocare.</summary>
 public static void Finale(Sim s,float age){
  Ui.Loud=true;
  float a=Mathf.Clamp01(age*.7f)*Mathf.Clamp01((22-age)*.8f);Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.03f,.05f,.93f*a),0);float c=Ui.W/2-500;
  void Say(float at,float y,string t,int size,Color tone,bool strong=true){float k=Mathf.Clamp01((age-at)*.9f)*a;if(t.Length>110)Ui.Block(c+40,y,t,size,Ui.A(tone,k),920,strong,true);else Ui.Text(c,y,t,size,Ui.A(tone,k),strong,TextAnchor.MiddleCenter,1000);}
  int end=s.Done("end");Ui.Cover(end==1?"intro2":end==3?"keyart":"intro0",.3f*a,.08f);Ui.Bow(-10,-10,240,.8f*a,90);Ui.Bow(Ui.W+10,Ui.H+10,240,.8f*a,-90);
  Say(1,Ui.H*.2f,end==1?"Viva il Barone":end==3?"Di nuovo in tre":"Siete il banco",74,Ui.Ivory);Say(3,Ui.H*.2f+104,end==1?"La poltrona è comoda, il cappello un po' largo. In strada abbassano la voce quando passi. Il silenzio, scopri, ha un prezzo e adesso lo riscuoti tu.":end==2?"Il registro brucia per un'ora. Qualcuno porta le castagne. Il vecchio Barone guarda da lontano e, per la prima volta, perde sorridendo.":end==3?"Zia Rosa non dice una parola: gli mette davanti un piatto. Lui rimescola i tre bicchieri, piano. La pallina, come sempre, è dove non guardavi.":"Il Barone posa le chiavi del Royal sul tavolo dello zio e, per la prima volta, perde sorridendo.",19,Ui.Soft);
  Say(6,Ui.H*.46f,s.Day+(s.Day==1?" giorno   ·":" giorni   ·")+"    "+s.Done("won")+" mani vinte   ·   "+Ui.Money(s.Earned)+" incassati",24,Ui.Gold);Say(8,Ui.H*.46f+44,s.Done("can")+" lattine raccolte, "+s.Done("coffee")+" caffè, "+s.Done("caught")+" figuracce",18,Ui.Soft);
  Say(11,Ui.H*.66f,end==1?"«Bravo. Adesso tocca a lei non dormire.»":end==3?"«Pistacchio. Ti avevo detto pistacchio.»":"«Te l'avevo detto che gocciolava.»",24,Ui.Ivory);Say(11.6f,Ui.H*.66f+40,end==1?"Il Barone, uscendo":end==3?"Zio Ottavio":"Zia Rosa",16,Ui.Soft);Say(15,Ui.H*.84f,"La città resta aperta. Buon divertimento.",18,Ui.Gold);
 }
 /// <summary>Fine della storia: 1, 2 o 3 la scelta, 4 ci si pensa ancora.</summary>
 public static int Fork(bool found){
  Ui.Loud=true;
  int r=0;Ui.Panel(0,0,Ui.W,Ui.H,Ui.Night,0);Ui.Cover("intro2",.55f,.06f);Ui.FootShade(Ui.H,.8f);Ui.Stripes(Ui.W/2-150,44,300,6);Ui.Stamp(Ui.W/2-600,60,"Che banco vuoi essere?",58,Ui.Ivory,TextAnchor.MiddleCenter,1200);Ui.Text(Ui.W/2-600,138,"Le chiavi del Royal sono sul tavolo. Quello che scegli adesso, la città se lo ricorda.",18,Ui.Soft,true,TextAnchor.MiddleCenter,1200);
  const float w=392,h=520;float x=Ui.W/2-(w*3+48)/2,y=196;
  void Way(int n,string face,Color tone,string title,string text,string gain,bool on){float cx=x+(n-1)*(w+24);bool over=on&&Ui.Hover(cx,y,w,h);float q=y-(over?7:0);Ui.Sheet(cx,q,w,h);Ui.Panel(cx+w/2-80,q+36,160,160,Ui.Night,80);Ui.Panel(cx+w/2-76,q+40,152,152,on?tone:Ui.A(tone,.3f),76);Ui.Picture(cx+w/2-70,q+44,140,140,face,on?1:.12f);Ui.Text(cx,q+214,on?title:"? ? ?",30,on?Ui.Ivory:Ui.Soft,true,TextAnchor.MiddleCenter,w);Ui.Block(cx+36,q+266,on?text:"Manca qualcuno all'appello. I suoi biglietti sono ancora in giro per la città.",16,Ui.Soft,w-72,false,true);if(on)Ui.Text(cx,q+398,gain,16,Ui.Gold,true,TextAnchor.MiddleCenter,w);if(Ui.Primary(cx+36,q+h-80,w-72,50,"Scelgo questo",on))r=n;}
  Way(1,"face_barone",new Color32(124,62,84,255),"Il nuovo Barone","Tieni il Royal, i debiti e la paura che si portano dietro. Domani Tano lavora per te. È quello che volevi, no?","+$50.000  ·  La città vi teme",true);
  Way(2,"face_rosa",new Color32(200,104,112,255),"Falò in piazza","Si bruciano i debiti di tutti, davanti a tutti. Il Royal resta aperto, ma si entra per giocare e non per obbligo.","La città vi vuole bene",true);
  Way(3,"face_ottavio",new Color32(74,122,96,255),"Una sedia per lo zio","Il registro al fuoco e lui al suo vecchio tavolo, col grembiule da gelataio. La famiglia, finalmente, al completo.","Il finale di chi ha cercato bene",found);
  if(Ui.Button(Ui.W/2-90,y+h+26,180,40,"Ci penso ancora",true,null,16))r=4;return r;
 }
 static readonly Dictionary<string,string> items=new Dictionary<string,string>{{"cups","Kit del banco"},{"skate","Skateboard"},{"crowbar","Piede di porco"},{"cutter","Tagliavetro"},{"loot","Refurtiva"},{"key","Garage"},{"fiches","Valigetta di fiches"},{"scarti","Sacco di scarti"},{"kit","Kit di pronto soccorso"},{"stampante","Stampante 3D"},{"coloratrice","Macchina del colore"},{"scaffale","Scaffale"},{"bobina","Bobina di filo"},{"vuota","Valigetta vuota"},{"banchetto","Banco delle valigette"},{Sim.More,"Altri oggetti"}};
 static readonly Dictionary<string,string> faces1=new Dictionary<string,string>{{"skate","Skateboard"},{"stampante","Stampante"},{"coloratrice","Coloratrice"},{"scaffale","ScaffaleFiches"},{"bobina","Bobina"},{"vuota","ValigettaVuota"},{"banchetto","BancoValigette"}};
 public static string ItemName(string id)=>items.TryGetValue(id,out var s)?s:Shelves.Find(id)?.Name??id;
 /// <summary>Barra oggetti in basso al centro: bottoni tondi, quello scelto si alza.</summary>
 static readonly float[] hop=new float[9];
 public static void Belt(Sim sim,int selected,float age,bool always){
  float show=always||age<4?1:Mathf.Clamp01(1-(age-4)*3);if(show<=0)return;
  var own=sim.Belt;int n=Mathf.Min(9,own.Count);if(n==0)return;Pad.Most=n;Pad.Pick=Mathf.Min(Pad.Pick,n);if(Pad.Active&&Pad.PickAge<4){selected=Pad.Pick-1;age=Mathf.Min(age,.5f);}const float d=56,gap=12;float x=Ui.W/2-(n*d+(n-1)*gap)/2,y=Ui.H-d-30+90*(1-show);
  for(int i=0;i<n;i++){
   string id=own[i];int held=sim.Held(id);float q=x+i*(d+gap);bool on=i==selected&&age<2.4f;hop[i]=Mathf.Lerp(hop[i],on?1:0,Mathf.Clamp01(Time.unscaledDeltaTime*14));float up=12*hop[i];
   Ui.Label(q,y-up,d,d,Color.Lerp(new Color32(44,34,37,235),Ui.Gold,hop[i]),2,16,1.5f);bool deck=id=="skate";if(id==Sim.More)Ui.Text(q,y-up+8,"›",34,Ui.Ivory,true,TextAnchor.MiddleCenter,d,false);else Ui.Picture(q+(deck?-10:5),y-up+(deck?-10:4),deck?d+20:d-10,deck?d+20:d-10,faces1.TryGetValue(id,out var face)?face:id);
   Ui.Panel(q-7,y-up-8,20,20,Ui.Night,10);Ui.Text(q-7,y-up-11,(i+1).ToString(),13,Ui.Ivory,true,TextAnchor.MiddleCenter,20,false);if(held>1){float w=Ui.Measure("×"+held,14,true)+12;Ui.Panel(q+d-w+6,y-up+d-17,w,21,Ui.Ivory,10);Ui.Text(q+d-w+6,y-up+d-19,"×"+held,14,Ui.Night,true,TextAnchor.MiddleCenter,w,false);}
  }
  if(selected>=0&&selected<n&&age<2.4f)Ui.Stamp(Ui.W/2-300,y-62,ItemName(own[selected]),26,Ui.A(Ui.Ivory,Mathf.Clamp01((2.4f-age)*3)),TextAnchor.MiddleCenter,600);
 }
 static string asked;static float askedAt,askedLast;
 /// <summary>Cosa si può fare qui: sale appena quando compare, e il prezzo si stacca dal resto.</summary>
 public static void Prompt(string key,string text,float lift=0){
  if(text!=asked||Time.unscaledTime-askedLast>.25f){asked=text;askedAt=Time.unscaledTime;}askedLast=Time.unscaledTime;float k=1-Mathf.Pow(1-Mathf.Clamp01((Time.unscaledTime-askedAt)*7),3);
  string cost=null;int cut=text.LastIndexOf("  ·  $");if(cut>0){cost=text.Substring(cut+5);text=text.Substring(0,cut);}float cap=Mathf.Max(26,16+key.Length*9),tw=Ui.Measure(text,18,true),cw=cost==null?0:Ui.Measure(cost,17,true)+30,w=tw+cap+42+cw,y=Ui.H-190-lift+8*(1-k),x=Ui.W/2-w/2;
  Ui.Panel(x,y+2,w,46,new Color(0,0,0,.25f*k),14);Ui.Panel(x,y,w,44,new Color(.106f,.082f,.09f,.92f*k),14);Ui.Frame(x,y,w,44,Ui.A(Ui.Ivory,.14f*k),14,1);Ui.Cap(x+12,y+8,key);Ui.Text(x+cap+23,y+8,text,18,Ui.A(Ui.Ivory,k),true);
  if(cost!=null){Ui.Panel(x+w-cw-2,y+8,cw-10,28,Ui.A(Ui.Gold,.16f*k),9);Ui.Text(x+w-cw-2,y+8,cost,17,Ui.A(Ui.Gold,k),true,TextAnchor.MiddleCenter,cw-10);}
 }
 public static readonly Dictionary<string,Color> Faces=new Dictionary<string,Color>{{Tale.Rosa,new Color32(200,104,112,255)},{Tale.Bruni,new Color32(86,122,150,255)},{Tale.Baron,new Color32(124,62,84,255)},{Tale.Gino,new Color32(206,138,52,255)},{Tale.Nives,new Color32(52,152,142,255)},{Tale.Tano,new Color32(120,52,46,255)},{Tale.Uncle,new Color32(74,122,96,255)}};
 public static void Avatar(float x,float y,float d,string who,string role=null){
  Ui.Panel(x-3,y+1,d+6,d+6,Ui.Night,d/2+3);Ui.Panel(x-3,y-3,d+6,d+6,Ui.Night,d/2+3);Ui.Panel(x,y,d,d,Faces.TryGetValue(who,out var c)?c:role!=null?(Color)new Color32(74,88,124,255):Ui.Gold,d/2);string key="face_"+(who==Tale.Rosa?"rosa":who==Tale.Bruni?"bruni":who==Tale.Baron?"barone":who==Tale.Gino?"gino":who==Tale.Nives?"nives":who==Tale.Tano?"tano":who==Tale.Uncle?"ottavio":who==Town.Chief?"principale":role!=null?role.ToLowerInvariant():"rosa");
  Ui.Picture(x+d*.04f,y+d*.02f,d*.92f,d*.92f,key);Ui.Frame(x,y,d,d,Ui.Ivory,d/2,2.5f);
 }
 /// <summary>La vita: un filo sotto la barra degli oggetti. A posto quasi sparisce, ferito si fa vedere.</summary>
 public static void Life(float v,float age,bool fight){
  if(v>99.5f&&!fight&&age>3)return;float a=age<3||fight?1:.85f,x=Ui.W/2-38,y=Ui.H-14;var c=v>35?Ui.Mint:Ui.Loss;if(v<=35)a=.85f+.15f*Mathf.Sin(Time.unscaledTime*6);
  Ui.SuitAt(x-19,y-5.5f,14,0,Ui.A(v<=30?Ui.Loss:c,a));Ui.Panel(x-1,y-1,78,6,Ui.A(Ui.Night,.6f*a),3);Ui.Panel(x,y,76,4,Ui.A(Ui.Ivory,.18f*a),2);if(v>1)Ui.Panel(x,y,76*v/100,4,Ui.A(c,a),2);if(age<3||fight)Ui.Text(x+118,y-11,Mathf.CeilToInt(v).ToString(),13,Ui.A(c,a),true);
 }
 /// <summary>Colpo subito: un lampo rosso solo ai bordi.</summary>
 public static void Ouch(float k){var c=Ui.A(Ui.Blood,.5f*k);Ui.Panel(0,0,Ui.W,10*k,c,0);Ui.Panel(0,Ui.H-10*k,Ui.W,10*k,c,0);Ui.Panel(0,0,10*k,Ui.H,c,0);Ui.Panel(Ui.W-10*k,0,10*k,Ui.H,c,0);}
 public static void Curtain2(string s,string tip){Ui.Panel(0,0,Ui.W,Ui.H,new Color(.35f,.05f,.04f,.28f),0);Ui.Text(Ui.W/2-500,Ui.H*.4f,s,46,Ui.Ivory,true,TextAnchor.MiddleCenter,1000);Ui.Text(Ui.W/2-500,Ui.H*.4f+62,tip,17,Ui.Soft,true,TextAnchor.MiddleCenter,1000);}
 // ---------------------------------------------------------------- creazione dell'omino
 static void Title(float x,float y,float k=1){
  string art=Lingua.Id!="it"&&Ui.Icon("logo_"+Lingua.Id)?"logo_"+Lingua.Id:"logo";if(Ui.Icon(art)){Ui.Picture(x-12*k,y-34*k,620*k,232*k,art);return;}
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
 // ---------------------------------------------------------------- la prima cosa che si vede
 public static string Tongues(){
  if(!Ui.Cover("keyart",1,.05f))Ui.Panel(0,0,Ui.W,Ui.H,new Color(.05f,.03f,.04f,.45f),0);Ui.SideShade(0,0,Ui.W*.62f,Ui.H,.82f,false);Ui.FootShade(200,.55f);Title(70,64);string r="";float x=76,y=Mathf.Max(276,Ui.H*.33f);
  float step=Mathf.Min(66,(Ui.H-84-y)/Lingua.All.Length);for(int i=0;i<Lingua.All.Length;i++)if(Ui.Entry(x,y+i*step,420,Lingua.All[i].name,Lingua.All[i].id==Lingua.Id,42))r=Lingua.All[i].id;Ui.Text(x+2,Ui.H-56,"Lingua / Language / Idioma / Langue / Sprache",15,Ui.Soft,true);return r;
 }
 // ---------------------------------------------------------------- schermata iniziale
 static int door,listPage;static string newName="";static bool newOnline;static World marked;
 /// <summary>Riporta l'inizio alla prima schermata.</summary>
 public static void DoorReset(){door=0;listPage=0;marked=null;newName="";}
 static string Ago(long stamp){double h=(DateTimeOffset.UtcNow.ToUnixTimeSeconds()-stamp)/3600.0;return h<1?"poco fa":h<24?(int)h+(h<2?" ora fa":" ore fa"):h<48?"ieri":(int)(h/24)+" giorni fa";}
 /// <summary>Restituisce cosa fare: play:id, force:id, new:0|1:nome, code:, near:, look, quit, delete:id, rename:id:nome, leave, enter, inside, steam. Vuoto se si sta ancora scegliendo.</summary>
 public static string Doorway(string nick,List<World> worlds,bool guest,bool ready,List<Vicini.Party> near,ref string room,string error,string inside,bool looking,Func<Rect,string,int,string> field,bool steam){
  string r="";if(!Ui.Cover("keyart",1,.05f))Ui.Panel(0,0,Ui.W,Ui.H,new Color(.05f,.03f,.04f,.45f),0);Ui.SideShade(0,0,Ui.W*.62f,Ui.H,.82f,false);Ui.FootShade(200,.55f);Title(70,64);float x=76,y=Mathf.Max(276,Ui.H*.33f);const float w=640;
  void Head(string s,string sub,float h){Ui.Sheet(x,y,w,h);Ui.Text(x+36,y+24,s,32,Ui.Ivory,true,TextAnchor.MiddleLeft,w-190);if(sub!="")Ui.Block(x+37,y+72,sub,16,Ui.Soft,w-76);}
  bool Back1(){if(Ui.Button(x+w-140,y+28,104,36,"Indietro",true,null,14)){door=door==4||door==5?1:0;return true;}return false;}
  if(guest){Head("Entri nella partita di un amico",ready?"Ci siamo…":"Collegamento in corso. Ci vogliono pochi secondi.",170);if(Ui.Button(x+36,y+110,180,42,"Annulla",true,Ui.Loss,16))r="leave";}
  else if(inside!=null&&marked!=null){
   Head(inside+" è già in questa partita","Vuoi entrare nel suo gruppo? Se apri la tua copia da solo, le due partite diventano diverse: poi vale quella in cui rientrate insieme.",222);
   if(Ui.Primary(x+36,y+152,250,50,"Entra con "+inside))r="inside";if(Ui.Button(x+300,y+152,190,50,"Apri la mia copia",true,null,16))r="force:"+marked.Id;if(Ui.Button(x+504,y+152,100,50,"Lascia",true,null,15)){marked=null;r="forget";}
  }
  else if(door==0){
   float q=y;bool Line(string s,string sub=null){bool hit=Ui.Entry(x,q,400,s,false,40);if(sub!=null){Ui.Text(x+2,q+54,sub,15,Ui.Soft,true,TextAnchor.MiddleLeft,560);q+=24;}q+=62;return hit;}
   var last=worlds.Count>0?worlds[0]:null;if(last!=null&&Line(looking?"Controllo…":"Continua",last.Name+"  ·  giorno "+last.Day+(last.Online?"  ·  online":"")+"  ·  "+Ago(last.Stamp))&&!looking){marked=last;r="play:"+last.Id;}
   bool room5=worlds.Count<Worlds.Most;if(Line("Nuova partita",room5?null:"Hai già cinque partite: eliminane una per cominciarne un'altra")){if(room5){door=2;newName="";newOnline=false;}else door=1;}if(worlds.Count>0&&Line("Le mie partite",worlds.Count(z=>!z.Online)+" da solo, "+worlds.Count(z=>z.Online)+" online"))door=1;if(Line("Entra da un amico"))door=3;if(Line("Cambia aspetto"))r="look";if(Line("Esci"))r="quit";
  }
  else if(door==1){
   const int per=5;int pages=Mathf.Max(1,(worlds.Count+per-1)/per);listPage=Mathf.Clamp(listPage,0,pages-1);if(worlds.Count==0){door=0;return r;}y=Mathf.Min(y,Ui.H-560);Head("Le mie partite  ·  "+worlds.Count+" di "+Worlds.Most,"Quelle online le può riaprire chiunque di voi, anche senza chi le ha create.",520);Back1();
   for(int i=0;i<per&&listPage*per+i<worlds.Count;i++){
    var z=worlds[listPage*per+i];float q=y+122+i*70;Ui.Panel(x+28,q,w-56,62,new Color(1,.93f,.8f,.07f),14);var tone=z.Online?new Color32(170,92,230,255):(Color32)Ui.Gold;Ui.Panel(x+42,q+12,72,20,Ui.A(tone,.85f),10);Ui.Text(x+42,q+8,z.Online?"online":"da solo",12,Ui.Night,true,TextAnchor.MiddleCenter,72,false);
    Ui.Text(x+126,q+4,z.Name,19,Ui.Ivory,true,TextAnchor.MiddleLeft,260);Ui.Text(x+44,q+34,"Giorno "+z.Day+"  ·  "+Ui.Money(z.Cash)+"  ·  "+Ago(z.Stamp),14,Ui.Soft);
    if(Ui.Button(x+w-150,q+12,108,38,looking&&marked==z?"…":"Gioca",!looking,Ui.Gold,15)){marked=z;r="play:"+z.Id;}if(Ui.Button(x+w-238,q+12,80,38,"Altro",true,null,14)){marked=z;newName=z.Name;door=4;}
   }
   if(pages>1){if(Ui.Button(x+28,y+474,54,34,"‹",listPage>0))listPage--;if(Ui.Button(x+90,y+474,54,34,"›",listPage<pages-1))listPage++;}
  }
  else if(door==2){
   Head("Nuova partita","",352);Back1();Ui.Text(x+36,y+84,"Come si chiama",16,Ui.Soft,true);Ui.Panel(x+36,y+110,w-72,50,Ui.Night,12);newName=field(new Rect(x+52,y+120,w-104,30),newName,24);if(newName=="")Ui.Text(x+52,y+117,newOnline?"La banda":"Partita di "+nick,18,Ui.A(Ui.Ivory,.3f));
   float half=(w-84)/2;void Way(int i,bool on,string s,string sub){float q=x+36+i*(half+12);Ui.Panel(q,y+176,half,86,on?Ui.A(Ui.Gold,.16f):new Color(1,1,1,.06f),14);if(on)Ui.Frame(q,y+176,half,86,Ui.Gold,14,2.5f);Ui.Text(q+18,y+184,s,21,Ui.Ivory,true);Ui.Block(q+18,y+214,sub,14,Ui.Soft,half-34);if(Ui.Tap(q,y+176,half,86))newOnline=i==1;}
   Way(0,!newOnline,"Da solo","Un saldo solo, il tuo");Way(1,newOnline,"In compagnia","Fino a quattro, soldi personali e conto comune");if(Ui.Primary(x+36,y+282,w-72,50,"Inizia"))r="new:"+(newOnline?1:0)+":"+newName;
  }
  else if(door==3){
   Head("Entra da un amico",steam?"Il codice lo legge chi ospita premendo Esc.":"Steam è chiuso: aprilo e il gioco lo riconosce da solo.",360);Back1();
   Ui.Text(x+36,y+112,"Codice",16,Ui.Soft,true);Ui.Panel(x+36,y+138,220,50,Ui.Night,12);room=field(new Rect(x+52,y+148,190,30),room,5).ToUpperInvariant();if(room=="")Ui.Text(x+52,y+145,"es. K7QFM",18,Ui.A(Ui.Ivory,.3f));if(steam){if(Ui.Primary(x+270,y+138,160,50,"Entra",room.Length==5))r="code:"+room;}else if(Ui.Primary(x+270,y+138,200,50,"Apri Steam"))r="steam";
   Ui.Stripes(x+36,y+214,w-72,2,.5f);Ui.Text(x+36,y+226,"Aperte in casa tua, senza codice",15,Ui.Soft,true);if(near==null||near.Count==0)Ui.Text(x+36,y+262,"Nessuna per ora. Le partite sulla stessa rete compaiono qui da sole.",15,Ui.Soft);
   else for(int i=0;i<near.Count&&i<2;i++){var n=near[i];float q=y+254+i*46;Ui.Text(x+36,q,n.Name,17,Ui.Ivory,true,TextAnchor.MiddleLeft,300);Ui.Text(x+36,q+20,"di "+n.Host+"  ·  "+n.People+" su 4",13,Ui.Soft);if(Ui.Button(x+w-150,q,114,38,n.People<4?"Entra":"Piena",n.People<4,Ui.Mint,15))r="near:"+i;}
  }
  else if(door==4&&marked!=null){
   Head(marked.Name,"Giorno "+marked.Day+"  ·  "+Ui.Money(marked.Cash)+(marked.Online?"  ·  online":"  ·  da solo"),290);Back1();Ui.Text(x+36,y+110,"Cambia nome",16,Ui.Soft,true);Ui.Panel(x+36,y+136,360,48,Ui.Night,12);newName=field(new Rect(x+52,y+145,330,30),newName,24);if(Ui.Button(x+408,y+136,150,48,"Salva nome",newName.Trim()!=""&&newName!=marked.Name,Ui.Gold,16)){r="rename:"+marked.Id+":"+newName;door=1;}
   if(Ui.Button(x+36,y+218,220,46,"Elimina partita",true,Ui.Loss,16))door=5;
  }
  else if(door==5&&marked!=null){Head("Eliminare "+marked.Name+"?","Sparisce da questo computer e non si può recuperare."+(marked.Online?" Le copie degli amici restano.":""),200);if(Ui.Button(x+36,y+130,200,46,"Sì, elimina",true,Ui.Loss,16)){r="delete:"+marked.Id;door=1;}if(Ui.Button(x+250,y+130,160,46,"No, tienila",true,null,16))door=4;}
  else door=0;
  if(!string.IsNullOrEmpty(error)&&(guest||door==3||door==0))Ui.Text(x,Ui.H-92,error,17,Ui.Loss,true,TextAnchor.MiddleLeft,900);Ui.Text(x+2,Ui.H-56,"Giochi come "+nick,15,Ui.Soft,true,TextAnchor.MiddleLeft,400);return r;
 }
 // ---------------------------------------------------------------- pausa
 public static bool Away;
 public static int PauseMenu(int page,float fade,Sim sim,string code="",string world=""){
  var before=GUI.color;GUI.color=new Color(1,1,1,fade);Ui.Panel(0,0,Ui.W,Ui.H,new Color(.06f,.03f,.04f,.4f),0);Ui.Bow(Ui.W+4,Ui.H+4,210,.85f,-90);Ui.SideShade(0,0,Ui.W*.62f,Ui.H,.8f,false);float slide=26*(1-fade);
  float x=92-slide,y=Mathf.Max(40,Ui.H*.12f);int r=-1;Title(x-2,y,.8f);y+=212;
  var items=new (int id,string name)[]{(0,"Riprendi"),(5,"Come si gioca"),(1,"Impostazioni"),(2,"Comandi"),(3,"Torna al menu"),(4,"Esci dal gioco")};for(int i=0;i<items.Length;i++)if(Ui.Entry(x,y+i*60,340,items[i].name,page==items[i].id&&page>0,40))r=items[i].id;
  if(Away)Ui.Text(x,Ui.H-104,"In pausa da solo: non c'era nessuno al computer, e la città ha aspettato",17,Ui.Gold,true,TextAnchor.MiddleLeft,900);
  Ui.Key(x,Ui.H-64,"Esc",page==0?"Torna in città":"Indietro");
  if(page==0&&sim!=null){
   // stesso stile delle missioni: testo allineato a destra su un velo
   Ui.SideShade(Ui.W*.55f,0,Ui.W*.45f,Ui.H,.62f,true);float e=Ui.W-76+slide,q=Mathf.Max(60,Ui.H*.16f);void Row(string label,string value,Color c){Ui.Text(e-420,q,value,30,c,true,TextAnchor.MiddleRight,420);Ui.Text(e-420,q+36,label,14,Ui.Soft,true,TextAnchor.MiddleRight,420);q+=70;}
   if(world!=""){Row("partita",world,Ui.Ivory);}if(code!=""){Ui.Panel(e-270,q,270,74,new Color(.05f,.1f,.08f,.85f),14);Ui.Text(e-258,q+6,"Codice per gli amici",13,Ui.Soft,true);Ui.Text(e-258,q+24,code,code.Length>6?22:36,Ui.Mint,true);if(Ui.Button(e-92,q+20,80,36,"Copia",true,Ui.Mint,14))GUIUtility.systemCopyBuffer=code;q+=88;}
   Row(sim.Shared?"in tasca tua":"i tuoi soldi",Ui.Money(sim.Cash),Ui.Ivory);if(sim.Shared)Row("sul conto comune",Ui.Money(sim.Bank),Ui.Mint);Row("all'ora",Ui.Money(Mathf.RoundToInt(sim.Rate())),Ui.Mint);Row("mani vinte",sim.Done("won").ToString(),Ui.Gold);Row("sospetto",Mathf.RoundToInt(sim.Heat*100)+"%",sim.Heat>.6f?Ui.Loss:Ui.Ivory);
   var m=sim.Current;q+=18;Ui.Diamond(e-7,q+17,7,Ui.Gold);Ui.Text(e-500,q,m!=null?m.Title:"Siete il banco",22,Ui.Gold,true,TextAnchor.MiddleRight,478);Ui.Text(e-600,q+32,m!=null?m.Task:"La città è vostra.",17,Ui.Ivory,true,TextAnchor.MiddleRight,600);if(m!=null&&m.Need>1){Ui.Bar(e-190,q+68,190,5,m.Progress(sim)/(float)m.Need,Ui.Gold);Ui.Text(e-360,q+56,m.Progress(sim)+" / "+m.Need,14,Ui.Soft,true,TextAnchor.MiddleRight,158);}
  }
  GUI.color=before;return r;
 }
 public static float Slider(float x,float y,float w,string label,string value,float u){
  Ui.Text(x,y,label,18,Ui.Ivory,true);Ui.Text(x,y,value,17,Ui.Gold,true,TextAnchor.MiddleRight,w);Ui.Bar(x,y+38,w,7,u,Ui.Gold);Ui.Panel(x+w*u-11,y+30.5f,22,22,Ui.Ivory,11);
  var ev=Event.current;if((ev.type==EventType.MouseDown||ev.type==EventType.MouseDrag)&&Ui.Hover(x-12,y+22,w+24,36)){u=Mathf.Clamp01((ev.mousePosition.x-x)/w);ev.Use();}if(Pad.Active&&Pad.Holding&&ev.type==EventType.Repaint&&Ui.Hover(x-12,y+22,w+24,36))u=Mathf.Clamp01((Pad.Point.x-x)/w);return u;
 }
 static bool padPage;
 public static void Controls(float x,float y){
  if(Ui.Chip(x,y-8,190,36,"Tastiera e mouse",!padPage))padPage=false;if(Ui.Chip(x+200,y-8,150,36,"Controller",padPage))padPage=true;y+=42;
  if(padPage){
   var pads=new (string,string)[]{("Levetta","Muoviti, e sposta la freccia nei menu"),("X","Interagisci"),("A","Salta, e clic nei menu"),("B","Abbassati, e torna indietro"),("Y","Telefono"),("RT","Pugno, tira, acceleratore"),("LT","Guardia, freno"),("LB","Prepara il trucco"),("RB","Eseguilo sul verde"),("L3","Corri"),("R3","Prima o terza persona"),("Croce","Scegli e usa un oggetto: lati e giù"),("Su","Parla con chi è vicino"),("Select","Mappa"),("Start","Pausa")};
   bool was=Pad.Active;for(int i=0;i<pads.Length;i++){float px=x+i/8*330,py=y+i%8*50;string s=pads[i].Item1;float k=Mathf.Max(26,16+s.Length*9);Ui.Panel(px-2,py-2,k+4,33,Ui.Night,8);Ui.Panel(px,py,k,25,Ui.Ivory,6);Ui.Text(px,py,s,14,Ui.Night,true,TextAnchor.MiddleCenter,k,false);Ui.Text(px+k+11,py-1,pads[i].Item2,15,Ui.Ivory,true,TextAnchor.MiddleLeft,310-k);}return;
  }
  var all=Tasti.All;for(int i=0;i<all.Length;i++){
   var a=all[i];float px=x+i/8*330,py=y+i%8*46;bool wait=Tasti.Waiting==a;Ui.Text(px+104,py+6,a.Name,16,wait?Ui.Gold:Ui.Ivory,true,TextAnchor.MiddleLeft,214);if(Ui.Chip(px,py,94,36,wait?"Premi…":Tasti.Label(a),wait))Tasti.Ask(a);}
  float q=y+6*46;Ui.Key(x+330,q+4,"SX","Pugno, o tira");Ui.Key(x+330,q+48,"DX","Guardia, o solleva");Ui.Text(x,y+8*46+4,"1-9 usa un oggetto  ·  Esc pausa",15,Ui.Soft,true);if(Tasti.Changed&&Ui.Button(x+330,y+8*46-2,200,36,"Torna ai tasti di serie",true,Ui.Gold,14))Tasti.Reset();
 }

}
}
