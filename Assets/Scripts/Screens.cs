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
  Ui.Veil(-190,-150,720,400,.7f);
  float pulse=Mathf.Clamp01(1-age*2);var tone=delta>=0?Ui.Mint:Ui.Loss;float grow=pulse*4;
  Ui.Picture(24-grow/2,18-grow/2,76+grow,62+grow,"cash");string cash=Ui.Money(Mathf.RoundToInt(shown));
  Ui.Text(110,18,cash,46,Color.Lerp(Ui.Ivory,tone,pulse),true,TextAnchor.MiddleLeft,500);
  if(age<2.2f&&delta!=0){float a=Mathf.Clamp01((2.2f-age)*2);Ui.Text(124+Ui.Measure(cash,46,true),28-age*7,(delta>0?"+":"−")+Ui.Money(Mathf.Abs(delta)),25,Ui.A(tone,a),true);}
  int level=Mathf.Min(4,(int)(heat*5));var c=level>=3?Ui.Loss:level==2?Ui.Amber:Ui.Mint;
  for(int i=0;i<5;i++){float part=Mathf.Clamp01(heat*5-i);Ui.Panel(113+i*30,80,26,6,Ui.A(Ui.Ivory,.17f),3);if(part>.03f)Ui.Panel(113+i*30,80,26*part,6,c,3);}
  Ui.Text(272,70,mood[level],14,level==0?Ui.Soft:c,true);
  if(loot>0){Ui.Picture(388,62,28,28,"loot");Ui.Text(420,69,Ui.Money(loot),15,Ui.Amber,true);}
 }
 /// <summary>Giorno: quadrante con sole o luna che percorre le 24 ore.</summary>
 public static void Clock(int day,float minute,string sky,bool night,string online){
  Ui.Veil(Ui.W-470,-160,680,400,.66f);float cx=Ui.W-62,cy=60,turn=minute/1440;
  Ui.Ring(cx,cy,37,turn,night?new Color32(150,168,232,255):Ui.Gold,36,4);
  if(night){Ui.Panel(cx-15,cy-15,30,30,new Color32(222,230,255,255),15);Ui.Panel(cx-7,cy-18,27,27,new Color32(22,26,48,255),14);}
  else{var old=GUI.matrix;for(int i=0;i<8;i++){GUI.matrix=old*Matrix4x4.TRS(new Vector3(cx,cy,0),Quaternion.Euler(0,0,i*45+minute*.2f),Vector3.one);Ui.Panel(-1.8f,-22,3.6f,7,Ui.Gold,2);}GUI.matrix=old;Ui.Panel(cx-11,cy-11,22,22,Ui.Gold,11);}
  string time=((int)minute/60).ToString("00")+":"+((int)minute/10%6)+"0";
  Ui.Text(Ui.W-420,20,time,36,Ui.Ivory,true,TextAnchor.MiddleRight,305);Ui.Text(Ui.W-420,63,Week[(day-1)%7]+" "+day+"  ·  "+sky,15,Ui.Soft,true,TextAnchor.MiddleRight,305);
  if(!string.IsNullOrEmpty(online))Ui.Text(Ui.W-420,88,online,14,Ui.Mint,true,TextAnchor.MiddleRight,305);
 }
