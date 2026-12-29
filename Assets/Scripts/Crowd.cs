using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Passanti: scelgono una meta, attraversano, entrano, usano il locale, escono.</summary>
public class Crowd:MonoBehaviour {
 public class Walker {public Puppet body;public Transform t;public List<int> path=new List<int>();public int step,at,spot=-1;public float wait,side,pace,stuck;public bool inside,clerk;public Layout.Spot post;}
 public readonly List<Walker> people=new List<Walker>();
 City city;Traffic traffic;Sim sim;Transform player;
 readonly List<int>[] near=new List<int>[1024];
 bool[] taken;Vector3[] nodes;System.Random random=new System.Random(77);
 public float hurry=1;
 public void Begin(City c,Traffic cars,Transform me,int count){
  city=c;traffic=cars;player=me;
  nodes=System.Array.ConvertAll(c.plan.nodes,n=>n.Pos);taken=new bool[c.plan.spots.Length];
  for(int i=0;i<nodes.Length;i++)near[i]=new List<int>();
  foreach(var l in c.plan.links){near[l.a].Add(l.b);near[l.b].Add(l.a);}
  for(int i=0;i<c.plan.spots.Length;i++){
   var s=c.plan.spots[i];if(s.kind!="clerk")continue;taken[i]=true;
   var w=Make(new Look{skin=i%6,hair=2+i%5,shade=i%5,top=i%10,pants=3,style=3,face=i%3},nodes[s.node]);
   w.clerk=true;w.post=s;w.t.rotation=Quaternion.Euler(0,s.r+180,0);w.body.pose=Puppet.Pose.Use;
  }
  for(int i=0;i<count;i++){
   int n;do n=random.Next(nodes.Length);while(near[n].Count<2);
   var w=Make(Look.Any(random),nodes[n],i%13==5?"2C3E63":"");w.at=n;
  }
 }
 Walker Make(Look look,Vector3 p,string livery=""){
  var o=new GameObject("Passante");o.transform.SetParent(transform,false);p.y=City.Ground(p.x,p.z);o.transform.position=p;
  var w=new Walker{t=o.transform,body=o.AddComponent<Puppet>(),side=(float)random.NextDouble()*1.1f-.55f,pace=1.05f+(float)random.NextDouble()*.6f};
  w.body.Build(look,livery);
  var c=o.AddComponent<CapsuleCollider>();c.radius=.24f;c.height=1.8f;c.center=Vector3.up*.9f;o.layer=1;
  people.Add(w);traffic.obstacles.Add(o.transform);return w;
 }
 public void Attach(Sim s)=>sim=s;
 bool Useful(int i){
  var s=city.plan.spots[i];if(taken[i]||s.kind=="clerk")return false;
  if(s.kind=="fortuna")return sim.FortunaOpen&&sim.Count.Count>0;
  if(s.place=="home"||s.place=="park")return true;
  return s.place=="laundry"?sim.Minute>=7*60&&sim.Minute<21*60&&sim.ShopOpen("laundry"):sim.ShopOpen(s.place);
 }
 void Plan(Walker w){
  if(w.spot>=0){taken[w.spot]=false;w.spot=-1;}
  int goal=-1;
  for(int k=0;k<14&&goal<0;k++){int i=random.Next(taken.Length);if(Useful(i)&&(city.plan.spots[i].kind!="home"||k>5||random.Next(3)==0)){w.spot=i;goal=city.plan.spots[i].node;}}
  if(goal<0)goal=random.Next(nodes.Length);else taken[w.spot]=true;
  Route(w.at,goal,w.path);w.step=0;
  if(w.path.Count==0&&w.at!=goal){if(w.spot>=0)taken[w.spot]=false;w.spot=-1;w.wait=1;}
 }
 // Dijkstra su poche centinaia di nodi, chiamato solo al cambio di meta
 float[] cost;int[] from;readonly List<int> open=new List<int>();
 void Route(int a,int b,List<int> path){
  path.Clear();cost??=new float[nodes.Length];from??=new int[nodes.Length];
  for(int i=0;i<nodes.Length;i++){cost[i]=float.MaxValue;from[i]=-1;}
  cost[a]=0;open.Clear();open.Add(a);
  while(open.Count>0){
   int k=0;for(int i=1;i<open.Count;i++)if(cost[open[i]]<cost[open[k]])k=i;
   int n=open[k];open.RemoveAt(k);if(n==b)break;
   foreach(int m in near[n]){float c=cost[n]+(nodes[n]-nodes[m]).magnitude;if(c<cost[m]){if(from[m]<0&&m!=a)open.Add(m);cost[m]=c;from[m]=n;}}
  }
  if(from[b]<0)return;for(int n=b;n!=a;n=from[n])path.Add(n);path.Reverse();
 }
 void Update(){
  if(sim==null)return;float dt=Time.deltaTime;var eye=player.position;
  foreach(var w in people){
   bool far=(w.t.position-eye).sqrMagnitude>85*85;
   if(w.clerk){
    bool on=(w.post.place=="laundry"?sim.Minute>=7*60&&sim.Minute<21*60:sim.ShopOpen(w.post.place))&&!far;
    if(w.body.gameObject.activeSelf!=on)w.body.gameObject.SetActive(on);continue;
   }
   if(w.wait>0){
    w.wait-=dt;w.body.speed=0;
    if(w.spot>=0&&!w.inside){var s=city.plan.spots[w.spot];w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.Euler(0,s.r+(s.kind=="sit"?180:0),0),dt*5);}
    if(w.wait<=0){
     if(w.inside){w.inside=false;w.body.gameObject.SetActive(true);w.body.Build(Look.Any(random));}
     w.body.pose=Puppet.Pose.Stand;Plan(w);
    }
    continue;
   }
   if(w.step>=w.path.Count){
    if(w.spot<0){Plan(w);if(w.path.Count==0)w.wait=1;continue;}
    string kind=city.plan.spots[w.spot].kind;w.wait=6+(float)random.NextDouble()*14;
    if(kind=="home"){w.inside=true;w.body.gameObject.SetActive(false);}
    w.body.pose=kind switch{"sit"=>Puppet.Pose.Sit,"wash"=>Puppet.Pose.Use,"slot"=>Puppet.Pose.Use,"table"=>Puppet.Pose.Bar,"bar"=>Puppet.Pose.Bar,"fortuna"=>Puppet.Pose.Use,"buy"=>Puppet.Pose.Use,_=>Puppet.Pose.Stand};
    if(kind=="sit"){ // si siede sulla panchina davanti
     w.t.rotation=Quaternion.Euler(0,city.plan.spots[w.spot].r+180,0);}
    continue;
   }
   int next=w.path[w.step];Vector3 a=nodes[w.at],b=nodes[next],pos=w.t.position,along=b-a;along.y=0;
   float len=along.magnitude;along=len>.01f?along/len:Vector3.forward;
   // scarto laterale solo sui tratti larghi, si annulla presso porte e arredi
   float wide=near[w.at].Count>1&&near[next].Count>1&&len>3?1:0;
   var target=b+Vector3.Cross(Vector3.up,along)*w.side*wide;target.y=pos.y;
   var step=target-pos;step.y=0;
   if(step.magnitude<.22f){w.at=next;w.step++;w.stuck=0;continue;}
   var dir=step.normalized;float speed=w.pace*hurry;
   float here=City.Ground(pos.x,pos.z),ahead=City.Ground(pos.x+dir.x*1.1f,pos.z+dir.z*1.1f);
   if(here>.1f&&ahead<.05f&&Mathf.Abs(pos.x)>5.2f&&traffic.Danger(pos+dir*3)){w.body.speed=0;continue;}
   var gap=eye-pos;gap.y=0;
   if(gap.sqrMagnitude<.9f&&Vector3.Dot(gap,dir)>0){dir=(dir+Vector3.Cross(Vector3.up,dir)*1.3f).normalized;w.stuck+=dt;if(w.stuck<.8f)speed*=.3f;}
   pos+=dir*speed*dt;pos.y=Mathf.MoveTowards(pos.y,City.Ground(pos.x,pos.z),dt*1.1f);
   w.t.position=pos;w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.LookRotation(dir),1-Mathf.Exp(-8*dt));
   w.body.speed=speed;
   if(w.body.enabled==far)w.body.enabled=!far;
  }
 }
}
}
