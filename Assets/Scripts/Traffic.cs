using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Auto in marcia su anelli a corsia destra. Frenano per pedoni, giocatori e altre auto.</summary>
public class Traffic:MonoBehaviour {
 public class Car {public string model;public Transform root;public Transform[] wheels;public float radius,length,s,speed,cruise,wait,angle;public Vector3[] path;public Transform[] front;}
 static readonly Dictionary<string,float[]> frame=new Dictionary<string,float[]>{ // raggio, carreggiata, assale ant., assale post., lunghezza
  {"CarSedan",new[]{.33f,.8f,1.3f,-1.28f,4.3f}},{"CarTaxi",new[]{.33f,.8f,1.3f,-1.28f,4.3f}},{"CarPolice",new[]{.33f,.8f,1.3f,-1.28f,4.3f}},
  {"CarCity",new[]{.29f,.74f,1.05f,-1.05f,3.3f}},{"CarClassic",new[]{.34f,.8f,1.42f,-1.42f,4.7f}},{"CarSport",new[]{.34f,.86f,1.35f,-1.33f,4.3f}},
  {"Van",new[]{.36f,.88f,1.6f,-1.45f,4.9f}},{"Bus",new[]{.45f,1.1f,2.9f,-2.7f,9.2f}},{"Scooter",new[]{0f,0,0,0,1.8f}}};
 public readonly List<Car> cars=new List<Car>();
 public readonly List<Transform> obstacles=new List<Transform>();
 City city;
 public static Car Dress(City city,string model,Transform parent,string paint){
  var f=frame[model];var root=city.Spawn(model,parent,Vector3.zero,0,1,paint).transform;
  var car=new Car{model=model,root=root,radius=f[0],length=f[4],wheels=new Transform[f[0]>0?4:0],front=new Transform[f[0]>0?2:0]};
  for(int i=0;i<car.wheels.Length;i++){
   var hub=new GameObject("Mozzo").transform;hub.SetParent(root,false);hub.localPosition=new Vector3((i%2*2-1)*f[1],f[0],i<2?f[2]:f[3]);
   var w=city.Spawn("Wheel",hub,Vector3.zero,0).transform;w.localScale=new Vector3(1.05f,f[0],f[0]);car.wheels[i]=w;if(i<2)car.front[i]=hub;
  }
  return car;
 }
 public void Begin(City c){
  city=c;string[] kinds={"CarSedan","CarTaxi","CarCity","Bus","CarClassic","Van","CarSedan","CarPolice","CarCity","CarSport"};
  string[] paint={"CarC","CarA","CarF","CarD","CarE","CarG","CarB"};int n=0;
  for(int l=0;l<c.plan.loops.Length;l++){
   var p=System.Array.ConvertAll(c.plan.loops[l].p,q=>q.Pos);int count=l<2?4:2;
   for(int i=0;i<count;i++,n++){
    string m=kinds[n%kinds.Length];if(m=="Bus"&&l>1)m="CarSedan";
    bool own=m=="CarTaxi"||m=="CarPolice"||m=="Van"||m=="Bus";
    var car=Dress(c,m,transform,own?null:paint[n%paint.Length]);
    car.path=p;car.s=(i+.35f)*p.Length/count;car.cruise=m=="Bus"?5.5f:Random.Range(6.3f,9);
    var b=car.root.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,m=="Bus"?1.5f:.75f,0);b.size=new Vector3(m=="Bus"?2.4f:1.8f,m=="Bus"?3:1.5f,car.length);
    var body=car.root.gameObject.AddComponent<Rigidbody>();body.isKinematic=true;
    cars.Add(car);Place(car,0);
   }
  }
 }
 static Vector3 At(Vector3[] p,float s){s=Mathf.Repeat(s,p.Length);int i=(int)s;return Vector3.Lerp(p[i%p.Length],p[(i+1)%p.Length],s-i);}
 void Place(Car c,float dt){
  float half=c.length*.3f/1.5f;
  Vector3 a=At(c.path,c.s+half),b=At(c.path,c.s-half),dir=a-b;
  if(dir.sqrMagnitude<.01f)return;
  var look=Quaternion.LookRotation(dir);
  float steer=Mathf.DeltaAngle(look.eulerAngles.y,Quaternion.LookRotation(At(c.path,c.s+half+1.4f)-a).eulerAngles.y);
  c.root.SetPositionAndRotation((a+b)*.5f,look*Quaternion.Euler(0,0,Mathf.Clamp(steer*c.speed*.02f,-2,2)));
  Spin(c,c.speed*dt,Mathf.Clamp(steer*1.6f,-34,34));
 }
 public static void Spin(Car c,float distance,float steer){
  if(c.radius<=0)return;c.angle=Mathf.Repeat(c.angle+distance/c.radius*Mathf.Rad2Deg,360);
  foreach(var w in c.wheels)w.localRotation=Quaternion.Euler(c.angle,0,0);
  foreach(var h in c.front)h.localRotation=Quaternion.Euler(0,steer,0);
 }
 /// <summary>Vero se un'auto in movimento sta per passare vicino al punto.</summary>
 public bool Danger(Vector3 p){
  foreach(var c in cars){
   var d=p-c.root.position;d.y=0;if(d.sqrMagnitude>240)continue;
   float ahead=Vector3.Dot(d,c.root.forward);
   if(c.speed>1&&ahead>-c.length*.5f&&ahead<c.speed*1.7f+c.length*.5f&&Mathf.Abs(Vector3.Dot(d,c.root.right))<3.4f)return true;
  }
  return false;
 }
 float Gap(Car c){
  float best=99,nose=c.length*.5f;var pos=c.root.position;
  // controlla la traiettoria, non solo la direzione del muso
  foreach(var o in cars){
   if(o==c)continue;var d=o.root.position-pos;if(d.sqrMagnitude>400)continue;
   for(int k=1;k<=8;k++){
    var q=At(c.path,c.s+(nose+k*1.5f)/1.5f);var local=o.root.InverseTransformPoint(q);
    if(Mathf.Abs(local.x)<1.75f&&Mathf.Abs(local.z)<o.length*.5f+.7f){
     // precedenza simmetrica: se entrambe si vedono, passa quella con indice minore
     if(Vector3.Dot(o.root.forward,c.root.forward)<.3f&&c.wait>2.5f)break;
     best=Mathf.Min(best,k*1.5f);break;}
   }
  }
  foreach(var t in obstacles){
   if(!t||!t.gameObject.activeInHierarchy)continue;var d=t.position-pos;d.y=0;if(d.sqrMagnitude>260)continue;
   for(int k=0;k<=8;k++){var q=At(c.path,c.s+(nose+k*1.5f)/1.5f)-t.position;q.y=0;if(q.sqrMagnitude<2.9f){best=Mathf.Min(best,k*1.5f);break;}}
  }
  return best;
 }
 void Update(){
  if(city==null)return;float dt=Time.deltaTime;if(dt<=0)return;
  for(int i=0;i<cars.Count;i++){
   var c=cars[i];
   float gap=Gap(c),aim=gap<2.2f?0:Mathf.Min(c.cruise,(gap-1.4f)*1.5f);
   var a=At(c.path,c.s+2)-At(c.path,c.s);var b=At(c.path,c.s+6)-At(c.path,c.s+4);
   if(Vector3.Angle(a,b)>14)aim=Mathf.Min(aim,4.2f);
   c.speed=Mathf.MoveTowards(c.speed,aim,dt*(aim<c.speed?9:3));
   c.wait=c.speed<.2f?c.wait+dt:0;
   c.s=Mathf.Repeat(c.s+c.speed*dt/1.5f,c.path.Length);Place(c,dt);
  }
 }
}
}
