using UnityEngine;
namespace Hustle {
/// <summary>Un cartello da mostrare: chi, titolo, riga sotto, stelle.</summary>
public sealed class Frame {public int kind,stars;public string who,big,small;}
/// <summary>Grafica da locandina anni Settanta: titoli di testa, fermo immagine, giornate, colpi, serrature.</summary>
public static class Cards {
 public const int Notches=40;
 public static float Length(Frame f)=>f.kind==0?3.5f:f.kind==1?4.2f:f.kind==3?60:f.kind==4?5.6f:f.kind==6?8.5f:4.6f;
 public static readonly (string big,string small)[] Opening={("Borgo Grotta","Autunno. Piove sui tavolini."),("Lo zio Ottavio","È sparito una notte. Ha lasciato tre bicchieri, una pallina e un debito."),("Il Barone","Aspetta. Una rata ogni due giorni, e non accetta scuse."),("","")};
 /// <summary>Ampiezza dello spicchio verde e velocità della lancetta: ogni giro è più cattivo del precedente.</summary>
 public static float Arc(int round)=>66-11*round;public static float Pace(int round)=>165+48*round;
 /// <summary>0 presenta un personaggio, 1 apre la giornata, 2 chiude un colpo con le stelle.</summary>
 public static void Draw(Frame f,float t){
  float end=Length(f),k=1-Mathf.Pow(1-Mathf.Clamp01(t*3.4f),4),o=Mathf.Clamp01((t-end+.45f)*2.4f),a=1-o;
  Ui.Loud=true;if(f.kind==3){   // un biglietto scritto a mano, appoggiato storto
   Ui.Panel(0,0,Ui.W,Ui.H,new Color(.07f,.04f,.05f,.55f*k),0);const float pw=640;float tall=Ui.Block(-9999,-9999,f.small,23,Color.clear,pw-110),ph=tall+190;var was=GUI.matrix;GUI.matrix=was*Matrix4x4.TRS(new Vector3(Ui.W/2,Ui.H*.48f+260*(1-k),0),Quaternion.Euler(0,0,-2.2f+6*(1-k)),Vector3.one);
   Ui.Label(-pw/2,-ph/2,pw,ph,new Color32(240,228,200,255),9,6,3);Ui.Wash(-pw/2+6,-ph/2+6,pw-12,ph-12,.35f);for(int i=0;i<(int)(ph/34)-3;i++)Ui.Panel(-pw/2+40,-ph/2+104+i*34,pw-80,1.2f,new Color(.45f,.3f,.2f,.18f),0);Ui.Panel(-46,-ph/2-16,92,30,new Color(.93f,.75f,.4f,.8f),2);
   Ui.Text(-pw/2+54,-ph/2+38,f.big,26,Ui.Blood,true,TextAnchor.MiddleLeft,500,false);Ui.Block(-pw/2+55,-ph/2+94,f.small,23,new Color32(58,34,30,255),pw-110);Ui.Text(pw/2-260,ph/2-62,"— O.",30,new Color32(58,34,30,255),true,TextAnchor.MiddleRight,200,false);GUI.matrix=was;if(t>.5f)Ui.Key(Ui.W/2-60,Ui.H-88,"E","Metti via");return;
  }
  if(f.kind==6){Chapter(f,t);return;}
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
  }
 }
 /// <summary>
 /// Apertura di capitolo: una tavola illustrata a tutto schermo, come i titoli di testa. Dal nero si apre una lama, la tavola scivola piano,
 /// il numero e il titolo si stampano uno dopo l'altro; alla fine la stessa lama richiude e si torna in città.
 /// </summary>
 static void Chapter(Frame f,float t){
  float end=Length(f),open=1-Mathf.Pow(1-Mathf.Clamp01((t-.15f)*1.15f),3),shut=Mathf.SmoothStep(0,1,(t-end+.75f)*1.5f),seen=Mathf.Clamp01(t*3.2f),a=1-Mathf.Clamp01((t-end+.3f)*3.6f);
  Ui.Panel(0,0,Ui.W,Ui.H,new Color(.055f,.032f,.04f,seen*a),0);if(seen<1)return;
  // la tavola compare solo dove la lama è già passata
  float wide=Ui.W*1.5f,cut=shut>0?shut:0;if(a>=1){Ui.Cover("capitolo"+f.stars,1,.09f);Ui.FootShade(460,.92f);
   float bar=62;Ui.Panel(0,0,Ui.W,bar,Ui.Night,0);Ui.Panel(0,Ui.H-bar,Ui.W,bar,Ui.Night,0);float skew=-.32f,lean=Ui.H*.32f;
   if(open<1){float x=Mathf.Lerp(-lean,Ui.W+lean,open);Ui.Slab(x,-2,wide,Ui.H+4,new Color(.055f,.032f,.04f,1),skew);Ui.Slab(x-26,-2,26,Ui.H+4,Ui.Gold,skew);Ui.Slab(x-52,-2,26,Ui.H+4,Ui.Orange,skew);Ui.Slab(x-78,-2,26,Ui.H+4,Ui.Blood,skew);}
   float n=1-Mathf.Pow(1-Mathf.Clamp01((t-.95f)*2.2f),3),b=1-Mathf.Pow(1-Mathf.Clamp01((t-1.15f)*2.2f),3),c=Mathf.Clamp01((t-1.8f)*1.8f),y=Ui.H-300,left=92;
   Ui.Stripes(left-70*(1-n),y-20,250*n,7,n);Ui.Text(left-60*(1-n),y+8,f.who,30,Ui.A(Ui.Gold,n),true,TextAnchor.MiddleLeft,900);Ui.Stamp(left-4-90*(1-b),y+52,f.big,104,Ui.A(Ui.Ivory,b),TextAnchor.MiddleLeft,1500);
   Ui.Block(left+2,y+172,f.small,21,Ui.A(Ui.Ivory,c),900,true);if(t>1.6f&&cut<=0)Ui.Key(Ui.W-170,Ui.H-47,"E","Continua");
   if(cut>0){float x=Mathf.Lerp(-wide-lean,-lean*.2f,cut);Ui.Slab(x,-2,wide,Ui.H+4,new Color(.055f,.032f,.04f,1),skew);Ui.Slab(x+wide,-2,26,Ui.H+4,Ui.Gold,skew);Ui.Slab(x+wide+26,-2,26,Ui.H+4,Ui.Orange,skew);Ui.Slab(x+wide+52,-2,26,Ui.H+4,Ui.Blood,skew);}}
 }
 public const float Panel=4.6f;
 public static void Titles(float introAge){
  Ui.Loud=true;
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
  string s=lockDone>=0?lockHits>=5?"Dentro, e nessuno ha sentito niente: fai con calma":lockHits>=2?"Dentro, ma qualcosa si è sentito: occhio alle ronde":"L'allarme! Prendi quello che puoi e scappa":"Ferma la lancetta nel verde. Cinque su cinque: nessuno sente niente. Ogni errore, una ronda in più";
  Ui.Text(cx-460,cy+r+84,s,20,lockDone>=0?lockHits>=5?Ui.Mint:lockHits>=2?Ui.Amber:Ui.Loss:Ui.Soft,true,TextAnchor.MiddleCenter,920);if(lockDone<0){Ui.Key(cx-128,cy+r+132,"E","Forza");Ui.Key(cx+16,cy+r+132,"Esc","Lascia stare");}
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
