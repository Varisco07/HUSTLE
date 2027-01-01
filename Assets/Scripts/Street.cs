using UnityEngine;
using UnityEngine.InputSystem;
using System.Collections;
namespace Hustle {
public partial class Street:MonoBehaviour {
 public Walker player;
 public Transform[] cups;
 public Transform die,milo;
 public Observer npc=new Observer();
 public int capital=100,guest=80;
 public float pulseSeconds=1.2f;
 public Round game{get;private set;}
 Camera cam;
 int[] slots={0,1,2};
 int drag=-1;
 float age,start,armed=-1,focus,flash;
 bool busy,near;
 Vector3 home;
 Quaternion look;
 public Observer.Tier profile;
 public Client client;
 Ledger wallet;
 readonly System.Random draw=new System.Random();
 Transform head,stake;
 Transform[] arms=new Transform[2],legs=new Transform[2];
 int current=-1,other=-1,delta;
 float progress,reach;
 Vector3 offset;
 bool lifted;
 // ---------------------------------------------------------------- il cartone: il banco va dalla gente
 bool Cart=>!town||Fixed;/// <summary>Solo per le prove automatiche: monta il banco nel vicolo.</summary>
 public static bool Fixed;
 public bool Pitched{get;private set;}
 /// <summary>Chi c'è davanti al cartone, per mostrarlo anche agli amici.</summary>
 public Look Guest=>worn;
 GameObject carton,tarp;bool covered;Look? guise;Crowd.Walker mark;Vector3 intro;Quaternion introLook;
 /// <summary>Il banco fisso non fa parte del gioco: resta nascosto, si lavora sempre in giro col cartone.</summary>
 void Cover(bool on){
  if(on==covered)return;covered=on;GetComponent<MeshRenderer>().enabled=!on;foreach(var c in GetComponents<Collider>())c.enabled=!on;foreach(var c in cups)c.gameObject.SetActive(!on);signs="";desks=-1;
  for(int k=0;k<4;k++){if(stalls[k])Destroy(stalls[k]);if(extra[k])Destroy(extra[k]);stalls[k]=extra[k]=null;}
  if(!on){if(tarp)Destroy(tarp);return;}
  // niente bancarella: il vicolo resta libero, i bicchieri viaggiano in tasca
 }
 /// <summary>Bicchieri smaltati e pallina di panno al posto dei pezzi della scena: si montano una volta sola, sugli stessi punti.</summary>
 bool enamel;void Enamel(){
  if(enamel||!town)return;enamel=true;
  void Swap(Transform t,string model){foreach(var r in t.GetComponentsInChildren<Renderer>(true))r.enabled=false;var o=town.city.Spawn(model,t,Vector3.zero,0).transform;o.rotation=Quaternion.identity;var s=t.lossyScale;o.localScale=new Vector3(1/s.x,1/s.y,1/s.z);foreach(var q in o.GetComponentsInChildren<Transform>())q.gameObject.layer=t.gameObject.layer;}
  foreach(var c in cups)Swap(c,"Bicchiere");Swap(die,"PallinaRossa");
 }
 void Shift(Vector3 to){var move=to-Desk;Desk=to;stake.position+=move;for(int i=0;i<3;i++){slots[i]=i;cups[i].position=Seat(i);}}
 static readonly Collider[] around=new Collider[24];
 /// <summary>C'è posto per il cartone, chi tiene banco e il cliente? Terreno in piano, fuori dalla strada, senza ostacoli.</summary>
 bool Room(Vector3 at){
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){float x=at.x+i*.6f,z=at.z+j*1.15f;if(!City.Walk(x,z)||Mathf.Abs(City.Near(new Vector3(x,at.y,z))-at.y)>.09f)return false;}
  int n=Physics.OverlapBoxNonAlloc(at+Vector3.up*.95f,new Vector3(.68f,.75f,1.42f),around,Quaternion.identity,1,QueryTriggerInteraction.Ignore);
  for(int i=0;i<n;i++)if(!(around[i] is CharacterController)&&!around[i].GetComponentInParent<Puppet>())return false;return true;
 }
 // ---------------------------------------------------------------- serate su invito: un gruppo, una mano a testa
 /// <summary>Invito in corso (0 nessuno) e a chi tocca.</summary>
 public int Gig{get;private set;}public int GigTurn{get;private set;}int gigLeft,gigPay;string gigName="";System.Collections.Generic.List<Look> gigLooks;
 public bool Pitch(int id,System.Collections.Generic.List<Look> looks,string name,int pay,int left,Vector3 at){
  if(player.seated)return false;Gig=id;GigTurn=0;gigLooks=looks;gigName=name;gigPay=pay;gigLeft=left;if(Open(at,Quaternion.identity,looks[0],null))return true;Gig=0;return false;
 }
 /// <summary>Il passante ha accettato: si apre il cartone nel primo punto libero e si gioca.</summary>
 public bool Pitch(Crowd.Walker w){Gig=0;return Open(w.t.position,w.t.rotation,w.body.look,w);}
 bool Open(Vector3 from,Quaternion turn,Look guest1,Crowd.Walker w){
  if(player.seated||game.State!=Phase.Idle&&game.State!=Phase.Leave)return false;var mid=Vector3.Lerp(player.transform.position,from,.5f);mid.y=City.Near(mid);bool found=false;
  for(int i=0;i<40&&!found;i++){float a=i*2.4f,r=.55f*Mathf.Sqrt(i);var at=mid+new Vector3(Mathf.Cos(a)*r,0,Mathf.Sin(a)*r);at.y=City.Near(at);if(Mathf.Abs(at.y-mid.y)<.5f&&Room(at)){mid=at;found=true;}}
  if(!found)return false;
  intro=cam.transform.position;introLook=cam.transform.rotation;mark=w;guise=guest1;Shift(mid);Pitched=true;hype=0;town.crowd.Table(mid);
  Enamel();carton=town.city.Spawn("Cartone",null,Desk,0);foreach(var c in cups)c.gameObject.SetActive(true);
  player.Teleport(Desk+new Vector3(0,.05f,-1.1f),0);home=player.transform.position+Vector3.up*1.65f;look=Quaternion.identity;
  NewHand();Dress((Outfit)(((int)outfit+1)%4));milo.position=from;milo.rotation=turn;milo.gameObject.SetActive(true);if(w!=null)town.crowd.Lend(w);
  age=0;player.seated=true;game.Enter();Play(5);if(Gig==0)town.crowd.Gather(Desk,Mathf.Min(6,town.sim.Audience));return true;
 }
 void Fold(){
  if(!Pitched)return;Pitched=false;guise=null;town.crowd.Table(null);if(carton)Destroy(carton);foreach(var c in cups)c.gameObject.SetActive(false);if(mark!=null)town.crowd.Return(mark,milo.position);mark=null;milo.gameObject.SetActive(false);Gig=0;
 }
 public string ClientName=>client switch{Client.Distratto=>"Distratto",Client.Curioso=>"Curioso",Client.Attento=>"Attento",Client.Riccone=>"Riccone",_=>"Sguardo fisso"};
 public void NewHand(){
  var sim=town?town.sim:null;int seed=System.Guid.NewGuid().GetHashCode();
  if(sim!=null){if(!Pitched||hype==0)client=sim.Draw(draw);if(Gig>0&&client==Client.InBorghese)client=Client.Attento;npc=sim.Observe(client,seed);if(Gig>0)npc.stake=Mathf.Clamp(gigPay,1,Mathf.Max(1,sim.Cash));else if(bait){npc.stake=Mathf.Min(sim.Cap,Mathf.Max(npc.stake,lastStake*2));npc.recall-=.18f;npc.attention*=.75f;}bait=false;wallet=new Ledger(sim.Cash,npc.stake*3);}
  else{npc=new Observer(profile,seed);wallet=new Ledger(capital,guest);}
  glancing=0;feint=0;lookUsed=feintUsed=false;Offer=npc.stake;SideDelta=0;side=new Punters(draw);
  game=new Round(wallet,npc){window=(pulseSeconds+(client==Client.Distratto?.3f:0))*(sim!=null?sim.Window:1)};
 }
 /// <summary>Il saldo comune cambia una sola volta per mano, a piatto chiuso.</summary>
 public Punters side;public int SideDelta{get;private set;}public int Offer{get;private set;}
 /// <summary>Questo cliente ha finito: lo si sa prima di premere E, e mai prima della terza mano.</summary>
 public bool Parting{get;private set;}
 bool rage;int hype;float lean;bool waved;
 int Fame=>town?Mathf.Min(8,town.sim.Done("won")/3):0;
 void Commit(int value,bool caught){
  if(town)town.Send("hand "+value+" "+(caught?1:0)+" "+(client==Client.InBorghese?1:client==Client.Riccone?2:0)+" "+Mathf.Max(0,SideDelta)+(Gig>0?" "+Gig:""));if(Gig>0)gigLeft=caught?0:gigLeft-1;
 }
 void Result(){
  bool lost=game.Caught||game.Die==game.Pick;
  delta=lost?-game.Stake:game.Stake;SideDelta=side!=null?side.Settle(game.Die,game.Pick,game.Caught):0;Commit(delta+SideDelta,game.Caught);Parting=Pitched&&Gig==0&&hype>=2&&draw.NextDouble()<.3;if(town){int won=delta+SideDelta;town.crowd.React(won<0);if(won>0)town.life.Burst(Desk+new Vector3(-.3f,.9f,.1f),Mathf.Clamp(6+won/8,8,40),Mathf.Clamp(won/20,1,14));Sound.Play(won<0?"esulta":"delusione",.55f);}hype++;
  React(lost);lastStake=game.Stake;rage=town&&Gig==0&&game.Caught&&client!=Client.InBorghese&&draw.Next(100)<(town.sim.Done("box")==0?80:55);
  Play(lost?8:3);if(!lost)Sound.Play("vittoria",.7f);
 }
 void Start(){
  cam=player.eye;NewHand();
  stake=GameObject.Find("Stake").transform;Dress(outfit);SetTable();
  Preferences();cam.fieldOfView=field;
  player.sound=Play;
 }
 IEnumerator DieTap(){
  yield return new WaitForSeconds(.32f);Play(7);
  yield return new WaitForSeconds(.77f);Play(1);
 }
 // indici storici: passo, tocco del bicchiere, conferma, incasso, —, presa, alzata, dado, scoperto, delusione, urto
 static readonly string[] names={"passo0","bicchiere","tocco","cassa","tocco","striscio","striscio","dado","sconfitta","delusione","urto"};
 void Play(int i)=>Sound.Play(i==0?(player&&City.Soft(player.transform.position)?"erba":"passo")+Random.Range(0,3):names[i],i==0?.32f:i==5||i==6?.45f:.8f);
 /// <summary>Punto del vicolo dove sta il proprio tavolino: uno per ogni persona della banda.</summary>
 public Vector3 Desk{get;private set;}
 static readonly float[] rows={0,7.3f,14.6f,-7.3f};readonly GameObject[] extra=new GameObject[4];int desks=-1,mine=-1;string signs="";readonly GameObject[] stalls=new GameObject[4];
 /// <summary>Tanti tavolini quante persone in partita; il proprio è quello giocabile.</summary>
 public void Lay(int count,int index,string[] names=null){
  if(player.seated)return;Cover(!Cart);if(covered)return;
  // tettuccio con il nome del proprietario, uno per tavolino
  string now=count+"|"+(names==null?"":string.Join("|",names));if(town&&now!=signs){signs=now;for(int k=0;k<4;k++){if(stalls[k])Destroy(stalls[k]);stalls[k]=null;if(k>=count)continue;var s=town.city.Spawn("Stall",null,new Vector3(0,0,rows[k]),0);stalls[k]=s;string n=names!=null&&k<names.Length&&!string.IsNullOrWhiteSpace(names[k])?names[k]:"SOCIO "+(k+1);town.city.Write(s.transform,n,new Vector3(0,2.07f,-.445f),0,.135f,1.22f,"NeonGold");town.city.Write(s.transform,n,new Vector3(0,2.07f,-.365f),180,.135f,1.22f,"Gold");}}
  count=Mathf.Clamp(count,1,4);index=Mathf.Clamp(index,0,count-1);if(player.seated||count==desks&&index==mine)return;
  var move=new Vector3(0,0,rows[index])-Desk;Desk+=move;for(int i=0;i<3;i++){slots[i]=i;cups[i].position=Seat(i);}stake.position+=move;milo.position+=move;
  var mesh=GetComponent<MeshFilter>();var skin=GetComponent<MeshRenderer>();
  for(int k=0;k<4;k++){
   if(extra[k]){Destroy(extra[k]);extra[k]=null;}if(k>=count||k==0&&index==0)continue;var g=new GameObject("Tavolino "+(k+1));g.transform.position=new Vector3(0,0,rows[k]);extra[k]=g;
   if(k>0){var copy=new GameObject("Piano");copy.transform.SetParent(g.transform,false);copy.AddComponent<MeshFilter>().sharedMesh=mesh.sharedMesh;copy.AddComponent<MeshRenderer>().sharedMaterials=skin.sharedMaterials;var b=copy.AddComponent<BoxCollider>();b.center=new Vector3(0,.4f,0);b.size=new Vector3(1.54f,.8f,.82f);}
   if(k!=index)for(int i=0;i<3;i++){var c=Instantiate(cups[i].gameObject,g.transform);c.transform.SetLocalPositionAndRotation(new Vector3((i-1)*.28f,.781f,0),cups[i].rotation);foreach(var q in c.GetComponentsInChildren<Collider>())Destroy(q);}
  }
  desks=count;mine=index;
 }
 Vector3 Seat(int i)=>Desk+new Vector3((slots[i]-1)*.28f,.781f,0);
 public void Exit(){
  if(game.funds.Pot>0){delta=-game.Stake;SideDelta=side!=null?-side.Total:0;Commit(delta+SideDelta,false);Play(8);}
  if(town)town.crowd.Disperse();hype=0;
  StopAllCoroutines();game.Exit();flash=0;current=other=-1;progress=0;lifted=false;age=0;drag=-1;armed=-1;busy=false;
  for(int i=0;i<3;i++){slots[i]=i;cups[i].position=Seat(i);}
  die.gameObject.SetActive(false);player.ReturnView(home,look,field);player.seated=false;Fold();
 }
 /// <summary>Mano successiva senza alzarsi: la gente resta e ne arriva altra.</summary>
 void Again(){
  StopAllCoroutines();game.Exit();game.Next();flash=0;current=other=-1;progress=0;lifted=false;drag=-1;armed=-1;busy=false;age=0;
  for(int i=0;i<3;i++){slots[i]=i;cups[i].position=Seat(i);}die.gameObject.SetActive(false);
  NewHand();if(!Pitched){Dress((Outfit)(((int)outfit+1)%4));milo.position=Desk+new Vector3(hype%2==0?2.4f:-2.4f,0,2.2f);}game.Enter();game.Next();
  if(town&&!Pitched)town.crowd.Gather(Desk,Mathf.Min(12,town.sim.Audience+hype));
 }
 void Update(){
  fade=Mathf.MoveTowards(fade,player.paused?1:0,Time.unscaledDeltaTime*7);
  var input=player.Read();
  if(town&&town.Lobbying)return;
  if(input.escape){
   if(player.seated){Exit();return;}
   if(player.busy&&!(town&&town.Riding)||player.Released==Time.frameCount)return;
   if(player.paused&&menuPage!=0)menuPage=0;else Pause(!player.paused);
   return;
  }
  if(player.paused)return;
  float dt=Time.deltaTime;age+=dt;flash-=dt;
  Phase p=game.State;
  Vector3 goal=Desk+(player.seated?new Vector3(0,0,.925f):new Vector3(2.4f,0,10));
  // nessuno aspetta fermo: il cliente esce dalla gente che si raduna
  if(town){bool shown=player.seated||Cart&&milo.position.z<Desk.z+9;if(milo.gameObject.activeSelf!=shown)milo.gameObject.SetActive(shown);}
  milo.position=Vector3.MoveTowards(milo.position,goal,dt*2);
  AnimateMilo(goal,p,dt);
  stake.gameObject.SetActive(game.funds.Pot>0);
  if(!player.seated){
   if(p==Phase.Leave&&age>1.3f){game.Next();NewHand();Dress((Outfit)(((int)outfit+1)%4));}
   // il telo si toglie appena il carretto è vostro; finché il banco non è montato non ci si siede
   if(town)Cover(!Cart);
   near=Cart&&!covered&&(!town||desks>0)&&p==Phase.Idle&&!player.busy&&(player.transform.position-Desk).magnitude<2&&player.transform.position.z<Desk.z-.4f;
   if(near&&input.use&&player.GetComponent<CharacterController>().isGrounded){
    NewHand();intro=home=cam.transform.position;introLook=look=cam.transform.rotation;age=0;player.seated=true;game.Enter();Play(2);
    if(town){milo.position=Desk+new Vector3(2.5f,0,2.3f);town.crowd.Gather(Desk,Mathf.Min(12,town.sim.Audience+hype));}
   }
   return;
  }
  if(p==Phase.ApproachTable){
   float t=Mathf.SmoothStep(0,1,age*2);
   cam.transform.SetPositionAndRotation(Vector3.Lerp(intro,Desk+new Vector3(0,1.39f,-1.1f),t),Quaternion.Slerp(introLook,Quaternion.Euler(12.5f,0,0),t));
   cam.fieldOfView=Mathf.Lerp(field,55,t);
   if(age>1.2f)game.Next();
  }
  if(p==Phase.Observe&&age>1.65f)game.Next();
  if(p==Phase.PlaceBet){
   // A e D trattano la puntata, fino al doppio dell'offerta
   float push=input.move.x;if(Gig==0&&Mathf.Abs(push)>.5f&&Mathf.Abs(lean)<.5f){int cap=town?town.sim.Cap:Punters.Limit,unit=Offer>=12?5:1;npc.stake=Mathf.Clamp(npc.stake+(push>0?unit:-unit),1,Mathf.Min(Offer*2,cap));Play(2);}lean=push;
   if(input.move.y<-.5f&&!waved&&town&&!Pitched){waved=true;Again();return;}waved=input.move.y<-.5f;
  }
  if(p==Phase.PlaceBet&&input.use&&game.Accept()){
   side.Clear();if(town)for(int i=0;i<town.crowd.Watching;i++)if(draw.Next(4)>0)side.Join(Mathf.Min(town.sim.Cash,town.sim.Cap)-game.Stake,Fame);
   age=0;die.gameObject.SetActive(true);Play(2);StartCoroutine(DieTap());
  }
  if(p==Phase.ChooseCup&&age>.85f){game.Next();age=0;Result();}
  if(p==Phase.ReactToResult){
   int i=game.Die;cups[i].position=Vector3.MoveTowards(cups[i].position,Seat(i)+Vector3.up*.195f+Vector3.forward*.065f,dt*(.25f+1.6f*Mathf.Sin(Mathf.Clamp01(age*1.7f)*Mathf.PI)));
   if(rage&&age>1.5f){rage=false;var foe=mark;var where=milo.position;bool street1=Pitched;var who=worn;Exit();if(!street1){milo.position=Desk+new Vector3(2.4f,0,10);where=Desk+new Vector3(.9f,0,1.5f);}town.Offend(who,where,street1?foe:null);return;}
   if(age>.6f&&input.use&&!rage){if(Gig>0){if(gigLeft<=0||town.sim.Cash<2){Exit();return;}GigTurn++;guise=gigLooks[GigTurn%gigLooks.Count];Again();Dress((Outfit)(((int)outfit+1)%4));milo.position=Desk+new Vector3(GigTurn%2==0?1.5f:-1.5f,0,1.7f);return;}if(Parting)Exit();else if(town&&town.sim.Cash>=2)Again();else Exit();}
  }
  if(p!=Phase.FollowCups)return;
  if(age<1.1f){
   cups[game.Die].position=Seat(game.Die)+Vector3.up*.18f*Mathf.Clamp01((1.1f-age)*4);return;
  }
  if(!busy&&drag<0&&game.Moves==0)cups[game.Die].position=Seat(game.Die);
  focus=npc.Focus(age);if(glancing>0){glancing-=dt;focus*=.12f;}
  npc.suspicion=Mathf.Max(0,npc.suspicion-dt*.017f);
  if(busy)return;
  if(drag<0){
   if(input.pulse&&armed>=0){armed=-1;feedback="Impulso annullato";flash=1.2f;return;}
   if(input.pulse&&(game.Used||game.Moves==0)){feedback=game.Used?"Impulso già usato":"Completa prima uno scambio";flash=1.2f;}
   if(armed<0&&game.Moves>0&&!game.Used&&input.pulse){armed=Time.time;Play(2);}
   if(armed>=0){
    if(Time.time-armed>game.window||input.fire||input.press){
     game.Pulse(Time.time-armed,focus);Snap(game.Caught);feedback=game.Caught?"Fuori tempo":"Impulso riuscito";flash=1.35f;armed=-1;Play(2);
     if(game.Caught)age=0;
    }
    return;
   }
   if(Tricks(input))return;
   if(input.jump&&game.Moves>0){game.Finish();Play(7);age=0;return;}
  }
  Ray ray=cam.ScreenPointToRay(input.pointer);
  bool valid=new Plane(Vector3.up,-(Desk.y+.848f)).Raycast(ray,out float d);
  Vector3 q=valid?ray.GetPoint(d):Vector3.zero;
  current=-1;
  if(drag<0&&valid&&Physics.Raycast(ray,out RaycastHit hit,4,Physics.DefaultRaycastLayers,QueryTriggerInteraction.Collide)){
   current=System.Array.IndexOf(cups,hit.transform);
   if(input.press&&current>=0){
    drag=current;heldCup=current;gripSide=Seat(current).x<Desk.x?0:1;start=Time.time;offset=Seat(drag)-q;Play(5);
   }
  }
  if(drag<0)return;
  if(lifted!=input.lift){lifted=input.lift;Play(lifted?6:1);}
  int a=drag;
  float x=valid?Mathf.Clamp((q+offset).x,Desk.x-.28f,Desk.x+.28f):Seat(a).x;
  int b=System.Array.IndexOf(slots,Mathf.Clamp(Mathf.RoundToInt((x-Desk.x)/.28f)+1,0,2));
  if(other<0&&b!=a)other=b;
  if(other>=0&&other!=b&&progress<.02f)other=b==a?-1:b;
  float target=other<0?0:Mathf.InverseLerp(Seat(a).x,Seat(other).x,x);
  if(other>=0&&other!=b&&b!=a)target=0;
  progress=Mathf.MoveTowards(progress,target,dt*5.7f);
  if(other>=0)Path(a,other,progress,input.lift,dt);
  else{
   var v=Seat(a)+new Vector3(Mathf.Clamp(x-Seat(a).x,-.115f,.115f),input.lift?.16f:0,Mathf.Clamp(q.z+offset.z-Desk.z,-.185f,.185f));
   cups[a].position=Vector3.MoveTowards(Vector3.Lerp(cups[a].position,v,1-Mathf.Exp(-20*dt)),v,dt*.4f);
  }
  if(!input.held){
   drag=-1;lifted=false;StartCoroutine(Settle(a,other,b));
  }
 }
 void LateUpdate(){
  if(game!=null)FollowHands();
  if(game!=null&&game.State==Phase.FollowCups){
   var pos=cups[game.Die].position;pos.y=Desk.y+.781f;die.position=pos;
  }
 }
 void Path(int a,int b,float t,bool up,float dt){
  var arc=Vector3.forward*(.205f*Mathf.Sin(t*Mathf.PI));
  var v=Vector3.Lerp(Seat(a),Seat(b),t)+arc;
  v.y=Mathf.MoveTowards(cups[a].position.y,Desk.y+(up?.941f:.781f),dt*1.35f);
  // la mano è morbida: insegue il gesto e arriva in fondo senza scatti
  cups[a].position=Vector3.MoveTowards(Vector3.Lerp(cups[a].position,v,1-Mathf.Exp(-24*dt)),v,dt*.6f);
  cups[b].position=Vector3.Lerp(cups[b].position,Vector3.Lerp(Seat(b),Seat(a),t)-arc,1-Mathf.Exp(-30*dt));
 }
 IEnumerator Settle(int a,int b,int dest){
  busy=true;float speed=.28f/Mathf.Max(.17f,Time.time-start);
  if(b>=0&&b!=dest){
   while(progress>0){progress=Mathf.MoveTowards(progress,0,Time.deltaTime*6);Path(a,b,progress,false,Time.deltaTime);yield return null;}
  }
  if(a!=dest){
   while(progress<1){progress=Mathf.MoveTowards(progress,1,Time.deltaTime*4.3f);Path(a,dest,progress,false,Time.deltaTime);yield return null;}
   int old=slots[a];slots[a]=slots[dest];slots[dest]=old;game.Swap(a,dest,speed+(feint>0?.9f:0));if(feint>0)feint--;
  }
  // anche l'altro bicchiere finisce la corsa prima che si possa ricominciare
  for(int q=0;q<90&&(cups[a].position!=Seat(a)||b>=0&&cups[b].position!=Seat(b)||cups[dest].position!=Seat(dest));q++){for(int c=0;c<3;c++)cups[c].position=Vector3.MoveTowards(Vector3.Lerp(cups[c].position,Seat(c),1-Mathf.Exp(-18*Time.deltaTime)),Seat(c),Time.deltaTime*.7f);yield return null;}
  for(int c=0;c<3;c++)cups[c].position=Seat(c);
  Play(1);busy=false;progress=0;other=-1;
 }
 void AnimateMilo(Vector3 goal,Phase p,float dt){
  Unfeel();float t=Time.time,walk=milo.position!=goal?Mathf.Sin(t*10):0;
  bool end=p==Phase.ReactToResult;
  float beat=end?Mathf.Sin(Mathf.Clamp01(age)*Mathf.PI):0;
  bool won=game.Pick==game.Die;
  if(p!=Phase.FollowCups)glancing=0; // finito il giro torna a guardare chi ha davanti
  float gaze=glancing>0?1.05f:drag>=0?cups[drag].position.x-Desk.x:p==Phase.ChooseCup?Seat(npc.Choose()).x-Desk.x:0;
  Expression(t,beat,gaze,walk,won);
  Vector3 dir=milo.position!=goal?goal-milo.position:cam.transform.position-milo.position;dir.y=0;
  if(dir.sqrMagnitude>.001f)milo.rotation=Quaternion.Slerp(milo.rotation,Quaternion.LookRotation(dir),1-Mathf.Exp(-9*dt));
  head.localRotation=Quaternion.Slerp(head.localRotation,Quaternion.Euler((player.seated?-3:2)+Mathf.Sin(t*2)*2+beat*(game.Caught?-25:won?-18:16),-gaze*73+Mathf.Sin(t)*4,beat*9),dt*8);
  head.localPosition=Vector3.up*(Puppet.Neck-Puppet.Hip+.005f*Mathf.Sin(t*3));
  bool points=!game.Caught&&(p==Phase.ChooseCup||end&&age<.9f);reach=Mathf.MoveTowards(reach,points?1:0,dt*4);
  for(int i=0;i<2;i++){
   float side=i*2-1;
   legs[i].localRotation=Quaternion.Euler(walk*21*side,0,0);
   arms[i].localRotation=Quaternion.Slerp(arms[i].localRotation,Quaternion.Euler(-walk*19*side-(player.seated?(i==0?16:23):7)+Mathf.Sin(t*2)*2-(i==1?reach*35:0)-beat*(game.Caught?77:won?51:8),(player.seated?-side*(i==0?12:26):0)-(i==1?reach*(21+gaze*80):0),side*(4+beat*16)),dt*10);
  }
  Feel(dt,end);
  // il braccio va dritto sul bicchiere scelto, senza approssimare
  if(reach>.01f){var to=cups[npc.Choose()].position+Vector3.up*.16f-arms[1].position;arms[1].rotation=Quaternion.Slerp(arms[1].rotation,Quaternion.FromToRotation(Vector3.down,to.normalized),Mathf.SmoothStep(0,1,reach));}
 }
}
}
