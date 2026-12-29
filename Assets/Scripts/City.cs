using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Planimetria generata da Tools/Blender/Generators/city04.py.</summary>
[Serializable] public class Layout {
 [Serializable] public class Item {public string m,tint;public float x,y,z,r,s=1;}
 [Serializable] public class Solid {public float x,y,z,sx,sy,sz,r;}
 [Serializable] public class Point {public float x,y,z;public Vector3 Pos=>new Vector3(x,y,z);}
 [Serializable] public class Link {public int a,b;}
 [Serializable] public class Place {public string id,title;public float x,z,r,w,cx,cz;}
 [Serializable] public class Act {public string kind,place;public float x,y,z,reach;public Vector3 Pos=>new Vector3(x,y,z);}
 [Serializable] public class Spot {public int node;public string kind,place;public float r;}
 [Serializable] public class Glow {public float x,y,z,range,power;public string color;public int night;}
 [Serializable] public class Mount {public string kind,place,model;public float x,y,z,r;}
 [Serializable] public class Loop {public Point[] p;}
 public Item[] items,parked;public Solid[] solids;public Point[] nodes,cans;public Link[] links;public Place[] places;public Act[] acts;
 public Spot[] spots;public Glow[] lights;public Mount[] mounts;public Loop[] loops;
 public static Layout Read()=>JsonUtility.FromJson<Layout>(Resources.Load<TextAsset>("City/Layout").text);
}
/// <summary>Istanzia la città dai prefab FBX, crea collisioni, porte, luci e arredi acquistati.</summary>
public class City:MonoBehaviour {
 public Layout plan;
 public readonly Dictionary<string,Material> mats=new Dictionary<string,Material>();
 readonly Dictionary<string,GameObject> models=new Dictionary<string,GameObject>();
 readonly List<Light> lamps=new List<Light>(),rooms=new List<Light>();
 readonly List<Door> doors=new List<Door>();
 readonly List<(Layout.Mount data,GameObject view)> mounts=new List<(Layout.Mount,GameObject)>();
 public readonly List<Transform> cans=new List<Transform>();
 /// <summary>Oggetti piccoli: livello con distanza di disegno ridotta.</summary>
 const int Small=1;
 public bool night;
 float tick;
 class Door {public Layout.Place place;public Transform[] leaves;public BoxCollider block;public float open;}

 public Material Mat(string key){
  if(mats.TryGetValue(key,out var m))return m;
  var source=Resources.Load<Material>("City/Mats/"+key);
  if(!source){Debug.LogError("Materiale mancante: "+key);source=Resources.Load<Material>("City/Mats/Stone");}
  m=new Material(source){name=key};mats[key]=m;return m;
 }
 public GameObject Spawn(string model,Transform parent,Vector3 position,float yaw,float size=1,string tint=null){
  if(!models.TryGetValue(model,out var source)){source=Resources.Load<GameObject>("City/Models/"+model);models[model]=source;}
  var root=new GameObject(model).transform;root.SetParent(parent,false);
  if(!source){Debug.LogError("Modello mancante: "+model);return root.gameObject;}
  Instantiate(source,root,false);
  foreach(var r in root.GetComponentsInChildren<Renderer>()){
   var list=r.sharedMaterials;
   for(int i=0;i<list.Length;i++){
    string id=list[i]?list[i].name.Split('.')[0]:"Stone";
    if(!string.IsNullOrEmpty(tint)&&(id.StartsWith("Wall")||id.StartsWith("Car")&&id.Length==4))id=tint;
    list[i]=Mat(id);
   }
   r.sharedMaterials=list;
  }
  root.localPosition=position;root.localRotation=Quaternion.Euler(0,yaw,0);root.localScale=Vector3.one*size;
  return root.gameObject;
 }
 static void Layer(GameObject o,int layer){foreach(var t in o.GetComponentsInChildren<Transform>())t.gameObject.layer=layer;}
 static bool Large(string m)=>m.StartsWith("House")||m.StartsWith("Tree")||m.StartsWith("Pine")||new[]{"Ground","Mountains","Forest","Cave","Laundry","Fortuna","Market","Cafe","Pawn","Fashion","Jewel","Cars","Police","CasinoRoyal","Infill","GasStation","Billboard","Lamp2","Pole"}.Contains(m);

