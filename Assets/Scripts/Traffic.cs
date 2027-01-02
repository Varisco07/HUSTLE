using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Porta in scena la circolazione di Flow: modelli, ruote, semafori, frenate, clacson e urti.</summary>
public class Traffic:MonoBehaviour {
 public class Car {public string model;public Transform root,shell;public Transform[] wheels,front;public float radius,length,angle,pitch;public Flow.Unit unit;public bool skid;public Puppet driver;}
 /// <summary>Dove siede chi guida: sinistra, quota del bacino, avanti; e distanza del volante.</summary>
 static readonly Dictionary<string,Vector4> seats=new Dictionary<string,Vector4>{{"CarSedan",new Vector4(-.378f,0.30f,0,.4f)},{"CarTaxi",new Vector4(-.378f,0.30f,0,.4f)},{"CarPolice",new Vector4(-.378f,0.30f,0,.4f)},{"CarCity",new Vector4(-.36f,0.33f,-.06f,.4f)},{"CarSport",new Vector4(-.386f,0.27f,-.03f,.4f)},{"CarClassic",new Vector4(-.39f,0.56f,-.12f,.4f)},{"Pickup",new Vector4(-.378f,0.40f,0,.4f)},{"Van",new Vector4(-.4f,0.60f,.93f,.27f)},{"Gelati",new Vector4(-.4f,0.60f,.93f,.27f)},{"CarSpider",new Vector4(-.37f,0.29f,-.26f,.4f)},{"CarLimo",new Vector4(-.4f,0.31f,.64f,.4f)},{"Apetta",new Vector4(0,.44f,.2f,.47f)}};
 /// <summary>Fa salire un omino: al volante, in sella o in piedi sulla tavola.</summary>
 public static Puppet Seat(Car car,Look look){
  bool open=car.model=="Scooter"||car.model=="Skateboard";if(!open&&!seats.ContainsKey(car.model))return null;var p=new GameObject("Alla guida").AddComponent<Puppet>();p.transform.SetParent(car.root,false);p.Build(look);Settle(p,car.model);car.driver=p;return p;
 }
 public static void Settle(Puppet p,string model){p.pose=model=="Scooter"?Motion.Pose.Ride:model=="Skateboard"?Motion.Pose.Skate:Motion.Pose.Wheel;if(seats.TryGetValue(model,out var s)){p.move.cabin=new Vector3(s.x,s.y,s.z);p.move.rim=s.w;bool ape=model=="Apetta";p.move.column=ape?.57f:.68f;p.move.grip=ape?.27f:.17f;}}
 static readonly Dictionary<string,float[]> frame=new Dictionary<string,float[]>{ // raggio, carreggiata, assale ant., assale post., lunghezza, larghezza
  {"CarSedan",new[]{.34f,.8f,1.27f,-1.27f,4.48f,1.98f}},{"CarTaxi",new[]{.34f,.8f,1.27f,-1.27f,4.48f,1.98f}},{"CarPolice",new[]{.34f,.8f,1.27f,-1.27f,4.48f,1.98f}},{"Pickup",new[]{.39f,.8f,1.3f,-1.32f,4.5f,1.98f}},
  {"CarCity",new[]{.33f,.76f,1.08f,-1.08f,3.84f,1.9f}},{"CarClassic",new[]{.44f,.83f,1.18f,-1.18f,4.35f,2f}},{"CarSport",new[]{.36f,.82f,1.2f,-1.2f,4.26f,2f}},
  {"Van",new[]{.37f,.84f,1.42f,-1.5f,4.8f,2.05f}},{"CarSpider",new[]{.35f,.8f,1.24f,-1.22f,4.3f,1.95f}},{"CarLimo",new[]{.37f,.85f,2.12f,-2.1f,6.4f,2.04f}},{"Gelati",new[]{.37f,.84f,1.42f,-1.5f,4.8f,2.05f}},{"Apetta",new[]{.27f,.62f,1.02f,-.92f,2.8f,1.4f,.03f}},
  {"Bus",new[]{.45f,1.1f,2.9f,-2.7f,9.7f,2.6f}},{"Scooter",new[]{0f,0,0,0,1.8f,.7f}},{"Skateboard",new[]{0f,0,0,0,.9f,.3f}}};
 public readonly List<Car> cars=new List<Car>();
 public readonly List<Transform> obstacles=new List<Transform>();
 public Flow flow{get;private set;}
 /// <summary>Un'auto ha urtato il giocatore: direzione e velocità.</summary>
 public System.Action<Vector3,float> struck;
 /// <summary>Auto guidata dal giocatore: gli altri la vedono come un ingombro in movimento.</summary>
 public Transform ride;Vector3 rideAt;
 /// <summary>Mezzo personale parcheggiato: solido anche lui.</summary>
 public Car mine;CharacterController legs;
 /// <summary>Quanto è lungo il mezzo guidato dal giocatore.</summary>
 public float rideLong=4;
 /// <summary>Un mezzo fermo o guidato vale come ingombro dal muso alla coda: il traffico lo vede tutto, anche una limousine.</summary>
 void Hulk(Transform t,float length,Vector3 v){int n=Mathf.Max(1,Mathf.CeilToInt(length/1.3f));for(int k=0;k<=n;k++)flow.Bodies.Add(new Flow.Body{Position=t.position+t.forward*((k/(float)n-.5f)*(length-.5f)),Velocity=v});}
 /// <summary>Di quanto si sposta chi cammina per girare attorno a un mezzo invece di passarci dentro.</summary>
 public Vector3 Skirt(Vector3 p,Vector3 head,float r){
  var sum=Vector3.zero;void Out(Transform t,string model,float length){
   if(!t||length<1.5f)return;var d=p-t.position;if(d.sqrMagnitude>64||Mathf.Abs(d.y)>1.7f)return;float half=frame[model][5]*.5f+r,along=length*.5f+r;var q=Quaternion.Inverse(t.rotation)*d;q.y=0;var push=Slip(q,half,along);if(push==Vector3.zero)return;
   var h=Quaternion.Inverse(t.rotation)*head;h.y=0;if(Vector3.Dot(h.normalized,push.normalized)<-.3f)push+=push.x!=0?new Vector3(0,0,(Mathf.Abs(h.z)>.2f?h.z:q.z)>=0?.05f:-.05f):new Vector3((Mathf.Abs(h.x)>.2f?h.x:q.x)>=0?.05f:-.05f,0,0);sum+=t.rotation*push;}
  foreach(var c in cars)Out(c.root,c.model,c.length);if(mine!=null)Out(mine.root,mine.model,mine.length);if(ride&&rideModel!="")Out(ride,rideModel,rideLong);sum.y=0;return sum;
 }
 public string rideModel="";
 readonly Dictionary<Transform,Vector3> last=new Dictionary<Transform,Vector3>();
 readonly List<(Layout.Signal data,Renderer view,int[] slots,int state)> lights=new List<(Layout.Signal,Renderer,int[],int)>();
 Material[] lit=new Material[3],dark=new Material[3];
 City city;Transform me;float grace,ear;/// <summary>In casa d'altri il traffico lo decide chi ospita.</summary>
 public bool Remote;
 /// <summary>Ogni mezzo ha le sue ruote.</summary>
 static readonly Dictionary<string,string> wheels=new Dictionary<string,string>{{"CarCity","WheelCity"},{"CarSport","WheelSport"},{"CarSpider","WheelWire"},{"CarClassic","WheelOff"},{"Pickup","WheelOff"},{"Van","WheelVan"},{"Gelati","WheelVan"},{"Apetta","WheelVan"},{"CarPolice","WheelVan"},{"CarLimo","WheelLux"},{"Bus","WheelBus"}};
 public static string WheelOf(string model)=>wheels.TryGetValue(model,out var w)?w:"Wheel";
 public static Car Dress(City city,string model,Transform parent,string paint){
  var f=frame[model];var root=new GameObject(model).transform;root.SetParent(parent,false);
  var shell=city.Spawn(model,root,Vector3.zero,0,1,paint).transform;
  var car=new Car{model=model,root=root,shell=shell,radius=f[0],length=f[4],wheels=new Transform[f[0]>0?4:0],front=new Transform[f[0]>0?2:0]};
  for(int i=0;i<car.wheels.Length;i++){
   var hub=new GameObject("Mozzo").transform;hub.SetParent(root,false);hub.localPosition=new Vector3((i%2*2-1)*(f.Length>6&&i<2?f[6]:f[1]),f[0],i<2?f[2]:f[3]);
   var w=city.Spawn(WheelOf(model),hub,Vector3.zero,0).transform;w.localScale=new Vector3(model=="Bus"?1.05f:1.35f,f[0],f[0]);car.wheels[i]=w;if(i<2)car.front[i]=hub;
  }
  return car;
 }
 public static float Width(string model)=>frame[model][5];public static bool Known(string model)=>frame.ContainsKey(model);
 public void Begin(City c,Transform player){
  city=c;me=player;flow=new Flow(c.plan);
  string[] kinds={"CarSedan","CarTaxi","CarCity","Bus","CarClassic","Van","CarSedan","CarPolice","CarCity","CarSpider","CarClassic","Apetta","Pickup","CarCity","Gelati","CarSport","CarTaxi","CarLimo","Apetta","CarSpider"};
  string[] paint={"CarC","CarA","CarH","CarF","CarD","CarE","CarG","CarJ","CarB","CarI"};int n=0;
  for(int l=0;l<c.plan.loops.Length;l++){
   var p=Flow.Even(System.Array.ConvertAll(c.plan.loops[l].p,q=>q.Pos));int count=l<2?3:l<8?1:l<10?3:l<12?2:1;
   for(int i=0;i<count;i++,n++){
    string m=kinds[n%kinds.Length];if(m=="Bus"&&l>1)m="CarSedan";bool own=m=="CarTaxi"||m=="CarPolice"||m=="Bus"||m=="CarLimo"||m=="Gelati";
    var car=Dress(c,m,transform,own?null:paint[n%paint.Length]);
    car.unit=flow.Add(m,p,(i+.35f+l*.11f)*p.Length/count%p.Length,m=="Bus"?6:l==8||l==9?10.5f+n*37%20*.12f:7+n*37%20*.13f,car.length,frame[m][5]);
    var b=car.root.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,m=="Bus"?1.5f:.75f,0);b.size=new Vector3(frame[m][5],m=="Bus"?3:1.5f,car.length);
    car.root.gameObject.AddComponent<Rigidbody>().isKinematic=true;cars.Add(car);Pose(car,0);int who=n;if(m!="Bus"){Seat(car,m=="CarPolice"?Look.Role("Polizia",new System.Random(who)):m=="CarLimo"?Look.Role("Bodyguard",new System.Random(who)):m=="Gelati"?Look.Clerk("pizzeria",new System.Random(who)):Look.Any(new System.Random(who*31+7)));}
   }
  }
  Signals();
 }
 void Signals(){
  string[] keys={"SignalRed","SignalAmber","SignalGreen"};
  for(int i=0;i<3;i++){lit[i]=city.Mat(keys[i]);dark[i]=new Material(lit[i]);dark[i].SetColor("_EmissionColor",Color.black);dark[i].SetColor("_BaseColor",lit[i].GetColor("_BaseColor")*.16f);}
  foreach(var s in city.plan.signals){
   var o=city.Spawn("TrafficLight",transform,new Vector3(s.x,City.Ground(s.x,s.z),s.z),s.r);var view=o.GetComponentInChildren<Renderer>();
   var list=view.sharedMaterials;var slots=new int[3];for(int i=0;i<list.Length;i++)for(int k=0;k<3;k++)if(list[i].name==keys[k])slots[k]=i;
   lights.Add((s,view,slots,-1));
  }
 }
 /// <summary>Un mezzo in più nella circolazione: gli altri lo vedono e lui vede loro.</summary>
 public Car Join(string model,string paint,Vector3[] path,float s,float cruise,Look driver){
  var car=Dress(city,model,transform,paint);car.unit=flow.Add(model,path,s,cruise,car.length,frame[model][5]);
  var b=car.root.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,.75f,0);b.size=new Vector3(frame[model][5],1.5f,car.length);car.root.gameObject.AddComponent<Rigidbody>().isKinematic=true;
  cars.Add(car);Seat(car,driver);Pose(car,0);return car;
 }
 public void Leave(Car c){if(c==null)return;flow.Units.Remove(c.unit);cars.Remove(c);if(c.root)Destroy(c.root.gameObject);}
 void Pose(Car c,float dt){
  var u=c.unit;var q=u.Position;float a=City.Road(q.x+u.Forward.x*c.length*.3f,q.z+u.Forward.z*c.length*.3f),b=City.Road(q.x-u.Forward.x*c.length*.3f,q.z-u.Forward.z*c.length*.3f);q.y=(a+b)*.5f;var look=Quaternion.LookRotation(u.Forward+Vector3.up*((a-b)/(c.length*.6f)));
  var next=Flow.At(u.Path,u.S+c.length*.3f+2)-Flow.At(u.Path,u.S+c.length*.3f);
  float steer=next.sqrMagnitude>.01f?Mathf.DeltaAngle(look.eulerAngles.y,Quaternion.LookRotation(next).eulerAngles.y):0;
  c.pitch=Mathf.Lerp(c.pitch,u.Panic>.5f?3.4f:0,1-Mathf.Exp(-12*dt));
  c.root.SetPositionAndRotation(q,look);c.shell.localRotation=Quaternion.Euler(c.pitch,0,Mathf.Clamp(steer*u.Speed*.025f,-2.4f,2.4f));
  if(c.driver)c.driver.move.steer=Mathf.Lerp(c.driver.move.steer,Mathf.Clamp(steer/22,-1,1),dt*5);Spin(c,u.Panic>.9f?0:u.Speed*dt,Mathf.Clamp(steer*1.5f,-34,34));
 }
 public static void Spin(Car c,float distance,float steer){
  if(c.radius<=0)return;c.angle=Mathf.Repeat(c.angle+distance/c.radius*Mathf.Rad2Deg,360);
  foreach(var w in c.wheels)w.localRotation=Quaternion.Euler(c.angle,0,0);
  foreach(var h in c.front)h.localRotation=Quaternion.Euler(0,steer,0);
 }
 public bool Danger(Vector3 p)=>flow.Danger(p);
 void Update(){
  if(city==null)return;float dt=Mathf.Min(.1f,Time.deltaTime);if(dt<=0)return;
  flow.Bodies.Clear();
  foreach(var t in obstacles){
   if(!t||!t.gameObject.activeInHierarchy)continue;var p=t.position;
   if(!last.TryGetValue(t,out var before))before=p;var v=(p-before)/dt;if(v.sqrMagnitude>80)v=Vector3.zero;last[t]=p;
   // chi è fermo sul marciapiede non blocca la strada
   if(Mathf.Abs(p.y-City.Road(p.x,p.z))>1.6f||v.sqrMagnitude<.3f&&City.Walk(p.x,p.z))continue;flow.Bodies.Add(new Flow.Body{Position=p,Velocity=v});
  }
  if(ride){var v=(ride.position-rideAt)/dt;if(v.sqrMagnitude>900)v=Vector3.zero;rideAt=ride.position;Hulk(ride,rideLong,v);}
  if(mine!=null&&mine.root)Hulk(mine.root,mine.length,Vector3.zero);
  if(Remote)flow.Glide(dt);else for(float left=dt;left>0;left-=.034f)flow.Step(Mathf.Min(.034f,left));
  ear-=dt;
  foreach(var c in cars){
   bool shown=(c.unit.Position-me.position).sqrMagnitude<240*240;if(c.shell.gameObject.activeSelf!=shown){c.shell.gameObject.SetActive(shown);foreach(var w in c.wheels)w.gameObject.SetActive(shown);}
   Pose(c,dt);if(c.driver){bool seen=(c.unit.Position-me.position).sqrMagnitude<48*48;if(c.driver.gameObject.activeSelf!=seen)c.driver.gameObject.SetActive(seen);}
   if(c.unit.Panic>.95f&&!c.skid){c.skid=true;Sound.At("frenata",c.unit.Position,me.position,.3f,24);}else if(c.unit.Panic<.1f)c.skid=false;
   // un colpetto ogni tanto, e solo se è il giocatore a bloccare la strada
   if(c.unit.Honk&&ear<0&&(c.unit.Position-me.position).sqrMagnitude<90){ear=16;Sound.At("clacson",c.unit.Position,me.position,.16f,20);}
  }
  Shoulder();
  grace-=dt;
  if(grace<0&&me.gameObject.activeInHierarchy){var hit=Mathf.Abs(me.position.y-City.Road(me.position.x,me.position.z))<1.6f?flow.Striking(me.position):null;if(hit!=null){grace=2.5f;struck?.Invoke(hit.Forward,hit.Speed);hit.Speed=0;hit.Panic=1;}}
  for(int i=0;i<lights.Count;i++){
   var (s,view,slots,state)=lights[i];int now=flow.Light(s.cross,s.phase);if(now==state)continue;
   var m=view.sharedMaterials;for(int k=0;k<3;k++)m[slots[k]]=k==now?lit[k]:dark[k];view.sharedMaterials=m;lights[i]=(s,view,slots,now);
  }
 }
 /// <summary>Nessuno finisce dentro un'auto: chi si trova nella carrozzeria viene spinto fuori dal lato più vicino.</summary>
 void Shoulder(){
  if(!legs)legs=me.GetComponent<CharacterController>();if(!legs||!legs.enabled)return;
  void Out(Car c){
   if(c==null||!c.root||c.root==ride)return;var p=me.position;var d=p-c.root.position;if(d.sqrMagnitude>64||Mathf.Abs(d.y)>1.7f)return;
   var push=Slip(Quaternion.Inverse(c.root.rotation)*d,frame[c.model][5]*.5f+legs.radius,c.length*.5f+legs.radius);if(push!=Vector3.zero)legs.Move(Vector3.ProjectOnPlane(c.root.rotation*push,Vector3.up));
  }
  foreach(var c in cars)Out(c);Out(mine);
 }
 /// <summary>Spinta minima per uscire da un rettangolo: zero se si è già fuori.</summary>
 public static Vector3 Slip(Vector3 p,float half,float along){
  float x=half-Mathf.Abs(p.x),z=along-Mathf.Abs(p.z);if(x<=0||z<=0)return Vector3.zero;return x<z?new Vector3(p.x<0?-x:x,0,0):new Vector3(0,0,p.z<0?-z:z);
 }
 void OnDestroy(){foreach(var m in dark)if(m)Destroy(m);}
}
}
