using UnityEngine;
namespace Hustle {
public partial class Street {
 public bool hideHud;
 Font regular,bold;
 GUIStyle type;
 readonly Color ivory=new Color32(255,247,226,255),mint=new Color32(163,213,181,255),
 amber=new Color32(255,192,103,255),loss=new Color32(255,142,119,255),ink=new Color32(19,26,29,220);
 void Panel(float x,float y,float width,float height,Color color,float radius=8){
  if(width<=0)return;
  GUI.DrawTexture(new Rect(x,y,width,height),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color,0,radius);
 }
 void TextAt(float x,float y,string value,int size,Color color,bool strong=false,TextAnchor anchor=TextAnchor.MiddleLeft,float width=420){
  type.fontSize=size;type.font=strong?bold:regular;type.alignment=anchor;
  var rect=new Rect(x,y+1,width,size+10);
  type.normal.textColor=new Color(0,0,0,.54f);GUI.Label(rect,value,type);
  rect.y-=1;type.normal.textColor=color;GUI.Label(rect,value,type);
 }
 void Key(float x,float y,string key,string text){
  float k=Mathf.Max(29,14+key.Length*9);
  Panel(x,y,k,27,ivory,5);
  TextAt(x,y,key,15,Color.black,true,TextAnchor.MiddleCenter,k);
  TextAt(x+k+10,y-2,text,17,ivory,true);
 }
 void OnGUI(){
  if(game==null||hideHud)return;
  if(type==null){
   regular=Resources.Load<Font>("Lato-Regular");
   bold=Resources.Load<Font>("Lato-Bold");
   type=new GUIStyle(GUI.skin.label){padding=new RectOffset(),wordWrap=false};
  }
  float scale=Mathf.Min(Screen.height/900f,Screen.width/1200f);
  GUI.matrix=Matrix4x4.Scale(Vector3.one*scale);
  float w=Screen.width/scale,h=Screen.height/scale,c=w/2;
  var p=game.State;
  bool end=p==Phase.ReactToResult,choosing=p==Phase.ChooseCup,play=p==Phase.FollowCups;
  float bottom=h-77;
  Panel(30,28,149,58,ink,14);Panel(45,45,5,24,mint,2);
  TextAt(62,34,"$ "+wallet.Bank,31,ivory,true);
  if(wallet.Pot>0){Panel(30,91,149,32,ink);TextAt(42,93,"$"+wallet.Pot/2+" impegnati",16,amber);}
  if(toast>0&&!training){
   float y=107-9*(2.3f-toast);
   Panel(37,y+5,91,36,ink);
   TextAt(49,y,(delta>0?"+$":"-$")+Mathf.Abs(delta),23,delta>0?mint:loss,true);
  }
  if(player.paused){
   Panel(0,0,w,h,new Color(0,0,0,.46f));Panel(c-177,h/2-132,354,264,ink,19);
   TextAt(c-140,h/2-108,"Pausa",32,ivory,true);
   TextAt(c-140,h/2-45,"Sensibilità mouse",18,ivory);
   player.sensitivity=GUI.HorizontalSlider(new Rect(c-140,h/2-3,280,24),player.sensitivity,.03f,.3f);
   Key(c-140,h/2+57,"Esc","Riprendi");
   if(GUI.Button(new Rect(c+29,h/2+53,110,35),"Esci"))Application.Quit();
   return;
  }
  if(training||!player.seated){
   Panel(30,h-67,202,41,ink);
   Key(40,h-60,"T",training?"Salta allenamento":"Ripeti tutorial");
  }
  if(training){
   Panel(c-130,29,260,36,ink,18);
   TextAt(c-130,34,"ALLENAMENTO   ·   $0 a rischio",15,mint,true,TextAnchor.MiddleCenter,260);
  }
  if(!player.seated){
   Panel(c-3,h/2-3,6,6,ivory,3);
   if(near||training&&p==Phase.Idle){
    Panel(c-133,bottom-9,266,45,ink);
    Key(c-110,bottom,near?"E":"WASD",near?"Gioca con Milo":"Vai al tavolino");
   }
   return;
  }
  bool lost=game.Caught||game.Pick==game.Die;
  string state=p switch{
   Phase.PlaceBet=>"Offerta",Phase.FollowCups=>age<1.1f?"Osserva il dado":"Mescolamento",
   Phase.ChooseCup=>game.Caught?"Irregolarità":"Scelta",Phase.ReactToResult=>"Risultato",_=>"In arrivo"};
  float right=w-286;
  Panel(right,28,256,109,ink,15);
  TextAt(right+17,35,"Milo",23,ivory,true);
  TextAt(right+17,67,npc.tier+"  ·  "+state,15,ivory);
  TextAt(right+163,36,"$"+(play||choosing||end?game.Stake:game.Bet),22,amber,true,TextAnchor.MiddleRight,74);
  TextAt(right+17,97,"Sospetto",14,ivory);
  Panel(right+93,107,143,5,new Color(1,1,1,.22f));
  Panel(right+93,107,143*npc.suspicion,5,npc.suspicion>.7f?loss:amber);
  int marked=end?game.Die:choosing&&!game.Caught?npc.Choose():play&&!busy&&age>=1.1f&&armed<0?(drag>=0?drag:current):-1;
  if(marked>=0){
   Vector3 screen=cam.WorldToScreenPoint(cups[marked].position+Vector3.up*.16f);
   float x=screen.x/scale,y=h-screen.y/scale;
   Panel(x-15,y-4,30,5,choosing?amber:mint);
   if(choosing||end){Panel(x-60,y-41,120,31,ink);TextAt(x-60,y-40,end?"Dado":"Milo",16,ivory,true,TextAnchor.MiddleCenter,120);}
  }
  void Hint(string text,Color color){
   Panel(c-289,bottom-48,578,43,ink,11);
   TextAt(c-289,bottom-43,text,19,color,true,TextAnchor.MiddleCenter,578);
  }
  void Single(string key,string label){
   Panel(c-137,bottom-9,274,45,ink,10);Key(c-117,bottom,key,label);
  }
  if(p==Phase.PlaceBet){
   if(game.Bet==0)Hint("Fondi esauriti",amber);
   else Single("E",training?"Prova una puntata":"Accetta  $"+game.Bet);
  }
  if(play){
   if(age<1.1f)Hint("Memorizza il bicchiere con il dado",ivory);
   else if(armed>=0){
    float t=Mathf.Clamp01((Time.time-armed)/game.window);
    bool safe=focus<=npc.Limit;
    Panel(c-222,bottom-47,444,92,ink,14);
    Panel(c-198,bottom-33,396,9,new Color(1,1,1,.23f));
    Panel(c-111,bottom-33,309,9,safe?mint:amber);
    Panel(c-201+396*t,bottom-40,6,23,ivory);
    Key(c-190,bottom,"F",safe&&t>=.22f?"Ora! Attiva l’impulso":"Aspetta la zona verde");
   }else if(!busy){
    if(drag>=0){
     Single("DX",lifted?"Abbassa al rilascio":"Tieni per sollevare");
     if(training)Hint("Rilascia il sinistro su un altro bicchiere",ivory);
    }else if(game.Moves==0)Single("SX","Trascina su un altro");
    else{
     if(game.Used)Single("Spazio","Termina");
     else{
      Panel(c-199,bottom-9,398,45,ink);
      Key(c-178,bottom,"Q","Impulso");Key(c-3,bottom,"Spazio","Termina");
     }
     if(flash>0)Hint("Impulso riuscito. Il dado ha cambiato bicchiere.",mint);
     else if(training)Hint(game.Used?"Termina il giro o continua a mescolare":"Premi Q per spostare il dado con un impulso",ivory);
    }
   }
  }
  if(choosing)Hint(game.Caught?"Impulso fuori tempo. Milo se n’è accorto.":"Milo punta sul bicchiere "+(slots[npc.Choose()]+1),amber);
  if(end){
   Hint((game.Caught?"Impulso scoperto":lost?"Milo ha trovato il dado":"Milo ha sbagliato")+(training?"   ·   Saldo invariato":lost?"   −$"+game.Stake:"   +$"+game.Stake),lost?loss:mint);
   if(age>.6f)Single("E",training?"Fine allenamento":"Torna al vicolo");
  }
  if(!training){Panel(30,h-67,208,41,ink);Key(40,h-60,"Esc",game.funds.Pot>0?"Cedi la puntata":"Esci");}
 }
}
}