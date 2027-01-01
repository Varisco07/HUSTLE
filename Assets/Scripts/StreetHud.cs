using UnityEngine;
namespace Hustle {
public partial class Street {
  public bool hideHud;
 const string none="";
 string GuestLine=>ClientName;
 void OnGUI(){
  if(game==null||hideHud||town&&town.Lobbying)return;Ui.Begin(player.paused||fade>.01f);float w=Ui.W,h=Ui.H,c=w/2;
  if(player.paused||fade>.01f){Menu(w,h);return;}
  if(!player.seated){
   if(!player.busy&&!player.Down){Ui.Panel(c-3.5f,h/2-3.5f,7,7,new Color(0,0,0,.35f),4);Ui.Panel(c-2.5f,h/2-2.5f,5,5,Ui.Ivory,3);}
   if(near&&!player.busy)Screens.Prompt("E","Apri il carretto: raduna gente");return;
  }
  var p=game.State;bool lost=game.Caught||game.Pick==game.Die,end=p==Phase.ReactToResult,choosing=p==Phase.ChooseCup,play=p==Phase.FollowCups;
  // chi hai davanti e quanto c'è sul tavolo
  Ui.Veil(w-560,-150,760,480,.66f);Ui.Text(w-420,18,GuestName,34,Ui.Ivory,true,TextAnchor.MiddleRight,386);Ui.Text(w-420,60,ClientName,16,client==Client.InBorghese||client==Client.Attento?Ui.Amber:Ui.Soft,true,TextAnchor.MiddleRight,386);
  Ui.Text(w-420,88,"Attenzione",13,Ui.Soft,false,TextAnchor.MiddleRight,220);Ui.Bar(w-188,98,154,6,npc.suspicion,npc.suspicion>.7f?Ui.Loss:Ui.Amber);
  int people=town?town.crowd.Watching:0,extra=side!=null?side.Total:0,main=play||choosing||end?game.Stake:game.Bet;
  Ui.Text(w-420,118,Ui.Money(main+extra),40,Ui.Gold,true,TextAnchor.MiddleRight,386);Ui.Text(w-420,164,extra>0?Ui.Money(main)+" al tavolo, "+Ui.Money(extra)+" dalla folla":people>0?people+" curiosi attorno":"sul tavolo",15,Ui.Soft,true,TextAnchor.MiddleRight,386);
  if(town){
   int skill=town.sim.Done("won"),rank=skill>=30?2:skill>=10?1:0;string read=rank<1?"":client==Client.InBorghese?"Scarpe lucide, sguardo fermo: è un agente":client==Client.Riccone?"Orologio vero, risata facile: portafoglio gonfio":rank>1?(npc.recall>.95f?"Non perde un movimento":npc.recall>.8f?"Segue, ma si distrae":"Ha già la testa altrove"):"";
   if(read!="")Ui.Text(w-520,188,read,15,Ui.Amber,true,TextAnchor.MiddleRight,486);
   if(Gig>0)Ui.Text(w-420,210,gigLeft>0&&!end?"Mani rimaste: "+gigLeft:"",18,Ui.Soft,true,TextAnchor.MiddleRight,386);else if(town.sim.Streak>1){Ui.Text(w-420,210,town.sim.Streak+" di fila",22,Ui.Gold,true,TextAnchor.MiddleRight,386);for(int i=0;i<Mathf.Min(10,town.sim.Streak);i++)Ui.Diamond(w-42-i*17,252,5,Ui.Gold);}
  }
  int marked=end?game.Die:choosing&&!game.Caught?npc.Choose():play&&!busy&&age>=1.1f&&armed<0?(drag>=0?drag:current):-1;
  if(marked>=0){
   Vector3 q=cam.WorldToScreenPoint(cups[marked].position+Vector3.up*.16f);float x=q.x/Ui.Scale,y=h-q.y/Ui.Scale;Ui.Diamond(x,y-8,6,choosing?Ui.Amber:Ui.Mint);
   if(choosing||end){string s=end?"La pallina":GuestName;float k=Ui.Measure(s,15,true)+26;Ui.Panel(x-k/2,y-50,k,30,Ui.Ink,15);Ui.Text(x-k/2,y-48,s,15,Ui.Ivory,true,TextAnchor.MiddleCenter,k);}
  }
  // dopo il trucco chi tiene banco sa sempre dov'è finito il dado
  if((play||choosing)&&game.Used&&!game.Caught&&!busy){Vector3 q=cam.WorldToScreenPoint(cups[game.Die].position+Vector3.up*.16f);float x=q.x/Ui.Scale,y=h-q.y/Ui.Scale;Ui.Diamond(x,y-8,6,Ui.Gold);float k=Ui.Measure("La pallina è qui",15,true)+26;Ui.Panel(x-k/2,y-50,k,30,Ui.Ink,15);Ui.Text(x-k/2,y-48,"La pallina è qui",15,Ui.Gold,true,TextAnchor.MiddleCenter,k);}
  void Say(string s,Color tone){float k=Ui.Measure(s,20,true)+56;Ui.Panel(c-k/2,h-158,k,48,Ui.Ink,24);Ui.Text(c-k/2,h-149,s,20,tone,true,TextAnchor.MiddleCenter,k);}
  void Row(params (string key,string text)[] keys){
   float k=24;foreach(var (a,b) in keys)k+=Mathf.Max(26,14+a.Length*9)+Ui.Measure(b,17,true)+42;float x=c-k/2+18;Ui.Panel(c-k/2,h-94,k,52,Ui.Ink,26);
   foreach(var (a,b) in keys){Ui.Key(x,h-81,a,b);x+=Mathf.Max(26,14+a.Length*9)+Ui.Measure(b,17,true)+42;}
  }
  if(p==Phase.PlaceBet){
   if(game.Bet==0)Say("Servono contanti: raccogli lattine in giro, poi torna",Ui.Amber);
   else{Say(npc.stake>Offer?GuestName+" ci pensa, poi annuisce":GuestName+" mette sul tavolo "+Ui.Money(game.Bet),Ui.Ivory);if(Gig>0)Row(("E","Accetta "+Ui.Money(game.Bet)));else if(Pitched)Row(("A",none),("D","Tratta"),("E","Accetta "+Ui.Money(game.Bet)));else Row(("A",none),("D","Tratta"),("S","Un altro cliente"),("E","Accetta "+Ui.Money(game.Bet)));}
  }
  if(play){
   if(age<1.1f)Say("Guarda bene dov'è la pallina",Ui.Ivory);
   else if(armed>=0){Gauge(c,h-77);}
   else if(!busy){
    if(drag>=0)Row(("DX",lifted?"Abbassa":"Solleva"));
    else if(game.Moves==0){Row(("SX","Trascina un bicchiere su un altro"));if(flash>0)Say(feedback,Ui.Amber);}
    else{if(game.Used)Row(("Spazio","Fai scegliere"));else Row(Moves().ToArray());if(flash>0)Say(feedback,game.Used?Ui.Mint:Ui.Amber);}
   }
  }
  if(choosing)Say(game.Caught?"Ti ha visto la mano":GuestName+" indica il bicchiere "+(slots[npc.Choose()]+1),Ui.Amber);
  if(end){
   int total=delta+SideDelta;Say(game.Caught?"Trucco scoperto: pagate tutti":total<0?GuestName+" ha indovinato: il banco paga "+Ui.Money(-total):total>=0?"Il banco incassa "+Ui.Money(total):"Il banco paga "+Ui.Money(-total),total>=0?Ui.Mint:Ui.Loss);
   if(age>.6f)Row(("E",Gig>0?gigLeft>0?"Avanti il prossimo":"Saluta tutti":town&&town.sim.Cash<2?"Lascia il tavolo: servono $2":rage?"Ti ha visto…":Parting?GuestName+" ha finito: salutalo":"Un'altra mano"),("Esc","Alzati"));
  }else if(armed<0)Ui.Key(34,h-60,"Esc",game.funds.Pot>0?"Cedi la puntata":"Alzati");
 }
}
}
