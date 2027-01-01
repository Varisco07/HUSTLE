using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Le piante degli edifici, per chi vola: i piccioni scivolano lungo i muri e non entrano mai, nemmeno da una porta aperta.</summary>
public sealed class Tetti {
 const float Cell=16,Skin=.45f;
 readonly struct Slab {public readonly Vector3 c;public readonly float sin,cos,x,z;public Slab(Vector3 at,float w,float d,float yaw){c=at;sin=Mathf.Sin(yaw*Mathf.Deg2Rad);cos=Mathf.Cos(yaw*Mathf.Deg2Rad);x=w*.5f+Skin;z=d*.5f+Skin;}
  public bool Has(float px,float pz){px-=c.x;pz-=c.z;return Mathf.Abs(px*cos-pz*sin)<x&&Mathf.Abs(px*sin+pz*cos)<z;}}
 readonly Dictionary<(int,int),List<Slab>> map=new Dictionary<(int,int),List<Slab>>();
 /// <summary>Le sagome vere dei modelli, grondaie, tende e tettoie comprese, con la loro quota più alta.</summary>
 readonly struct Roof {public readonly Slab at;public readonly float top;public Roof(Slab s,float t){at=s;top=t;}}
 readonly Dictionary<(int,int),List<Roof>> roofs=new Dictionary<(int,int),List<Roof>>();
 static readonly string[] open={"Ground","Country","Tunnel","Mountains","Forest","Raccordi","Waterfall","Splash","Cave","Meadow","Tree","Pine","Palm","Cypress","Bush","Lamp","StringLights","Clothesline","Campetto","Bocciofila","Skatepark","Ivy","Flower","Scala"};
 static bool Solid(string m){foreach(var o in open)if(m.StartsWith(o))return false;return true;}
 void Shapes(Layout plan){
  var known=new Dictionary<string,Bounds>();
  foreach(var i in plan.items){if(!Solid(i.m))continue;
   if(!known.TryGetValue(i.m,out var b)){var o=Resources.Load<GameObject>("City/Models/"+i.m);bool first=true;if(o)foreach(var f in o.GetComponentsInChildren<MeshFilter>()){if(!f.sharedMesh)continue;var q=f.sharedMesh.bounds;
      for(int k=0;k<8;k++){var v=o.transform.InverseTransformPoint(f.transform.TransformPoint(q.center+Vector3.Scale(q.extents,new Vector3((k&1)*2-1,(k&2)-1,(k&4)/2-1))));if(first){b=new Bounds(v,Vector3.zero);first=false;}else b.Encapsulate(v);}}known[i.m]=b;}
   if(b.max.y*i.s<2||Mathf.Min(b.size.x,b.size.z)*i.s<1.2f)continue;
   var c=new Vector3(i.x,0,i.z)+Quaternion.Euler(0,i.r,0)*new Vector3(b.center.x,0,b.center.z)*i.s;Put(roofs,new Roof(new Slab(c,b.size.x*i.s,b.size.z*i.s,i.r),i.y+b.max.y*i.s),c,b.extents.magnitude*i.s+1);}
 }
 static void Put<T>(Dictionary<(int,int),List<T>> into,T s,Vector3 c,float r){for(int i=At(c.x-r);i<=At(c.x+r);i++)for(int j=At(c.z-r);j<=At(c.z+r);j++){if(!into.TryGetValue((i,j),out var l))into[(i,j)]=l=new List<T>();l.Add(s);}}
 /// <summary>Qui c'è un tetto, una tenda o un ponte più alto di chi passa.</summary>
 public bool Under(Vector3 p){if(Covers(p))return true;if(!roofs.TryGetValue((At(p.x),At(p.z)),out var l))return false;foreach(var s in l)if(p.y<s.top+.5f&&s.at.Has(p.x,p.z))return true;return false;}
 /// <summary>Un giro sulla baia che non tocca né tetti né ponte né colline: si prova finché non se ne trova uno.</summary>
 public (Vector3 center,float radius,float high) Loop(System.Func<float,float,float> pick){
  for(int k=0;k<400;k++){var c=new Vector3(pick(82,122),0,pick(-34,30));float r=pick(9,24),h=pick(9,22);if(Free(c,r,h))return (c,r,h);}return (new Vector3(100,0,-10),9,40);
 }
 public bool Free(Vector3 c,float r,float h){for(int i=0;i<576;i++){float a=i*Mathf.PI/96,w=r+(i/192-1)*.9f;var p=c+new Vector3(Mathf.Cos(a)*w,h-1.9f,Mathf.Sin(a)*w*.7f);if(Under(p)||City.Ground(p.x,p.z)>p.y-1.5f)return false;}return true;}
 static int At(float v)=>Mathf.FloorToInt(v/Cell);
 /// <summary>Profondità e larghezza della sala di un locale col varco sulla strada.</summary>
 static (float w,float d) Room(string id)=>id switch{"palace" or "royal"=>(30,24),"laundry"=>(12,13),"garage"=>(14,16),"pizzeria"=>(15,18),"gym"=>(20,17),"club"=>(20,22),_=>(10,10)};
 public Tetti(Layout plan){
  Shapes(plan);
  // gli edifici pieni hanno un volume solo; i locali, che sono cavi, si prendono dalla porta
  foreach(var s in plan.solids)if(s.sy>=5&&s.sx>=4&&s.sz>=4)Add(new Slab(new Vector3(s.x,0,s.z),s.sx,s.sz,s.r));
  foreach(var p in plan.places)if(p.w>0){var (w,d)=Room(p.id);Add(new Slab(new Vector3(p.x,0,p.z)+Quaternion.Euler(0,p.r,0)*new Vector3(0,0,d*.5f),w,d,p.r));}
 }
 void Add(Slab s){float r=Mathf.Sqrt(s.x*s.x+s.z*s.z);for(int i=At(s.c.x-r);i<=At(s.c.x+r);i++)for(int j=At(s.c.z-r);j<=At(s.c.z+r);j++){if(!map.TryGetValue((i,j),out var l))map[(i,j)]=l=new List<Slab>();l.Add(s);}}
 public bool Covers(Vector3 p){if(!map.TryGetValue((At(p.x),At(p.z)),out var l))return false;foreach(var s in l)if(s.Has(p.x,p.z))return true;return false;}
 /// <summary>Un piccione non passa né sopra né sotto: gira sempre attorno alla sagoma, così non scende mai attraverso un tetto.</summary>
 public bool Blocked(Vector3 p)=>Under(new Vector3(p.x,-99,p.z));
 /// <summary>Un passo di volo: se davanti c'è un edificio si scivola di lato, altrimenti si sale e basta.</summary>
 public Vector3 Glide(Vector3 p,ref Vector3 speed,float dt){
  var to=p+speed*dt;if(!Blocked(to))return to;
  var x=new Vector3(to.x,to.y,p.z);if(!Blocked(x)){speed.z=0;return x;}var z=new Vector3(p.x,to.y,to.z);if(!Blocked(z)){speed.x=0;return z;}
  speed.x*=-.5f;speed.z*=-.5f;return new Vector3(p.x,to.y,p.z);
 }
}
}
