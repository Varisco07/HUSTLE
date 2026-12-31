using UnityEngine;
namespace Hustle {
/// <summary>Un cartello da mostrare: chi, titolo, riga sotto, stelle.</summary>
public sealed class Frame {public int kind,stars;public string who,big,small;}
/// <summary>Grafica da locandina anni Settanta: titoli di testa, fermo immagine, giornate, colpi, serrature.</summary>
public static class Cards {
 public const int Notches=40;
 public static float Length(Frame f)=>f.kind==0?3.5f:f.kind==1?4.2f:f.kind==3?60:f.kind==4?5.6f:4.6f;
 public static readonly (string big,string small)[] Opening={("Borgo Grotta","Autunno. Piove sui tavolini."),("Lo zio Ottavio","È sparito una notte. Ha lasciato tre bicchieri, un dado e un debito."),("Il Barone","Aspetta. Una rata ogni due giorni, e non accetta scuse."),("","")};
 /// <summary>Ampiezza dello spicchio verde e velocità della lancetta: ogni giro è più cattivo del precedente.</summary>
 public static float Arc(int round)=>66-11*round;public static float Pace(int round)=>165+48*round;
 /// <summary>0 presenta un personaggio, 1 apre la giornata, 2 chiude un colpo con le stelle.</summary>
 public static void Draw(Frame f,float t,bool due){
  float end=Length(f),k=1-Mathf.Pow(1-Mathf.Clamp01(t*3.4f),4),o=Mathf.Clamp01((t-end+.45f)*2.4f),a=1-o;
  if(f.kind==3){   // un biglietto scritto a mano, appoggiato storto
   Ui.Panel(0,0,Ui.W,Ui.H,new Color(.07f,.04f,.05f,.55f*k),0);const float pw=640;float tall=Ui.Block(-9999,-9999,f.small,23,Color.clear,pw-110),ph=tall+190;var was=GUI.matrix;GUI.matrix=was*Matrix4x4.TRS(new Vector3(Ui.W/2,Ui.H*.48f+260*(1-k),0),Quaternion.Euler(0,0,-2.2f+6*(1-k)),Vector3.one);
   Ui.Label(-pw/2,-ph/2,pw,ph,new Color32(240,228,200,255),9,6,3);Ui.Wash(-pw/2+6,-ph/2+6,pw-12,ph-12,.35f);for(int i=0;i<(int)(ph/34)-3;i++)Ui.Panel(-pw/2+40,-ph/2+104+i*34,pw-80,1.2f,new Color(.45f,.3f,.2f,.18f),0);Ui.Panel(-46,-ph/2-16,92,30,new Color(.93f,.75f,.4f,.8f),2);
   Ui.Text(-pw/2+54,-ph/2+38,f.big,26,Ui.Blood,true,TextAnchor.MiddleLeft,500,false);Ui.Block(-pw/2+55,-ph/2+94,f.small,23,new Color32(58,34,30,255),pw-110);Ui.Text(pw/2-260,ph/2-62,"— O.",30,new Color32(58,34,30,255),true,TextAnchor.MiddleRight,200,false);GUI.matrix=was;if(t>.5f)Ui.Key(Ui.W/2-60,Ui.H-88,"E","Metti via");return;
  }
  if(f.kind==4){   // cartolina di un posto appena scoperto: sale dal basso, non ferma il gioco
   float pw=Mathf.Max(560,Ui.Measure(f.big,40,true)+250),ph=150,py=Ui.H-ph-128+260*(1-k)+300*o*o;var was=GUI.matrix;GUI.matrix=was*Matrix4x4.TRS(new Vector3(Ui.W/2,py+ph/2,0),Quaternion.Euler(0,0,-1.4f+5*(1-k)),Vector3.one);
   Ui.Label(-pw/2,-ph/2,pw,ph,new Color32(240,228,200,255),7,8,3);Ui.Wash(-pw/2+5,-ph/2+5,pw-10,ph-10,.3f);Ui.Panel(-pw/2+18,-ph/2+18,114,114,Ui.Night,10);void Sun(float r,Color q)=>Ui.Panel(-pw/2+75-r,-ph/2+75-r,r*2,r*2,q,r);Sun(48,Ui.Blood);Sun(38,Ui.Orange);Sun(28,Ui.Gold);Ui.Picture(-pw/2+47,-ph/2+47,56,56,"m_lampada");
   Ui.Text(-pw/2+152,-ph/2+14,"Scoperta "+f.stars+" di "+Tale.Finds.Count,16,Ui.Blood,true,TextAnchor.MiddleLeft,400,false);Ui.Text(-pw/2+151,-ph/2+38,f.big,40,Ui.Night,true,TextAnchor.MiddleLeft,pw-170,false);Ui.Stripes(-pw/2+152,-ph/2+92,190,4);Ui.Block(-pw/2+152,-ph/2+106,f.small,15,new Color32(74,48,44,255),pw-176,true);GUI.matrix=was;return;
  }
  if(f.kind==0){
   var tone=Screens.Faces.TryGetValue(f.who,out var c)?c:(Color)new Color32(150,40,44,255);Ui.Panel(0,0,Ui.W,Ui.H,new Color(.05f,.03f,.02f,.5f*a),0);
   // bande da cinema, lama di colore e il nome stampato come su una locandina
   Ui.Panel(0,0,Ui.W,92*k*a,Color.black,0);Ui.Panel(0,Ui.H-92*k*a,Ui.W,92*k*a+2,Color.black,0);float y=Ui.H*.5f-110,x=-300-Ui.W*(1-k)+Ui.W*1.4f*o;
   Ui.Slab(x,y+14,Ui.W+600,214,Ui.A(Color.black,.55f*a),-.12f);Ui.Slab(x,y,Ui.W+600,214,new Color(.045f,.03f,.045f,.95f*a),-.12f);Ui.Slab(x,y-10,Ui.W+600,10,Ui.A(tone,a),-.12f);Ui.Slab(x,y+210,Ui.W+600,10,Ui.A(tone,a),-.12f);Ui.Slab(x+Ui.W*.5f,y+224,Ui.W,4,Ui.A(Ui.Gold,a),-.12f);
   float d=300,ax=Ui.W*.13f-160*(1-k)+30*t;
   // il sole a tre cerchi della locandina si apre dietro la faccia
   void Disc(float r,Color q,float late){float g=Mathf.Clamp01((t-late)*4);g=1-(1-g)*(1-g)*(1-g);r*=g;Ui.Panel(ax+d/2-r,Ui.H*.5f-r,r*2,r*2,Ui.A(q,a),r);}Disc(262,Ui.Blood,.02f);Disc(228,Ui.Orange,.08f);Disc(194,Ui.Gold,.14f);if(k>.9f)Ui.Stripes(ax+d+142-14*t,y-2,210,6,a*Mathf.Clamp01((t-.3f)*5));
Screens.Avatar(ax,Ui.H*.5f-d/2,d,f.who,f.who==Tale.Tano?"Bodyguard0":null);
   Ui.Text(ax+d+140+90*(1-k)-14*t,y+26,f.big,96,Ui.A(Ui.Ivory,a),true,TextAnchor.MiddleLeft,1400);Ui.Text(ax+d+146+190*(1-k)-6*t,y+142,f.small,27,Ui.A(Ui.Gold,a*Mathf.Clamp01((t-.35f)*4)),true,TextAnchor.MiddleLeft,1400);
  }else if(f.kind==1){
   // il giorno sorge: tre cerchi dietro al numero, le strisce sotto
   float y=Ui.H*.3f;Ui.Veil(Ui.W/2-820,y-220,1640,620,.8f*a);float up=60*(1-k);void Sun(float r,Color q,float late){float g=Mathf.Clamp01((t-late)*3);g=1-Mathf.Pow(1-g,3);r*=g;Ui.Panel(Ui.W/2-r,y+66+up-r,r*2,r*2,Ui.A(q,a*.94f),r);}Sun(236,Ui.Blood,0);Sun(196,Ui.Orange,.07f);Sun(156,Ui.Gold,.14f);
   Ui.Stamp(Ui.W/2-900,y-30-30*(1-k),f.big,150,Ui.A(Ui.Ivory,a*k),TextAnchor.MiddleCenter,1800);float w=Mathf.Max(Ui.Measure(f.small,24,true)+70,320)*k;Ui.Panel(Ui.W/2-w/2,y+168,w,50,Ui.A(Ui.Night,.94f*a),10);Ui.Stripes(Ui.W/2-w/2+12,y+212,w-24,4,a);
   Ui.Text(Ui.W/2-900,y+172,f.small,24,Ui.A(due?Ui.Amber:Ui.Ivory,a*Mathf.Clamp01((t-.4f)*3)),true,TextAnchor.MiddleCenter,1800);
  }else{
   float y=Ui.H*.28f,w=Ui.W+200;Color[] tone={Ui.Gold,Ui.Orange,Ui.Blood};bool flop=f.stars==0;float Slide(float d)=>1-Mathf.Pow(1-Mathf.Clamp01((t-d)*2.6f),4);
   for(int i=0;i<3;i++){float g=Slide(i*.07f);var q=flop?Color.Lerp(Ui.Loss,Ui.Night,i*.3f):tone[i];Ui.Panel(-100-w*(1-g)+w*o*o,y-40+i*13,w,10,q,0);Ui.Panel(-100+w*(1-g)-w*o*o,y+206-i*13,w,10,q,0);}
   float b=Slide(.1f);Ui.Panel(-100,y+2+80*(1-b),w,170*b*(1-o),new Color(.115f,.075f,.088f,.97f),0);Ui.Wash(0,y+2,Ui.W,170,.06f*b*a);
   Ui.Stamp(Ui.W/2-900+420*(1-b),y+14,f.big,86,Ui.A(Ui.Ivory,a*b),TextAnchor.MiddleCenter,1800);Ui.Text(Ui.W/2-900-300*(1-b),y+122,f.small,22,Ui.A(Ui.Gold,a*b),true,TextAnchor.MiddleCenter,1800);
   for(int i=0;i<3;i++){float s=Mathf.Clamp01((t-.6f-i*.22f)*5);var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(Ui.W/2-96+i*96,y+262+(i==1?10:0),0),Quaternion.Euler(0,0,(i-1)*-7+40*(1-s)),Vector3.one*(2-s));bool won=i<f.stars;Ui.Panel(-36,-36,72,72,Ui.A(Ui.Night,s*a),36);Ui.Panel(-32,-32,64,64,Ui.A(won?Ui.Gold:new Color(.2f,.14f,.15f),s*a),32);if(won)Ui.Panel(-26,-26,52,52,Ui.A(Ui.Orange,s*a*.55f),26);Ui.SuitAt(-17,-17,34,i,Ui.A(won?Ui.Night:Ui.Ivory,s*a*(won?1:.16f)));GUI.matrix=old;}
  }
 }
 public const float Panel=4.6f;
 public static void Titles(float introAge){
  // tre tavole a fumetti e il logo: ognuna scivola piano, il testo si stampa sopra
  int i=Mathf.Min(Opening.Length-1,(int)(introAge/Panel));float t=introAge-i*Panel,a=Mathf.Clamp01(t*2.2f)*Mathf.Clamp01((Panel-t)*2.4f);var (big,small)=Opening[i];bool last=i==Opening.Length-1;
  Ui.Panel(0,0,Ui.W,Ui.H,new Color(.07f,.04f,.05f,last?Mathf.Clamp01((Panel-t)*.9f):1),0);
  if(last){float k=1-Mathf.Pow(1-Mathf.Clamp01(t*2.6f),3),z=1+.35f*(1-k);Ui.Wash(0,0,Ui.W,Ui.H,.07f*a);Ui.Bow(-10,-10,330,a,90);Ui.Bow(Ui.W+10,Ui.H+10,330,a,-90);float w=880*z,h=331*z;Ui.Picture(Ui.W/2-w/2,Ui.H*.48f-h/2,w,h,"logo",a);}
  else{
   Ui.Cover("intro"+i,a,.1f);Ui.FootShade(420,.9f*a);float bar=62*Mathf.Clamp01(introAge*1.4f);Ui.Panel(0,0,Ui.W,bar,Ui.Night,0);Ui.Panel(0,Ui.H-bar,Ui.W,bar,Ui.Night,0);
   float s=1-Mathf.Pow(1-Mathf.Clamp01((t-.35f)*2.2f),3),y=Ui.H-262;Ui.Stripes(92-60*(1-s),y-16,220*s,7,a);Ui.Stamp(88-60*(1-s),y+14,big,82,Ui.A(Ui.Ivory,a*s),TextAnchor.MiddleLeft,1400);Ui.Text(94,y+112,small,24,Ui.A(Ui.Gold,a*Mathf.Clamp01((t-.9f)*2)),true,TextAnchor.MiddleLeft,1400);
  }
  Ui.Key(Ui.W-150,Ui.H-47,"E","Salta");
 }
 /// <summary>Serratura a cerchio: spicchio verde, lancetta, cinque giri.</summary>
 public static void Lock(int lockRound,int lockHits,float lockAngle,float lockMid,float lockFlash,bool lockGood,float lockDone){
  float cx=Ui.W/2,cy=Ui.H*.5f,r=118;Ui.Veil(cx-430,cy-330,860,660,.86f);
  Ui.Text(cx-400,cy-248,"Forza la serratura",46,Ui.Ivory,true,TextAnchor.MiddleCenter,800);
  int round=Mathf.Min(4,lockRound);float arc=Arc(round);
  for(int a=0;a<360;a+=3){bool green=lockDone<0&&Mathf.Abs(Mathf.DeltaAngle(a,lockMid))<=arc*.5f;Spoke(cx,cy,a,r,green?26:18,3.4f*r*Mathf.Deg2Rad,green?Ui.Mint:new Color(.62f,.14f,.15f,.92f));}
  if(lockDone<0){Spoke(cx,cy,lockAngle,r-8,54,6,Ui.Ivory);Spoke(cx,cy,lockAngle,r-46,20,3,Ui.Gold);}
  Ui.Panel(cx-46,cy-46,92,92,lockFlash>0?lockGood?Ui.A(Ui.Mint,.9f):Ui.A(Ui.Loss,.9f):new Color(.07f,.06f,.08f,.95f),46);Ui.Text(cx-60,cy-26,lockDone>=0?lockHits+"/5":(lockRound+1).ToString(),44,Ui.Ivory,true,TextAnchor.MiddleCenter,120);
  for(int i=0;i<5;i++)Ui.Diamond(cx-72+i*36,cy+r+58,9,i<lockHits?Ui.Mint:i<lockRound?Ui.Loss:Ui.A(Ui.Ivory,.25f));
  string s=lockDone>=0?lockHits>=4?"Dentro, e nessuno ha sentito niente":"L'allarme! Prendi quello che puoi e scappa":"Ferma la lancetta nel verde. Con almeno 4 su 5 l'allarme resta muto";
  Ui.Text(cx-460,cy+r+84,s,20,lockDone>=0?lockHits>=4?Ui.Mint:Ui.Loss:Ui.Soft,true,TextAnchor.MiddleCenter,920);if(lockDone<0){Ui.Key(cx-128,cy+r+132,"E","Forza");Ui.Key(cx+16,cy+r+132,"Esc","Lascia stare");}
 }
 static void Spoke(float cx,float cy,float angle,float r,float len,float wide,Color c){var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(cx,cy,0),Quaternion.Euler(0,0,angle),Vector3.one);Ui.Panel(-wide/2,-r,wide,len,c,0);GUI.matrix=old;}
 /// <summary>Combinazione: la ghiera gira, la barra dice quanto si sente il numero sotto le dita.</summary>
 public static void Dial(string name,float dialAt,float f,int dialStep,float dialFlash,bool dialGood){
  float cx=Ui.W/2,cy=Ui.H*.5f;const float r=124;Ui.Veil(cx-430,cy-330,860,660,.86f);Ui.Text(cx-400,cy-252,name,44,Ui.Ivory,true,TextAnchor.MiddleCenter,800);
  Ui.Panel(cx-r-16,cy-r-16,2*r+32,2*r+32,new Color(.05f,.05f,.06f,.97f),r+16);Ui.Panel(cx-r,cy-r,2*r,2*r,new Color(.2f,.2f,.23f,1),r);
  for(int i=0;i<Notches;i++)Spoke(cx,cy,(i-dialAt)*360f/Notches,r-4,i%5==0?18:9,i%5==0?3:2,i%5==0?Ui.Ivory:Ui.Soft);
  Ui.Panel(cx-54,cy-54,108,108,dialFlash>0?dialGood?Ui.A(Ui.Mint,.9f):Ui.A(Ui.Loss,.9f):new Color(.09f,.09f,.11f,1),54);Ui.Text(cx-60,cy-30,Mathf.RoundToInt(dialAt)%Notches+"",46,Ui.Ivory,true,TextAnchor.MiddleCenter,120);Ui.Diamond(cx,cy-r-24,9,Ui.Gold);
  Ui.Text(cx-250,cy+r+34,"Sotto le dita",15,Ui.Soft,true,TextAnchor.MiddleCenter,500);float shake=f>.5f?Mathf.Sin(Time.unscaledTime*60)*3*f:0;Ui.Bar(cx-150+shake,cy+r+66,300,9,f,f>.86f?Ui.Mint:Ui.Amber);
  for(int i=0;i<3;i++)Ui.Diamond(cx-36+i*36,cy+r+98,9,i<dialStep?Ui.Mint:Ui.A(Ui.Ivory,.25f));Ui.Key(cx-230,cy+r+126,"A D","Gira piano");Ui.Key(cx-46,cy+r+126,"E","Blocca il numero");Ui.Key(cx+176,cy+r+126,"Esc","Lascia");
 }
}
}
