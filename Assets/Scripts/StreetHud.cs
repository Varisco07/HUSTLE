using UnityEngine;
namespace Hustle {
public partial class Street {
 public bool hideHud;
 static Color ivory=>Ui.Ivory;static Color mint=>Ui.Mint;static Color amber=>Ui.Amber;static Color loss=>Ui.Loss;static Color ink=>Ui.Ink;
 static void Panel(float x,float y,float width,float height,Color color,float radius=8)=>Ui.Panel(x,y,width,height,color,radius);
 static void TextAt(float x,float y,string value,int size,Color color,bool strong=false,TextAnchor anchor=TextAnchor.MiddleLeft,float width=420)=>Ui.Text(x,y,value,size,color,strong,anchor,width);
 static void Key(float x,float y,string key,string text)=>Ui.Key(x,y,key,text);
 void OnGUI(){
  if(game==null||hideHud)return;
  float scale=Ui.Begin();
  float w=Screen.width/scale,h=Screen.height/scale,c=w/2;
  var p=game.State;
  bool end=p==Phase.ReactToResult,choosing=p==Phase.ChooseCup,play=p==Phase.FollowCups;
  float bottom=h-77;
  if(player.paused||fade>.01f){Menu(w,h);return;}
  if(town&&town.Lobbying)return;
  if(!player.seated){
   if(!player.busy)Panel(c-3,h/2-3,6,6,ivory,3);
   if(near&&!player.busy){Panel(c-150,bottom-9,300,45,ink);Key(c-130,bottom,"E","Apri il banco  ·  "+GuestName);}
   return;
  }
  bool lost=game.Caught||game.Pick==game.Die;
  string state=p switch{
   Phase.PlaceBet=>"Offerta",Phase.FollowCups=>age<1.1f?"Osserva il dado":"Mescolamento",
   Phase.ChooseCup=>game.Caught?"Irregolarità":"Scelta",Phase.ReactToResult=>"Risultato",_=>"In arrivo"};
  float right=w-286;
  Panel(right,28,256,109,ink,15);
  TextAt(right+17,35,GuestName,23,ivory,true);
  TextAt(right+17,67,ClientName+"  ·  "+state,15,ivory);
  TextAt(right+163,36,"$"+(play||choosing||end?game.Stake:game.Bet),22,amber,true,TextAnchor.MiddleRight,74);
  TextAt(right+17,97,"Sospetto",14,ivory);
  Panel(right+93,107,143,5,new Color(1,1,1,.22f));
  Panel(right+93,107,143*npc.suspicion,5,npc.suspicion>.7f?loss:amber);
  int marked=end?game.Die:choosing&&!game.Caught?npc.Choose():play&&!busy&&age>=1.1f&&armed<0?(drag>=0?drag:current):-1;
  if(marked>=0){
   Vector3 screen=cam.WorldToScreenPoint(cups[marked].position+Vector3.up*.16f);
   float x=screen.x/scale,y=h-screen.y/scale;
   Panel(x-15,y-4,30,5,choosing?amber:mint);
   if(choosing||end){Panel(x-60,y-41,120,31,ink);TextAt(x-60,y-40,end?"Dado":GuestName,16,ivory,true,TextAnchor.MiddleCenter,120);}
  }
  void Hint(string text,Color color){
   Panel(c-289,bottom-48,578,43,ink,11);
   TextAt(c-289,bottom-43,text,19,color,true,TextAnchor.MiddleCenter,578);
  }
  void Single(string key,string label){
   Panel(c-137,bottom-9,274,45,ink,10);Key(c-117,bottom,key,label);
  }
  if(p==Phase.PlaceBet){
   if(game.Bet==0)Hint("Servono contanti: raccogli lattine in giro, poi torna al banco",amber);
   else Single("E","Accetta  $"+game.Bet);
  }
  if(play){
   if(age<1.1f)Hint("Memorizza il bicchiere con il dado",ivory);
   else if(armed>=0){
    Gauge(c,bottom);Key(40,h-60,"Q","Annulla");
   }else if(!busy){
    if(drag>=0){
     Single("DX",lifted?"Abbassa al rilascio":"Tieni per sollevare");
     }else if(game.Moves==0){Single("SX","Trascina su un altro");if(flash>0)Hint(feedback,amber);}
    else{
     if(game.Used)Single("Spazio","Termina");
     else{
      Panel(c-199,bottom-9,398,45,ink);
      Key(c-178,bottom,"Q","Impulso");Key(c-3,bottom,"Spazio","Termina");
     }
     if(flash>0)Hint(feedback,game.Used?mint:amber);
    }
   }
  }
  if(choosing)Hint(game.Caught?"Impulso fallito · "+GuestName+" se n’è accorto.":GuestName+" punta sul bicchiere "+(slots[npc.Choose()]+1),amber);
  if(end){
   Hint((game.Caught?"Impulso scoperto":lost?GuestName+" ha trovato il dado":GuestName+" ha sbagliato")+(lost?"   −$"+game.Stake:"   +$"+game.Stake),lost?loss:mint);
   if(age>.6f)Single("E","Torna al vicolo");
  }
  if(armed<0){Panel(30,h-67,208,41,ink);Key(40,h-60,"Esc",game.funds.Pot>0?"Cedi la puntata":"Esci");}
 }
}
}
