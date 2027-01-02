using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Anima il locale più vicino: clienti ai tavoli, croupier, bodyguard, manager, palo, ubriachi e polizia.</summary>
public class Floor:MonoBehaviour {
 sealed class Actor {public Puppet body;public Vector3 goal;public float yaw,bid,cheer;public Motion.Pose pose;public readonly List<Vector3> path=new List<Vector3>();public string game="";public bool gone,win,front,vip;public int stake;public Transform at;public bool mine;public readonly Spazio.Body room=new Spazio.Body();}
 /// <summary>Una puntata che si legge sopra la testa di chi gioca.</summary>
 sealed class Bid {public Transform who;public string text;public Color tone;public float age;}
 readonly List<Bid> bids=new List<Bid>();readonly List<Actor> leaving=new List<Actor>();string hall="";float hallAge;readonly System.Random luck=new System.Random();
 readonly Dictionary<string,Actor> cast=new Dictionary<string,Actor>();readonly List<string> stale=new List<string>();
 Town town;City city;float tick;string near="";
 public Vector3 Drunk{get;private set;}public Transform Sot{get;private set;}
 /// <summary>Tavoli del locale vicino con il posto del croupier e se qualcuno li dirige già.</summary>
 public readonly List<(string kind,Transform at,bool staffed)> tables=new List<(string,Transform,bool)>();
 /// <summary>Croupier in servizio, per tavolo.</summary>
 public readonly Dictionary<Transform,Puppet> Dealers=new Dictionary<Transform,Puppet>();
 /// <summary>Chi dirige i tavoli del vostro locale: a loro si danno le fiches.</summary>
 public readonly Dictionary<Transform,Transform> Hands=new Dictionary<Transform,Transform>();
 /// <summary>Al Royal, il tavolo a cui aspetta il Barone.</summary>
 public Transform BaronTable{get;private set;}
 public void Begin(Town t){town=t;city=t.city;}
 static readonly string[] order=Venues.Goods.Values.Where(g=>g.Table).OrderByDescending(g=>g.Hour).Select(g=>g.Id).ToArray();
 readonly HashSet<string> posted=new HashSet<string>();
 void Put(string key,Vector3 at,float yaw,Motion.Pose pose,System.Func<Look> look,bool staff=false){
  bool fresh=!cast.TryGetValue(key,out var a);if(fresh){a=new Actor{body=new GameObject(key).AddComponent<Puppet>()};a.body.transform.SetParent(transform,false);a.body.transform.position=at;a.body.transform.rotation=Quaternion.Euler(0,yaw,0);a.body.Build(look());cast[key]=a;}
  // chi lavora qui va al suo posto a piedi, aggirando i tavoli: dalla porta se è appena assunto, da dov'era se cambia tavolo
  if(staff&&rear!=null&&Mathf.Abs(at.y-rear.y)<1.5f){var here=a.body.transform.position;if(fresh?hallAge>2.5f:Flat(at-a.goal)>.25f){if(!Way(at,a.path,fresh?(Vector3?)null:here)){a.path.Clear();a.body.transform.position=at;}else if(fresh)Enter(a);a.body.pose=Motion.Pose.Stand;}}
  // al Palace i piani sono tre: chi cambia tavolo è già al posto nuovo
  else if(staff&&!fresh&&(at-a.goal).sqrMagnitude>.25f){a.path.Clear();a.body.transform.position=at;}
  a.goal=at;a.yaw=yaw;a.pose=pose;if(pose==Motion.Pose.Sit){a.body.move.seat=.46f;a.body.move.hang=0;}stale.Remove(key);
 }
 // ---------------------------------------------------------------- i tre al tavolo che dirigete voi
 string MyKey(int g)=>hall+"/mio"+town.DealSeed+"/"+g;
 public Puppet Guest(int g,out bool sat){sat=false;if(!cast.TryGetValue(MyKey(g),out var a))return null;sat=a.path.Count==0&&Flat(a.goal-a.body.transform.position)<.02f;return a.body;}
 public void Cheer(int g,float time){if(cast.TryGetValue(MyKey(g),out var a))a.cheer=time;}
 void MyGuest(int g,string kind,Transform m){
  var p=m.TransformPoint(Seat(kind,g+1,out float y));string key=MyKey(g);bool fresh=!cast.ContainsKey(key);Put(key,p,m.eulerAngles.y+y,Motion.Pose.Stool,()=>Look.Any(new System.Random(Seed(key))));var a=cast[key];a.body.move.ledge=Ledge(kind);a.mine=true;a.game=kind;a.at=m;if(!fresh)return;
  // entrano dalla porta del retro, a passo svelto; dove non c'è, arrivano da dietro il tavolo
  if(rear!=null){Way(p,a.path);int skip=Mathf.Min(rear.p.Length-1,a.path.Count-1);a.path.RemoveRange(0,skip);}else{var back=p-m.position;back.y=0;a.path.Add(p+back.normalized*3);a.path.Add(p);}
  if(a.path.Count>0){a.body.transform.position=a.path[0]+m.right*(g-1)*.6f;a.body.pose=Motion.Pose.Stand;}
 }
 /// <summary>Un cliente del retro: arriva dalla porta dietro a piedi, gioca, e quando ha finito esce da dove è entrato.</summary>
 /// <summary>Dove c'è un croupier con le fiches si gioca sempre, a qualunque ora: almeno metà dei posti, la sera quasi tutti.</summary>
 public static int Players(int seats,float minute)=>Mathf.Clamp(Mathf.RoundToInt(seats*(minute>=18*60||minute<3*60?.9f:minute<9*60?.5f:.7f)),2,seats);
 void Gambler(string key,Vector3 at,float yaw,Motion.Pose pose,string game,Transform machine){
  bool fresh=!cast.ContainsKey(key);Put(key,at,yaw,pose,()=>Look.Any(new System.Random(Seed(key))));var a=cast[key];a.game=game;a.at=machine;if(pose==Motion.Pose.Stool)a.body.move.ledge=Ledge(game=="riposo"?"alto":game);if(!fresh)return;a.bid=2+(float)luck.NextDouble()*5;
  if(hallAge<2.5f||rear==null)return;Way(at,a.path);if(a.path.Count==0)return;Enter(a);a.body.pose=Motion.Pose.Stand;
 }
 /// <summary>Chi arriva parte dal marciapiede: se un altro è già lì, un passo più avanti.</summary>
 void Enter(Actor a){
  var at=a.path[0];var on=a.path.Count>1?a.path[1]-at:Vector3.zero;float room=on.magnitude;if(room>.1f)for(float k=0;k<Mathf.Min(room,6);k+=.7f){var p=at+on/room*k;bool free=true;foreach(var o in cast.Values)if(o!=a&&Flat(o.body.transform.position-p)<.4f){free=false;break;}if(free){at=p;break;}}a.body.transform.position=at;
 }
 Layout.Rear rear;Layout.Place rearHome;bool[] block;int gw,gd;float gz;const float Cell=.35f;
 static Vector2 Bulk(string kind)=>kind switch{"slot"=>new Vector2(.42f,.42f),"blackjack"=>new Vector2(1.5f,.95f),"baccarat"=>new Vector2(1.5f,.95f),"dice"=>new Vector2(1.65f,1),"roulette"=>new Vector2(1.7f,1),"wheel"=>new Vector2(.95f,.4f),"poker"=>new Vector2(1.5f,1),"bar"=>new Vector2(1.9f,1.2f),"sofa"=>new Vector2(1,.5f),"desk"=>new Vector2(.85f,.75f),"aquarium"=>new Vector2(.9f,.4f),"chandelier"=>Vector2.zero,"arredo_piano"=>Vector2.zero,"arredo_muro"=>Vector2.zero,"arredo_tavolino"=>new Vector2(.8f,.35f),"arredo_separe"=>new Vector2(1.4f,.85f),"arredo_cordone"=>new Vector2(.95f,.15f),"arredo_cassa"=>new Vector2(1.45f,.35f),_=>new Vector2(.4f,.4f)};
 /// <summary>Di quanto il mobile sporge dal suo centro: dietro al tavolo ci sta il croupier.</summary>
 static float Lean(string kind)=>kind switch{"blackjack"=>-.62f,"baccarat"=>-.62f,"dice"=>-.24f,"roulette"=>-.18f,"bar"=>.25f,_=>0};
 /// <summary>Dal marciapiede alla sedia: fuori lungo la strada del retro, dentro aggirando tavoli e macchine. Con un punto di partenza si resta dentro. Falso se non c'è passaggio.</summary>
 bool Way(Vector3 seat,List<Vector3> path,Vector3? start=null){
  foreach(float fat in fats)if(Way1(seat,path,start,fat))return true;return false;
 }
 static readonly float[] fats={.24f,.1f,-.1f};
 bool Way1(Vector3 seat,List<Vector3> path,Vector3? start,float fat){
  bool found=false;path.Clear();var turn=Quaternion.Euler(0,rearHome.r,0);var origin=new Vector3(rearHome.x,seat.y,rearHome.z);Vector3 Local(Vector3 p)=>Quaternion.Inverse(turn)*(p-origin);var h=city.Hall(rearHome.id);gw=Mathf.CeilToInt(h.w/Cell);gz=h.z+.4f;gd=Mathf.CeilToInt((h.d-gz)/Cell);block=new bool[gw*gd];
  foreach(var (kind,t) in city.Fitted(rearHome.id)){var b=Bulk(kind);if(b.x==0)continue;var c=Local(t.position+t.forward*Lean(kind));float a=Mathf.Abs(Mathf.Sin((t.eulerAngles.y-rearHome.r)*Mathf.Deg2Rad));float hx=Mathf.Lerp(b.x,b.y,a)+fat,hz=Mathf.Lerp(b.y,b.x,a)+fat;for(int i=0;i<gw;i++)for(int j=0;j<gd;j++){float x=(i+.5f)*Cell-h.w/2,z=gz+(j+.5f)*Cell;if(Mathf.Abs(x-c.x)<hx&&Mathf.Abs(z-c.z)<hz)block[j*gw+i]=true;}}
  if(start==null)foreach(var p in rear.p)path.Add(p.Pos);int At(Vector3 p,out bool ok){var q=Local(p);int i=Mathf.Clamp((int)((q.x+h.w/2)/Cell),1,gw-2),j=Mathf.Clamp((int)((q.z-gz)/Cell),0,gd-2);ok=true;for(int r=0;r<7;r++)for(int u=-r;u<=r;u++)for(int v=-r;v<=r;v++){int x=i+u,y=j+v;if(x>0&&y>=0&&x<gw-1&&y<gd-1&&!block[y*gw+x])return y*gw+x;}ok=false;return j*gw+i;}
  int s=At(start??rear.p[rear.p.Length-1].Pos,out bool a1),g=At(seat,out bool a2);if(s==g)found=true;else if(a1&&a2){
   var from=new int[gw*gd];for(int i=0;i<from.Length;i++)from[i]=-1;var todo=new Queue<int>();todo.Enqueue(g);from[g]=g;while(todo.Count>0&&from[s]<0){int n=todo.Dequeue(),x=n%gw,y=n/gw;for(int u=-1;u<=1;u++)for(int v=-1;v<=1;v++){int X=x+u,Y=y+v;if(X<1||Y<0||X>=gw-1||Y>=gd-1)continue;int m=Y*gw+X;if(from[m]>=0||block[m]||u!=0&&v!=0&&(block[y*gw+X]||block[Y*gw+x]))continue;from[m]=n;todo.Enqueue(m);}}
   if(from[s]>=0){found=true;int k=0;for(int n=from[s];n!=g;n=from[n])if(k++%2==1)path.Add(origin+turn*new Vector3((n%gw+.5f)*Cell-h.w/2,0,gz+(n/gw+.5f)*Cell));}
  }
  path.Add(seat);return found;
 }
 void Pop(Actor a,string text,Color tone){bids.RemoveAll(b=>b.who==a.body.transform);if(bids.Count<14)bids.Add(new Bid{who=a.body.transform,text=text,tone=tone});}
 /// <summary>Si punta, si aspetta un attimo, si vince o si perde: quasi sempre vince il banco.</summary>
 void Gamble(Actor a,float dt){
  if(a.game==""||a.game=="riposo"||town.sim.Raid!=null)return;if(a.cheer>0){a.cheer-=dt;a.body.pose=Motion.Pose.Cheer;return;}float was=a.bid;a.bid-=dt;var me=town.Here;
  if(a.game=="bar"){if(was>0&&a.bid<=0){Pop(a,"Beve  ·  "+Ui.Money(5+luck.Next(4)*2),Ui.Mint);Sound.At("bicchiere",a.body.transform.position,me,.16f,9);}else if(a.bid<-3.4f)a.bid=6+(float)luck.NextDouble()*10;return;}
  if(was>0&&a.bid<=0){int unit=a.game=="slot"?1+luck.Next(3):a.game=="wheel"?5:5+luck.Next(6)*5;a.stake=unit;Pop(a,"Punta "+Ui.Money(unit),Ui.Ivory);if(a.game=="slot"&&a.at){var r=a.at.GetComponent<Reels>();if(r)r.Idle();}Sound.At(a.game=="slot"?"slot":"moneta",a.body.transform.position,me,.16f,9);}
  else if(was>-1.9f&&a.bid<=-1.9f){bool win=luck.Next(100)<22;Pop(a,win?"Vince "+Ui.Money(a.stake*(a.game=="slot"?5:2)):"Perde",win?Ui.Mint:Ui.Loss);if(win){a.cheer=1.3f;Sound.At("cassa",a.body.transform.position,me,.2f,9);}}
  else if(a.bid<-3.4f)a.bid=2.5f+(float)luck.NextDouble()*6;
 }
 /// <summary>Le puntate, scritte piccole sopra le teste. Si leggono solo da vicino.</summary>
 public void Bids(Camera cam){
  foreach(var b in bids){if(!b.who)continue;var q=cam.WorldToScreenPoint(b.who.position+Vector3.up*(2.05f+b.age*.08f));if(q.z<.5f||q.z>8.5f)continue;float a=Mathf.Clamp01(b.age*7)*Mathf.Clamp01((1.7f-b.age)*4)*Mathf.Clamp01((8.5f-q.z)*.7f),w=Ui.Measure(b.text,15,true)+18,x=q.x/Ui.Scale-w/2,y=Ui.H-q.y/Ui.Scale;Ui.Panel(x,y-13,w,26,Ui.A(Ui.Night,.82f*a),9);Ui.Text(x,y-14,b.text,15,Ui.A(b.tone,a),true,TextAnchor.MiddleCenter,w,false);}
 }
 /// <summary>Quanto c'è in ogni macchina, scritto sopra: verde mentre si riempie, dorato quando è piena e ferma. Col manager non serve.</summary>
 public void Drawers(Camera cam){
  var v=town.HallNow;if(v==null||town.sim.Hired(v,"Manager")>0||!town.sim.Has(v.Id)||Ahead(v.Id,town.Here))return;count1.Clear();
  foreach(var (kind,at) in city.Fitted(v.Id)){if(!Venues.Goods.TryGetValue(kind,out var g)||g.Hour<1)continue;count1.TryGetValue(kind,out int n);count1[kind]=n+1;int sum=town.sim.Till(v,kind+n),room=Sim.Drawer(v,kind+n);if(sum<1)continue;
   var q=cam.WorldToScreenPoint(at.position+Vector3.up*(g.Table?1.55f:2.12f));if(q.z<.5f||q.z>11)continue;bool full=sum>=room;float a=Mathf.Clamp01((11-q.z)*.6f);string s=full?Ui.Money(sum)+"  piena":Ui.Money(sum);float w=Mathf.Max(64,Ui.Measure(s,15,true)+22),x=q.x/Ui.Scale-w/2,y=Ui.H-q.y/Ui.Scale;if(full)y+=3*Mathf.Sin(Time.time*4);
   Ui.Panel(x,y-14,w,28,Ui.A(full?Ui.Gold:Ui.Night,.9f*a),9);Ui.Text(x,y-16,s,15,Ui.A(full?Ui.Night:Ui.Mint,a),true,TextAnchor.MiddleCenter,w,false);if(!full)Ui.Panel(x+8,y+9,(w-16)*sum/room,2.5f,Ui.A(Ui.Mint,a),1);}
 }
 /// <summary>Nella sala davanti, con il muro di mezzo: da lì le cassette non si leggono.</summary>
 bool Ahead(string id,Vector3 me){var p=System.Array.Find(city.plan.places,q=>q.id==id);return p!=null&&(Quaternion.Inverse(Quaternion.Euler(0,p.r,0))*(me-new Vector3(p.x,me.y,p.z))).z<city.Hall(id).z;}
 readonly Dictionary<string,int> count1=new Dictionary<string,int>();
 static int Seed(string s){int h=17;foreach(char c in s)h=h*31+c;return h&0x7fffffff;}
 public static Vector3 Dealer(string kind)=>kind=="roulette"||kind=="dice"?new Vector3(0,0,1.15f):kind=="poker"?new Vector3(0,0,1.4f):new Vector3(0,0,.8f);
 public static Vector3 Seat(string kind,int i,out float yaw){
  if(kind=="slot"){yaw=0;return new Vector3(0,0,-.95f);}if(kind=="wheel"){yaw=0;return new Vector3(-1.1f+i*1.1f,0,-1.8f-i%2*.4f);}
  if(kind=="roulette"){yaw=0;return new Vector3(-.5f+i*.5f,0,-1.05f);}if(kind=="dice"){yaw=0;return new Vector3(-1.3f+i*.65f,0,-1.05f);}
  float a=Mathf.PI+(i+.8f)*Mathf.PI/5.6f,rx=1.62f,rz=1.42f;if(kind=="poker"){a=Mathf.PI*(1.02f+i*.19f);rx=2.15f;}var p=new Vector3(rx*Mathf.Cos(a),0,rz*Mathf.Sin(a));yaw=Quaternion.LookRotation(-p).eulerAngles.y;return p;
 }
 /// <summary>Distanza e altezza del bordo davanti allo sgabello: le mani ci stanno sopra, mai dentro.</summary>
 public static Vector2 Ledge(string kind)=>kind switch{"roulette"=>new Vector2(.25f,1.085f),"dice"=>new Vector2(.31f,1.265f),"poker"=>new Vector2(.42f,1.015f),"alto"=>new Vector2(.5f,1.15f),_=>new Vector2(.36f,1.1f)};
 public void Refresh()=>tick=0;
 /// <summary>Vero se lì c'è già seduto qualcuno.</summary>
 public bool Seated(Vector3 p){foreach(var a in cast.Values)if(a.body&&a.body.pose==Motion.Pose.Sit){var d=a.body.transform.position-p;if(Mathf.Abs(d.y)<1&&d.x*d.x+d.z*d.z<.52f*.52f)return true;}return false;}
 void Update(){
  if(!town||town.Lobbying)return;float dt=Time.deltaTime;var sim=town.sim;
  if((tick-=dt)<0){tick=.8f;Compose(sim);}
  hallAge+=dt;for(int i=bids.Count-1;i>=0;i--)if((bids[i].age+=dt)>1.7f||!bids[i].who)bids.RemoveAt(i);
  foreach(var a in cast.Values)if(Walk(a,dt)){a.body.pose=a.pose;if(!a.mine)Gamble(a,dt);else if(a.cheer>0){a.cheer-=dt;a.body.pose=Motion.Pose.Cheer;}}
  for(int i=leaving.Count-1;i>=0;i--)if(Walk(leaving[i],dt)){Destroy(leaving[i].body.gameObject);leaving.RemoveAt(i);}
 }
 /// <summary>Segue la sua strada; vero quando è arrivato.</summary>
 bool Walk(Actor a,float dt){
  var t=a.body.transform;while(a.path.Count>1&&(Flat(a.path[0]-t.position)<.04f||Flat(a.path[1]-t.position)<Flat(a.path[1]-a.path[0])))a.path.RemoveAt(0);var goal=a.path.Count>0?a.path[0]:a.goal;var d=goal-t.position;d.y=0;float far=d.magnitude;
  if(far>.06f){if(a.body.pose==Motion.Pose.Stool||a.path.Count>0)a.body.pose=Motion.Pose.Stand;var dir=d/far;float pace=a.mine?2.5f:a.path.Count>0?1.45f:2.2f;t.position=Vector3.MoveTowards(t.position,goal,dt*pace);t.rotation=Quaternion.Slerp(t.rotation,Quaternion.LookRotation(dir),dt*8);a.body.speed=pace;return false;}
  if(a.path.Count>1){a.path.RemoveAt(0);return false;}a.path.Clear();if(a.gone)return true;a.body.speed=0;t.rotation=Quaternion.Slerp(t.rotation,Quaternion.Euler(0,a.yaw,0),dt*6);return true;
 }
 static float Flat(Vector3 v)=>v.x*v.x+v.z*v.z;
 void Leave(Actor a){
  // chi stava in discoteca esce da dove è entrato: la porta davanti
  if(a.front&&city.disco&&city.disco.Live&&leaving.Count<14){a.path.Clear();a.path.Add(a.body.transform.position);if(a.vip)a.path.AddRange(toVip.Reverse().Select(Club));a.path.Add(Club(new Vector3(0,0,1.4f)));a.path.Add(Club(new Vector3(0,0,-2.2f)));a.gone=true;a.goal=a.path[a.path.Count-1];a.body.pose=Motion.Pose.Stand;leaving.Add(a);return;}
  if(a.front){Destroy(a.body.gameObject);return;}
  if(a.game==""||rear==null||leaving.Count>14||a.body.transform.position.y>rear.y+2){Destroy(a.body.gameObject);return;}
  var here=a.body.transform.position;Way(here,a.path);a.path.Reverse();a.path.Insert(0,here);a.gone=true;a.goal=a.path[a.path.Count-1];a.body.pose=Motion.Pose.Stand;leaving.Add(a);
 }
 float pourIn=5;static readonly string[] pourLines={"Il solito?","Offre la casa. Scherzo","Con ghiaccio o con rimpianto?","Uno spritz in arrivo","Chi perde beve, chi vince offre"};
 // ---------------------------------------------------------------- la discoteca del Luna Rossa
 /// <summary>Posti in pista, a coppie e gruppetti: metri dal centro della pista, e verso dove si guarda.</summary>
 static readonly Vector3[] dance={new Vector3(-2.7f,-1.1f,60),new Vector3(.5f,-1.35f,20),new Vector3(2.1f,-.5f,-70),new Vector3(-.5f,1.35f,10),new Vector3(-2.2f,.35f,150),new Vector3(2.6f,.95f,-150),new Vector3(-1.5f,-.85f,-80),new Vector3(1.05f,1.35f,-30),new Vector3(-.25f,-.15f,0),new Vector3(-2.9f,1.5f,70),new Vector3(3,-1.5f,-50)};
 /// <summary>Dalla porta al cordone dell'area VIP, passando fra pista e bancone.</summary>
 static readonly Vector3[] toVip={new Vector3(2.6f,0,3.1f),new Vector3(5,0,5),new Vector3(6.8f,0,4.9f)};
 static readonly string[] djLines={"Luna Rossa, fatevi sentire!","Questo pezzo è per chi ha perso tutto!","Mani in alto, portafogli in basso!","Chi resta seduto paga doppio!"};
 Layout.Place club;float discoAge,djIn=4;
 Vector3 Club(Vector3 p){club??=System.Array.Find(city.plan.places,q=>q.id=="club");return new Vector3(club.x,City.Ground(club.x,club.z),club.z)+Quaternion.Euler(0,club.r,0)*p;}
 /// <summary>Quanti ballano a quest'ora: la sera è pieno, di giorno provano in pochi.</summary>
 public static int Crowded(float minute)=>minute>=20*60||minute<3*60?11:minute>=18*60?8:minute<9*60?2:4;
 void Front(string key,Vector3 at,float yaw,Motion.Pose pose,System.Func<Look> look,bool vip=false){
  bool fresh=!cast.ContainsKey(key);Put(key,at,yaw,pose,look);var a=cast[key];a.front=true;a.vip=vip;if(!fresh||discoAge<2.5f)return;
  a.path.Clear();a.path.Add(Club(new Vector3(0,0,-2.2f)));a.path.Add(Club(new Vector3(0,0,1.4f)));if(vip)a.path.AddRange(toVip.Select(Club));a.path.Add(at);Enter(a);a.body.pose=Motion.Pose.Stand;
 }
 /// <summary>Il costume da palco, una volta sola: diadema di piume, frange e polsini per lei, polsini per lui. I due passi sono specchiati.</summary>
 void Costume(Puppet b,bool her){
  if(b.move.mirror!=0)return;b.move.mirror=her?1:-1;void Wear(string model,string joint){var t=city.Spawn(model,b.Hang(joint),Vector3.zero,0).transform;foreach(var q in t.GetComponentsInChildren<Transform>())q.gameObject.layer=1;}
  Wear("ShowBracciale","elbow0");Wear("ShowBracciale","elbow1");if(her){Wear("ShowPiume","head");Wear("ShowFrange","body");}
 }
 /// <summary>La sala davanti del club vive da sola, anche prima che il locale sia vostro: basta che sia aperto.</summary>
 void Disco(Sim sim,Vector3 me){
  var d=city.disco;if(!d)return;var o=d.transform;bool near=(o.position-me).sqrMagnitude<40*40,live=near&&sim.ShopOpen("club")&&(sim.Raid==null||sim.Raid.Venue!="club");if(live&&!d.Live)discoAge=0;d.Live=live;if(!live)return;discoAge+=.8f;
  int Turn(int i)=>(int)((sim.Day*1440+sim.Minute+i*53)/95);float r=o.eulerAngles.y;System.Func<Look> Any(string key)=>()=>Look.Any(new System.Random(Seed(key)));
  Put("club/dj",o.TransformPoint(new Vector3(.1f*Mathf.Sin(Time.time*.2f),.3f,4.02f)),r+180,Motion.Pose.Dj,()=>Look.Role("Dj",new System.Random(sim.Day/2*7+3)));
  if((djIn-=.8f)<0){djIn=14+Random.value*12;town.crowd.Say(cast["club/dj"].body.transform,djLines[Random.Range(0,djLines.Length)]);}
  int n=Crowded(sim.Minute);for(int i=0;i<n;i++){var p=dance[i];string key="club/pista"+i+"/"+Turn(i);Front(key,o.TransformPoint(new Vector3(p.x,.055f,p.y)),r+p.z,Motion.Pose.Disco,Any(key));}
  // chi riposa: sulla panca a muro e nel separé accanto al palco
  for(int i=0;i<5;i++){if((i+sim.Day)%5==4||n<8&&i%2==1)continue;string key="club/panca"+i+"/"+Turn(20+i);bool wall=i<2;float a=(i-3)*52*Mathf.Deg2Rad;
   Front(key,Club(wall?new Vector3(-9.33f,0,2.85f+i*1.15f):new Vector3(-.15f+1.02f*Mathf.Sin(a),0,6.38f+1.02f*Mathf.Cos(a))),club.r+(wall?90:180+a*Mathf.Rad2Deg),Motion.Pose.Sit,Any(key));var on=cast[key].body.move;on.seat=.54f;on.hang=.08f;}
  // area VIP: due cubisti sui podi, chi balla sotto, chi beve sui divani, il buttafuori al cordone
  foreach(var m in city.Placed("club","vip")){
   float y=m.eulerAngles.y;for(int i=0;i<2;i++){int cube=i;Put("club/cubo"+i,m.TransformPoint(new Vector3(i==0?-.95f:.95f,.62f,-.75f)),y,Motion.Pose.Show,()=>Look.Role(cube==0?"Cubista":"Cubista2",new System.Random(sim.Day%5*7+cube)));Costume(cast["club/cubo"+i].body,i==0);}
   Put("club/buttafuori",m.TransformPoint(new Vector3(2.15f,0,2.5f)),y,Motion.Pose.Cross,()=>Look.Role("Bodyguard",new System.Random(41)));
   for(int i=0;i<4;i++){if(n<8&&i>1)break;string key="club/vip"+i+"/"+Turn(31+i);Front(key,m.TransformPoint(i switch{0=>new Vector3(-.45f,0,.35f),1=>new Vector3(.5f,0,.45f),2=>new Vector3(-.3f,0,1.35f),_=>new Vector3(.55f,0,1.4f)}),y+180+(i%2==0?14:-14),Motion.Pose.Disco,Any(key),true);}
   for(int i=0;i<4;i++){if(n<8&&i%2==1)continue;bool left=i<2;float z=i%2==0?-.45f:.45f;string key="club/divano"+i+"/"+Turn(41+i);Front(key,m.TransformPoint(left?new Vector3(-1.7f,0,.55f+z):new Vector3(2.16f,0,.69f+z)),y+(left?90:270),Motion.Pose.Sit,Any(key),true);var on=cast[key].body.move;on.seat=.555f;on.hang=.095f;}
   if((callIn-=.8f)<0){callIn=9+Random.value*9;if(cast.TryGetValue("club/cubo"+Random.Range(0,2),out var star))town.crowd.Say(star.body.transform,vipLines[Random.Range(0,vipLines.Length)]);}}
 }
 // ---------------------------------------------------------------- il piano VIP del Palace
 /// <summary>Accessori di scena di chi si esibisce al Palace, una volta sola.</summary>
 void Dress(Puppet b,Varieta.Artist a,bool her){
  if(b.move.mirror!=0)return;b.move.mirror=a.Side;b.move.phrase=a.Phrase;void Wear(string model,string joint){var t=city.Spawn(model,b.Hang(joint),Vector3.zero,0).transform;foreach(var q in t.GetComponentsInChildren<Transform>())q.gameObject.layer=1;}
  if(a.Head!="")Wear(a.Head,"head");if(a.Fringe)Wear("ShowFrange","body");for(int i=0;i<2;i++){if(a.Cuffs)Wear("ShowBracciale","elbow"+i);if(a.Fans)Wear("ShowVentaglio","elbow"+i);if(her)Wear("ShowTacco","foot"+i);}
 }
 /// <summary>La stella passa dal fondo alla punta della passerella ogni venti secondi circa; gli altri tengono il posto.</summary>
 public static Vector2 Mark(int artist,float beat){var a=Varieta.Troupe[artist].At;return artist==0&&Mathf.Repeat(beat,80)>=40?new Vector2(0,-6.5f):a;}
 static readonly Vector3[] floorVip={new Vector3(-1.75f,-8.5f,12),new Vector3(1.75f,-8.6f,-14),new Vector3(-6.2f,-5.1f,50),new Vector3(6.6f,-5.2f,-52),new Vector3(-6,-9.9f,35)};float vipIn=3;
 void Vip(Sim sim,Vector3 me){
  var stage=city.palco;if(!stage)return;var o=stage.transform;bool live=stage.gameObject.activeInHierarchy&&Mathf.Abs(me.y-o.position.y)<3&&(o.position-me).sqrMagnitude<34*34&&sim.ShopOpen("palace")&&(sim.Raid==null||sim.Raid.Venue!="palace");stage.Live=live;if(!live)return;
  float r=o.eulerAngles.y;var podiums=city.Placed("palace","arredo_podio").ToList();int n=Crowded(sim.Minute);int Turn(int i)=>(int)((sim.Day*1440+sim.Minute+i*53)/95);System.Func<Look> Any(string key)=>()=>Look.Any(new System.Random(Seed(key)));
  for(int i=0;i<Varieta.Troupe.Length;i++){
   var a=Varieta.Troupe[i];int who=i;bool her=Varieta.Costume(i).sex==1;if(a.Podium>=podiums.Count)continue;var q=Mark(i,Discoteca.Beat);float up=Varieta.Top+(her?Varieta.Heel:0);
   string key="palace/stella"+i;Put(key,a.Podium>=0?podiums[a.Podium].TransformPoint(new Vector3(0,up,0)):o.TransformPoint(new Vector3(q.x,up,q.y)),r+180+(a.Podium<0?0:a.Podium==0?-35:35),Motion.Pose.Show,()=>Varieta.Costume(who));Dress(cast[key].body,a,her);}
  int b=0;foreach(var m in city.Placed("palace","arredo_divano")){for(int i=0;i<3;i++){if((b*3+i+sim.Day)%3==2||n<8&&i==1)continue;string key="palace/vip"+b+"/"+i+"/"+Turn(b*3+i);float a=(i-1)*52*Mathf.Deg2Rad;
   Put(key,m.TransformPoint(new Vector3(1.02f*Mathf.Sin(a),0,1.02f*Mathf.Cos(a))),m.eulerAngles.y+180+a*Mathf.Rad2Deg,Motion.Pose.Sit,Any(key));var on=cast[key].body.move;on.seat=.54f;on.hang=.08f;}b++;}
  for(int i=0;i<(n<8?2:floorVip.Length);i++){var p=floorVip[i];string key="palace/sotto"+i+"/"+Turn(60+i);Put(key,o.TransformPoint(new Vector3(p.x,0,p.y)),r+p.z,i%2==0?Motion.Pose.Disco:Motion.Pose.Dance,Any(key));}
  if((vipIn-=.8f)<0){vipIn=10+Random.value*9;if(cast.TryGetValue("palace/stella"+Random.Range(0,Varieta.Troupe.Length),out var star))town.crowd.Say(star.body.transform,vipLines[Random.Range(0,vipLines.Length)]);}
 }
 float callIn=3;static readonly string[] vipLines={"Su le mani!","Stasera il banco trema!","Chi ha ancora fiches balla!","Un giro ai tavoli e poi tutti qui!","La roulette vi aspetta, noi pure!","Questo è il posto migliore della città!"};
 float bossIn=6;static readonly string[] bossLines={"Tutto versato sul conto","Occhio al signore col cappello","Oggi le slot cantano","Quello lì conta le carte. Male","I gettoni tornano. Tutti","Una serata così la incornicio"};
 void Compose(Sim sim){
  stale.Clear();stale.AddRange(cast.Keys);tables.Clear();Dealers.Clear();Hands.Clear();var me=town.Here;Layout.Place at=null;float best=46*46;
  foreach(var p in city.plan.places){var v0=Venues.Find(p.id);if(v0==null||!sim.Has(p.id))continue;float d=(new Vector3(p.cx,0,p.cz)-new Vector3(me.x,0,me.z)).sqrMagnitude;if(d<best){best=d;at=p;}}
  string now=at?.id??"";if(now!=hall){hall=now;hallAge=0;foreach(var l in leaving)if(!l.front)Destroy(l.body.gameObject);leaving.RemoveAll(l=>!l.front);}rear=at==null||city.plan.rears==null?null:System.Array.Find(city.plan.rears,r=>r.place==at.id);rearHome=at;
  if(at!=null){
   var v=Venues.Find(at.id);int Turn(int n,int i)=>(int)((sim.Day*1440+sim.Minute+n*37+i*53)/95);var turn=Quaternion.Euler(0,at.r,0);var origin=new Vector3(at.x,City.Ground(at.x,at.z),at.z);string id=v.Id;
   Vector3 L(float x,float z,float y=0)=>origin+turn*new Vector3(x,y,z);
   bool open2=sim.BackOpen(v)&&(sim.Raid==null||sim.Raid.Venue!=id);posted.Clear();int guests=sim.Raid!=null&&sim.Raid.Venue==id?0:sim.Guests(v),used=0;var desks=sim.Desks(v).ToList();
   foreach(var kind in order)foreach(var m in city.Placed(id,kind)){
    bool staffed=used<desks.Count&&desks[used].dealer!=null,dry=staffed&&sim.Chips(v,desks[used].unit)<1,mine=town.Dealing==m;tables.Add((kind,m,staffed));
    if(staffed){var w=desks[used].dealer;/* la chiave è la persona, non il tavolo: chi cambia posto ci va a piedi invece di sparire */string post1=id+"/c"+w.Name;while(!posted.Add(post1))post1+="+";if(sim.BackOpen(v))Put(post1,m.TransformPoint(Dealer(kind)),m.eulerAngles.y+180,dry?Motion.Pose.Cross:Motion.Pose.Deal,()=>Person(w),true);if(cast.TryGetValue(post1,out var hand))Hands[m]=hand.body.transform;}
    if(mine){for(int i=0;i<3;i++)MyGuest(i,kind,m);}
    else if(staffed&&open2){int seats=Venues.Goods[kind].Seats,want=dry?1:Players(seats,sim.Minute);for(int i=0;i<seats&&want>0;i++){if((i*7+used*3)%5==4&&seats-i>want)continue;guests--;want--;var p=m.TransformPoint(Seat(kind,i,out float y));Gambler(id+"/"+kind+used+"/"+i+"/"+Turn(used,i),p,m.eulerAngles.y+y,Motion.Pose.Stool,kind,m);}}
    used++;
   }
   foreach(var kind in new[]{"wheel","slot"}){int n=0;foreach(var m in city.Placed(id,kind)){for(int i=0;i<Venues.Goods[kind].Seats&&(guests>0||open2&&n%3==0);i++){if((n*3+i+sim.Day)%4==3)continue;guests--;var p=m.TransformPoint(Seat(kind,i,out float y));Gambler(id+"/"+kind+n+"/"+i+"/"+Turn(n,i),p,m.eulerAngles.y+y,kind=="wheel"?Motion.Pose.Bar:Motion.Pose.Use,kind,m);}n++;}}
   // al bancone: il barista versa, i clienti bevono e pagano
   var baristas=sim.Staff.Where(w=>w.Place==id&&w.Role=="Barista"&&!w.Idle).ToList();int bn=0;bool open1=sim.BackOpen(v)||v.Palace;foreach(var m in city.Placed(id,"bar")){var tender=bn<baristas.Count?baristas[bn]:null;
    if(tender!=null&&open1){string key=id+"/bar"+tender.Name;Put(key,m.TransformPoint(new Vector3(.35f*Mathf.Sin(Time.time*.13f+bn),0,.82f)),m.eulerAngles.y+180,(int)(Time.time/5+bn)%3==0?Motion.Pose.Host:Motion.Pose.Use,()=>Person(tender));if((pourIn-=.8f)<0){pourIn=14+Random.value*14;town.crowd.Say(cast[key].body.transform,pourLines[Random.Range(0,pourLines.Length)]);}}
    for(int i=0;i<(tender!=null?3:1)&&guests>0;i++){guests--;Gambler(id+"/bar"+bn+"/"+i+"/"+Turn(bn+5,i),m.TransformPoint(new Vector3(-.95f+i*.95f,0,-1.02f)),m.eulerAngles.y,Motion.Pose.Bar,"bar",m);}bn++;}
   // chi non gioca: sul divano, davanti all'acquario, accanto al jukebox
   if(open1&&sim.Guests(v)>1&&(sim.Raid==null||sim.Raid.Venue!=id)){int sn=0;
    foreach(var m in city.Placed(id,"sofa")){for(int i=0;i<2;i++){if((sn*5+i*3+sim.Day)%5==0)continue;var who=id+"/sofa"+sn+"/"+i+"/"+Turn(sn+9,i);Gambler(who,m.TransformPoint(new Vector3(i==0?-.45f:.45f,0,-.12f)),m.eulerAngles.y+180,Motion.Pose.Sit,"riposo",m);var on=cast[who].body.move;on.seat=.555f;on.hang=.095f;}sn++;}
    bool Near1(Transform m)=>Mathf.Abs(m.position.y-me.y)<3;int loose=Mathf.Min(14,1+sim.Guests(v)/2);
    foreach(var m in city.Placed(id,"arredo_separe")){sn++;if(!Near1(m)||loose<2||(sn+sim.Day)%4==0)continue;for(int i=0;i<2;i++){loose--;Gambler(id+"/divano"+sn+"/"+i+"/"+Turn(sn+11,i),m.TransformPoint(new Vector3(i==0?-.62f:.62f,0,.28f)),m.eulerAngles.y+180+(i==0?-24:24),Motion.Pose.Sit,"riposo",m);}}
    foreach(var m in city.Placed(id,"arredo_tavolino")){sn++;if(!Near1(m)||loose<2||(sn+sim.Day)%5==0)continue;for(int i=0;i<2;i++){loose--;Gambler(id+"/alto"+sn+"/"+i+"/"+Turn(sn+11,i),m.TransformPoint(new Vector3(i==0?-.82f:.82f,0,0)),m.eulerAngles.y+(i==0?90:-90),Motion.Pose.Stool,"riposo",m);}}
    foreach(var (kind,pose,z) in new[]{("aquarium",Motion.Pose.Stand,-1.05f),("jukebox",Motion.Pose.Dance,-1.25f),("statue",Motion.Pose.Cross,-1.5f)})foreach(var m in city.Placed(id,kind)){Gambler(id+"/"+kind+sn+"/"+Turn(sn+3,0),m.TransformPoint(new Vector3(-.3f,0,z)),m.eulerAngles.y,pose,"riposo",m);sn++;}}
   // squadra: i bodyguard fuori, ai lati della porta del retro, e dal terzo in poi dentro a guardarla; manager in giro, palo sul marciapiede
   var back=city.Hall(id);int b=0,q=0,g=0;
   foreach(var w in sim.Staff.Where(w=>w.Place==id)){
    if(w.Role=="Bodyguard"){var (post,look)=rear==null||v.Palace?Gate(L,at.r,b):Post(rear,b);Put(id+"/b"+w.Name,post,look,Motion.Pose.Cross,()=>Person(w));b++;}
    else if(w.Role=="Manager"&&g==0&&city.Placed(id,"desk").FirstOrDefault() is Transform desk&&desk){
     // alla sua scrivania in fondo alla sala: segue i tavoli con lo sguardo e ogni tanto dice la sua
     var key=id+"/m"+w.Name;Put(key,desk.TransformPoint(new Vector3(0,0,.62f)),desk.eulerAngles.y+180+22*Mathf.Sin(Time.time*.35f),Motion.Pose.Sit,()=>Person(w),true);cast[key].body.move.seat=.46f;g++;if((bossIn-=.8f)<0){bossIn=16+Random.value*18;town.crowd.Say(cast[key].body.transform,bossLines[Random.Range(0,bossLines.Length)]);}
    }
    else if(w.Role=="Manager"){Put(id+"/m"+w.Name,v.Palace?L(-13.9f,3.4f-g*1.1f):L(back.door-2.8f,back.z-1.1f),at.r+(v.Palace?90:180),Motion.Pose.Stand,()=>Person(w));g++;}
    else if(w.Role=="Palo"){Put(id+"/p"+w.Name,L(-back.w/2+.8f+q*1.1f,-1.1f),at.r+180,Motion.Pose.Cross,()=>Person(w));q++;}
   }
   var loud=sim.Party!=null&&sim.Party.Venue==id?sim.Party.Asks.Find(a=>a.Kind==Need.Drunk):null;Sot=null;if(sim.Brawl==id||loud!=null){Drunk=v.Palace?L(3,8):L(back.door-2.4f,back.z+2.2f);string key=id+"/ubriaco"+sim.Day+(loud!=null?"s"+loud.Id:"");Put(key,Drunk,at.r+Time.time*40%360,Motion.Pose.Cheer,()=>Look.Any(new System.Random(Seed(key)),0));if(cast.TryGetValue(key,out var a))Sot=a.body.transform;if(a!=null&&Random.value<.35f)town.crowd.Say(a.body.transform,new[]{"Io da qui non mi muovo!","Lei non sa chi sono io!","Un altro giro! Pago domani!","La roulette mi ha guardato male"}[Random.Range(0,4)]);}
  }
  Disco(sim,me);Vip(sim,me);
  // al Royal lavora gente vera: un croupier per tavolo e qualche cliente, un posto resta sempre libero
  if((me-new Vector3(194,me.y,90)).sqrMagnitude<38*38){int n=0;foreach(var (model,m) in city.tables){
   if(m.position.z<80||m.position.z>101||Mathf.Abs(m.position.x-194)>16)continue;string kind=model=="RouletteTable"?"roulette":model=="BlackjackTable"?"blackjack":model=="BaccaratTable"?"baccarat":null;if(kind==null)continue;n++;string id="royal/t"+n;int q=n;
   if(town.Duelling&&kind=="blackjack"&&(BaronTable==null||BaronTable==m)){BaronTable=m;Put("royal/barone",m.TransformPoint(Dealer(kind)),m.eulerAngles.y+180,Motion.Pose.Deal,()=>Look.Role("Barone",new System.Random(5)));Dealers[m]=cast["royal/barone"].body;continue;}
   Put(id,m.TransformPoint(Dealer(kind)),m.eulerAngles.y+180,Motion.Pose.Deal,()=>Look.Role("Croupier",new System.Random(q*17+4)));Dealers[m]=cast[id].body;
   foreach(int i in new[]{0,4}){if((q*3+i+sim.Day)%5==0)continue;var p=m.TransformPoint(kind=="roulette"?new Vector3(i==0?-.5f:1.5f,0,-1.05f):Seat(kind,i,out _));Seat(kind,i,out float y);string key=id+"/"+i+"/"+sim.Day;Put(key,p,m.eulerAngles.y+(kind=="roulette"?0:y),Motion.Pose.Stool,()=>Look.Any(new System.Random(Seed(key))));cast[key].body.move.ledge=Ledge(kind);}}}
  // la polizia aspetta davanti al locale
  if(sim.Raid!=null)foreach(var p in city.plan.places)if(p.id==sim.Raid.Venue&&(new Vector3(p.x,0,p.z)-me).sqrMagnitude<90*90){var turn=Quaternion.Euler(0,p.r,0);for(int i=0;i<3;i++){int k=i;Put("polizia"+i,new Vector3(p.x,City.Ground(p.x,p.z),p.z)+turn*new Vector3(-1.4f+i*1.4f,0,-1.7f-i%2*.5f),p.r,i==1?Motion.Pose.Cross:Motion.Pose.Stand,()=>Look.Role(k==1?"Bruni":"Polizia",new System.Random(k*5+3)));}}
  {var eye=town.player.eye.transform.position;foreach(var a in cast.Values)if(a.body&&Mathf.Abs(a.goal.x)<15&&a.goal.z>77&&a.goal.z<101){bool on=City.Storey(eye,a.goal.y);if(a.body.gameObject.activeSelf!=on)a.body.gameObject.SetActive(on);}}
  foreach(var k in stale){var a=cast[k];cast.Remove(k);if(a.front||at!=null&&k.StartsWith(at.id+"/"))Leave(a);else Destroy(a.body.gameObject);}
 }
 /// <summary>Portone del Palace: i primi due fuori ai lati, come si deve; gli altri dentro, oltre le palme, con gli occhi sulla porta.</summary>
 static (Vector3 at,float yaw) Gate(System.Func<float,float,float,Vector3> L,float r,int n){int s=n%2==0?-1:1;if(n<2)return (L(s*2.45f,-.95f,0),r+180);var p=L(s*(4.1f+(n/2-1)%2*.9f),.8f+(n/2-1)*.55f,0);var see=L(0,.2f,0)-p;return (p,Mathf.Atan2(see.x,see.z)*Mathf.Rad2Deg);}
 /// <summary>Posto di guardia alla porta del retro: i primi due fuori, rivolti a chi arriva; gli altri appena dentro, con gli occhi sulla porta.</summary>
 public static (Vector3 at,float yaw) Post(Layout.Rear r,int n){
  var turn=Quaternion.Euler(0,r.r,0);var door=new Vector3(r.x,r.y,r.z);int side=n%2==0?-1:1;if(n<2){
   // il primo sceglie il lato libero: contro un muro d'angolo non si sta
   Vector3 Out(int s)=>door+turn*new Vector3(s*(r.w/2+.5f),0,-.7f);bool Tight(int s)=>Physics.CheckSphere(Out(s)+Vector3.up*1.1f,.55f,1,QueryTriggerInteraction.Ignore);if(Tight(-1)&&!Tight(1))side=-side;return (Out(side),r.r+180);}
  var at=door+turn*new Vector3(side*(r.w/2+.55f),0,.85f+(n/2-1)*.9f);var see=door-at;return (at,Mathf.Atan2(see.x,see.z)*Mathf.Rad2Deg);
 }
 /// <summary>Chi c'è in sala, per la distanza fra le persone.</summary>
 public void Bodies(List<Spazio.Body> list,HashSet<Transform> known){foreach(var a in cast.Values)Body1(a,list,known);foreach(var a in leaving)Body1(a,list,known);}
 static void Body1(Actor a,List<Spazio.Body> list,HashSet<Transform> known){var t=a.body.transform;var b=a.room;b.T=t;b.At=t.position;var d=(a.path.Count>0?a.path[0]:a.goal)-b.At;d.y=0;float left=Flat(a.goal-b.At);b.Free=a.path.Count>0||left>.0036f;b.Close=left<.5f;b.Head=b.Free&&d.sqrMagnitude>1e-4f?d.normalized:t.forward;known.Add(t);list.Add(b);}
 public static Look Person(Worker w){var r=new System.Random(Seed(w.Name+w.Role));Look l;int guard=0;do l=Look.Role(w.Role,r);while((l.sex==1)!=w.Girl&&guard++<30);return l;}
}
}
