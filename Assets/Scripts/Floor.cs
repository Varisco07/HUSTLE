using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Anima il locale più vicino: clienti ai tavoli, croupier, bodyguard, manager, palo, ubriachi e polizia.</summary>
public class Floor:MonoBehaviour {
 sealed class Actor {public Puppet body;public Vector3 goal;public float yaw;public Puppet.Pose pose;}
 readonly Dictionary<string,Actor> cast=new Dictionary<string,Actor>();readonly List<string> stale=new List<string>();
 Town town;City city;float tick;string near="";
 public Vector3 Drunk{get;private set;}
 /// <summary>Tavoli del locale vicino con il posto del croupier e se qualcuno li dirige già.</summary>
 public readonly List<(string kind,Transform at,bool staffed)> tables=new List<(string,Transform,bool)>();
 public void Begin(Town t){town=t;city=t.city;}
 static readonly string[] order=Venues.Goods.Values.Where(g=>g.Table).OrderByDescending(g=>g.Hour).Select(g=>g.Id).ToArray();
 void Put(string key,Vector3 at,float yaw,Puppet.Pose pose,System.Func<Look> look){
  if(!cast.TryGetValue(key,out var a)){a=new Actor{body=new GameObject(key).AddComponent<Puppet>()};a.body.transform.SetParent(transform,false);a.body.transform.position=at;a.body.transform.rotation=Quaternion.Euler(0,yaw,0);a.body.Build(look());cast[key]=a;}
  a.goal=at;a.yaw=yaw;a.pose=pose;stale.Remove(key);
 }
 static int Seed(string s){int h=17;foreach(char c in s)h=h*31+c;return h&0x7fffffff;}
 public static Vector3 Dealer(string kind)=>kind=="roulette"||kind=="dice"?new Vector3(0,0,1.15f):kind=="poker"?new Vector3(0,0,1.4f):new Vector3(0,0,.8f);
 static Vector3 Seat(string kind,int i,out float yaw){
  if(kind=="slot"){yaw=0;return new Vector3(0,0,-.95f);}if(kind=="wheel"){yaw=0;return new Vector3(-1.1f+i*1.1f,0,-1.8f-i%2*.4f);}
  if(kind=="roulette"||kind=="dice"){yaw=0;return new Vector3(-1.2f+i*.62f,0,-1.42f);}
  float a=Mathf.PI+(i+.8f)*Mathf.PI/5.6f,rx=kind=="poker"?2.35f:1.9f,rz=kind=="poker"?1.75f:1.78f;var p=new Vector3(rx*Mathf.Cos(a),0,rz*Mathf.Sin(a));yaw=Quaternion.LookRotation(-p).eulerAngles.y;return p;
 }
 public void Refresh()=>tick=0;
 void Update(){
  if(!town||town.Lobbying)return;float dt=Time.deltaTime;var sim=town.sim;
  if((tick-=dt)<0){tick=.8f;Compose(sim);}
  foreach(var a in cast.Values){
   var t=a.body.transform;var d=a.goal-t.position;d.y=0;float far=d.magnitude;
   if(far>.06f){var dir=d/far;t.position=Vector3.MoveTowards(t.position,a.goal,dt*2.2f);t.rotation=Quaternion.Slerp(t.rotation,Quaternion.LookRotation(dir),dt*8);a.body.speed=2;}
   else{a.body.speed=0;a.body.pose=a.pose;t.rotation=Quaternion.Slerp(t.rotation,Quaternion.Euler(0,a.yaw,0),dt*6);}
  }
 }
 void Compose(Sim sim){
  stale.Clear();stale.AddRange(cast.Keys);tables.Clear();var me=town.Here;Layout.Place at=null;float best=46*46;
  foreach(var p in city.plan.places){var v0=Venues.Find(p.id);if(v0==null||!sim.Has(p.id))continue;float d=(new Vector3(p.cx,0,p.cz)-new Vector3(me.x,0,me.z)).sqrMagnitude;if(d<best){best=d;at=p;}}
  if(at!=null){
   var v=Venues.Find(at.id);var turn=Quaternion.Euler(0,at.r,0);var origin=new Vector3(at.x,City.Ground(at.x,at.z),at.z);string id=v.Id;
   Vector3 L(float x,float z,float y=0)=>origin+turn*new Vector3(x,y,z);
   int guests=sim.Raid!=null&&sim.Raid.Venue==id?0:sim.Guests(v),dealers=sim.Hired(v,"Croupier"),used=0;var croupiers=sim.Staff.Where(w=>w.Role=="Croupier"&&w.Place==id).ToList();
   foreach(var kind in order)foreach(var m in city.Placed(id,kind)){
    bool staffed=used<dealers,mine=town.Dealing==m;tables.Add((kind,m,staffed));
    if(staffed){var w=croupiers[used];if(sim.BackOpen(v)||v.Palace)Put(id+"/c"+used+w.Name,m.TransformPoint(Dealer(kind)),m.eulerAngles.y+180,Puppet.Pose.Deal,()=>Person(w));}
    if(staffed||mine){int seats=Venues.Goods[kind].Seats;for(int i=0;i<seats&&(guests>0||mine&&i<3);i++){if(!mine&&(i*7+used*3)%5==4)continue;guests--;var p=m.TransformPoint(Seat(kind,i,out float y));string key=id+"/"+kind+used+"/"+i+"/"+sim.Day;Put(key,p,m.eulerAngles.y+y,i%3==1?Puppet.Pose.Bar:Puppet.Pose.Use,()=>Look.Any(new System.Random(Seed(key))));}}
    used++;
   }
   foreach(var kind in new[]{"wheel","slot"}){int n=0;foreach(var m in city.Placed(id,kind)){for(int i=0;i<Venues.Goods[kind].Seats&&guests>0;i++){if((n*3+i+sim.Day)%4==3)continue;guests--;var p=m.TransformPoint(Seat(kind,i,out float y));string key=id+"/"+kind+n+"/"+i+"/"+sim.Day;Put(key,p,m.eulerAngles.y+y,kind=="wheel"?(i%2==0?Puppet.Pose.Cheer:Puppet.Pose.Bar):Puppet.Pose.Use,()=>Look.Any(new System.Random(Seed(key))));}n++;}}
   // squadra: bodyguard alla porta del retro, manager in giro, palo sul marciapiede
   var back=city.Hall(id);int b=0,q=0,g=0;
   foreach(var w in sim.Staff.Where(w=>w.Place==id)){
    if(w.Role=="Bodyguard"){Put(id+"/b"+w.Name,v.Palace?L(b%2==0?-2.6f:2.6f,1.2f+b/2*1.1f):L(back.door-1.3f-b*.9f,back.z+1.1f),at.r+(v.Palace?180:0)+180*(v.Palace?0:1),Puppet.Pose.Cross,()=>Person(w));b++;}
    else if(w.Role=="Manager"){Put(id+"/m"+w.Name,v.Palace?L(-12.2f+g,4.6f):L(back.door-2.8f,back.z-1.1f),at.r+180,Puppet.Pose.Stand,()=>Person(w));g++;}
    else if(w.Role=="Palo"){Put(id+"/p"+w.Name,L(-back.w/2+.8f+q*1.1f,-1.1f),at.r+180,Puppet.Pose.Cross,()=>Person(w));q++;}
   }
   if(sim.Brawl==id){Drunk=v.Palace?L(3,8):L(back.door-2.4f,back.z+2.2f);string key=id+"/ubriaco"+sim.Day;Put(key,Drunk,at.r+Time.time*40%360,Puppet.Pose.Cheer,()=>Look.Any(new System.Random(Seed(key)),0));if(cast.TryGetValue(key,out var a)&&Random.value<.35f)town.crowd.Say(a.body.transform,new[]{"Io da qui non mi muovo!","Lei non sa chi sono io!","Un altro giro! Pago domani!","La roulette mi ha guardato male"}[Random.Range(0,4)]);}
  }
  // la polizia aspetta davanti al locale
  if(sim.Raid!=null)foreach(var p in city.plan.places)if(p.id==sim.Raid.Venue&&(new Vector3(p.x,0,p.z)-me).sqrMagnitude<90*90){var turn=Quaternion.Euler(0,p.r,0);for(int i=0;i<3;i++){int k=i;Put("polizia"+i,new Vector3(p.x,City.Ground(p.x,p.z),p.z)+turn*new Vector3(-1.4f+i*1.4f,0,-1.7f-i%2*.5f),p.r,i==1?Puppet.Pose.Cross:Puppet.Pose.Stand,()=>Look.Role(k==1?"Bruni":"Polizia",new System.Random(k*5+3)));}}
  foreach(var k in stale){Destroy(cast[k].body.gameObject);cast.Remove(k);}
 }
 public static Look Person(Worker w){var r=new System.Random(Seed(w.Name+w.Role));Look l;int guard=0;do l=Look.Role(w.Role,r);while((l.sex==1)!=w.Girl&&guard++<30);return l;}
}
}
