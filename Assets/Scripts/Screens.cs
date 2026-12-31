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
 /// <summary>Cassa: niente riquadri, la mazzetta e la cifra sopra un velo.</summary>
 public static void Purse(float shown,int delta,float age,float heat,int loot){
  Ui.Veil(-190,-150,720,400,.74f);float pulse=Mathf.Clamp01(1-age*2);var tone=delta>=0?Ui.Mint:Ui.Loss;string cash=Ui.Money(Mathf.RoundToInt(shown));float w=Ui.Measure(cash,54,true);
  Ui.Slab(0,24,20,48,Ui.Gold);Ui.Slab(24,24,6,48,Ui.Blood);Ui.Text(48,12-pulse*3,cash,54,Color.Lerp(Ui.Ivory,tone,pulse),true,TextAnchor.MiddleLeft,600);
  if(age<2.2f&&delta!=0){float a=Mathf.Clamp01((2.2f-age)*2);Ui.Text(66+w,26-age*9,(delta>0?"+":"−")+Ui.Money(Mathf.Abs(delta)),28,Ui.A(tone,a),true);}
  // sospetto: cinque tacche oblique, come dita di chi conta i giorni
  int level=Mathf.Min(4,(int)(heat*5));var c=level>=3?Ui.Loss:level==2?Ui.Amber:Ui.Ivory;for(int i=0;i<5;i++){float part=Mathf.Clamp01(heat*5-i);Ui.Slab(48+i*19,84,11,16,Ui.A(Ui.Ivory,.16f),-.35f);if(part>.03f)Ui.Slab(48+i*19,84+16*(1-part),11,16*part,c,-.35f);}
  Ui.Text(150,79,mood[level],15,level==0?Ui.Soft:c,true);if(loot>0){Ui.Picture(262,76,28,28,"loot");Ui.Text(294,79,Ui.Money(loot),16,Ui.Amber,true);}
 }
 /// <summary>Giorno: quadrante con sole o luna che percorre le 24 ore.</summary>
 public static void Clock(int day,float minute,string sky,bool night,string online){
  Ui.Veil(Ui.W-470,-160,680,400,.66f);string time=((int)minute/60).ToString("00")+":"+((int)minute/10%6)+"0";Ui.Slab(Ui.W-14,24,20,48,night?new Color32(120,136,206,255):Ui.Gold);
  Ui.Text(Ui.W-460,14,time,46,Ui.Ivory,true,TextAnchor.MiddleRight,428);Ui.Text(Ui.W-460,68,(Week[(day-1)%7]+" "+day+"  /  "+sky).ToUpperInvariant(),14,Ui.Soft,true,TextAnchor.MiddleRight,428);
  // la giornata che passa: un filo che si riempie
  Ui.Bar(Ui.W-182,93,150,3,minute/1440,night?new Color32(150,168,232,255):Ui.Gold);if(!string.IsNullOrEmpty(online))Ui.Text(Ui.W-460,99,online,14,Ui.Mint,true,TextAnchor.MiddleRight,428);
 }
