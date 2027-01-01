using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Dietro al tavolo: i clienti si siedono e puntano uno alla volta, voi chiudete le puntate, girate la ruota o date le carte, poi si fanno i conti.
/// Un tasto solo per andare avanti, e fa sempre la cosa giusta. Chi vuole barare preme Q prima di cominciare.
/// </summary>
public partial class Town {
 enum Beat {Arrivi,Puntate,Pronti,Colore,Trucco,Corsa,Clienti,Banco,Conti,Paga,Fine}
 Beat beat;float beatAge;string dealKind;float cursor,sweep;readonly int[] stakes=new int[3];readonly string[] who=new string[3];readonly bool[] here1=new bool[3];
 /// <summary>Cambia a ogni turno al tavolo: clienti nuovi.</summary>
 public int DealSeed{get;private set;}
 HouseBlackjack bank;HouseRoulette ruota;readonly Queue<int> toBet=new Queue<int>();readonly Dictionary<HouseRoulette.Bet,Transform> chips=new Dictionary<HouseRoulette.Bet,Transform>();readonly Transform[] piles1=new Transform[3];
 readonly Vector3[] reach1=new Vector3[3];readonly float[] reachAge={9,9,9},talkAge={9,9,9};readonly string[] talk1={"","",""};readonly Color[] talkTone=new Color[3];
 readonly Queue<System.Action> toPay=new Queue<System.Action>();bool rigged,tried,holeUp,bankWins;string rigColor="";float peek=9;int payoff;System.Action after;
 static readonly string[] boys={"Milo","Elia","Teo","Bruno","Santo","Pietro","Nello","Ciro"},girls1={"Nora","Ada","Livia","Greta","Emma","Dina","Iris","Mina"};
 static readonly string[] happy1={"Evviva!","Grazie!","Lo sapevo!","Ancora!"},sad1={"Uffa","Peccato","Ci rifaremo","Sigh"};
 bool Cards1=>dealKind=="blackjack";bool Wheel1=>dealKind=="roulette";
 void Go(Beat b){beat=b;beatAge=0;turnOf=b==Beat.Fine?9:b<Beat.Corsa?2:3;}
 void Deal(string kind,Transform at){
  Dealing=at;dealKind=kind;DealSeed=luck.Next(99999);for(int i=0;i<3;i++){who[i]=null;here1[i]=false;}Play("deal",at);floor.Refresh();NewDeal();
 }
 void NewDeal(){
  sweep=0;int hour=Venues.Goods[dealKind].Hour;for(int i=0;i<3;i++)stakes[i]=Mathf.Max(5,Hustle.Deal.Stake(hour,luck)/3/5*5);
  // chi ha prenotato porta i suoi soldi: tre mani, divise fra tutti
  var party=Booked;if(party!=null)for(int i=0;i<3;i++)stakes[i]=Mathf.Max(5,party.Pay/9/5*5);
  int cover=Mathf.Max(9,sim.Cash+DeskChips);if(stakes.Sum()>cover)for(int i=0;i<3;i++)stakes[i]=Mathf.Max(1,cover/3);
  result=null;after=null;gameAge=0;rigged=tried=holeUp=false;rigColor="";peek=9;payoff=0;toBet.Clear();toPay.Clear();chips.Clear();mineCards.Clear();bank=null;ruota=null;felt.Clear();for(int i=0;i<3;i++){piles1[i]=null;reachAge[i]=9;}
  Go(Beat.Arrivi);
 }
 void Settle(int value,bool caught,string line){
  var party=Booked;gameAge=1;Go(Beat.Fine);Outcome(line,value>0);Send("deal "+value+" "+(caught?1:0)+" "+(party!=null?party.Id:0)+" "+DeskKey);Sound.Play(caught?"sconfitta":value>0?"cassa":"delusione",.8f);if(value>0)life.Burst(Dealing.position+Vector3.up*1.1f,Mathf.Clamp(5+value/14,6,30),Mathf.Clamp(value/40,0,10));
 }
 // ---------------------------------------------------------------- dove stanno le cose
 static Vector3 GuestSeat(string kind,int g)=>Floor.Seat(kind,g+1,out _);
 /// <summary>Dove poggia le fiche il cliente: davanti a lui, sempre.</summary>
 static Vector3 GuestSpot(string kind,int g){var p=GuestSeat(kind,g);return kind=="poker"?new Vector3(p.x*.42f,.853f,p.z*.42f):kind=="dice"?new Vector3(p.x,.916f,-.28f):new Vector3(p.x*.568f,.935f,p.z*.577f);}
 static float GuestYaw(Vector3 p)=>Mathf.Atan2(-p.x,-p.z)*Mathf.Rad2Deg;
 static Vector3 GuestCard(int g,int i){var p=GuestSpot("blackjack",g);var d=new Vector3(-p.x,0,-p.z).normalized;var s=new Vector3(d.z,0,-d.x);return p+d*(.24f+i*.012f)+s*(-.03f+i*.055f)+Vector3.up*.0018f*i;}
 static Vector3 OwnCard(int i)=>new Vector3(.12f-i*.145f,.9345f+i*.0012f,.0f);
 void GuestSay(int g,string s,Color? tone=null){talk1[g]=s;talkAge[g]=0;talkTone[g]=tone??Ui.Ivory;}
 string Who1(int g)=>who[g]??"Cliente";
 // ---------------------------------------------------------------- un fotogramma
 void HouseTick(Controls input,float dt){
  beatAge+=dt;peek+=dt;if(covered>0)covered-=dt;sweep+=dt;cursor=Mathf.PingPong(sweep*.8f,1);for(int i=0;i<3;i++){reachAge[i]+=dt;talkAge[i]+=dt;}
  for(int g=0;g<3;g++){var b=floor.Guest(g,out bool sat);if(!b)continue;if(sat&&!here1[g]){here1[g]=true;var pool=b.look.sex==1?girls1:boys;who[g]=g==0&&Booked!=null?People.Who(Booked.Who).Name:pool[(DealSeed+g*3)%pool.Length];}
   var m=b.move;float k=reachAge[g]<.8f?Mathf.Sin(reachAge[g]/.8f*Mathf.PI):0;m.hold[1]=k;if(k>0)m.grab[1]=b.transform.InverseTransformPoint(W(reach1[g]+Vector3.up*.06f));}
  Peek();bool go=input.use||input.press;
  switch(beat){
   case Beat.Arrivi: // si aspetta che siano seduti davvero: nessuna fiche senza un padrone
    if(here1.All(h=>h)||beatAge>16&&here1.Any(h=>h)){if(beatAge<.5f)break;OpenBets();}break;
   case Beat.Puntate:if(beatAge>.95f&&!felt.Busy){if(toBet.Count>0){beatAge=0;PlaceBet(toBet.Dequeue());}else{Speak(Wheel1?"Avete puntato tutti?":"Puntate fatte?");for(int g=0;g<3;g++)if(here1[g])GuestSay(g,"Sì!");Go(Beat.Pronti);}}break;
   case Beat.Pronti:if(beatAge<.35f)break;
    if(go)Run1();else if(input.pulse&&!tried){if(Wheel1)Go(Beat.Colore);else{sweep=0;Go(Beat.Trucco);}Sound.Play("tocco",.5f);}break;
   case Beat.Colore:if(input.pulse){Go(Beat.Pronti);break;}if(input.slot>0&&input.slot<4){rigColor=new[]{"rosso","nero","zero"}[input.slot-1];sweep=0;Go(Beat.Trucco);Sound.Play("tocco",.5f);}break;
   case Beat.Trucco:if(beatAge<.25f||!go&&!input.pulse)break;Sleight1();break;
   case Beat.Corsa:if(felt.Busy||wheel&&wheel.Spinning)break;if(after!=null){var f=after;after=null;f();}break;
   case Beat.Clienti:if(felt.Busy)break;if(input.fire){peek=0;break;}if(bank.Turn>2){Go(Beat.Banco);break;}if(go)ServeGuest();break;
   case Beat.Banco:if(felt.Busy)break;
    if(!holeUp){if(input.fire){peek=0;break;}if(bank.Natural||bank.Turn>3){Reveal1();break;}if(go)Reveal1();break;}
    if(bank.Turn>3){if(beatAge>.5f)Go(Beat.Conti);break;}if(!go)break;
    if(bank.Bank()){int i=bank.Own.Count-1;mineCards.Add(felt.Card(bank.Own[i],ShoeAt,OwnCard(i),180,true,0,1.15f));Gesture("push");int t=Blackjack.Total(bank.Own);Speak(t>21?"Il banco sballa!":"Il banco ha "+t);beatAge=0;if(t>21)bank.Bank();}else{Speak("Il banco sta a "+Blackjack.Total(bank.Own));Gesture("wave");beatAge=0;}break;
   case Beat.Conti:if(beatAge>.3f&&go){Accounts();Go(Beat.Paga);}break;
   case Beat.Paga:if(beatAge<.55f||felt.Busy)break;beatAge=0;if(toPay.Count>0)toPay.Dequeue()();else{int tip=stakes.Where((s,g)=>here1[g]).Sum()/10,sum=Mathf.Clamp(payoff,-sim.Cash-DeskChips,99999);Settle(sum+tip,false,(sum>0?"Banco +"+Ui.Money(sum):sum<0?"Banco −"+Ui.Money(-sum):"Banco pari")+"  ·  mance "+Ui.Money(tip));Speak(sum>=0?"La casa ringrazia":"La casa si rifarà");}break;
   case Beat.Fine:if(!felt.Busy&&gameAge>1.4f&&go){if(sim.Cash+DeskChips>5)NewDeal();else LeaveTable();}break;
  }
 }
 // ---------------------------------------------------------------- le puntate
 void OpenBets(){
  Speak("Fate il vostro gioco");for(int g=0;g<3;g++)if(!here1[g])stakes[g]=0;if(Wheel1)ruota=new HouseRoulette(luck,stakes);
  for(int r=0;r<2;r++)for(int g=0;g<3;g++)if(here1[g]&&(r==0||Wheel1&&luck.Next(2)==0))toBet.Enqueue(g);Go(Beat.Puntate);
 }
 void PlaceBet(int g){
  Vector3 to;int sum;string on="";if(Wheel1){var b=ruota.Place(g);to=Middle(b.Cell)+new Vector3((g-1)*.03f,0,0);sum=b.Amount;on="  ·  "+Name(b.Cell);}else{to=GuestSpot(dealKind,g);sum=stakes[g];}
  var seat=GuestSeat(dealKind,g);var from=new Vector3(seat.x*.8f,1.05f,seat.z*.8f);var pile=felt.Stack(sum,from,to,.25f);if(Wheel1)chips[ruota.Bets[ruota.Bets.Count-1]]=pile;else piles1[g]=pile;reach1[g]=to;reachAge[g]=0;GuestSay(g,Ui.Money(sum)+on,Ui.Gold);
 }
 // ---------------------------------------------------------------- la mano svelta
 void Sleight1(){
  float green=sim.Sleight+(covered>0?.12f:0);bool ok=Mathf.Abs(cursor-.5f)<green,bad=covered<=0&&(cursor<.12f||cursor>.88f);tried=true;
  if(bad&&luck.Next(100)<55){for(int g=0;g<3;g++)if(here1[g])GuestSay(g,new[]{"Ehi!","Imbroglione!","Ti ho visto!"}[g],Ui.Loss);Settle(-stakes.Sum(),true,Wheel1?"Ti hanno visto toccare la ruota":"Qualcuno ha visto la mano muoversi");return;}
  rigged=ok;Sound.Play(ok?"striscio":"urto",.5f);Tell(ok?"Nessuno ha visto. Adesso vai avanti come se niente fosse":"Troppo lento: questa mano resta onesta");Go(Beat.Pronti);
 }
 // ---------------------------------------------------------------- si gioca
 void Run1(){
  Gesture("push");if(Wheel1){Speak("Rien ne va plus!");int n=rigged?ruota.Steer(rigColor):luck.Next(37);ruota.Number=n;Go(Beat.Corsa);wheel.Spin(n,()=>after=()=>Called(n));return;}
  if(Cards1){
   shoe??=new Shoe(luck);bank=new HouseBlackjack(shoe,luck,stakes,rigged);Speak("Carte!");float w=.15f;for(int r=0;r<2;r++){for(int g=0;g<3;g++)if(here1[g]){felt.Card(bank.Hands[g][r],ShoeAt,GuestCard(g,r),GuestYaw(GuestSpot("blackjack",g)),true,w,1.15f);w+=.48f;}mineCards.Add(felt.Card(bank.Own[r],ShoeAt,OwnCard(r),180,r==0,w,1.15f));w+=.6f;}
   Go(Beat.Corsa);after=()=>{peek=0;Go(bank.Turn<3?Beat.Clienti:Beat.Banco);};return;}
  bankWins=luck.NextDouble()<(rigged?.9:.53);Unfold(bankWins);Go(Beat.Corsa);after=()=>{Speak(dealKind=="dice"?bankWins?"Sette! Vince il banco":"Vincono i clienti":dealKind=="poker"?bankWins?"Colore del banco":"Full del cliente":bankWins?"Vince il banco":"Vince il punto");Cheer1(g=>bankWins?-1:1);Go(Beat.Conti);};
 }
 void Called(int n){
  Speak(n==0?"0, verde!":Games.Red(n)?n%2==0?n+", rosso, pari!":n+", rosso, dispari!":n%2==0?n+", nero, pari!":n+", nero, dispari!");felt.Stack(1,Middle("n"+n)+Vector3.up*.3f,Middle("n"+n)+Vector3.up*.04f,.05f,"bicchiere");history.Insert(0,n);if(history.Count>8)history.RemoveAt(8);
  Cheer1(g=>ruota.Bets.Where(b=>b.Who==g).Sum(b=>ruota.Pays(b)));Go(Beat.Conti);
 }
 void Cheer1(System.Func<int,int> sum){for(int g=0;g<3;g++){if(!here1[g])continue;int v=sum(g);if(v>0)floor.Cheer(g,1.8f);GuestSay(g,v>0?happy1[luck.Next(4)]:v<0?sad1[luck.Next(4)]:"Pari",v>0?Ui.Mint:Ui.Ivory);}}
 void ServeGuest(){
  int g=bank.Turn;if(!here1[g]){while(bank.Turn==g)bank.Serve();return;}int n=bank.Hands[g].Count;
  if(bank.Serve()){felt.Card(bank.Hands[g][n],ShoeAt,GuestCard(g,n),GuestYaw(GuestSpot("blackjack",g)),true,0,1.15f);Gesture("push");int t=Blackjack.Total(bank.Hands[g]);GuestSay(g,t>21?"Sballato!":t==21?"Ventuno!":"Grazie",t>21?Ui.Loss:Ui.Ivory);if(t>21)Sound.Play("delusione",.3f);}else{GuestSay(g,"Sto così");Gesture("wave");}
 }
 void Reveal1(){holeUp=true;peek=9;felt.Flip(mineCards[1],180,.1f);Speak(bank.Natural?"Blackjack del banco!":"Il banco ha "+Blackjack.Total(bank.Own));beatAge=0;}
 /// <summary>La carta coperta si solleva verso di voi: i clienti ne vedono solo il dorso.</summary>
 void Peek(){if(!Cards1||holeUp||mineCards.Count<2||felt.Busy)return;var t=mineCards[1];float k=peek<1.9f?Mathf.Clamp01(peek*5)*Mathf.Clamp01((1.9f-peek)*5):0;t.localPosition=OwnCard(1)+Vector3.up*.1f*k;t.localRotation=Quaternion.Euler(-112*k,0,0)*Felt.Lay(180,false);}
 /// <summary>Un conto alla volta, da sinistra a destra: chi vince incassa, a chi perde si ritira la puntata.</summary>
 void Accounts(){
  var rack=Wheel1?new Vector3(.4f,.95f,.56f):dealKind=="poker"?new Vector3(0,.87f,.5f):dealKind=="dice"?new Vector3(0,.93f,.45f):Rack;
  void One(int g,int win,Transform pile,int stake){toPay.Enqueue(()=>{payoff-=win;if(pile){var at=pile.localPosition;if(win>0)felt.Stack(Mathf.Min(win,2000),rack,at+new Vector3(.09f,0,0),0);else if(win<0)felt.Move(pile,rack,0,.5f,"striscio",()=>felt.Remove(pile));reach1[g]=at;if(win>=0)reachAge[g]=0;}Gesture(win>0?"push":"tap");GuestSay(g,win>0?"+"+Ui.Money(win):win<0?"−"+Ui.Money(-win):"Pari",win>0?Ui.Mint:win<0?Ui.Loss:Ui.Ivory);});}
  if(Wheel1){foreach(var b in ruota.Bets.OrderBy(b=>ruota.Wins(b)?0:1))One(b.Who,ruota.Pays(b),chips[b],b.Amount);return;}
  for(int g=0;g<3;g++)if(here1[g])One(g,Cards1?-bank.Verdict(g)*stakes[g]:bankWins?-stakes[g]:stakes[g],piles1[g],stakes[g]);
 }
 /// <summary>Dadi, poker e baccarat: succede sul tavolo l'esito già deciso.</summary>
 void Unfold(bool win){
  switch(dealKind){
   case "dice":{var seven=new[]{(1,6),(2,5),(3,4),(4,3),(5,2),(6,1)};var other=new[]{(4,6),(5,5),(6,2),(4,4),(3,1),(6,5)};var (a,b)=(win?seven:other)[luck.Next(6)];var from=new Vector3(.9f,1.2f,.5f);felt.Die(from,new Vector3(-.55f,.957f,.08f),a,luck.Next(360),0);felt.Die(from+new Vector3(.1f,0,.05f),new Vector3(-.32f,.957f,-.07f),b,luck.Next(360),.06f);break;}
   case "poker":{ // due carte a testa, cinque in tavola e le proprie due: il punto si vede davvero
     float w=0;for(int r=0;r<2;r++)for(int g=0;g<3;g++)if(here1[g]){felt.Card(luck.Next(52),new Vector3(0,.95f,.6f),GuestSpot("poker",g)+new Vector3(-.2f+r*.06f,.0005f*r,.16f),0,false,w);w+=.2f;}
     int s=luck.Next(4);int[] board=win?new[]{s*13+1,s*13+6,(s+1)%4*13+10,s*13+9,(s+2)%4*13+3}:new[]{12,25,4,(s+1)%4*13+8,17},mine2=win?new[]{s*13+12,s*13+3}:new[]{7,22};var his=new[]{38,43};
     for(int i=0;i<5;i++)felt.Card(board[i],new Vector3(0,.95f,.6f),new Vector3(.26f-i*.13f,.8535f,.02f),180,true,w+i*.42f);for(int i=0;i<2;i++)felt.Card(mine2[i],new Vector3(0,.95f,.6f),new Vector3(.065f-i*.13f,.8535f,.3f),180,true,w+2.3f+i*.3f);if(!win)for(int i=0;i<2;i++)felt.Card(his[i],GuestSpot("poker",1)+new Vector3(0,.05f,.16f),GuestSpot("poker",1)+new Vector3(-.06f+i*.13f,.002f,.2f),180,true,w+3f+i*.25f);break;}
   default:{shoe??=new Shoe(luck);Baccarat b;int guard=0;do b=new Baccarat(shoe);while(b.Winner!=(win?1:0)&&guard++<400);deal=b;float w=0;for(int i=0;i<3;i++)for(int q=0;q<2;q++){var l=q==0?b.Punto:b.Banco;if(i<l.Count){felt.Card(l[i],ShoeAt,Table(q==1,i),i==2?90:180,true,w);w+=.6f;}}break;}
  }
 }
 // ---------------------------------------------------------------- scritte
 /// <summary>Le tappe in alto, una frase su cosa succede, i tasti in basso. Niente da indovinare.</summary>
 void HouseHud(){
  var steps=Wheel1?new[]{"Puntate","Ruota","Conti"}:Cards1?new[]{"Puntate","Carte","Clienti","Banco","Conti"}:new[]{"Puntate","Mano","Conti"};
  int now=beat<Beat.Corsa?0:beat==Beat.Corsa?1:beat==Beat.Clienti?2:beat==Beat.Banco?3:steps.Length-1;float sw=132,sx=(Ui.W-sw*steps.Length)/2;
  for(int i=0;i<steps.Length;i++){bool on=i==now,past=i<now;Ui.Panel(sx+i*sw+4,24,sw-8,32,on?Ui.Gold:Ui.A(Ui.Night,past?.85f:.6f),9);Ui.Text(sx+i*sw,26,steps[i],16,on?Ui.Night:past?Ui.Mint:Ui.Soft,true,TextAnchor.MiddleCenter,sw);}
  for(int g=0;g<3;g++){
   if(!here1[g])continue;var seat=GuestSeat(dealKind,g);var head=new Vector3(seat.x*.9f,1.66f,seat.z*.9f);bool turn=beat==Beat.Clienti&&bank!=null&&bank.Turn==g;Tag(head,Who1(g),turn?Ui.Gold:Ui.Soft,turn?19:15);
   if(talkAge[g]<2.2f&&talk1[g]!="")Tag(head-Vector3.up*.17f,talk1[g],Ui.A(talkTone[g],Mathf.Clamp01((2.2f-talkAge[g])*3)),19);else if(turn&&!felt.Busy)Tag(head-Vector3.up*.17f,bank.Wants?"Carta!":"Sto così",Ui.Gold,21);
   if(bank!=null&&!Busy1)Tag(GuestSpot("blackjack",g)+new Vector3(0,.1f,-.04f),Total1(bank.Hands[g]),Blackjack.Total(bank.Hands[g])>21?Ui.Loss:turn?Ui.Gold:Ui.Ivory,turn?23:18);
  }
  if(bank!=null&&!Busy1&&mineCards.Count>1){int all=Blackjack.Total(bank.Own);string s=holeUp?Total1(bank.Own):peek<1.9f?"Hai "+all+", lo sai solo tu":Blackjack.Total(bank.Own.Take(1).ToList())+" + coperta";Tag(new Vector3(.3f,.95f,.02f),s,all>21&&holeUp?Ui.Loss:Ui.Gold,holeUp?24:17);}
  if(deal!=null&&dealKind=="baccarat"&&beat>=Beat.Conti){Tag(new Vector3(-.46f,.95f,-.06f),"Punto "+Baccarat.Total(deal.Punto),Ui.Ivory,18);Tag(new Vector3(.4f,.95f,-.06f),"Banco "+Baccarat.Total(deal.Banco),Ui.Ivory,18);}
  if(ruota!=null)Board1();string line="";int sitting=here1.Count(h=>h);
  switch(beat){
   case Beat.Arrivi:line="I clienti stanno prendendo posto  ·  "+sitting+" su 3";Hints(("Esc","Lascia il tavolo"));break;
   case Beat.Puntate:line="Stanno puntando, aspetta che finiscano";break;
   case Beat.Pronti:line=rigged?"Trucco pronto. Nessuno sospetta niente":"Hanno puntato tutti. In gioco "+Ui.Money(ruota!=null?ruota.Bets.Sum(b=>b.Amount):stakes.Sum());string e=Wheel1?"Chiudi le puntate e gira":Cards1?"Distribuisci le carte":dealKind=="dice"?"Lancia i dadi":"Dai le carte";if(tried)Hints(("E",e),("Esc","Lascia il tavolo"));else Hints(("E",e),("Q",Wheel1?"Trucca la ruota":Cards1?"Mescola a modo tuo":"Bara"),("Esc","Lascia il tavolo"));break;
   case Beat.Colore:line="Dove la fai cadere? Guarda cosa conviene al banco";Hints(("1","Rosso  "+Signed(ruota.Expect("rosso"))),("2","Nero  "+Signed(ruota.Expect("nero"))),("3","Zero  "+Signed(ruota.Expect("zero"))),("Q","Lascia perdere"));break;
   case Beat.Trucco:line="Ferma la lama nel verde. Ai bordi ti vedono";Blade();Hints(("E","Adesso"));break;
   case Beat.Corsa:line=Wheel1?"La pallina gira":Cards1?"Una carta a testa, poi la tua. La seconda tua resta coperta":"";break;
   case Beat.Clienti:if(!felt.Busy&&bank.Turn<3){line=bank.Wants?Who1(bank.Turn)+" chiede carta":Who1(bank.Turn)+" sta";Hints(("E",bank.Wants?"Dai la carta":"Passa oltre"),("F","Guarda la tua coperta"));}break;
   case Beat.Banco:if(felt.Busy)break;if(!holeUp){line="Tocca a te";Hints(("E","Scopri la tua carta"),("F","Guardala prima"));}else if(bank.Turn<4){line=bank.MustDraw?"Sotto il 17 il banco pesca":"Da 17 in su il banco si ferma";Hints(("E",bank.MustDraw?"Prendi una carta":"Fermati"));}break;
   case Beat.Conti:line="Chi ha vinto incassa, il resto è della casa";Hints(("E","Fai i conti"));break;
   case Beat.Fine:Hints(("E","Altra mano"),("Esc","Lascia il tavolo"));break;
  }
  if(line!="")Ui.Text(Ui.W/2-500,beat==Beat.Trucco?Ui.H-164:Ui.H-106,line,20,Ui.Ivory,true,TextAnchor.MiddleCenter,1000);
 }
 bool Busy1=>felt.Busy&&beat==Beat.Corsa;
 static string Total1(List<int> h){int t=Blackjack.Total(h);return h.Count==2&&t==21?"Blackjack":t>21?t+" sballa":t.ToString();}
 static string Signed(int v)=>(v<0?"−":"+")+Ui.Money(Mathf.Abs(v));
 /// <summary>Quanto c'è su ogni casella: serve a capire dove pende il tavolo.</summary>
 void Board1(){
  var rows=ruota.Bets.GroupBy(b=>b.Cell).Select(g=>(cell:g.Key,sum:g.Sum(b=>b.Amount))).OrderByDescending(r=>r.sum).ToList();if(rows.Count==0)return;float w=196,x=Ui.W-w-26,y=96;Ui.Panel(x,y,w,40+rows.Count*28,Ui.A(Ui.Night,.84f),12);Ui.Text(x+14,y+7,"Sul tavolo",14,Ui.Soft,true);Ui.Text(x,y+5,Ui.Money(rows.Sum(r=>r.sum)),17,Ui.Gold,true,TextAnchor.MiddleRight,w-14);
  for(int i=0;i<rows.Count;i++){var (cell,sum)=rows[i];float q=y+36+i*28;bool win=beat>=Beat.Conti&&ruota.Number>=0&&Games.Roulette(cell,ruota.Number)>0;string n=Name(cell);var dot=cell=="rosso"||cell[0]=='n'&&cell!="nero"&&Games.Red(int.Parse(cell.Substring(1)))?(Color)new Color32(200,44,46,255):cell=="nero"||cell[0]=='n'?(Color)new Color32(60,56,66,255):Ui.Soft;Ui.Panel(x+14,q+6,12,12,dot,6);Ui.Text(x+34,q,char.ToUpperInvariant(n[0])+n.Substring(1),15,win?Ui.Mint:Ui.Ivory,true);Ui.Text(x,q,Ui.Money(sum),15,win?Ui.Mint:Ui.Ivory,true,TextAnchor.MiddleRight,w-14);}
 }
 void Blade(){const float bw=420;float bx=(Ui.W-bw)/2,by=Ui.H-112,green=sim.Sleight+(covered>0?.12f:0);Ui.Panel(bx,by,bw,10,new Color(1,1,1,.16f),5);if(covered<=0)foreach(float q in new[]{0f,.88f})Ui.Panel(bx+bw*q,by,bw*.12f,10,Ui.Loss,5);Ui.Panel(bx+bw*(.5f-green),by,bw*green*2,10,Ui.Mint,5);Ui.Panel(bx+bw*cursor-2,by-8,4,26,Ui.Ivory,2);}
 // ---------------------------------------------------------------- la sfida al Barone: primo a tre
 bool duello;int mineWon,hisWon;float sleeve=-1;bool cheats,decoy;public bool Duelling=>sim.Current!=null&&sim.Current.Place=="@duello";
 bool Challenge1(Transform at){if(!at||!Send("duel open")){Tell("Servono "+Ui.Money(Sim.DuelStake)+" per sedersi col Barone");return false;}duello=true;mineWon=hisWon=0;Play("blackjack",at);Speak("Si accomodi. Primo a tre. E mi guardi le maniche, se ci riesce.");return true;}
 /// <summary>Alzarsi a metà vuol dire perdere.</summary>
 void Forfeit(){if(!duello)return;duello=false;Send("duel lose");Tell("Ti sei alzato: la posta resta al Barone");}
 /// <summary>Dopo che il banco ha scoperto: il Barone può infilare la mano nella manica. Vero finché dura il gesto.</summary>
 bool Sleeve(Controls input){
  int d=Blackjack.Total(hand.Dealer),p=Blackjack.Total(hand.Player);
  if(sleeve<0){bool losing=p<=21&&(d>21||d<p);cheats=losing&&covered<=0&&luck.Next(100)<62;decoy=!cheats&&luck.Next(100)<34;if(!cheats&&!decoy)return false;sleeve=0;Sound.Play("striscio",.25f);}
  if(sleeve>1.7f)return false;sleeve+=Time.deltaTime;if(dealer){var m=dealer.move;float k=Mathf.Sin(Mathf.Clamp01(sleeve/1.7f)*Mathf.PI);m.hold[0]=1;m.grab[0]=cheats?new Vector3(.2f,1.02f+.06f*k,.3f):new Vector3(-.06f,1.62f,.26f);}
  if(input.fire){sleeve=9;if(cheats){cheats=false;Speak("…Ottimo occhio. La mano è sua.");Point1(true,"Beccato! La carta era nella manica");}else{Speak("Mi stavo grattando il naso. La mano è mia.");Point1(false,"Non stava barando");}return true;}
  if(sleeve>1.7f&&cheats){int n=hand.Dealer.Count-1,rest=Blackjack.Total(hand.Dealer.Take(n).ToList()),want=Mathf.Clamp(Mathf.Min(21,Blackjack.Total(hand.Player)+1)-rest,1,10);var at=dealerCards[n].localPosition;felt.Remove(dealerCards[n]);hand.Dealer[n]=want-1;dealerCards[n]=felt.Card(want-1,at+Vector3.up*.02f,at,0,true,0,1.36f);cheats=false;return true;}
  return sleeve<=1.7f;
 }
 void Point1(bool me,string line){if(me)mineWon++;else hisWon++;Outcome(line+"  ·  "+mineWon+" a "+hisWon,me);Sound.Play(me?"vittoria":"delusione",.6f);turnOf=9;gameAge=1;}
 void DuelScore(){
  int d=Blackjack.Total(hand.Dealer),p=Blackjack.Total(hand.Player);if(p<=21&&d<=21&&p==d){Outcome("Pari  ·  "+mineWon+" a "+hisWon,false);turnOf=9;gameAge=1;Speak("Pari. Si rifà.");return;}bool me=p<=21&&(d>21||p>d);Speak(me?mineWon==2?"…":"Questa è sua":p>21?"Troppa fretta":"Come suo zio");Point1(me,me?"Mano tua":"Mano al Barone");
 }
 /// <summary>Tre mani: la partita è chiusa.</summary>
 bool DuelOver(){if(!duello||mineWon<3&&hisWon<3)return false;bool won=mineWon>2;duello=false;Send(won?"duel win":"duel lose");LeaveTable();if(won){Sound.Play("missione",1);life.Burst(player.transform.position+player.transform.forward*1.5f+Vector3.up,40,14);}else Tell("Il Barone si tiene la posta. Il tavolo resta lì.");return true;}
 void DuelHud(){if(!duello)return;float c=Ui.W/2;Ui.Text(c-330,30,"Tu",20,Ui.Ivory,true,TextAnchor.MiddleRight,240);Ui.Text(c+90,30,Tale.Baron,20,Ui.Ivory,true);for(int i=0;i<3;i++){Ui.Diamond(c-20-i*22,46,7,i<mineWon?Ui.Mint:Ui.A(Ui.Ivory,.2f));Ui.Diamond(c+20+i*22,46,7,i<hisWon?Ui.Loss:Ui.A(Ui.Ivory,.2f));}if(sleeve>=0&&sleeve<=1.7f)Hints(("F","«Ti ho visto!»"));}
}
}
