using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Giochi dal vivo: ci si siede al tavolo, il croupier dà le carte, la ruota gira davvero. A schermo restano solo i tasti.</summary>
public partial class Town {
 string game;Transform place;Felt felt;Reels reels;RouletteWheel wheel;Puppet dealer;int turnOf;float gameAge,sayAge=9,pushed,handAge=9;string dealerSays="",result;bool resultGood;
 Vector3 dealAt;float dealAge=9,dealTime=1;Transform stakePile,ghost;readonly List<Transform> mineCards=new List<Transform>(),dealerCards=new List<Transform>();int bet=10;Blackjack hand;Baccarat deal;int side;Shoe shoe;readonly System.Random luck=new System.Random();
 readonly Dictionary<string,int> bets=new Dictionary<string,int>(),lastBets=new Dictionary<string,int>();readonly Dictionary<string,Transform> piles=new Dictionary<string,Transform>();readonly List<int> history=new List<int>();string hover;Vector2 glance;HandPair paws;Transform pawsRoot;string gesture="";
 public bool Gaming=>game!=null;public void Sit(string kind,Transform at)=>Play(kind,at);public bool StandUp()=>LeaveTable();public string GameName=>game;
 static readonly int[] steps={5,10,25,50,100,250,500,1000};
 Vector3 W(Vector3 local)=>place.TransformPoint(local);
 static readonly Vector3 Rack=new Vector3(0,.95f,.1f),ShoeAt=new Vector3(.74f,.985f,-.14f),Discard=new Vector3(-.78f,1.0f,.08f);
 // ---------------------------------------------------------------- sedersi e alzarsi
 void Play(string kind,Transform at){
  if(!at)return;Stand();game=kind;place=at;turnOf=0;gameAge=0;result=null;glance=Vector2.zero;bets.Clear();piles.Clear();mineCards.Clear();dealerCards.Clear();hand=null;deal=null;handAge=9;gesture="";
  felt?.Clear();felt=new Felt(city,at){handed=(p,t)=>{dealAt=p;dealTime=t+.12f;dealAge=0;}};reels=at.GetComponent<Reels>();wheel=at.GetComponent<RouletteWheel>();floor.Dealers.TryGetValue(at,out dealer);
  bool free=kind=="roulette"||kind=="baccarat";player.busy=true;player.gazing=!free;player.Teleport(W(Chair)+Vector3.up*.05f,at.eulerAngles.y+(kind=="deal"?180:0));
  if(!pawsRoot){pawsRoot=new GameObject("Mani al tavolo").transform;paws=new HandPair(pawsRoot,city);}paws.Tint(look);pawsRoot.SetParent(at,false);pawsRoot.localPosition=Vector3.zero;pawsRoot.localRotation=Quaternion.Euler(0,kind=="deal"?180:0,0);
  bet=Mathf.Max(1,Mathf.Min(bet,sim.Cash));if(kind=="blackjack"||kind=="baccarat")Speak(new[]{"Prego, si accomodi. Quanto puntiamo?","Il tavolo è suo. Faccia il suo gioco."}[luck.Next(2)]);else if(kind=="roulette")Speak("Fate il vostro gioco");
  if(kind=="blackjack")Pile();
 }
 Vector3 Chair=>game=="slot"?new Vector3(0,0,-.95f):game=="roulette"?new Vector3(.5f,0,-1.05f):game=="deal"?Floor.Dealer(dealKind)+Vector3.forward*.1f:new Vector3(0,0,-1.42f);
 bool LeaveTable(){
  if(turnOf!=0&&turnOf!=9&&!(game=="deal"&&turnOf==2&&!acting&&!felt.Busy)){Tell("Prima si finisce la mano");return false;}
  felt?.Clear();felt=null;if(dealer){dealer.move.hold[0]=dealer.move.hold[1]=0;}dealer=null;paws?.Show(false);if(ghost)Destroy(ghost.gameObject);ghost=null;
  var out1=game=="deal"?Chair+Vector3.forward*.25f:game=="slot"?new Vector3(0,0,-1.1f):Chair+Vector3.back*.55f;var p=W(out1)+Vector3.up*.05f;float yaw=player.transform.eulerAngles.y;bool boss=game=="deal";game=null;if(boss){Dealing=null;floor.Refresh();}
  player.busy=player.gazing=false;player.Teleport(p,yaw);player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;player.eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);return true;
 }
 void Speak(string s){dealerSays=s;sayAge=0;Sound.Mumble(s,dealer?dealer.look.Voice:1,.5f);}
 void Outcome(string s,bool good){result=s;resultGood=good;}
 void Pay(int value,bool good){if(good)Sound.Play("vittoria",.7f);else if(game=="slot")Sound.Play("tocco",.3f);else Sound.Play("delusione",.4f);if(good){Sound.Play("cassa",.5f);player.Jolt(.35f);}if(value>0)Send("win "+value);if(good&&value>=bet*3)crowd.React(false);}
 bool Stake(int total){if(total<=0||total>sim.Cash||!Send("bet "+total)){Tell("Contanti insufficienti");return false;}result=null;return true;}
 void Raise(Controls input){
  float x=input.move.x;if(Mathf.Abs(x)>.5f&&Mathf.Abs(pushed)<.5f){int i=System.Array.FindLastIndex(steps,s=>s<=bet);if(i<0)i=0;i=x>0?i+1:bet>steps[i]?i:i-1;int next=steps[Mathf.Clamp(i,0,steps.Length-1)];next=Mathf.Clamp(next,1,Mathf.Max(1,sim.Cash));if(next!=bet){bet=next;Sound.Play("moneta",.5f);if(game=="blackjack")Pile();}}pushed=x;
 }
 static readonly Vector3 BetSpot=new Vector3(0,.935f,-.82f);
 void Pile(){if(stakePile)felt.Remove(stakePile);stakePile=felt.Stack(bet,BetSpot,BetSpot,0);}
 void Gesture(string g){gesture=g;handAge=0;}
 // ---------------------------------------------------------------- un fotogramma di gioco
 void GameTick(Controls input,float dt){
  gameAge+=dt;sayAge+=dt;dealAge+=dt;handAge+=dt;felt.Tick(dt);if(player.gazing){glance.x=Mathf.Clamp(glance.x+input.look.x*player.sensitivity*.6f,-34,34);glance.y=Mathf.Clamp(glance.y-input.look.y*player.sensitivity*.6f,-20,20);}
  if(input.escape){LeaveTable();return;}
  if(sim.Raid!=null&&game!="deal"&&turnOf==0&&input.slot>0)return;
  switch(game){case "slot":SlotTick(input);break;case "blackjack":BlackjackTick(input);break;case "roulette":RouletteTick(input);break;case "baccarat":BaccaratTick(input);break;case "deal":HouseTick(input,dt);break;}
  if(game==null)return;
  // il croupier porta la mano dal sabot fino al punto dove arriva la carta
  if(dealer){float u=dealAge/dealTime;var m=dealer.move;m.hold[1]=u<1.15f?1:0;if(u<1.15f)m.grab[1]=dealer.transform.InverseTransformPoint(W(Vector3.Lerp(ShoeAt,dealAt,Mathf.SmoothStep(0,1,u*1.3f)))+Vector3.up*.05f);m.hold[0]=1;m.grab[0]=dealer.transform.InverseTransformPoint(W(Floor.Dealer(game)+new Vector3(.24f,.98f,-.42f)));}
  Paws(dt);
 }
 /// <summary>Le proprie mani sul bordo del tavolo: toccano per chiedere carta, passano di taglio per stare, tirano la leva.</summary>
 void Paws(float dt){
  if(!pawsRoot)return;bool boss=game=="deal";float h=game=="slot"?0:boss&&dealKind=="dice"?1.17f:boss&&dealKind=="poker"?.95f:.985f;paws.Show(game!="slot"||handAge<1.1f);
  for(int i=0;i<2;i++){
   int s=i*2-1;var rest=new Vector3(boss?.3f*s:.26f*s+(game=="roulette"?.5f:0),h+.003f*Mathf.Sin(Time.time*2+i),boss?-.02f-(dealKind=="roulette"||dealKind=="dice"?.6f:dealKind=="poker"?.72f:.12f):game=="roulette"?-.78f:-1.0f);var grip=HandPair.Grip.Rest;var shoulder=new Vector3(rest.x*1.5f,h+.2f,rest.z-.75f);
   if(game=="slot"){if(i==0){paws.hands[0].gameObject.SetActive(false);continue;}var knob=pawsRoot.InverseTransformPoint(reels.Knob);rest=Vector3.Lerp(new Vector3(.5f,1.1f,-.7f),knob,Mathf.Clamp01(handAge*7))-Vector3.up*.02f;if(handAge>.75f)rest=Vector3.Lerp(knob,new Vector3(.6f,1f,-.9f),(handAge-.75f)*4);grip=HandPair.Grip.Cup;shoulder=new Vector3(.62f,.95f,-1.35f);}
   else if(i==1&&handAge<.8f){float u=handAge/.8f;if(gesture=="tap"){rest+=new Vector3(-.06f,.05f*Mathf.Abs(Mathf.Cos(u*Mathf.PI*2)),.13f*Mathf.Sin(u*Mathf.PI));grip=HandPair.Grip.Point;}else if(gesture=="wave")rest+=new Vector3(-.1f+.13f*Mathf.Sin(u*Mathf.PI*2),.05f,.1f*Mathf.Sin(u*Mathf.PI));else{rest+=new Vector3(-.2f*Mathf.Sin(u*Mathf.PI),.02f,.24f*Mathf.Sin(u*Mathf.PI));grip=HandPair.Grip.Pinch;}}
   paws.Drive(i,rest,grip,shoulder,dt,game=="slot"?26:14);
  }
 }
 // ---------------------------------------------------------------- visuale
 bool GameView(){
  if(game==null)return false;var eye=player.eye.transform;Vector3 at,look1;float fov=62;
  switch(game){
   case "slot":at=new Vector3(.03f,1.55f,-1.3f);look1=new Vector3(.03f,1.44f,-.2f);fov=52;break;
   case "roulette":{float near1=wheel&&wheel.Spinning?1:0;spinView=Mathf.MoveTowards(spinView,near1,Time.deltaTime*1.4f);float k=Mathf.SmoothStep(0,1,spinView);at=Vector3.Lerp(new Vector3(.36f,1.78f,-1.2f),new Vector3(-.62f,1.72f,-.82f),k);look1=Vector3.Lerp(new Vector3(.2f,.93f,.04f),new Vector3(-.98f,1.0f,.02f),k);fov=Mathf.Lerp(64,50,k);break;}
   case "deal":{var d=Floor.Dealer(dealKind);bool wide=dealKind=="roulette"||dealKind=="dice";float near1=wheel&&wheel.Spinning?1:0;spinView=Mathf.MoveTowards(spinView,near1,Time.deltaTime*1.4f);at=d+new Vector3(-.5f*spinView,1.72f,wide?-.1f:.06f);look1=wide?Vector3.Lerp(new Vector3(0,.95f,-.1f),new Vector3(-.98f,1,.02f),spinView):new Vector3(0,.93f,-.62f);fov=66;break;}
   default:at=new Vector3(0,1.6f,-1.36f);look1=new Vector3(0,1.02f,-.12f);fov=62;break;
  }
  var goal=W(at);var turn=Quaternion.LookRotation(W(look1)-goal)*Quaternion.Euler(glance.y,glance.x,0);float q=gameAge<.7f?1-Mathf.Exp(-9*Time.deltaTime):1-Mathf.Exp(-22*Time.deltaTime);
  eye.SetPositionAndRotation(Vector3.Lerp(eye.position,goal,q),Quaternion.Slerp(eye.rotation,turn,q));player.eye.fieldOfView=Mathf.Lerp(player.eye.fieldOfView,fov,q);if(self){Destroy(self.gameObject);self=null;}return true;
 }
 float spinView;
 /// <summary>Punto del panno sotto il puntatore, in coordinate del tavolo.</summary>
 bool Aim(Controls input,out Vector3 local){var ray=player.eye.ScreenPointToRay(input.pointer);local=default;if(!new Plane(Vector3.up,W(Vector3.up*.94f)).Raycast(ray,out float d))return false;local=place.InverseTransformPoint(ray.GetPoint(d));return true;}
 // ---------------------------------------------------------------- slot
 void SlotTick(Controls input){
  if(!reels){game=null;player.busy=player.gazing=false;return;}
  if(turnOf==0){Raise(input);if((input.use||input.press)&&!reels.Spinning&&Stake(bet)){int[] r=Games.Spin(luck);turnOf=1;Gesture("lever");Sound.Play("slot",.8f);reels.Spin(r,()=>{
   turnOf=0;int k=Games.Slot(r);if(k>1){reels.Win();life.Burst(W(new Vector3(0,.72f,-.42f)),Mathf.Clamp(6+k,8,44),Mathf.Clamp(k/8,0,8));}Outcome(k>1?"+"+Ui.Money(bet*k):k==1?"Puntata resa":"Niente",k>1);Pay(bet*k,k>1);});}}
 }
 // ---------------------------------------------------------------- blackjack
 Vector3 MySpot(int i)=>new Vector3(-.06f+i*.082f,.9345f+i*.0018f,-.575f+i*.014f);
 static Vector3 DealerSpot(int i)=>new Vector3(-.09f+i*.172f,.9345f+i*.0012f,-.13f);
 void BlackjackTick(Controls input){
  switch(turnOf){
   case 0:Raise(input);if((input.use||input.press)&&!felt.Busy&&Stake(bet)){
     Gesture("push");shoe??=new Shoe(luck);hand=new Blackjack(shoe);turnOf=1;Speak("Carte!");
     for(int i=0;i<2;i++){mineCards.Add(felt.Card(hand.Player[i],ShoeAt,MySpot(i),0,true,.25f+i*1.1f,1.36f));dealerCards.Add(felt.Card(hand.Dealer[i],ShoeAt,DealerSpot(i),0,i==0,.8f+i*1.1f,1.36f));}}
    break;
   case 1:if(felt.Busy)break;if(hand.Done){Turnover();break;}turnOf=2;Speak(Blackjack.Total(hand.Player)+". Carta o sta?");break;
   case 2:
    if(felt.Busy)break;
    if(input.use||input.press)Hit(false);else if(input.fire&&hand.Player.Count==2&&sim.Cash>=bet&&Send("bet "+bet)){felt.Stack(bet,BetSpot+new Vector3(.1f,.06f,-.3f),BetSpot+new Vector3(.1f,0,0),0);Hit(true);}
    else if(input.jump||input.lift){Gesture("wave");hand.Stand();Speak("Il signore sta");Turnover();}
    break;
   case 3:if(felt.Busy)break;{int d=Blackjack.Total(hand.Dealer),p=Blackjack.Total(hand.Player),back=bet*hand.HalfReturn()/2,put=bet*(hand.Doubled?2:1);
     bool win=back>put;Speak(p>21?"Sballato, mi dispiace":d>21?"Sballo io. Pagate il signore":back==put?"Pari. La puntata resta sua":win?(hand.HalfReturn()==5?"Blackjack! Tre a due":"Vince lei, "+p):d+". Vince il banco");
     Outcome(win?"+"+Ui.Money(back-put):back==put?"Pari":"−"+Ui.Money(put),win);if(win)felt.Stack(back-put,Rack,BetSpot+new Vector3(-.1f,0,0),.2f);else if(back<put)felt.Move(stakePile,Rack+Vector3.up*.02f,.4f,.5f,"striscio",()=>{if(stakePile){felt.Remove(stakePile);stakePile=null;}});Pay(back,win);turnOf=9;gameAge=1;}break;
   case 9:if(felt.Busy)break;if(gameAge>3.4f||gameAge>1.7f&&(input.use||input.press)){foreach(var c in mineCards.Concat(dealerCards))felt.Move(c,Discard,0,.35f,null);mineCards.Clear();dealerCards.Clear();turnOf=8;Sound.Play("carta",.6f);}break;
   case 8:if(felt.Busy)break;felt.Clear();stakePile=null;hand=null;turnOf=0;bet=Mathf.Max(1,Mathf.Min(bet,sim.Cash));if(sim.Cash<=0){Speak("Torni quando ha di che giocare");turnOf=0;LeaveTable();break;}Pile();Speak("Un'altra?");break;
  }
 }
 void Hit(bool twice){Gesture("tap");if(twice)hand.Double();else hand.Hit();int n=hand.Player.Count-1;mineCards.Add(felt.Card(hand.Player[n],ShoeAt,MySpot(n),twice?90:0,true,.18f,1.36f));Speak(twice?"Raddoppia. Una sola carta":"Carta");if(hand.Done)Turnover();else turnOf=1;}
 /// <summary>Il banco scopre la carta coperta e pesca finché deve.</summary>
 void Turnover(){turnOf=3;felt.Flip(dealerCards[1],0,.75f);if(Blackjack.Total(hand.Player)<=21)for(int i=2;i<hand.Dealer.Count;i++)dealerCards.Add(felt.Card(hand.Dealer[i],ShoeAt,DealerSpot(i),0,true,.9f+(i-1)*.95f,1.36f));}
 // ---------------------------------------------------------------- roulette
 /// <summary>Casella del panno sotto un punto, con il centro dove poggiare le fiche. Misure di felts.py.</summary>
 static string Cell(Vector3 p,out Vector3 mid){
  mid=p;mid.y=.9405f;if(p.x>-.34f&&p.x<-.2f&&p.z>-.15f&&p.z<.36f){mid.x=-.262f;mid.z=.02f;return "n0";}float x=p.x+.2f;if(x<0||x>=1.62f)return null;
  if(p.z>=-.15f&&p.z<.36f){int c=(int)(x/.135f),r=Mathf.Clamp((int)((p.z+.15f)/.17f),0,2);mid.x=-.2f+(c+.5f)*.135f;mid.z=-.15f+(r+.5f)*.17f;return "n"+(c*3+r+1);}
  if(p.z>=-.26f&&p.z<-.15f){int d=(int)(x/.54f);mid.x=-.2f+(d+.5f)*.54f;mid.z=-.205f;return "d"+(d+1);}
  if(p.z>=-.37f&&p.z<-.26f){int d=(int)(x/.405f);mid.x=-.2f+(d+.5f)*.405f;mid.z=-.315f;return new[]{"pari","rosso","nero","dispari"}[d];}return null;
 }
 static string Name(string c)=>c[0]=='n'&&c!="nero"?c.Substring(1):c[0]=='d'&&c!="dispari"?c[1]+"ª dozzina":c;
 int Total=>bets.Values.Sum();
 void Hover(string cell,Vector3 mid){
  hover=cell;if(!ghost){ghost=city.Spawn("Chip",place,Vector3.zero,0,1,"Gold").transform;foreach(var q in ghost.GetComponentsInChildren<Transform>())q.gameObject.layer=1;}if(ghost.gameObject.activeSelf!=(cell!=null))ghost.gameObject.SetActive(cell!=null);if(cell!=null)ghost.localPosition=mid+Vector3.up*(.03f+.008f*Mathf.Sin(Time.time*6));
 }
 void Drop(string cell,Vector3 mid,int value){if(Total+value>sim.Cash){Tell("Contanti insufficienti");return;}bets.TryGetValue(cell,out int had);bets[cell]=had+value;if(piles.TryGetValue(cell,out var old))felt.Remove(old);piles[cell]=felt.Stack(had+value,mid+new Vector3(0,.12f,-.25f),mid,0);Gesture("push");}
 void Wipe(){foreach(var p in piles.Values)felt.Remove(p);piles.Clear();bets.Clear();}
 void RouletteTick(Controls input){
  if(!wheel)return;
  if(turnOf==0){
   Raise(input);string cell=Aim(input,out var q)?Cell(q,out var mid):null;mid=default;if(cell!=null)Cell(q,out mid);Hover(cell,mid);if(cell!=null&&input.press)Drop(cell,mid,bet);if(input.lift&&bets.Count>0){Wipe();Sound.Play("striscio",.5f);}
   if(input.pulse&&bets.Count==0)foreach(var b in lastBets)Drop(b.Key,Middle(b.Key),b.Value);
   if((input.use||input.jump)&&bets.Count>0&&!felt.Busy&&Stake(Total)){lastBets.Clear();foreach(var b in bets)lastBets[b.Key]=b.Value;turnOf=1;Hover(null,default);Speak("Rien ne va plus!");dealAt=RouletteWheel.Center+new Vector3(.3f,.05f,.2f);dealTime=.9f;dealAge=0;int n=luck.Next(37);wheel.Spin(n,()=>Landed(n));}
   return;
  }
  if(turnOf==9&&!felt.Busy&&(gameAge>4||gameAge>1.6f&&(input.use||input.press))){Wipe();felt.Clear();turnOf=0;Speak("Fate il vostro gioco");}
 }
 static Vector3 Middle(string id){for(float x=-.3f;x<1.42f;x+=.045f)for(float z=-.34f;z<.36f;z+=.05f){var p=new Vector3(x,0,z);if(Cell(p,out var m)==id)return m;}return default;}
 void Landed(int n){
  history.Insert(0,n);if(history.Count>8)history.RemoveAt(8);int put=Total,back=0;foreach(var b in bets){int k=Games.Roulette(b.Key,n);back+=b.Value*k;if(k>0)felt.Stack(b.Value*(k-1),new Vector3(.4f,.95f,.55f),Middle(b.Key)+new Vector3(.05f,0,-.045f),1.1f);else felt.Move(piles[b.Key],new Vector3(.4f,.95f,.58f),.5f,.6f,"striscio");}
  string name=n+(n==0?", verde":Games.Red(n)?", rosso":", nero")+(n==0?"":n%2==0?", pari":", dispari");Speak(name+"!");var m=Middle("n"+n);var mark=felt.Stack(1,new Vector3(.4f,1.1f,.55f),m+Vector3.up*.03f,.1f,"bicchiere");
  Outcome(n+(back>put?"  ·  +"+Ui.Money(back-put):back==put?"  ·  pari":"  ·  −"+Ui.Money(put-back)),back>put);bet=Mathf.Max(1,bet);Pay(back,back>put);turnOf=9;gameAge=1;
 }
 // ---------------------------------------------------------------- baccarat
 static readonly float[] boxes={-.44f,.44f,0};
 static Vector3 Table(bool bank,int i)=>i<2?new Vector3((bank?.3f:-.46f)+i*.165f,.9345f,-.17f):new Vector3((bank?.66f:-.66f),.9345f,-.17f);
 void BaccaratTick(Controls input){
  switch(turnOf){
   case 0:{Raise(input);string cell=null;Vector3 mid=default;if(Aim(input,out var q)&&q.z>-.72f&&q.z<-.42f)for(int i=0;i<3;i++)if(Mathf.Abs(q.x-boxes[i])<(i==2?.15f:.25f)){cell="b"+i;mid=new Vector3(boxes[i]+(i==2?.0f:.1f),.935f,-.55f);}
     Hover(cell,mid);if(cell!=null&&input.press){if(bets.Count>0&&!bets.ContainsKey(cell))Wipe();Drop(cell,mid,bet);side=cell[1]-'0';}if(input.lift&&bets.Count>0)Wipe();
     if((input.use||input.jump)&&bets.Count>0&&!felt.Busy&&Stake(Total)){shoe??=new Shoe(luck);deal=new Baccarat(shoe);turnOf=1;Hover(null,default);Speak("Carte");float w=.2f;for(int i=0;i<3;i++)for(int b=0;b<2;b++){var l=b==0?deal.Punto:deal.Banco;if(i<l.Count){felt.Card(l[i],ShoeAt,Table(b==1,i),i==2?90:0,true,w+(i==2?.6f:0),1.3f);w+=i==2?1.3f:.7f;}}}break;}
   case 1:if(felt.Busy)break;{int put=Total,back=put*deal.Return20(side)/20;string who=new[]{"Punto","Banco","Pari"}[deal.Winner];Speak(Baccarat.Total(deal.Punto)+" a "+Baccarat.Total(deal.Banco)+". "+(deal.Winner==2?"Pari":"Vince il "+who.ToLowerInvariant()));foreach(var p in piles.Values)if(back>put)felt.Stack(back-put,Rack,p.localPosition+new Vector3(.09f,0,-.05f),.4f);else if(back<put)felt.Move(p,Rack,.4f,.5f,"striscio");
     Outcome(who+(back>put?"  ·  +"+Ui.Money(back-put):back==put?"  ·  resa":"  ·  −"+Ui.Money(put)),back>put);Pay(back,back>put);turnOf=9;gameAge=1;}break;
   case 9:if(!felt.Busy&&(gameAge>4||gameAge>1.7f&&(input.use||input.press))){Wipe();felt.Clear();deal=null;turnOf=0;Speak("Punto, banco o pari?");}break;
  }
 }
 // ---------------------------------------------------------------- dall'altra parte: il croupier sei tu
 static Vector3 GuestSpot(string kind,int i){float a=Mathf.PI+(i+1.8f)*Mathf.PI/5.6f;return kind=="poker"?new Vector3(-.75f+i*.75f,.853f,-.5f):new Vector3(.92f*Mathf.Cos(a),.935f,.82f*Mathf.Sin(a));}
 static float GuestYaw(Vector3 p)=>Mathf.Atan2(-p.x,-p.z)*Mathf.Rad2Deg;
 static Vector3 GuestCard(int g,int i){var p=GuestSpot("blackjack",g);var d=new Vector3(-p.x,0,-p.z).normalized;var s=new Vector3(d.z,0,-d.x);return p+d*(.24f+i*.012f)+s*(-.03f+i*.055f)+Vector3.up*.0018f*i;}
 static Vector3 OwnCard(int i)=>new Vector3(.12f-i*.13f,.9345f,-.02f);
 void Lay(){
  felt.Clear();mineCards.Clear();turnOf=2;string k=dealKind;
  for(int i=0;i<3;i++){Vector3 at=k=="roulette"?Middle("n"+(1+luck.Next(36)))+new Vector3(.02f*i,.0f,.02f):k=="dice"?new Vector3(-1.1f+i*1.05f,.916f,-.28f):GuestSpot(k,i);felt.Stack(stakes[i],at+new Vector3(0,.15f,-.35f),at,.1f*i);}
  if(k=="blackjack"){float w=.35f;for(int r=0;r<2;r++){for(int g=0;g<3;g++){felt.Card(hands[g][r],ShoeAt,GuestCard(g,r),GuestYaw(GuestSpot(k,g)),true,w);w+=.17f;}mineCards.Add(felt.Card(own[r],ShoeAt,OwnCard(r),180,true,w));w+=.17f;}for(int g=0;g<3;g++)for(int i=2;i<hands[g].Count;i++){felt.Card(hands[g][i],ShoeAt,GuestCard(g,i),GuestYaw(GuestSpot(k,g)),true,w);w+=.25f;}}
  if(k=="poker")for(int r=0;r<2;r++)for(int g=0;g<3;g++)felt.Card(luck.Next(52),new Vector3(0,.95f,.6f),GuestSpot(k,g)+new Vector3(-.2f+r*.06f,.0005f*r,.16f),0,false,.2f+(r*3+g)*.16f);
 }
 void OwnHit(int card,int i)=>mineCards.Add(felt.Card(card,ShoeAt,OwnCard(i),180,true,0));
 void HouseTick(Controls input,float dt){
  DealTick(dt);if(turnOf==9){if(!felt.Busy&&gameAge>1.4f&&(input.use||input.press)){if(sim.Cash>5)NewDeal();else LeaveTable();}return;}
  if(felt.Busy||dealt!=null)return;
  if(dealKind=="blackjack"){if((input.use||input.press)&&Blackjack.Total(own)<21){own.Add(shoe.Draw());OwnHit(own[own.Count-1],own.Count-1);Gesture("push");if(Blackjack.Total(own)>21)EndBlackjack();}else if(input.jump||input.lift)EndBlackjack();}
  else if(input.use||input.press)Hand7();
 }
 /// <summary>Fa succedere sul tavolo l'esito già deciso, poi chiude la mano.</summary>
 void Unfold(bool win,System.Action end){
  turnOf=3;Gesture("push");
  switch(dealKind){
   case "roulette":{int n=win?0:1+luck.Next(36);Say2("Rien ne va plus!");wheel.Spin(n,()=>end());return;}
   case "dice":{var seven=new[]{(1,6),(2,5),(3,4),(4,3),(5,2),(6,1)};var other=new[]{(4,6),(5,5),(6,2),(4,4),(3,1),(6,5)};var (a,b)=(win?seven:other)[luck.Next(6)];var from=new Vector3(.9f,1.2f,.5f);felt.Die(from,new Vector3(-.55f,.957f,.08f),a,luck.Next(360),0);felt.Die(from+new Vector3(.1f,0,.05f),new Vector3(-.32f,.957f,-.07f),b,luck.Next(360),.06f);break;}
   case "poker":{ // cinque carte in tavola e le proprie due: il punto si vede davvero
     int s=luck.Next(4);int[] board=win?new[]{s*13+1,s*13+6,(s+1)%4*13+10,s*13+9,(s+2)%4*13+3}:new[]{12,25,4,(s+1)%4*13+8,17},mine2=win?new[]{s*13+12,s*13+3}:new[]{38,3},his={30+0,43};if(!win)his=new[]{38+0,43};
     for(int i=0;i<5;i++)felt.Card(board[i],new Vector3(0,.95f,.6f),new Vector3(.26f-i*.13f,.8535f,.02f),180,true,i*.42f);for(int i=0;i<2;i++)felt.Card(win?mine2[i]:new[]{7,22}[i],new Vector3(0,.95f,.6f),new Vector3(.065f-i*.13f,.8535f,.3f),180,true,2.3f+i*.3f);if(!win)for(int i=0;i<2;i++)felt.Card(his[i],GuestSpot("poker",1)+new Vector3(0,.05f,.16f),GuestSpot("poker",1)+new Vector3(-.06f+i*.13f,.002f,.2f),180,true,3f+i*.25f);break;}
   case "baccarat":{shoe??=new Shoe(luck);Baccarat b;int guard=0;do b=new Baccarat(shoe);while(b.Winner!=(win?1:0)&&guard++<400);float w=0;for(int i=0;i<3;i++)for(int q=0;q<2;q++){var l=q==0?b.Punto:b.Banco;if(i<l.Count){felt.Card(l[i],ShoeAt,Table(q==1,i),i==2?90:180,true,w);w+=.5f;}}break;}
  }
  after=end;
 }
 System.Action after;void Say2(string s){Speak(s);}
 // ---------------------------------------------------------------- scritte minime
 /// <summary>Cartellino che galleggia su un punto del tavolo.</summary>
 void Tag(Vector3 local,string text,Color tone,int size=22){
  var q=player.eye.WorldToScreenPoint(W(local));if(q.z<.1f)return;float x=q.x/Ui.Scale,y=Ui.H-q.y/Ui.Scale,w=Ui.Measure(text,size,true)+22;Ui.Panel(x-w/2,y-size*.8f,w,size+10,new Color(.03f,.03f,.05f,.72f),6);Ui.Text(x-w/2,y-size*.8f,text,size,tone,true,TextAnchor.MiddleCenter,w,false);
 }
 void Hints(params (string key,string text)[] keys){float w=0;foreach(var k in keys)w+=Ui.Measure(k.text,17,true)+Mathf.Max(26,14+k.key.Length*9)+45;float x=(Ui.W-w)/2,y=Ui.H-54;Ui.Veil(x-160,y-90,w+320,230,.6f);foreach(var k in keys){Ui.Key(x,y,k.key,k.text);x+=Ui.Measure(k.text,17,true)+Mathf.Max(26,14+k.key.Length*9)+45;}}
 void GameHud(){
  if(dealerSays!=""&&sayAge<2.6f){ // il croupier parla sopra il tavolo, non in una finestra
   float a=Mathf.Clamp01(sayAge*7)*Mathf.Clamp01((2.6f-sayAge)*4);var at=dealer?dealer.transform.position+Vector3.up*1.98f:W(new Vector3(0,1.7f,.6f));var q=player.eye.WorldToScreenPoint(at);float w=Ui.Measure(dealerSays,20,true)+34,x=Mathf.Clamp(q.x/Ui.Scale-w/2,20,Ui.W-w-20),y=Mathf.Clamp(Ui.H-q.y/Ui.Scale,70,Ui.H*.4f);Ui.Panel(x,y,w,38,Ui.A(Ui.Ivory,a),12);Ui.Diamond(x+w/2,y+38,6,Ui.A(Ui.Ivory,a));Ui.Text(x,y+4,dealerSays,20,Ui.A(Ui.Night,a),true,TextAnchor.MiddleCenter,w,false);}
  if(result!=null&&(turnOf==9||game=="slot"&&turnOf==0)){float k=Mathf.Clamp01((gameAge-1)*4);if(game=="slot")k=1;var c=resultGood?Ui.Mint:Ui.Ivory;Ui.Veil(Ui.W/2-360,Ui.H*.56f-70,720,210,.6f*k);Ui.Text(Ui.W/2-500,Ui.H*.56f+14*(1-k),result,resultGood?58:40,Ui.A(c,k),true,TextAnchor.MiddleCenter,1000);}
  if(game=="deal"){HouseHud();return;}
  if(turnOf==0&&game!="roulette"&&game!="baccarat"||game=="slot")Tag(game=="slot"?new Vector3(0,1.1f,-.32f):BetSpot+new Vector3(0,.0f,-.1f),Ui.Money(bet),Ui.Gold,game=="slot"?26:22);
  if(game=="blackjack"&&hand!=null){if(!felt.Busy||turnOf>2)Tag(new Vector3(-.25f,.95f,-.575f),Blackjack.Total(hand.Player).ToString(),Ui.Ivory);bool open=turnOf>=3&&!felt.Busy;if(open||turnOf==2)Tag(new Vector3(-.28f,.95f,-.13f),open?Blackjack.Total(hand.Dealer).ToString():Blackjack.Total(new List<int>{hand.Dealer[0]}).ToString(),Ui.Soft);}
  if(game=="baccarat"&&deal!=null&&!felt.Busy){Tag(new Vector3(-.46f,.95f,-.06f),Baccarat.Total(deal.Punto).ToString(),Ui.Ivory);Tag(new Vector3(.4f,.95f,-.06f),Baccarat.Total(deal.Banco).ToString(),Ui.Ivory);}
  if(game=="roulette"){for(int i=0;i<history.Count;i++){float x=Ui.W-70,y=150+i*44;int n=history[i];Ui.Panel(x,y,36,36,Ui.A(n==0?(Color)new Color32(28,120,72,255):Games.Red(n)?(Color)new Color32(190,34,38,255):(Color)new Color32(26,24,30,255),1-i*.09f),18);Ui.Text(x,y+5,n.ToString(),17,Ui.A(Color.white,1-i*.09f),true,TextAnchor.MiddleCenter,36,false);}if(turnOf==0&&hover!=null)Tag(ghost.localPosition+Vector3.up*.09f,Name(hover)+(bets.TryGetValue(hover,out int had)?"  "+Ui.Money(had):""),Ui.Gold,18);}
  switch(game){
   case "slot":if(turnOf==0)Hints(("A D","Puntata"),("E","Tira la leva"),("Esc","Lascia"));break;
   case "blackjack":if(turnOf==0)Hints(("A D","Puntata"),("E","Gioca"),("Esc","Alzati"));else if(turnOf==2&&!felt.Busy){if(hand.Player.Count==2&&sim.Cash>=bet)Hints(("E","Carta"),("Spazio","Sto"),("F","Raddoppio"));else Hints(("E","Carta"),("Spazio","Sto"));}break;
   default:if(turnOf==0){string total="In gioco "+Ui.Money(Total);if(bets.Count>0){Ui.Text(Ui.W/2-300,Ui.H-96,total,20,Ui.Gold,true,TextAnchor.MiddleCenter,600);Hints(("SX","Punta "+Ui.Money(bet)),("A D","Taglio"),("DX","Ritira"),("E",game=="roulette"?"Via alla pallina":"Carte"));}else if(game=="roulette"&&lastBets.Count>0)Hints(("SX","Punta "+Ui.Money(bet)),("A D","Taglio"),("Q","Ripeti"),("Esc","Alzati"));else Hints(("SX","Punta "+Ui.Money(bet)),("A D","Taglio"),("Esc","Alzati"));}break;
  }
 }
 void HouseHud(){
  if(dealKind=="blackjack"){for(int g=0;g<3;g++){int t=Blackjack.Total(hands[g]);if(!felt.Busy)Tag(GuestSpot("blackjack",g)+new Vector3(0,.12f,-.04f),t>21?"sballa":t.ToString(),t>21?Ui.Mint:Ui.Ivory,20);}int m=Blackjack.Total(own);if(!felt.Busy)Tag(new Vector3(.27f,.95f,-.02f),m.ToString(),m>21?Ui.Loss:Ui.Gold,24);}
  if(dealt==null&&!swapped&&turnOf==2){ // la mano svelta: una lama sottile, verde riesce, rosso si vede
   const float bw=460;float bx=(Ui.W-bw)/2,by=Ui.H-112,green=sim.Sleight;Ui.Veil(bx-120,by-60,bw+240,170,.5f);Ui.Panel(bx,by,bw,8,new Color(1,1,1,.16f),4);Ui.Panel(bx,by,bw*.12f,8,Ui.Loss,4);Ui.Panel(bx+bw*.88f,by,bw*.12f,8,Ui.Loss,4);Ui.Panel(bx+bw*(.5f-green),by,bw*green*2,8,Ui.Mint,4);Ui.Panel(bx+bw*cursor-2,by-9,4,26,Ui.Ivory,2);}
  if(turnOf==9)Hints(("E","Altra mano"),("Esc","Lascia il tavolo"));else if(turnOf==2&&!felt.Busy){string pot="Nel piatto "+Ui.Money(stakes.Sum());Ui.Text(Ui.W/2-300,Ui.H-150,pot,17,Ui.Gold,true,TextAnchor.MiddleCenter,600);if(dealKind=="blackjack")Hints(("E","Carta"),("Spazio","Il banco sta"),("Q","Cambia l'ultima carta"));else Hints(("E",dealKind=="dice"?"Lancia i dadi":dealKind=="roulette"?"Lancia la pallina":"Gira le carte"),("Q","Accompagna la mano"));}
 }
}
}