 public void Build(){
  plan=Layout.Read();
  var world=new GameObject("Città").transform;world.SetParent(transform,false);
  foreach(var i in plan.items){
   var o=Spawn(i.m,world,new Vector3(i.x,i.y,i.z),i.r,i.s,i.tint);
   if(!Large(i.m))Layer(o,Small);
   if(i.m=="Ground"||i.m=="Mountains")foreach(var r in o.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
  }
  string[] paint={"CarA","CarB","CarC","CarD","CarE","CarF","CarG"};
  for(int i=0;i<plan.parked.Length;i++){
   var p=plan.parked[i];bool own=p.m=="CarPolice"||p.m=="CarTaxi"||p.m=="Van";
   var o=Traffic.Dress(this,p.m,world,own?null:paint[(i*3+1)%paint.Length]).root;
   o.position=new Vector3(p.x,0,p.z);o.rotation=Quaternion.Euler(0,p.r,0);
   Box(o,new Vector3(0,.8f,0),p.m=="Scooter"?new Vector3(.6f,1.6f,1.7f):new Vector3(1.8f,1.6f,4.1f));
  }
  var hull=new GameObject("Collisioni").transform;hull.SetParent(transform,false);
  foreach(var s in plan.solids){
   var t=new GameObject("Solido").transform;t.SetParent(hull,false);
   t.localPosition=new Vector3(s.x,s.y,s.z);t.localRotation=Quaternion.Euler(0,s.r,0);
   t.gameObject.AddComponent<BoxCollider>().size=new Vector3(s.sx,s.sy,s.sz);
  }
  foreach(var g in plan.lights){
   var l=new GameObject("Luce").AddComponent<Light>();l.transform.SetParent(transform,false);l.transform.localPosition=new Vector3(g.x,g.y,g.z);
   l.type=LightType.Point;l.range=g.range;l.intensity=g.power;l.shadows=LightShadows.None;
   ColorUtility.TryParseHtmlString("#"+g.color,out var c);l.color=c;l.enabled=false;(g.night==1?lamps:rooms).Add(l);
  }
  foreach(var p in plan.places)if(p.w>0)doors.Add(Hang(p));
  foreach(var m in plan.mounts){
   GameObject o;
   if(m.kind=="backdoor"){
    o=Spawn("Door",transform,new Vector3(m.x,m.y,m.z),m.r,1);o.transform.localScale=new Vector3(1.45f,.93f,1);o.transform.localPosition-=o.transform.right*.525f;
    Box(o.transform,new Vector3(.365f,1.2f,0),new Vector3(.75f,2.5f,.2f));
   }else{
    o=Spawn(m.model,transform,new Vector3(m.x,m.kind=="decor"&&m.model=="Chandelier"?m.y+4.2f:m.y,m.z),m.r);
    var size=Vector3.zero;var renderers=o.GetComponentsInChildren<Renderer>();
    if(m.model!="Chandelier"&&m.model!="Mattress"&&renderers.Length>0){
     var mesh=o.GetComponentInChildren<MeshFilter>();var b=mesh.sharedMesh.bounds;size=Vector3.Min(b.size,new Vector3(3.4f,2.2f,1.7f));
     var box=new GameObject("Ingombro").AddComponent<BoxCollider>();box.transform.SetParent(mesh.transform,false);box.center=b.center;box.size=size;
    }
   }
   Layer(o,Small);o.SetActive(false);mounts.Add((m,o));
  }
  foreach(var c in plan.cans){var o=Spawn("Can",transform,c.Pos,c.x*31,1.5f);Layer(o,Small);cans.Add(o.transform);}
 }
 static BoxCollider Box(Transform t,Vector3 center,Vector3 size){var b=t.gameObject.AddComponent<BoxCollider>();b.center=center;b.size=size;return b;}
 Door Hang(Layout.Place p){
  var root=new GameObject("Porta "+p.title).transform;root.SetParent(transform,false);
  root.localPosition=new Vector3(p.x,.16f,p.z);root.localRotation=Quaternion.Euler(0,p.r,0);
  var d=new Door{place=p,leaves=new Transform[2]};
  for(int i=0;i<2;i++){
   var leaf=Spawn("Door",root,new Vector3((i==0?-1:1)*p.w/2,0,0),0).transform;
   leaf.localScale=new Vector3((i==0?1:-1)*p.w/1.48f,p.w>4?1.5f:1,1);d.leaves[i]=leaf;
  }
  d.block=Box(root,new Vector3(0,1.3f,0),new Vector3(p.w,2.6f,.16f));return d;
 }
 /// <summary>Aggiorna gli arredi visibili secondo gli acquisti.</summary>
 public void Furnish(Sim sim){
  var used=new Dictionary<string,int>();
  foreach(var (m,o) in mounts){
   bool show;
   if(Sim.Room.ContainsKey(m.kind)){used.TryGetValue(m.kind,out int n);used[m.kind]=n+1;show=n<sim.Number(m.kind);}
   else show=m.kind switch{"backdoor"=>!sim.Has("backroom"),"back0"=>sim.Has("backroom"),"bed0"=>!sim.Has("bed1"),_=>sim.Has(m.kind)};
   if(o.activeSelf!=show)o.SetActive(show);
  }
 }
 public Vector3 MountAt(string kind){foreach(var (m,o) in mounts)if(m.kind==kind&&o.activeInHierarchy)return o.transform.position;return Vector3.zero;}
 /// <summary>Le porte si aprono da sole; fuori orario restano chiuse.</summary>
 public void Swing(Sim sim,List<Vector3> people,float dt){
  foreach(var d in doors){
   bool allowed=sim.ShopOpen(d.place.id),near=false;var c=new Vector3(d.place.x,0,d.place.z);
   foreach(var p in people){float x=p.x-c.x,z=p.z-c.z;if(x*x+z*z<5.5f){near=true;break;}}
   d.block.enabled=!allowed;
   d.open=Mathf.MoveTowards(d.open,allowed&&near?1:0,dt*2.6f);
   float a=Mathf.SmoothStep(0,1,d.open)*96;
   d.leaves[0].localRotation=Quaternion.Euler(0,-a,0);d.leaves[1].localRotation=Quaternion.Euler(0,a,0);
  }
 }
 public void Lights(Vector3 eye,float dt,Sim sim){
  tick-=dt;if(tick>0)return;tick=.35f;
  foreach(var l in lamps)l.enabled=night&&(l.transform.position-eye).sqrMagnitude<75*75;
  foreach(var l in rooms)l.enabled=(l.transform.position-eye).sqrMagnitude<42*42;
 }
 /// <summary>Quota del suolo: strade a zero, marciapiedi e lotti a 14 cm.</summary>
 public static float Ground(float x,float z){
  if(Mathf.Abs(x)<5&&z>-25.5f&&z<17.5f)return Mathf.Abs(x)>3.34f&&Mathf.Abs(z)<12.5f?.14f:0;
  if(x<-48.5f||x>48.5f||z<-34.5f||z>70.5f)return .14f;
  if(Mathf.Abs(x)<39.5f&&z>-25.5f&&z<17.5f)return .14f;
  if(Mathf.Abs(x)<39.5f&&Mathf.Abs(x)>4.5f&&z>26.5f&&z<61.5f)return .14f;
  return 0;
 }
 void OnDestroy(){foreach(var m in mats.Values)if(m)Destroy(m);}
}
}
