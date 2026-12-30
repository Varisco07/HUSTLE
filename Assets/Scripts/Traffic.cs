using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Porta in scena la circolazione di Flow: modelli, ruote, semafori, frenate, clacson e urti.</summary>
public class Traffic:MonoBehaviour {
 public class Car {public string model;public Transform root,shell;public Transform[] wheels,front;public float radius,length,angle,pitch;public Flow.Unit unit;public bool skid;}
 static readonly Dictionary<string,float[]> frame=new Dictionary<string,float[]>{ // raggio, carreggiata, assale ant., assale post., lunghezza, larghezza
  {"CarSedan",new[]{.33f,.8f,1.3f,-1.28f,4.3f,1.8f}},{"CarTaxi",new[]{.33f,.8f,1.3f,-1.28f,4.3f,1.8f}},{"CarPolice",new[]{.33f,.8f,1.3f,-1.28f,4.3f,1.8f}},
  {"CarCity",new[]{.29f,.74f,1.05f,-1.05f,3.3f,1.65f}},{"CarClassic",new[]{.34f,.8f,1.42f,-1.42f,4.7f,1.8f}},{"CarSport",new[]{.34f,.86f,1.35f,-1.33f,4.3f,1.9f}},
  {"Van",new[]{.36f,.88f,1.6f,-1.45f,4.9f,1.9f}},{"Bus",new[]{.45f,1.1f,2.9f,-2.7f,9.2f,2.45f}},{"Scooter",new[]{0f,0,0,0,1.8f,.7f}}};
 public readonly List<Car> cars=new List<Car>();
 public readonly List<Transform> obstacles=new List<Transform>();
 public Flow flow{get;private set;}
 /// <summary>Un'auto ha urtato il giocatore: direzione e velocità.</summary>
 public System.Action<Vector3,float> struck;
 /// <summary>Auto guidata dal giocatore: gli altri la vedono come un ingombro in movimento.</summary>
 public Transform ride;Vector3 rideAt;
 readonly Dictionary<Transform,Vector3> last=new Dictionary<Transform,Vector3>();
 readonly List<(Layout.Signal data,Renderer view,int[] slots,int state)> lights=new List<(Layout.Signal,Renderer,int[],int)>();
 Material[] lit=new Material[3],dark=new Material[3];
 City city;Transform me;float grace,ear;AudioSource voice;AudioClip skid,horn,thump;
 public static Car Dress(City city,string model,Transform parent,string paint){
  var f=frame[model];var root=new GameObject(model).transform;root.SetParent(parent,false);
  var shell=city.Spawn(model,root,Vector3.zero,0,1,paint).transform;
  var car=new Car{model=model,root=root,shell=shell,radius=f[0],length=f[4],wheels=new Transform[f[0]>0?4:0],front=new Transform[f[0]>0?2:0]};
  for(int i=0;i<car.wheels.Length;i++){
   var hub=new GameObject("Mozzo").transform;hub.SetParent(root,false);hub.localPosition=new Vector3((i%2*2-1)*f[1],f[0],i<2?f[2]:f[3]);
   var w=city.Spawn("Wheel",hub,Vector3.zero,0).transform;w.localScale=new Vector3(1.05f,f[0],f[0]);car.wheels[i]=w;if(i<2)car.front[i]=hub;
  }
  return car;
 }
 public static float Width(string model)=>frame[model][5];
 public void Begin(City c,Transform player){
  city=c;me=player;flow=new Flow(c.plan);
  string[] kinds={"CarSedan","CarTaxi","CarCity","Bus","CarClassic","Van","CarSedan","CarPolice","CarCity","CarSport","CarClassic","CarSedan"};
  string[] paint={"CarC","CarA","CarF","CarD","CarE","CarG","CarB"};int n=0;
  for(int l=0;l<c.plan.loops.Length;l++){
   var p=Flow.Even(System.Array.ConvertAll(c.plan.loops[l].p,q=>q.Pos));int count=l<2?3:2;
   for(int i=0;i<count;i++,n++){
    string m=kinds[n%kinds.Length];if(m=="Bus"&&l>1)m="CarSedan";bool own=m=="CarTaxi"||m=="CarPolice"||m=="Van"||m=="Bus";
    var car=Dress(c,m,transform,own?null:paint[n%paint.Length]);
    car.unit=flow.Add(m,p,(i+.35f+l*.11f)*p.Length/count%p.Length,m=="Bus"?6:7+n*37%20*.13f,car.length,frame[m][5]);
    var b=car.root.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,m=="Bus"?1.5f:.75f,0);b.size=new Vector3(frame[m][5],m=="Bus"?3:1.5f,car.length);
    car.root.gameObject.AddComponent<Rigidbody>().isKinematic=true;cars.Add(car);Pose(car,0);
   }
  }
  Signals();
  voice=gameObject.AddComponent<AudioSource>();voice.spatialBlend=0;
  skid=Sound("Frenata",.75f,(t,r)=>(Mathf.Sin(t*5200+Mathf.Sin(t*190)*3)*.35f+r*.4f)*Mathf.Exp(-t*2.6f)*.5f);
  horn=Sound("Clacson",.5f,(t,r)=>(Mathf.Sign(Mathf.Sin(t*2640))+Mathf.Sign(Mathf.Sin(t*3320)))*.09f*Mathf.Clamp01(t*60)*Mathf.Clamp01((.5f-t)*30));
  thump=Sound("Urto",.4f,(t,r)=>(Mathf.Sin(t*420*Mathf.Exp(-t*7))+r*.5f)*Mathf.Exp(-t*13)*.9f);
 }
 static AudioClip Sound(string name,float seconds,System.Func<float,float,float> wave){
  var d=new float[(int)(22050*seconds)];var r=new System.Random(3);for(int i=0;i<d.Length;i++)d[i]=wave(i/22050f,(float)r.NextDouble()*2-1);
  var c=AudioClip.Create(name,d.Length,1,22050,false);c.SetData(d,0);return c;
 }
 void Say(AudioClip c,Vector3 p,float volume){float d=(p-me.position).magnitude;if(d<45)voice.PlayOneShot(c,volume*Mathf.Clamp01(1.15f-d/45));}
 void Signals(){
  string[] keys={"SignalRed","SignalAmber","SignalGreen"};
  for(int i=0;i<3;i++){lit[i]=city.Mat(keys[i]);dark[i]=new Material(lit[i]);dark[i].SetColor("_EmissionColor",Color.black);dark[i].SetColor("_BaseColor",lit[i].GetColor("_BaseColor")*.16f);}
  foreach(var s in city.plan.signals){
   var o=city.Spawn("TrafficLight",transform,new Vector3(s.x,City.Ground(s.x,s.z),s.z),s.r);var view=o.GetComponentInChildren<Renderer>();
   var list=view.sharedMaterials;var slots=new int[3];for(int i=0;i<list.Length;i++)for(int k=0;k<3;k++)if(list[i].name==keys[k])slots[k]=i;
   lights.Add((s,view,slots,-1));
  }
 }
 void Pose(Car c,float dt){
  var u=c.unit;var look=Quaternion.LookRotation(u.Forward);
  var next=Flow.At(u.Path,u.S+c.length*.3f+2)-Flow.At(u.Path,u.S+c.length*.3f);
  float steer=next.sqrMagnitude>.01f?Mathf.DeltaAngle(look.eulerAngles.y,Quaternion.LookRotation(next).eulerAngles.y):0;
  c.pitch=Mathf.Lerp(c.pitch,u.Panic>.5f?3.4f:0,1-Mathf.Exp(-12*dt));
  c.root.SetPositionAndRotation(u.Position,look);c.shell.localRotation=Quaternion.Euler(c.pitch,0,Mathf.Clamp(steer*u.Speed*.025f,-2.4f,2.4f));
  Spin(c,u.Panic>.9f?0:u.Speed*dt,Mathf.Clamp(steer*1.5f,-34,34));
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
   if(City.Ground(p.x,p.z)>.1f&&v.sqrMagnitude<.3f)continue;flow.Bodies.Add(new Flow.Body{Position=p,Velocity=v});
  }
  if(ride){var v=(ride.position-rideAt)/dt;if(v.sqrMagnitude>900)v=Vector3.zero;rideAt=ride.position;for(int k=-1;k<=1;k++)flow.Bodies.Add(new Flow.Body{Position=ride.position+ride.forward*1.35f*k,Velocity=v});}
  for(float left=dt;left>0;left-=.034f)flow.Step(Mathf.Min(.034f,left));
  ear-=dt;
  foreach(var c in cars){
   Pose(c,dt);
   if(c.unit.Panic>.95f&&!c.skid){c.skid=true;Say(skid,c.unit.Position,.75f);Say(horn,c.unit.Position,.4f);}else if(c.unit.Panic<.1f)c.skid=false;
   if(c.unit.Honk&&ear<0){ear=1.2f;Say(horn,c.unit.Position,.5f);}
  }
  grace-=dt;
  if(grace<0&&me.gameObject.activeInHierarchy){var hit=flow.Striking(me.position);if(hit!=null){grace=2.5f;Say(thump,hit.Position,1);struck?.Invoke(hit.Forward,hit.Speed);hit.Speed=0;hit.Panic=1;}}
  for(int i=0;i<lights.Count;i++){
   var (s,view,slots,state)=lights[i];int now=flow.Light(s.cross,s.phase);if(now==state)continue;
   var m=view.sharedMaterials;for(int k=0;k<3;k++)m[slots[k]]=k==now?lit[k]:dark[k];view.sharedMaterials=m;lights[i]=(s,view,slots,now);
  }
 }
 void OnDestroy(){foreach(var m in dark)if(m)Destroy(m);}
}
}