/// <summary>In alto a destra: la missione principale, poi le secondarie con la loro ricompensa.</summary>
 public static void Task(Mission m,int progress,List<(int index,Mission quest)> sides,Sim sim){
  float r=Ui.W-32,y=136;string N(int v)=>v.ToString("N0",System.Globalization.CultureInfo.InvariantCulture).Replace(',','.');
  if(m!=null){Ui.Veil(Ui.W-430,y-60,620,250,.55f);Ui.Text(r-420,y-4,m.Title,26,Ui.Gold,true,TextAnchor.MiddleRight,420);Ui.Text(r-520,y+30,m.Task,17,Ui.Ivory,true,TextAnchor.MiddleRight,520);y+=60;
   if(m.Need>1){Ui.Bar(r-150,y+3,150,6,progress/(float)m.Need,Ui.Gold);Ui.Text(r-330,y-11,N(progress)+" / "+N(m.Need),15,Ui.Soft,true,TextAnchor.MiddleRight,168);y+=16;}y+=12;}
  if(sides==null)return;foreach(var (_,q) in sides){int p=q.Progress(sim);string s=q.Task+(q.Need>1?"  "+N(p)+"/"+N(q.Need):""),win="+"+Ui.Money(q.Reward);float w=Ui.Measure(win,14,true);Ui.Text(r-w,y,win,14,Ui.Mint,true,TextAnchor.MiddleLeft,w+4);Ui.Text(r-540-w,y,s,15,Ui.A(Ui.Ivory,.86f),false,TextAnchor.MiddleRight,528);y+=26;}
 }
 public static void Errand(string text,float part){var c=(Color)new Color32(96,214,232,255);Ui.Diamond(42,132,6,c);Ui.Text(60,116,text,18,c,true);if(part<1)Ui.Bar(60,148,190,5,part,part<.25f?Ui.Loss:c);}
 /// <summary>Livello ed esperienza, sotto la barra oggetti.</summary>
 public static void Growth(Sim sim,float age){
  float w=417,x=Ui.W/2-w/2,y=Ui.H-14;int l=sim.Level;float a=Sim.Need(l),b=Sim.Need(l+1);Ui.Bar(x,y,w,5,(sim.Xp-a)/(b-a),Ui.Gold);Ui.Panel(x-46,y-15,38,26,Ui.Ink,13);Ui.Text(x-46,y-17,l.ToString(),16,Ui.Gold,true,TextAnchor.MiddleCenter,38);
  if(sim.Points>0)Ui.Text(x+w+12,y-15,sim.Points+(sim.Points>1?" talenti":" talento")+" da scegliere",14,Ui.Gold,true);
  if(age<3.4f){float k=Mathf.Clamp01(age*4)*Mathf.Clamp01((3.4f-age)*2);Ui.Veil(Ui.W/2-360,Ui.H*.56f,720,240,.7f*k);Ui.Text(Ui.W/2-400,Ui.H*.62f,"Livello "+l,40,Ui.A(Ui.Gold,k),true,TextAnchor.MiddleCenter,800);Ui.Text(Ui.W/2-400,Ui.H*.62f+52,sim.Title,20,Ui.A(Ui.Ivory,k),true,TextAnchor.MiddleCenter,800);}
 }
 /// <summary>Titoli di coda della storia, poi si continua a giocare.</summary>
 public static void Finale(Sim s,float age){
  float a=Mathf.Clamp01(age*.7f)*Mathf.Clamp01((22-age)*.8f);Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.03f,.05f,.93f*a),0);float c=Ui.W/2-500;
  void Say(float at,float y,string t,int size,Color tone,bool strong=true){float k=Mathf.Clamp01((age-at)*.9f)*a;Ui.Text(c,y,t,size,Ui.A(tone,k),strong,TextAnchor.MiddleCenter,1000);}
  Say(1,Ui.H*.2f,"Siete il banco",74,Ui.Ivory);Say(3,Ui.H*.2f+104,"Il Barone posa le chiavi del Royal sul tavolo dello zio e, per la prima volta, perde sorridendo.",19,Ui.Soft);
  Say(6,Ui.H*.46f,s.Day+(s.Day==1?" giorno   ·":" giorni   ·")+"    "+s.Done("won")+" mani vinte   ·   "+Ui.Money(s.Earned)+" incassati",24,Ui.Gold);Say(8,Ui.H*.46f+44,s.Done("can")+" lattine raccolte, "+s.Done("coffee")+" caffè, "+s.Done("caught")+" figuracce",18,Ui.Soft);
  Say(11,Ui.H*.66f,"«Te l'avevo detto che gocciolava.»",24,Ui.Ivory);Say(11.6f,Ui.H*.66f+40,"Zia Rosa",16,Ui.Soft);Say(15,Ui.H*.84f,"La città resta aperta. Buon divertimento.",18,Ui.Gold);
 }
 static readonly Dictionary<string,string> items=new Dictionary<string,string>{{"cups","Kit del banco"},{"skate","Skateboard"},{"crowbar","Piede di porco"},{"cutter","Tagliavetro"},{"loot","Refurtiva"},{"key","Garage"},{"kit","Kit di pronto soccorso"}};
 public static string ItemName(string id)=>items.TryGetValue(id,out var s)?s:Shelves.Find(id)?.Name??id;
 /// <summary>Barra oggetti in basso al centro: solo quello che si possiede, col tasto da premere.</summary>
 public static void Belt(Sim sim,int selected,float age){
  var own=sim.Belt;int n=Mathf.Min(9,own.Count);if(n==0)return;const float d=52,gap=12;float x=Ui.W/2-(n*d+(n-1)*gap)/2,y=Ui.H-d-32;Ui.Veil(x-130,y-60,n*(d+gap)+260,d+190,.5f);
  for(int i=0;i<n;i++){
   string id=own[i];int held=sim.Held(id);float q=x+i*(d+gap);bool on=i==selected&&age<2.4f;float up=on?9:0;Ui.Slab(q,y-up,d,d,new Color(.05f,.04f,.05f,on?.78f:.5f),-.12f);if(on)Ui.Rim(q-2,y-up-2,d+4,d+4,Ui.Gold,2,-.12f);else Ui.Slab(q-3,y-up+d-2,d,2,Ui.A(Ui.Ivory,.3f),0);
   bool deck=id=="skate";Ui.Picture(q+(deck?-12:4),y-up+(deck?-12:3),deck?d+24:d-8,deck?d+24:d-8,deck?"Skateboard":id,on?1:.94f);Ui.Text(q+3,y-up-13,(i+1).ToString(),15,on?Ui.Gold:Ui.Ivory,true,TextAnchor.MiddleLeft,20);
   if(held>1)Ui.Text(q+d-32,y-up+d-24,"×"+held,15,Ui.Ivory,true,TextAnchor.MiddleRight,28);
  }
  if(selected>=0&&selected<n&&age<2.4f)Ui.Text(Ui.W/2-200,y-54,ItemName(own[selected]),24,Ui.A(Ui.Ivory,Mathf.Clamp01((2.4f-age)*3)),true,TextAnchor.MiddleCenter,400);
 }
 public static void Prompt(string key,string text,float lift=0){float w=Ui.Measure(text,20,true)+62,y=Ui.H-190-lift,x=Ui.W/2-w/2;Ui.Slab(x,y,w,40,new Color(.04f,.03f,.045f,.82f));Ui.Slab(x-4,y+38,w,2,Ui.Gold,0);Ui.Cap(x+13,y+7,key);Ui.Text(x+49,y+5,text,20,Ui.Ivory,true);}
 public static void Toast(string text,float age){
  float k=1-Mathf.Pow(1-Mathf.Clamp01(age*4.5f),3),a=Mathf.Clamp01((4.8f-age)*3),w=Ui.Measure(text,20,true)+56,x=(Ui.W-w)/2-70*(1-k),y=132;if(a*k<=0)return;Ui.Slab(x+5,y+6,w*k,40,Ui.A(Ui.Gold,a));Ui.Slab(x,y,w*k,40,new Color(.05f,.035f,.05f,.94f*a));if(k>.6f)Ui.Text(x,y+5,text,20,Ui.A(Ui.Ivory,a*(k-.6f)*2.5f),true,TextAnchor.MiddleCenter,w);
 }
 public static readonly Dictionary<string,Color> Faces=new Dictionary<string,Color>{{Tale.Rosa,new Color32(214,92,106,255)},{Tale.Bruni,new Color32(74,118,190,255)},{Tale.Baron,new Color32(122,74,168,255)},{Tale.Gino,new Color32(206,138,52,255)},{Tale.Nives,new Color32(52,152,142,255)}};
 public static void Avatar(float x,float y,float d,string who,string role=null){
  Ui.Panel(x,y,d,d,Faces.TryGetValue(who,out var c)?c:role!=null?(Color)new Color32(74,88,124,255):Ui.Gold,d/2);string key="face_"+(who==Tale.Rosa?"rosa":who==Tale.Bruni?"bruni":who==Tale.Baron?"barone":who==Tale.Gino?"gino":who==Tale.Nives?"nives":who==Tale.Tano?"tano":role!=null?role.ToLowerInvariant():"rosa");
  Ui.Picture(x+d*.04f,y+d*.02f,d*.92f,d*.92f,key);Ui.Frame(x,y,d,d,Ui.A(Ui.Ivory,.55f),d/2,1.5f);
 }
 /// <summary>Messaggio in arrivo, in alto al centro.</summary>
 public static void Incoming(string who,string text,float age,bool phone=true){
  float k=1-Mathf.Pow(1-Mathf.Clamp01(age*3),3),a=Mathf.Clamp01((8-age)*2);if(a*k<=0)return;const float w=540;float x=Ui.W/2-w/2,y=20-120*(1-k);string cut=text.Length>112?text.Substring(0,text.LastIndexOf(' ',109))+"…":text;var tone=Faces.TryGetValue(who,out var f)?f:Ui.Gold;
  Ui.Slab(x+7,y+8,w,88,Ui.A(tone,.95f*a));Ui.Slab(x,y,w,88,new Color(.045f,.035f,.05f,.93f*a));Avatar(x+22,y+13,62,who);Ui.Text(x+102,y+4,who,24,Ui.A(tone,a),true);if(phone)Ui.Cap(x+w-46,y+10,"T",22);Ui.Block(x+102,y+37,cut,15,Ui.A(Ui.Ivory,a),w-128);
 }
 public static void Curtain(string big,string small,float age){
  // una lama rossa taglia lo schermo, il titolo entra dal lato opposto
  float k=1-Mathf.Pow(1-Mathf.Clamp01(age*2.6f),4),o=Mathf.Clamp01((age-3.5f)*2.4f),a=1-o;if(a<=0)return;float y=Ui.H*.33f,w=Ui.W+300,x=-150-w*(1-k)+w*o*o,q=Ui.W/2-700+500*(1-k)-600*o*o;
  Ui.Slab(x,y,w,130,new Color(.045f,.03f,.045f,.93f));Ui.Slab(x,y-6,w,4,Ui.Gold);Ui.Slab(x,y+132,w,4,Ui.Gold);Ui.Slab(x+60,y+140,w,2,Ui.Blood);for(int i=0;i<4;i++)Ui.SuitAt(Ui.W-330+i*66+400*(1-k),y+38,54,i,Ui.A(Ui.Ivory,.07f));
  Ui.Text(q,y+4,"Missione compiuta",24,Ui.Gold,true,TextAnchor.MiddleCenter,1400);Ui.Text(q,y+32,big,70,Ui.Ivory,true,TextAnchor.MiddleCenter,1400);
  if(small!=""){float s=Mathf.Clamp01((age-.55f)*5);Ui.Slab(Ui.W/2-110,y+158,220,48,new Color(.04f,.03f,.045f,.94f*s*a));Ui.Text(Ui.W/2-200,y+161,small,34,Ui.A(Ui.Mint,s*a),true,TextAnchor.MiddleCenter,400);}
 }
 public static void Curtain2(string s,float a){Ui.Panel(0,0,Ui.W,Ui.H,new Color(.35f,.05f,.04f,.28f),0);Ui.Text(Ui.W/2-500,Ui.H*.4f,s,46,Ui.Ivory,true,TextAnchor.MiddleCenter,1000);Ui.Text(Ui.W/2-500,Ui.H*.4f+62,"Guarda a destra, a sinistra e ancora a destra",17,Ui.Soft,true,TextAnchor.MiddleCenter,1000);}
 // ---------------------------------------------------------------- creazione dell'omino
 static void Title(float x,float y,float k=1){
  float w=Ui.Measure("HUSTLE",(int)(118*k),true);Ui.Slab(x-90,y+104*k,w+128*k,9*k,Ui.Blood);Ui.Slab(x+w+44*k,y+104*k,16*k,9*k,Ui.Gold);Ui.Text(x,y-6*k,"HUSTLE",(int)(118*k),Ui.Ivory,true,TextAnchor.MiddleLeft,900);
  Ui.Text(x+4*k,y+124*k,"Parti da zero. Diventi il banco.",(int)(24*k)<24?18:(int)(24*k),Ui.Gold,true,TextAnchor.MiddleLeft,700);
 }
 static readonly string[] tabs={"Volto","Capelli","Vestiti","Stoffa","Dettagli"};
 /// <summary>Restituisce 1 per proseguire, 2 per un aspetto a caso.</summary>
 public static int Wardrobe(ref Look look,ref string nick,ref int tab,Func<Rect,string,int,string> field,out bool changed){
  int result=0;bool diff=false;const float w=580;float x=Ui.W-w-54,h=Mathf.Min(Ui.H-60,800),y=(Ui.H-h)/2;
  Ui.SideShade(0,0,Ui.W*.5f,Ui.H,.55f,false);Title(64,46);
  Ui.Text(66,Ui.H-150,nick==""?"Senza nome":nick,40,Ui.Ivory,true);Ui.Text(68,Ui.H-98,"Trascina per girare il personaggio",15,Ui.Soft);
  Ui.Sheet(x,y,w,h,28);float px=x+32,pw=w-64,cy=y+26;
  Ui.Text(px,cy,"Il tuo omino",28,Ui.Ivory,true);if(Ui.Button(px+pw-138,cy+3,138,36,"A caso",true,Ui.Gold,15))result=2;cy+=62;
  Ui.Panel(px,cy,pw,46,Ui.Lift,14);Ui.Text(px+18,cy+10,"Nome",15,Ui.Soft,true);nick=field(new Rect(px+82,cy+8,pw-100,30),nick,14);cy+=64;
  for(int i=0;i<tabs.Length;i++)if(Ui.Chip(px+i*(pw/tabs.Length),cy,pw/tabs.Length-6,38,tabs[i],tab==i))tab=i;cy+=62;
  void Colors(string label,string[] set,ref int v){Ui.Over(px,cy-6,label);cy+=22;int per=10;for(int i=0;i<set.Length;i++)if(Ui.Swatch(px+3+i%per*48,cy+i/per*50,34,Look.Tone(set[i]),v==i)){v=i;diff=true;}cy+=50*((set.Length-1)/per+1)+12;}
  void Choices(string label,string[] set,ref int v,int per,int locked=-1,int shut=-1){
   Ui.Over(px,cy-6,label);cy+=20;float cw=pw/per;for(int i=0;i<set.Length;i++){float cx=px+i%per*cw,q=cy+i/per*44;
    if((i==locked||i==shut)&&v!=i){Ui.Panel(cx,q,cw-8,36,new Color(1,1,1,.03f),13);Ui.Text(cx,q+6,set[i]+"  $",14,Ui.A(Ui.Ivory,.3f),true,TextAnchor.MiddleCenter,cw-8,false);continue;}
    if(Ui.Chip(cx,q,cw-8,36,set[i],v==i)){v=i;diff=true;}}cy+=44*((set.Length-1)/per+1)+14;}
  switch(tab){
   case 0:Colors("Carnagione",Look.Skins,ref look.skin);Choices("Corporatura",Look.Sexes,ref look.sex,3);if(look.sex==0)Choices("Barba e baffi",Look.Faces,ref look.face,3);break;
   case 1:Choices("Taglio o cappello",Look.HairNames,ref look.hair,4);Colors("Colore",Look.Shades,ref look.shade);break;
   case 2:Choices("Capo",Look.Styles,ref look.style,4,2,7);Colors("Sopra",Look.Tops,ref look.top);Colors("Sotto",Look.Bottoms,ref look.pants);break;
   case 3:Choices("Collo",Look.Necks,ref look.neck,4,7);Choices("Disegno",Look.Cloths,ref look.cloth,4);{int v=look.tone-1;Colors("Colore di collo, disegno e finiture",Look.Tops,ref v);if(v!=look.tone-1)look.tone=v+1;}if(look.tone>0&&Ui.Chip(px,cy-6,200,34,"Come il capo",false)){look.tone=0;diff=true;}break;
   default:Choices("Tocco finale",Look.Extras,ref look.extra,4);Colors("Scarpe",Look.Shoes,ref look.shoe);Ui.Block(px,cy,"Il completo, il cappotto e la pelliccia si comprano in città, da Eleganza sul Corso.",15,Ui.Soft,pw);break;
  }
  if(Ui.Primary(px,y+h-82,pw,54,"Avanti",true,21))result=1;changed=diff;return result;
 }
 /// <summary>1 continua, 2 nuova, 3 ospita, 4 entra, 5 inizia, 6 lascia, 7 indietro, 8 esci.</summary>
 public static int Doorway(string nick,string save,bool online,bool guest,bool ready,string label,string own,List<string> names,ref string address,ref string room,string error,Func<Rect,string,int,string> field,string code=null,bool steam=false){
  int r=0;Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.035f,.06f,.45f),0);Ui.SideShade(0,0,Ui.W*.7f,Ui.H,.5f,false);Title(64,46);
  float y=Mathf.Max(230,Ui.H*.3f),x=66,cw=Mathf.Min(384,(Ui.W-132-48)/3),ch=430;
  if(!online){
   bool has=save!=null;
   void Head(float cx,string icon,string title,string text,bool on){bool over=Ui.Hover(cx,y,cw,ch)&&on;Ui.Sheet(cx,y,cw,ch,26);Ui.Slab(cx+cw/2-92,y+44,184,96,new Color(1,1,1,over?.09f:.05f));if(over){Ui.Rim(cx+cw/2-92,y+44,184,96,Ui.Gold);Ui.Frame(cx,y,cw,ch,Ui.A(Ui.Gold,.55f),2,1.5f);}Ui.Picture(cx+cw/2-70,y+30,140,120,icon,on?1:.25f);Ui.Text(cx,y+158,title,36,on?Ui.Ivory:Ui.Soft,true,TextAnchor.MiddleCenter,cw);Ui.Block(cx+34,y+218,text,16,Ui.Soft,cw-68);}
   Head(x,"cash","Continua",has?save:"Nessun salvataggio. La prima partita si salva da sola.",has);if(Ui.Primary(x+30,y+ch-80,cw-60,52,"Riprendi",has))r=1;
   float x2=x+cw+24;Head(x2,"cups","Nuova partita",has?"Si riparte dalla grotta con zero dollari. Il salvataggio attuale viene sostituito.":"Una grotta che gocciola, un tavolino pieghevole e zero dollari in tasca.",true);if(has?Ui.Button(x2+30,y+ch-80,cw-60,52,"Ricomincia",true,Ui.Gold,19):Ui.Primary(x2+30,y+ch-80,cw-60,52,"Comincia"))r=2;
   float x3=x2+cw+24;Head(x3,"key","In compagnia",steam?"Fino a quattro via Internet. Chi ospita detta il codice, gli altri lo scrivono qui.":"Steam è chiuso. Aprilo: il gioco lo riconosce da solo in pochi secondi.",true);float cx3=x3+30,cwid=cw-60;
   if(steam){if(Ui.Button(cx3,y+286,cwid,44,"Ospita la partita",true,Ui.Mint,17))r=3;}else if(Ui.Button(cx3,y+286,cwid,44,"Apri Steam",true,Ui.Gold,17))r=9;
   Ui.Text(cx3,y+338,"CODICE STANZA",12,steam?Ui.Gold:Ui.Soft,true);Ui.Panel(cx3,y+358,cwid-92,46,new Color(1,1,1,steam?.1f:.04f),10);Ui.Frame(cx3,y+358,cwid-92,46,Ui.A(steam?Ui.Gold:Ui.Ivory,steam?.6f:.12f),10,1.2f);room=field(new Rect(cx3+16,y+366,cwid-124,30),room,5).ToUpperInvariant();if(room=="")Ui.Text(cx3+16,y+363,"es. K7QFM",18,Ui.A(Ui.Ivory,.3f));if(Ui.Button(cx3+cwid-82,y+358,82,46,"Entra",steam&&room.Length==5,Ui.Gold,16))r=4;
   // senza Steam resta la rete di casa
   float ly=y+ch+16;Ui.Text(cx3,ly+6,"Stessa rete, senza Steam",14,Ui.Soft,true);Ui.Panel(cx3,ly+34,cwid-190,38,new Color(1,1,1,.05f),10);address=field(new Rect(cx3+12,ly+40,cwid-210,26),address,40);if(Ui.Button(cx3+cwid-182,ly+34,82,38,"Entra",true,null,14))r=10;if(Ui.Button(cx3+cwid-92,ly+34,92,38,"Ospita",true,null,14))r=3;
  }else{
   const float w=620;Ui.Sheet(x,y,w,ch,26);Ui.Text(x+36,y+26,guest?"In arrivo da un amico":"La tua banda",28,Ui.Ivory,true);Ui.Text(x+36,y+68,label,16,Ui.Mint,true);float q=y+116;
   for(int i=0;i<4;i++){bool on=i<names.Count;Ui.Panel(x+36,q,w-72,46,on?Ui.Lift:new Color(1,1,1,.02f),14);if(on)Ui.Panel(x+48,q+13,20,20,Ui.Gold,10);Ui.Text(x+82,q+10,on?names[i]:"Posto libero",17,on?Ui.Ivory:Ui.A(Ui.Ivory,.3f),on);q+=54;}
   if(!string.IsNullOrEmpty(code)){Ui.Panel(x+w-226,y+22,190,72,new Color(1,1,1,.06f),12);Ui.Text(x+w-226,y+28,"CODICE STANZA",12,Ui.Soft,true,TextAnchor.MiddleCenter,190);Ui.Text(x+w-226,y+46,code,34,Ui.Gold,true,TextAnchor.MiddleCenter,190);}else if(!guest)Ui.Text(x+36,y+ch-96,"Indirizzo, sulla stessa rete:  "+own,16,Ui.Soft);if(Ui.Primary(x+36,y+ch-66,330,48,guest?"Entra in città":"Inizia",!guest||ready))r=5;if(Ui.Button(x+382,y+ch-66,202,48,"Lascia",true,Ui.Loss,16))r=6;
  }
  if(error!=null)Ui.Text(x,y+ch+20,error,17,Ui.Loss,true,TextAnchor.MiddleLeft,900);
  if(Ui.Button(66,Ui.H-76,170,44,"Cambia aspetto"))r=7;if(Ui.Button(250,Ui.H-76,110,44,"Esci",true,Ui.Loss))r=8;Ui.Text(Ui.W-466,Ui.H-70,nick,22,Ui.Ivory,true,TextAnchor.MiddleRight,400);return r;
 }
 // ---------------------------------------------------------------- pausa
 public static int PauseMenu(int page,float fade,Sim sim){
  var before=GUI.color;GUI.color=new Color(1,1,1,fade);Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.03f,.06f,.34f),0);Ui.SideShade(0,0,Ui.W*.62f,Ui.H,.8f,false);float slide=26*(1-fade);
  float x=92-slide,y=Mathf.Max(40,Ui.H*.12f);int r=-1;Title(x-2,y,.72f);y+=196;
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
  var keys=new (string,string)[]{("WASD","Muoviti"),("Shift","Corri"),("Spazio","Salta, o termina il giro"),("Ctrl","Abbassati"),("E","Interagisci"),("1-9","Usa, mangia o bevi"),("T","Telefono"),("M","Mappa"),("V","Prima o terza persona"),("SX","Trascina un bicchiere"),("DX","Sollevalo"),("Q","Prepara il trucco"),("F","Eseguilo sul verde"),("A / D","Abbassa o alza la puntata"),("Esc","Pausa")};
  for(int i=0;i<keys.Length;i++)Ui.Key(x+i/8*330,y+i%8*48,keys[i].Item1,keys[i].Item2);
 }
}
}
