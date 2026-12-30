using System.Collections;
using UnityEngine;
namespace Hustle {
/// <summary>Tre carte: due donne e un asso. Stesse regole di memoria e impulso dei bicchieri, altro ritmo.</summary>
public class Monte:MonoBehaviour {
 Town town;Transform table,guest,shill,ace;Puppet face,friend;readonly Transform[] cards=new Transform[3];readonly int[] slots={0,1,2};
 HandPair pair;Round game;Client client;readonly System.Random draw=new System.Random();
 static readonly Vector3 origin=new Vector3(0,0,14.6f);
 Punters side;int hype,total;int first=-1,moving=-1,partner=-1,delta;float age,armed=-1,flash,cool;bool busy;string feedback;Vector3 home;Quaternion look;bool seated;
 public bool Ready=>!seated&&cool<=0&&game==null;
 public bool Seated=>seated;
 public void Begin(Town t){
  town=t;
  // il tavolo dei bicchieri si riusa così com'è
  table=new GameObject("Tavolino tre carte").transform;table.SetParent(transform,false);table.position=origin;
  var source=t.street.transform;var copy=new GameObject("Tavolo");copy.transform.SetParent(table,false);
  copy.AddComponent<MeshFilter>().sharedMesh=source.GetComponent<MeshFilter>().sharedMesh;copy.AddComponent<MeshRenderer>().sharedMaterials=source.GetComponent<MeshRenderer>().sharedMaterials;
  var box=copy.AddComponent<BoxCollider>();box.center=new Vector3(0,.4f,0);box.size=new Vector3(1.54f,.8f,.82f);
  for(int i=0;i<3;i++){cards[i]=t.city.Spawn(i==1?"CardAce":"CardQueen",table,Seat(i),0,1.75f).transform;var c=cards[i].gameObject.AddComponent<BoxCollider>();c.size=new Vector3(.08f,.03f,.11f);c.isTrigger=true;}
  ace=cards[1];pair=new HandPair(table,t.city);
  face=new GameObject("Cliente carte").AddComponent<Puppet>();guest=face.transform;guest.SetParent(table,false);guest.localPosition=new Vector3(2.4f,0,1.7f);face.Build(Look.Any(draw));face.gameObject.SetActive(false);
  friend=new GameObject("Compare").AddComponent<Puppet>();shill=friend.transform;shill.SetParent(transform,false);friend.Build(new Look{skin=2,hair=1,shade=1,top=5,pants=0,style=0,face=1});shill.SetPositionAndRotation(new Vector3(1.05f,0,.85f),Quaternion.Euler(0,205,0));friend.gameObject.SetActive(false);
 }
 Vector3 Seat(int i)=>new Vector3((slots[i]-1)*.24f,.785f,.02f);
 public void Sit(){
  seated=true;town.player.busy=true;home=town.player.eye.transform.position;look=town.player.eye.transform.rotation;hype=0;Deal();
 }
 void Deal(){
  client=town.sim.Draw(draw);var npc=town.sim.Observe(client,draw.Next());
  game=new Round(new Ledger(town.sim.Cash,npc.stake*3),npc,draw.Next()){window=1.05f*town.sim.Window*(town.sim.Has("deck")?1.15f:1)};game.Enter();game.Next();game.Next();
  for(int i=0;i<3;i++)slots[i]=i;
  side=new Punters(draw);town.crowd.Gather(origin,Mathf.Min(12,town.sim.Audience-1+hype++));
  age=0;armed=-1;first=-1;busy=false;flash=0;face.Build(Look.Any(draw));face.gameObject.SetActive(true);guest.localPosition=new Vector3(1.9f,0,1.6f);
 }
 void Stand(){
  if(game!=null&&game.funds.Pot>0){town.Send("hand "+-(game.Stake+side.Total)+" 0 0");game.Exit();}
  town.crowd.Disperse();StopAllCoroutines();game=null;seated=false;busy=false;cool=1;pair.Show(false);
  var p=town.player;p.busy=false;p.ReturnView(home,look,p.eye.fieldOfView);
 }
 void Update(){
  if(town==null)return;float dt=Time.deltaTime;cool-=dt;
  bool help=town.sim.Has("compare");if(friend.gameObject.activeSelf!=help)friend.gameObject.SetActive(help);
  if(help)friend.pose=town.street.game!=null&&town.street.game.State==Phase.ReactToResult?Puppet.Pose.Cheer:Puppet.Pose.Bar;
  if(!seated){
   if(face.gameObject.activeSelf){guest.localPosition=Vector3.MoveTowards(guest.localPosition,new Vector3(2.6f,0,2.6f),dt*1.4f);face.speed=1.3f;guest.localRotation=Quaternion.Euler(0,60,0);if(cool<-1.2f)face.gameObject.SetActive(false);}
   return;
  }
  if(town.player.paused)return;
  var input=town.player.Read();age+=dt;flash-=dt;
  if(input.escape){Stand();return;}
  var goal=new Vector3(0,0,.9f);bool walking=(guest.localPosition-goal).sqrMagnitude>.001f;
  guest.localPosition=Vector3.MoveTowards(guest.localPosition,goal,dt*1.7f);face.speed=walking?1.6f:0;face.pose=game.State==Phase.ReactToResult&&(game.Caught||game.Pick==game.Die)?Puppet.Pose.Cheer:Puppet.Pose.Bar;
  guest.localRotation=Quaternion.Slerp(guest.localRotation,walking?Quaternion.LookRotation(goal-guest.localPosition+Vector3.forward*-.001f):Quaternion.Euler(0,180,0),dt*7);
  var cam=town.player.eye.transform;float t=1-Mathf.Exp(-6*dt);
  cam.position=Vector3.Lerp(cam.position,origin+new Vector3(0,1.42f,-.98f),t);cam.rotation=Quaternion.Slerp(cam.rotation,Quaternion.Euler(20,0,0),t);
  if(game.State==Phase.PlaceBet&&!walking&&input.use&&game.Accept()){
   MoveAce();age=0;for(int i=0;i<town.crowd.Watching;i++)if(draw.Next(4)>0)side.Join(town.sim.Cash-game.Stake,town.sim.Done("won")/3);
  }
  bool show=game.State==Phase.PlaceBet||game.State==Phase.FollowCups&&age<1.5f||game.State==Phase.ReactToResult;
  for(int i=0;i<3;i++){
   bool up=show&&(game.State!=Phase.ReactToResult||age>.2f);
   var target=Quaternion.Euler(0,0,up?0:180);cards[i].localRotation=Quaternion.RotateTowards(cards[i].localRotation,target,dt*620);
   if(moving!=i&&partner!=i)cards[i].localPosition=Vector3.MoveTowards(cards[i].localPosition,Seat(i)+Vector3.up*(first==i?.03f:up?0:.003f),dt*.7f);
  }
  if(game.State==Phase.ChooseCup&&age>1){
   game.Next();age=0;bool lost=game.Caught||game.Pick==game.Die;delta=lost?-game.Stake:game.Stake;total=delta+side.Settle(game.Die,game.Pick,game.Caught);town.crowd.React(total<0);
   town.Send("hand "+total+" "+(game.Caught?1:0)+" "+(client==Client.InBorghese?1:client==Client.Riccone?2:0)+" "+Mathf.Max(0,total-delta));Sound.Play(total<0?"sconfitta":"cassa",.8f);Sound.Play(total<0?"esulta":"delusione",.5f);if(total>0)town.life.Burst(origin+new Vector3(-.3f,.9f,.1f),Mathf.Clamp(6+total/8,8,40),Mathf.Clamp(total/20,1,14));
  }
  if(game.State==Phase.ReactToResult&&age>.6f&&input.use){Deal();return;}
  Hands(dt);
  if(game.State!=Phase.FollowCups||age<1.7f||busy)return;
  float focus=game.npc.Focus(age);
  if(armed>=0){
   if(input.pulse){armed=-1;return;}
   if(input.fire||Time.time-armed>game.window){game.Pulse(Time.time-armed,focus);armed=-1;town.life.Wave(origin+new Vector3(0,.79f,0),game.Caught?new Color(1,.32f,.28f):new Color(.35f,1,.6f));flash=1.3f;feedback=game.Caught?"Ti ha visto la mano":"Lancio truccato riuscito";
    if(!game.Caught)MoveAce();else age=0;}
   return;
  }
  if(input.pulse){if(game.Used||game.Moves==0){feedback=game.Used?"Trucco già usato":"Prima fai almeno un lancio";flash=1.2f;}else armed=Time.time;return;}
  if(input.jump&&game.Moves>0){game.Finish();age=0;first=-1;return;}
  if(!input.press)return;
  var ray=town.player.eye.ScreenPointToRay(input.pointer);
  if(!new Plane(Vector3.up,-.79f).Raycast(ray,out float d))return;
  var q=ray.GetPoint(d)-origin;int hit=-1;for(int i=0;i<3;i++)if(Mathf.Abs(q.x-Seat(i).x)<.1f&&Mathf.Abs(q.z-.02f)<.13f)hit=i;
  if(hit<0)return;if(first<0){first=hit;return;}if(first==hit){first=-1;return;}
  StartCoroutine(Throw(first,hit));first=-1;
 }
 // Round ragiona per identità della carta: l'asso è sempre cards[game.Die]
 void MoveAce(){
  int at=System.Array.IndexOf(cards,ace);if(at==game.Die)return;
  var other=cards[game.Die];cards[game.Die]=ace;cards[at]=other;(ace.localPosition,other.localPosition)=(other.localPosition,ace.localPosition);
 }
 IEnumerator Throw(int a,int b){
  busy=true;moving=a;partner=b;Sound.Play("carta",.7f);Vector3 from=Seat(a),to=Seat(b);float started=Time.time;
  for(float t=0;t<1;t+=Time.deltaTime*(3.1f+Mathf.Min(2.2f,game.Moves*.35f))){
   float s=Mathf.SmoothStep(0,1,t),h=Mathf.Sin(t*Mathf.PI);
   cards[a].localPosition=Vector3.Lerp(from,to,s)+new Vector3(0,.13f*h,-.05f*h);cards[b].localPosition=Vector3.Lerp(to,from,s)+new Vector3(0,.03f*h,.09f*h);yield return null;
  }
  (slots[a],slots[b])=(slots[b],slots[a]);game.Swap(a,b,.28f/Mathf.Max(.17f,Time.time-started));
  moving=partner=-1;busy=false;
 }
 void Hands(float dt){
  pair.Show(true);
  for(int i=0;i<2;i++){
   int side=i*2-1;var shoulder=origin+new Vector3(.46f*side,.9f,-1.08f);var target=origin+new Vector3(.27f*side,.825f+.003f*Mathf.Sin(Time.time*2+i),-.24f);var grip=HandPair.Grip.Rest;
   int held=i==1?(moving>=0?moving:first):partner;
   if(held>=0){target=cards[held].position+new Vector3(.03f*side,.012f,-.07f);grip=HandPair.Grip.Pinch;}
   else if(armed>=0&&i==1){target=cards[game.Die].position+new Vector3(.05f,.03f,-.08f);grip=HandPair.Grip.Pinch;}
   else if(i==1&&game.State==Phase.FollowCups&&age<1.4f){target=cards[game.Die].position+new Vector3(.01f,.03f,-.05f);grip=HandPair.Grip.Point;}
   pair.Drive(i,target,grip,shoulder,dt,held>=0?30:12);
  }
 }
 void OnGUI(){
  if(!seated||game==null||town.player.paused||town.street.hideHud)return;Ui.Begin();float c=Ui.W/2;
  void Hint(string s,Color k){float q=Ui.Measure(s,20,true)+56;Ui.Panel(c-q/2,Ui.H-158,q,48,Ui.Ink,24);Ui.Text(c-q/2,Ui.H-149,s,20,k,true,TextAnchor.MiddleCenter,q);}
  void Keys(params (string key,string text)[] keys){float k=24;foreach(var (a,b) in keys)k+=Mathf.Max(26,14+a.Length*9)+Ui.Measure(b,17,true)+42;float x=c-k/2+18;Ui.Panel(c-k/2,Ui.H-94,k,52,Ui.Ink,26);foreach(var (a,b) in keys){Ui.Key(x,Ui.H-81,a,b);x+=Mathf.Max(26,14+a.Length*9)+Ui.Measure(b,17,true)+42;}}
  int main=game.State==Phase.PlaceBet?game.Bet:game.Stake;Ui.Veil(Ui.W-560,-150,760,480,.66f);Ui.Text(Ui.W-420,18,"Tre carte",34,Ui.Ivory,true,TextAnchor.MiddleRight,386);
  Ui.Text(Ui.W-420,60,client==Client.InBorghese?"Sguardo fisso":client.ToString(),16,client==Client.InBorghese?Ui.Amber:Ui.Soft,true,TextAnchor.MiddleRight,386);Ui.Text(Ui.W-420,92,Ui.Money(main+side.Total),40,Ui.Gold,true,TextAnchor.MiddleRight,386);
  Ui.Text(Ui.W-420,138,side.Total>0?Ui.Money(side.Total)+" dalla folla":town.crowd.Watching+" curiosi attorno",15,Ui.Soft,true,TextAnchor.MiddleRight,386);
  if(game.State==Phase.PlaceBet){if(game.Bet==0)Hint("Servono contanti per aprire il banco",Ui.Amber);else Keys(("E","Accetta "+Ui.Money(game.Bet)));}
  else if(game.State==Phase.FollowCups){
   if(age<1.7f)Hint("Mostra l'asso, poi copri",Ui.Ivory);
   else if(armed>=0){
    float t=Mathf.Clamp01((Time.time-armed)/game.window);bool safe=game.npc.Focus(age)<=game.npc.Limit;
    Ui.Panel(c-210,Ui.H-150,420,26,Ui.Ink,13);Ui.Panel(c-206+91,Ui.H-146,321,18,safe?new Color32(86,196,108,255):new Color32(213,144,54,255),9);Ui.Panel(c-209+412*t,Ui.H-156,7,38,Ui.Ivory,3);Keys(("F",!safe?"Aspetta il verde":t<.22f?"Preparati":"Lancia"),("Q","Annulla"));
   }else{if(flash>0)Hint(feedback,Ui.Amber);else if(game.Moves==0)Hint("Clicca una carta, poi quella con cui scambiarla",Ui.Ivory);if(game.Moves>0){if(game.Used)Keys(("Spazio","Fai scegliere"));else Keys(("Q","Trucco"),("Spazio","Fai scegliere"));}}
  }else if(game.State==Phase.ChooseCup)Hint(game.Caught?"Trucco scoperto":"Il cliente indica la carta "+(slots[game.npc.Choose()]+1),Ui.Amber);
  else if(game.State==Phase.ReactToResult){Hint(game.Caught?"Trucco scoperto: pagate tutti":total>=0?"Il banco incassa "+Ui.Money(total):"Il banco paga "+Ui.Money(-total),total<0?Ui.Loss:Ui.Mint);Keys(("E","Un'altra mano"),("Esc","Alzati"));}
  if(game.State!=Phase.ReactToResult)Ui.Key(34,Ui.H-60,"Esc",game.funds.Pot>0?"Cedi la puntata":"Alzati");
 }
}
}