/// <summary>In alto a destra: la missione principale, poi le secondarie con la loro ricompensa.</summary>
 public static void Task(Mission m,int progress,List<(int index,Mission quest)> sides,Sim sim){
  float r=Ui.W-26,y=126;string N(int v)=>v.ToString("N0",System.Globalization.CultureInfo.InvariantCulture).Replace(',','.');
  if(m!=null){Ui.Veil(Ui.W-430,y-60,620,250,.5f);Ui.Diamond(r-7,y+17,7,Ui.Gold);Ui.Text(r-420,y,m.Title,20,Ui.Gold,true,TextAnchor.MiddleRight,398);Ui.Text(r-520,y+28,m.Task,16,Ui.Ivory,true,TextAnchor.MiddleRight,520);y+=60;
   if(m.Need>1){Ui.Bar(r-150,y+2,150,5,progress/(float)m.Need,Ui.Gold);Ui.Text(r-320,y-12,N(progress)+" / "+N(m.Need),14,Ui.Soft,true,TextAnchor.MiddleRight,160);y+=16;}y+=8;}
  if(sides==null)return;foreach(var (_,q) in sides){int p=q.Progress(sim);Ui.Diamond(r-6,y+13,4.5f,Ui.Mint);string s=q.Task+(q.Need>1?"  "+N(p)+"/"+N(q.Need):"");Ui.Text(r-520,y,s,14,Ui.A(Ui.Ivory,.82f),false,TextAnchor.MiddleRight,502);y+=23;Ui.Text(r-520,y-3,"+"+Ui.Money(q.Reward),12,Ui.Mint,true,TextAnchor.MiddleRight,502);y+=20;}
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
 public static readonly string[] SlotNames={"Kit del banco","Caffè da asporto","Skateboard","Piede di porco","Tagliavetro","Refurtiva","Garage"};
 /// <summary>Barra oggetti in basso al centro.</summary>
 public static void Belt(Sim sim,int selected,float age){
  const float d=62,gap=8;int n=0;foreach(var s in Sim.Slots)if(sim.Held(s)>0)n++;float x=Ui.W/2-(n*d+(n-1)*gap)/2,y=Ui.H-d-26;int k=0;
  for(int i=0;i<Sim.Slots.Length;i++){
   int held=sim.Held(Sim.Slots[i]);if(held==0)continue;float q=x+k++*(d+gap);bool on=i==selected&&age<2.4f;float up=on?7:0;
   Ui.Panel(q,y-up+4,d,d,new Color(0,0,0,.3f),18);Ui.Panel(q,y-up,d,d,on?(Color)new Color32(92,78,150,255):Ui.Ink,18);if(on)Ui.Frame(q,y-up,d,d,Ui.Gold,18,3);
   Ui.Picture(q+9,y-up+8,d-18,d-18,Sim.Slots[i]=="skate"?"Skateboard":Sim.Slots[i]);Ui.Panel(q-3,y-up-5,22,22,Ui.Ivory,8);Ui.Text(q-3,y-up-6,(i+1).ToString(),14,Ui.Night,true,TextAnchor.MiddleCenter,22,false);
   if(held>1){Ui.Panel(q+d-20,y-up+d-19,24,22,Ui.Gold,9);Ui.Text(q+d-20,y-up+d-20,held.ToString(),14,Ui.Night,true,TextAnchor.MiddleCenter,24,false);}
  }
  if(selected>=0&&age<2.4f){string s=SlotNames[selected];float w=Ui.Measure(s,15,true)+28,a=Mathf.Clamp01((2.4f-age)*3);Ui.Panel(Ui.W/2-w/2,y-46,w,30,Ui.A(Ui.Ink,a),15);Ui.Text(Ui.W/2-w/2,y-44,s,15,Ui.A(Ui.Ivory,a),true,TextAnchor.MiddleCenter,w);}
 }
 public static void Prompt(string key,string text,float lift=0){float w=Ui.Measure(text,18,true)+74,y=Ui.H-188-lift;Ui.Panel(Ui.W/2-w/2,y+3,w,46,new Color(0,0,0,.28f),23);Ui.Panel(Ui.W/2-w/2,y,w,46,Ui.Ink,23);Ui.Cap(Ui.W/2-w/2+13,y+10,key);Ui.Text(Ui.W/2-w/2+51,y+8,text,18,Ui.Ivory,true);}
 public static void Toast(string text,float age){
  float a=Mathf.Clamp01(age*5)*Mathf.Clamp01((4.8f-age)*2),w=Ui.Measure(text,19,true)+72,x=(Ui.W-w)/2,y=142-16*(1-a);if(a<=0)return;
  Ui.Panel(x,y+3,w,50,new Color(0,0,0,.25f*a),25);Ui.Panel(x,y,w,50,Ui.A(Ui.Ink,a),25);Ui.Diamond(x+27,y+25,5,Ui.A(Ui.Gold,a));Ui.Text(x+45,y+10,text,19,Ui.A(Ui.Ivory,a),true,TextAnchor.MiddleLeft,w);
 }
 public static readonly Dictionary<string,Color> Faces=new Dictionary<string,Color>{{Tale.Rosa,new Color32(214,92,106,255)},{Tale.Bruni,new Color32(74,118,190,255)},{Tale.Baron,new Color32(122,74,168,255)},{Tale.Gino,new Color32(206,138,52,255)},{Tale.Nives,new Color32(52,152,142,255)}};
 public static void Avatar(float x,float y,float d,string who,string role=null){
  Ui.Panel(x,y,d,d,Faces.TryGetValue(who,out var c)?c:role!=null?(Color)new Color32(74,88,124,255):Ui.Gold,d/2);string key="face_"+(who==Tale.Rosa?"rosa":who==Tale.Bruni?"bruni":who==Tale.Baron?"barone":who==Tale.Gino?"gino":who==Tale.Nives?"nives":role!=null?role.ToLowerInvariant():"rosa");
  Ui.Picture(x+d*.04f,y+d*.02f,d*.92f,d*.92f,key);Ui.Frame(x,y,d,d,Ui.A(Ui.Ivory,.55f),d/2,1.5f);
 }
 /// <summary>Messaggio in arrivo, in alto al centro.</summary>
 public static void Incoming(string who,string text,float age,bool phone=true){
  float a=Mathf.Clamp01(age*4)*Mathf.Clamp01((8-age)*2);if(a<=0)return;const float w=470;float x=Ui.W/2-w/2,y=26-18*(1-a);string cut=text.Length>104?text.Substring(0,text.LastIndexOf(' ',101))+"…":text;
  Ui.Panel(x,y+4,w,104,new Color(0,0,0,.3f*a),20);Ui.Panel(x,y,w,104,Ui.A(Ui.Deep,a),20);Avatar(x+18,y+18,50,who);Ui.Text(x+84,y+12,who,17,Ui.A(Ui.Ivory,a),true);Ui.Text(x+w-140,y+13,phone?"T  telefono":"un biglietto",13,Ui.A(Ui.Gold,a),true,TextAnchor.MiddleRight,120);Ui.Block(x+84,y+42,cut,15,Ui.A(Ui.Soft,a),w-106);
 }
 public static void Curtain(string big,string small,float age){
  float a=Mathf.Clamp01(age*3)*Mathf.Clamp01((4.2f-age)*1.6f);if(a<=0)return;float y=Ui.H*.3f;Ui.Veil(Ui.W/2-520,y-150,1040,400,.8f*a);
  Ui.Text(Ui.W/2-500,y-8,"MISSIONE COMPIUTA",15,Ui.A(Ui.Gold,a),true,TextAnchor.MiddleCenter,1000);Ui.Text(Ui.W/2-500,y+16,big,50,Ui.A(Ui.Ivory,a),true,TextAnchor.MiddleCenter,1000);
  if(small!="")Ui.Text(Ui.W/2-500,y+86,small,26,Ui.A(Ui.Mint,a),true,TextAnchor.MiddleCenter,1000);
 }
 public static void Curtain2(string s,float a){Ui.Panel(0,0,Ui.W,Ui.H,new Color(.35f,.05f,.04f,.28f),0);Ui.Text(Ui.W/2-500,Ui.H*.4f,s,46,Ui.Ivory,true,TextAnchor.MiddleCenter,1000);Ui.Text(Ui.W/2-500,Ui.H*.4f+62,"Guarda a destra, a sinistra e ancora a destra",17,Ui.Soft,true,TextAnchor.MiddleCenter,1000);}
 // ---------------------------------------------------------------- creazione dell'omino
 static void Title(float x,float y){
  Ui.Text(x,y,"HUSTLE",96,Ui.Ivory,true,TextAnchor.MiddleLeft,700);for(int i=0;i<4;i++)Ui.SuitAt(x+6+i*30,y+116,20,i,i%2==0?Ui.Loss:Ui.Ivory);
  Ui.Text(x+138,y+112,"Parti da zero. Diventi il banco.",18,Ui.Gold,true);
 }
 static readonly string[] tabs={"Volto","Capelli","Vestiti","Accessori"};
 /// <summary>Restituisce 1 per proseguire, 2 per un aspetto a caso.</summary>
 public static int Wardrobe(ref Look look,ref string nick,ref int tab,Func<Rect,string,int,string> field,out bool changed){
  int result=0;bool diff=false;const float w=500;float x=Ui.W-w-54,h=Mathf.Min(Ui.H-90,770),y=(Ui.H-h)/2;
  Ui.SideShade(0,0,Ui.W*.5f,Ui.H,.55f,false);Title(64,46);
  Ui.Text(66,Ui.H-150,nick==""?"Senza nome":nick,40,Ui.Ivory,true);Ui.Text(68,Ui.H-98,"Trascina per girare il personaggio",15,Ui.Soft);
  Ui.Sheet(x,y,w,h,28);float px=x+32,pw=w-64,cy=y+26;
  Ui.Text(px,cy,"Il tuo omino",28,Ui.Ivory,true);if(Ui.Button(px+pw-138,cy+3,138,36,"A caso",true,Ui.Gold,15))result=2;cy+=62;
  Ui.Panel(px,cy,pw,46,Ui.Lift,14);Ui.Text(px+18,cy+10,"Nome",15,Ui.Soft,true);nick=field(new Rect(px+82,cy+8,pw-100,30),nick,14);cy+=64;
  for(int i=0;i<4;i++)if(Ui.Chip(px+i*(pw/4),cy,pw/4-7,38,tabs[i],tab==i))tab=i;cy+=62;
  void Colors(string label,string[] set,ref int v){Ui.Over(px,cy-6,label);cy+=22;int per=9;for(int i=0;i<set.Length;i++)if(Ui.Swatch(px+3+i%per*48,cy+i/per*50,34,Look.Tone(set[i]),v==i)){v=i;diff=true;}cy+=50*((set.Length-1)/per+1)+12;}
  void Choices(string label,string[] set,ref int v,int per,int locked=-1){
   Ui.Over(px,cy-6,label);cy+=20;float cw=pw/per;for(int i=0;i<set.Length;i++){float cx=px+i%per*cw,q=cy+i/per*44;
    if(i==locked&&v!=i){Ui.Panel(cx,q,cw-8,36,new Color(1,1,1,.03f),13);Ui.Text(cx,q+6,set[i]+"  $",14,Ui.A(Ui.Ivory,.3f),true,TextAnchor.MiddleCenter,cw-8,false);continue;}
    if(Ui.Chip(cx,q,cw-8,36,set[i],v==i)){v=i;diff=true;}}cy+=44*((set.Length-1)/per+1)+14;}
  switch(tab){
   case 0:Colors("Carnagione",Look.Skins,ref look.skin);Choices("Corporatura",Look.Sexes,ref look.sex,3);if(look.sex==0)Choices("Barba e baffi",Look.Faces,ref look.face,3);break;
   case 1:Choices("Taglio o cappello",Look.HairNames,ref look.hair,3);Colors("Colore",Look.Shades,ref look.shade);break;
   case 2:Choices("Capo",Look.Styles,ref look.style,3,2);Colors("Sopra",Look.Tops,ref look.top);Colors("Sotto",Look.Bottoms,ref look.pants);break;
   default:Choices("Tocco finale",Look.Extras,ref look.extra,3);Colors("Scarpe",Look.Shoes,ref look.shoe);Ui.Block(px,cy,"Completi, occhiali firmati e altro si comprano in città, da Eleganza sul Corso.",15,Ui.Soft,pw);break;
  }
  if(Ui.Primary(px,y+h-82,pw,54,"Avanti",true,21))result=1;changed=diff;return result;
 }
 /// <summary>1 continua, 2 nuova, 3 ospita, 4 entra, 5 inizia, 6 lascia, 7 indietro, 8 esci.</summary>
 public static int Doorway(string nick,string save,bool online,bool guest,bool ready,string label,string own,List<string> names,ref string address,string error,Func<Rect,string,int,string> field,string code=null,bool steam=false){
  int r=0;Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.035f,.06f,.45f),0);Ui.SideShade(0,0,Ui.W*.7f,Ui.H,.5f,false);Title(64,46);
  float y=Mathf.Max(230,Ui.H*.3f),x=66,cw=Mathf.Min(384,(Ui.W-132-48)/3),ch=430;
  if(!online){
   bool has=save!=null;
   void Head(float cx,string icon,string title,string text,bool on){Ui.Sheet(cx,y,cw,ch,26);if(Ui.Hover(cx,y,cw,ch)&&on)Ui.Frame(cx,y,cw,ch,Ui.A(Ui.Gold,.7f),26,2);Ui.Picture(cx+cw/2-70,y+30,140,120,icon,on?1:.25f);Ui.Text(cx,y+166,title,28,on?Ui.Ivory:Ui.Soft,true,TextAnchor.MiddleCenter,cw);Ui.Block(cx+34,y+218,text,16,Ui.Soft,cw-68);}
   Head(x,"cash","Continua",has?save:"Nessun salvataggio. La prima partita si salva da sola.",has);if(Ui.Primary(x+30,y+ch-80,cw-60,52,"Riprendi",has))r=1;
   float x2=x+cw+24;Head(x2,"cups","Nuova partita",has?"Si riparte dalla grotta con zero dollari. Il salvataggio attuale viene sostituito.":"Una grotta che gocciola, un tavolino pieghevole e zero dollari in tasca.",true);if(has?Ui.Button(x2+30,y+ch-80,cw-60,52,"Ricomincia",true,Ui.Gold,19):Ui.Primary(x2+30,y+ch-80,cw-60,52,"Comincia"))r=2;
   float x3=x2+cw+24;Head(x3,"key","In compagnia",steam?"Fino a quattro via Internet: ospita e invita, o scrivi il codice di un amico.":"Steam è spento: si gioca con l'indirizzo, sulla stessa rete.",true);
   if(Ui.Button(x3+30,y+284,cw-60,46,"Ospita la partita",true,Ui.Mint,17))r=3;Ui.Panel(x3+30,y+ch-80,cw-152,46,Ui.Lift,14);address=field(new Rect(x3+44,y+ch-72,cw-176,30),address,40);if(Ui.Button(x3+cw-112,y+ch-80,82,46,"Entra",true,null,16))r=4;
  }else{
   const float w=620;Ui.Sheet(x,y,w,ch,26);Ui.Text(x+36,y+26,guest?"In arrivo da un amico":"La tua banda",28,Ui.Ivory,true);Ui.Text(x+36,y+68,label,16,Ui.Mint,true);float q=y+116;
   for(int i=0;i<4;i++){bool on=i<names.Count;Ui.Panel(x+36,q,w-72,46,on?Ui.Lift:new Color(1,1,1,.02f),14);if(on)Ui.Panel(x+48,q+13,20,20,Ui.Gold,10);Ui.Text(x+82,q+10,on?names[i]:"Posto libero",17,on?Ui.Ivory:Ui.A(Ui.Ivory,.3f),on);q+=54;}
   if(!string.IsNullOrEmpty(code)){Ui.Panel(x+w-226,y+22,190,72,new Color32(92,78,150,255),18);Ui.Text(x+w-226,y+28,"CODICE STANZA",12,Ui.Soft,true,TextAnchor.MiddleCenter,190);Ui.Text(x+w-226,y+46,code,34,Ui.Gold,true,TextAnchor.MiddleCenter,190);}else if(!guest)Ui.Text(x+36,y+ch-96,"Indirizzo, sulla stessa rete:  "+own,16,Ui.Soft);if(Ui.Primary(x+36,y+ch-66,330,48,guest?"Entra in città":"Inizia",!guest||ready))r=5;if(Ui.Button(x+382,y+ch-66,202,48,"Lascia",true,Ui.Loss,16))r=6;
  }
  if(error!=null)Ui.Text(x,y+ch+20,error,17,Ui.Loss,true,TextAnchor.MiddleLeft,900);
  if(Ui.Button(66,Ui.H-76,170,44,"Cambia aspetto"))r=7;if(Ui.Button(250,Ui.H-76,110,44,"Esci",true,Ui.Loss))r=8;Ui.Text(Ui.W-466,Ui.H-70,nick,22,Ui.Ivory,true,TextAnchor.MiddleRight,400);return r;
 }
 // ---------------------------------------------------------------- pausa
 public static int PauseMenu(int page,float fade,Sim sim){
  var before=GUI.color;GUI.color=new Color(1,1,1,fade);Ui.Panel(0,0,Ui.W,Ui.H,new Color(.07f,.05f,.13f,.74f),0);float slide=40*(1-fade);
  // insegna
  float x=76-slide,y=Mathf.Max(34,Ui.H*.09f);Ui.Text(x,y,"HUSTLE",104,Ui.Gold,true,TextAnchor.MiddleLeft,700);Ui.Text(x+4,y+116,"Partita in pausa",20,Ui.Ivory,true);
  int r=-1;(string name,string icon,Color tone)[] items={("Riprendi","m_freccia",new Color32(50,176,108,255)),("Impostazioni","m_chiave",new Color32(92,104,216,255)),("Comandi","m_dadi",new Color32(214,120,44,255)),("Salva ed esci","m_casa",new Color32(206,62,72,255))};
  float bh=Mathf.Min(78,(Ui.H-y-230)/4-12);y+=172;
  for(int i=0;i<4;i++){
   var it=items[i];float q=y+i*(bh+13);bool on=page==i&&i>0,over=Ui.Hover(x,q,352,bh);float push=on?18:over?10:0;var c=over||on?Color.Lerp(it.tone,Color.white,.14f):it.tone;
   Ui.Panel(x+push,q+6,352,bh,Color.Lerp(it.tone,Color.black,.5f),20);Ui.Panel(x+push,q,352,bh,c,20);Ui.Panel(x+push+8,q+5,336,bh*.3f,new Color(1,1,1,.13f),12);Ui.Panel(x+push+16,q+bh/2-23,46,46,new Color(0,0,0,.2f),15);Ui.Picture(x+push+24,q+bh/2-15,30,30,it.icon);Ui.Text(x+push+80,q+bh/2-20,it.name,29,Ui.Ivory,true);
   if(on)Ui.Frame(x+push,q,352,bh,Ui.Ivory,20,3);if(Ui.Tap(x,q,372,bh))r=i;
  }
  Ui.Key(x,Ui.H-56,"Esc",page==0?"Torna in città":"Indietro");
  if(page==0&&sim!=null){
   const float w=520;float px=Ui.W-w-76+slide,h=500,py=(Ui.H-h)/2;Ui.Sheet(px,py,w,h,28);Ui.Panel(px,py,w,104,new Color32(92,78,150,255),28);Ui.Panel(px,py+60,w,44,new Color32(92,78,150,255),0);Ui.Text(px+30,py+16,Week[(sim.Day-1)%7]+", giorno "+sim.Day,32,Ui.Ivory,true);Ui.Text(px+31,py+62,sim.Title+"  ·  livello "+sim.Level,17,Ui.Gold,true);
   void Tile(int i,string icon,string label,string value,Color c){float tx=px+26+i%2*238,ty=py+124+i/2*92;Ui.Panel(tx,ty,230,82,new Color(1,1,1,.07f),18);Ui.Panel(tx+12,ty+18,46,46,c,15);Ui.Picture(tx+20,ty+26,30,30,icon);Ui.Text(tx+70,ty+10,value,23,Ui.Ivory,true);Ui.Text(tx+70,ty+43,label,14,Ui.Soft,true);}
   Tile(0,"m_dollaro","in cassa",Ui.Money(sim.Cash),new Color32(38,166,98,255));Tile(1,"m_lavatrice","all'ora",Ui.Money(Mathf.RoundToInt(sim.Rate())),new Color32(66,122,214,255));Tile(2,"m_bicchieri","mani vinte",sim.Done("won")+" su "+sim.Done("hand"),new Color32(140,84,200,255));Tile(3,"m_distintivo","sospetto",Mathf.RoundToInt(sim.Heat*100)+"%",sim.Heat>.6f?(Color)new Color32(214,62,62,255):new Color32(232,158,30,255));
   var m=sim.Current;Ui.Panel(px+26,py+318,w-52,152,new Color(1,.78f,.24f,.12f),20);if(m!=null)Avatar(px+44,py+338,64,m.Who);Ui.Text(px+124,py+332,m!=null?m.Title:"Siete il banco",24,Ui.Gold,true);Ui.Block(px+124,py+372,m!=null?m.Task:"La città è vostra.",17,Ui.Ivory,w-180);if(m!=null&&m.Need>1){Ui.Bar(px+124,py+440,230,8,m.Progress(sim)/(float)m.Need,Ui.Gold);Ui.Text(px+366,py+429,m.Progress(sim)+" / "+m.Need,15,Ui.Soft,true);}
  }
  GUI.color=before;return r;
 }
 public static float Slider(float x,float y,float w,string label,string value,float u){
  Ui.Text(x,y,label,18,Ui.Ivory,true);Ui.Text(x,y,value,17,Ui.Gold,true,TextAnchor.MiddleRight,w);Ui.Bar(x,y+38,w,7,u,Ui.Gold);Ui.Panel(x+w*u-11,y+30.5f,22,22,Ui.Ivory,11);
  var ev=Event.current;if((ev.type==EventType.MouseDown||ev.type==EventType.MouseDrag)&&Ui.Hover(x-12,y+22,w+24,36)){u=Mathf.Clamp01((ev.mousePosition.x-x)/w);ev.Use();}return u;
 }
 public static void Controls(float x,float y){
  var keys=new (string,string)[]{("WASD","Muoviti"),("Shift","Corri"),("Spazio","Salta, o termina il giro"),("Ctrl","Abbassati"),("E","Interagisci"),("1-7","Usa un oggetto"),("T","Telefono"),("M","Mappa"),("V","Prima o terza persona"),("SX","Trascina un bicchiere"),("DX","Sollevalo"),("Q","Prepara il trucco"),("F","Eseguilo sul verde"),("A / D","Abbassa o alza la puntata"),("Esc","Pausa")};
  for(int i=0;i<keys.Length;i++)Ui.Key(x+i/8*330,y+i%8*48,keys[i].Item1,keys[i].Item2);
 }
}
}
