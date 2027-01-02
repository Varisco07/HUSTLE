using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Istanzia la città dai prefab FBX, crea collisioni, porte, luci e arredi acquistati.</summary>
public class City:MonoBehaviour {
 public Layout plan;
 public readonly Dictionary<string,Material> mats=new Dictionary<string,Material>();
 readonly Dictionary<string,GameObject> models=new Dictionary<string,GameObject>();
 readonly List<Light> lamps=new List<Light>(),rooms=new List<Light>();
 readonly List<Door> doors=new List<Door>();
 readonly List<(Layout.Mount data,GameObject view)> mounts=new List<(Layout.Mount,GameObject)>();
 /// <summary>I sacchi della palestra: dondolano quando li si colpisce.</summary>
 public Transform balloon;public readonly List<Transform> bags=new List<Transform>();
 public readonly List<Transform> cans=new List<Transform>();
 /// <summary>Quanto vale ciò che si raccoglie da terra: solo dollari interi.</summary>
 public static int Worth(string model)=>model=="Can"||model=="Pacchetto"?2:1;
 /// <summary>Oggetti piccoli: livello con distanza di disegno ridotta.</summary>
 const int Small=1;
 public bool night;readonly Light[] cast=new Light[2];
 float tick;
 class Door {public bool rear;public Layout.Place place;public Transform[] leaves;public BoxCollider block;public float open;public int way=1;}

 public Material Mat(string key){
  if(mats.TryGetValue(key,out var m))return m;
  var source=Resources.Load<Material>("City/Mats/"+key);
  if(!source){Debug.LogError("Materiale mancante: "+key);source=Resources.Load<Material>("City/Mats/Stone");}
  var special=key=="Lake"?"Acqua":key=="Fall"?"Cascata":key=="Cloud"?"Nuvola":null;var shader=special!=null?Resources.Load<Shader>(special):null;
  m=shader&&shader.isSupported?new Material(shader){name=key}:new Material(source){name=key};if(key=="Lake"&&shader&&shader.isSupported){m.SetTexture("_Shore",Shore());m.SetVector("_Area",new Vector4(55,-64,90,128));}
  mats[key]=m;if(key=="Etichette3")Signs(Lingua.Id);return m;
 }
 /// <summary>Insegne ed etichette nella lingua scelta: stesso disegno, parole diverse.</summary>
 public void Signs(string id){if(!mats.TryGetValue("Etichette3",out var m))return;var t=Resources.Load<Texture2D>("City/Tex/Etichette3"+(id=="it"?"":"_"+id));if(!t)return;m.mainTexture=t;if(m.HasProperty("_BaseMap"))m.SetTexture("_BaseMap",t);}
/// <summary>Distanza dalla riva, 0-14 metri, per bassi fondali e schiuma. Area x 55..145, z -64..64.</summary>
 Texture2D Shore(){
  const int w=180,h=256;var t=new Texture2D(w,h,TextureFormat.RGBA32,false,true){name="Riva",wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};var px=new Color32[w*h];var p=plan!=null?plan.water:null;
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   float x=55+(i+.5f)/w*90,z=-64+(j+.5f)/h*128,best=196;bool inside=false;
   if(p!=null)for(int a=0,b=p.Length-2;a<p.Length;b=a,a+=2){
    float ax=p[b],az=p[b+1],bx=p[a],bz=p[a+1],dx=bx-ax,dz=bz-az,k=Mathf.Clamp01(((x-ax)*dx+(z-az)*dz)/Mathf.Max(1e-5f,dx*dx+dz*dz)),ex=x-ax-dx*k,ez=z-az-dz*k;best=Mathf.Min(best,ex*ex+ez*ez);if(bz>z!=az>z&&x<(ax-bx)*(z-bz)/(az-bz)+bx)inside=!inside;
   }
   if(plan!=null&&plan.piers!=null)for(int q=0;q+3<plan.piers.Length;q+=4){float ex=Mathf.Max(0,Mathf.Max(plan.piers[q]-x,x-plan.piers[q+2])),ez=Mathf.Max(0,Mathf.Max(plan.piers[q+1]-z,z-plan.piers[q+3]));best=Mathf.Min(best,ex*ex+ez*ez);}
   byte v=(byte)(inside||p==null?Mathf.Clamp01(Mathf.Sqrt(best)/14)*255:0);px[j*w+i]=new Color32(v,v,v,255);
  }
  t.SetPixels32(px);t.Apply();return t;
 }
 public GameObject Spawn(string model,Transform parent,Vector3 position,float yaw,float size=1,string tint=null){
  if(!models.TryGetValue(model,out var source)){source=Resources.Load<GameObject>("City/Models/"+model);models[model]=source;}
  var root=new GameObject(model).transform;root.SetParent(parent,false);
  if(!source){Debug.LogError("Modello mancante: "+model);return root.gameObject;}
  Instantiate(source,root,false);var twin=Twin(model);Transform low=null;if(twin)low=Instantiate(twin,root,false).transform;
  foreach(var r in root.GetComponentsInChildren<Renderer>()){
   var list=r.sharedMaterials;
   for(int i=0;i<list.Length;i++){
    string id=list[i]?list[i].name.Split('.')[0]:"Stone";
    if(!string.IsNullOrEmpty(tint)&&(id.StartsWith("Wall")||id.StartsWith("Car")&&id.Length==4))id=tint;
    list[i]=Mat(id);
   }
   r.sharedMaterials=list;
  }
  if(low)Distance(root,low);
  root.localPosition=position;root.localRotation=Quaternion.Euler(0,yaw,0);root.localScale=Vector3.one*size;
  // slot e roulette sono vive ovunque si trovino
  if(model=="SlotMachine")root.gameObject.AddComponent<Reels>().Begin(this);else if(model=="RouletteTable")root.gameObject.AddComponent<RouletteWheel>().Begin(this);
  if(model=="SlotMachine"||model.EndsWith("Table"))tables.Add((model,root));
  return root.gameObject;
 }
 /// <summary>Controfigura leggera del modello, se il generatore ne ha preparata una.</summary>
 readonly Dictionary<string,GameObject> twins=new Dictionary<string,GameObject>();
 GameObject Twin(string model){if(!twins.TryGetValue(model,out var t)){t=Resources.Load<GameObject>("City/Models/"+model+"_far");twins[model]=t;}return t;}
 /// <summary>Da vicino il modello intero, da lontano la controfigura: stessa sagoma, un quinto del peso.</summary>
 static void Distance(Transform root,Transform low){
  var far=low.GetComponentsInChildren<Renderer>();var near=new List<Renderer>();foreach(var r in root.GetComponentsInChildren<Renderer>())if(!r.transform.IsChildOf(low))near.Add(r);
  var g=root.gameObject.AddComponent<LODGroup>();g.SetLODs(new[]{new LOD(.2f,near.ToArray()),new LOD(.0004f,far)});g.RecalculateBounds();
  // le cose piccole cambiano alla stessa distanza di un'auto, non sotto il naso
  g.SetLODs(new[]{new LOD(.2f*Mathf.Clamp(g.size/6,.05f,1),near.ToArray()),new LOD(.0004f,far)});
 }
 /// <summary>Tavoli e macchine da gioco presenti in città.</summary>
 public readonly List<(string model,Transform at)> tables=new List<(string,Transform)>();
 public Transform Nearest(string model,Vector3 p){Transform best=null;float d=36;foreach(var (m,t) in tables)if(m==model&&t&&t.gameObject.activeInHierarchy&&(t.position-p).sqrMagnitude<d){d=(t.position-p).sqrMagnitude;best=t;}return best;}
 static void Layer(GameObject o,int layer){foreach(var t in o.GetComponentsInChildren<Transform>())t.gameObject.layer=layer;}
 /// <summary>Edifici e alberi: si disegnano fin quasi all'orizzonte, non oltre.</summary>
 public const int Wide=4;
 /// <summary>Arredi che stanno solo dentro i negozi: dalla strada, oltre HallFar metri, dietro un vetro non si distinguono e non si disegnano.</summary>
 public const int Indoor=6;public const float HallFar=48;
 static readonly HashSet<string> indoors=new HashSet<string>("BancoMercato,BancoPegni,BancoModa,BancoLavanderia,BancoPalestra,BancoOfficina,BancoPizza,BancoLotto,BancoRobi,BancoFarmacia,PareteAttrezzi,ScaffaleGomme,SpecchieraPalestra,Tappetini,PedanaAuto,Bilancia,BarberMirror,Counter,Shelf,Fridge,Safe,ClothesRack,Mannequin,Washer,CabinatoRazzo,CabinatoCorsa,CabinatoPesca,LaundryBench,BoxingRing,Dumbbells,Showcase,DanceFloor,DjBooth,DiscoPanca,DiscoDivano,DiscoInsegna,PizzaOven,PizzaTable,WallShelf,BreadShelf,GumStand,BoxStack,WineRack,OldStuff,Jukebox,MirrorStand,ShoeWall,DisplayTable,LottoWheel,MedShelf,BarberChair,Orologio,Vasca,Asciugatrice,Detersivo,CarrelloBucato,PunchBag,SaccoTelaio,Panca,Guantoni,CarrelloAttrezzi,Compressore,WallClock,CoatStand".Split(','));
 static bool Kept(string m)=>indoors.Contains(m)||m.StartsWith("Quadro")||m.StartsWith("Tappeto");
 static bool Always(string m)=>m=="Ground"||m=="Country"||m=="Bridge"||m=="Raccordi"||m=="Tunnel"||m=="Mountains"||m=="Forest"||m=="Waterfall"||m=="Splash"||m=="Lighthouse"||m=="FerrisWheel"||m=="Crane"||m=="Windmill"||m=="BellTower"||m=="CasinoRoyal"||m=="Palace"||m=="Faro"||m=="Mongolfiera";
 static bool Large(string m)=>m.StartsWith("House")||m.StartsWith("Tree")||m.StartsWith("Pine")||new[]{"CinemaStella","Rotonda","BarcaSecca","Skatepark","Domino","Tram","Aereo","Osservatorio","Labirinto","Osteria","Lotto","Robi","Farmacia","Barber","Cypress","Hill","Barn","Container","Crane","Warehouse","Yacht","VineRow","Garage","Pizzeria","Gym","Club","Palm","Pier","Cave","Laundry","Market","Cafe","Pawn","Fashion","Jewel","Cars","Police","CasinoRoyal","Infill","GasStation","Billboard","Lamp2","Pole"}.Contains(m);

 public void Build(){
  plan=Layout.Read();pads=plan.pads;stairs=plan.stairs;lane=plan.lane;walls=plan.solids;slopes.Clear();
  var world=new GameObject("Città").transform;world.SetParent(transform,false);
  foreach(var i in plan.items){
   // le auto in mostra e quella sul ponte hanno anche le ruote
   GameObject o;if(Traffic.Known(i.m)){var car=Traffic.Dress(this,i.m,world,i.tint).root;car.localPosition=new Vector3(i.x,i.y,i.z);car.localRotation=Quaternion.Euler(0,i.r,0);car.localScale=Vector3.one*i.s;o=car.gameObject;}else o=Spawn(i.m,world,new Vector3(i.x,i.y,i.z),i.r,i.s,i.tint);
   if(i.m=="Splash")splash=o.transform;if(i.m=="PunchBag")bags.Add(o.transform);if(i.m=="Mongolfiera")balloon=o.transform;if(i.m=="DanceFloor"){disco=o.AddComponent<Discoteca>();disco.Begin(this);}if(i.m=="FishingBoat"||i.m=="Yacht"||i.m=="NoteBuoy")afloat.Add(o.transform);
   if(!Always(i.m))Layer(o,Large(i.m)?Wide:Kept(i.m)?Indoor:Small);
   if(i.m.StartsWith("Meadow")){Layer(o,Small);foreach(var r in o.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;}
   if(i.m=="Ground"||i.m=="Country"||i.m=="Tunnel"||i.m=="Mountains"||i.m=="Forest")foreach(var r in o.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
  }
  string[] paint={"CarA","CarH","CarC","CarD","CarE","CarF","CarG","CarJ","CarB","CarI"};
  for(int i=0;i<plan.parked.Length;i++){
   var p=plan.parked[i];bool own=p.m=="CarPolice"||p.m=="CarTaxi"||p.m=="CarLimo"||p.m=="Gelati";
   var o=Traffic.Dress(this,p.m,world,own?null:paint[(i*3+1)%paint.Length]).root;
   o.position=new Vector3(p.x,p.y,p.z);o.rotation=Quaternion.Euler(0,p.r,0);
   Box(o,new Vector3(0,.8f,0),p.m=="Scooter"?new Vector3(.6f,1.6f,1.7f):new Vector3(1.8f,1.6f,p.m=="CarLimo"?5.8f:p.m=="Apetta"?2.8f:4.1f));
  }
  var hull=new GameObject("Collisioni").transform;hull.SetParent(transform,false);
  foreach(var h in plan.hulls){
   var mesh=new Mesh{name="Suolo",indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};var v=new Vector3[h.v.Length/3];for(int i=0;i<v.Length;i++)v[i]=new Vector3(h.v[i*3],h.v[i*3+1],h.v[i*3+2]);mesh.vertices=v;mesh.triangles=h.t;
   var t=new GameObject("Suolo");t.transform.SetParent(hull,false);var ground=t.AddComponent<MeshCollider>();ground.sharedMesh=mesh;float far=0;foreach(var q in v)far=Mathf.Max(far,q.x);if(far>East+20)slopes.Add(ground);
  }
  foreach(var s in plan.solids){
   var t=new GameObject("Solido").transform;t.SetParent(hull,false);
   t.localPosition=new Vector3(s.x,s.y,s.z);t.localRotation=Quaternion.Euler(0,s.r,0);
   t.gameObject.AddComponent<BoxCollider>().size=new Vector3(s.sx,s.sy,s.sz);
  }
  foreach(var g in plan.lights){
   var l=new GameObject("Luce").AddComponent<Light>();l.transform.SetParent(transform,false);// le luci delle stanze stavano a mezzo metro dal soffitto e lo bruciavano: scendono sotto le lampade
   l.transform.localPosition=new Vector3(g.x,g.y-(g.night==0&&g.range<=12?.8f:0),g.z);
   l.type=LightType.Point;l.range=g.range;l.intensity=g.power;l.shadows=LightShadows.None;
   ColorUtility.TryParseHtmlString("#"+g.color,out var c);l.color=c;l.enabled=false;(g.night==1?lamps:rooms).Add(l);
  }
  foreach(var p in plan.places)if(p.w>0)doors.Add(Hang(p));
  if(plan.rears!=null)foreach(var q in plan.rears){var d=Hang(new Layout.Place{id=q.place,title="retro "+q.place,x=q.x,y=q.y,z=q.z,r=q.r,w=q.w});d.rear=true;doors.Add(d);}
  foreach(var m in plan.mounts){
   GameObject o;
   if(m.kind=="backdoor"){
    o=Spawn("Door",transform,new Vector3(m.x,m.y,m.z),m.r,1);o.transform.localScale=new Vector3(1.45f,.93f,1);o.transform.localPosition-=o.transform.right*.525f;
    Box(o.transform,new Vector3(.365f,1.2f,0),new Vector3(.75f,2.5f,.2f));
   }else{
    o=Spawn(m.model,transform,new Vector3(m.x,m.model=="Chandelier"?m.y+(m.place=="palace"?4.3f:m.place=="club"?4.5f:4.2f):m.y,m.z),m.r);
    var size=Vector3.zero;var renderers=o.GetComponentsInChildren<Renderer>();
    if(m.model!="Chandelier"&&m.model!="Mattress"&&m.kind!="arredo_piano"&&m.kind!="arredo_muro"&&renderers.Length>0){
     var mesh=o.GetComponentInChildren<MeshFilter>();var b=mesh.sharedMesh.bounds;size=Vector3.Min(b.size,new Vector3(3.4f,2.2f,1.7f));
     var box=new GameObject("Ingombro").AddComponent<BoxCollider>();box.transform.SetParent(mesh.transform,false);box.center=b.center;box.size=size;
    }
   }
   if(m.kind=="vip"){var loose=o.GetComponentInChildren<BoxCollider>();if(loose)Destroy(loose.gameObject);for(int i=-1;i<2;i+=2)Box(o.transform,new Vector3(i*.95f,.3f,-.75f),new Vector3(1,.6f,1));Box(o.transform,new Vector3(-1.85f,.45f,.55f),new Vector3(.84f,.9f,2.05f));Box(o.transform,new Vector3(0,.65f,-1.5f),new Vector3(3.4f,1.3f,.14f));foreach(float x in new[]{-1.12f,1.3f})Box(o.transform,new Vector3(x,.25f,.58f),new Vector3(.46f,.5f,.46f));}
   if(m.kind=="arredo_palco"){
    var loose=o.GetComponentInChildren<BoxCollider>();if(loose)Destroy(loose.gameObject);palco=o.AddComponent<Varieta>();palco.Begin(this);
    Box(o.transform,new Vector3(0,.25f,.55f),new Vector3(9,.5f,3.7f));Box(o.transform,new Vector3(0,.25f,-3.6f),new Vector3(2.2f,.5f,4.7f));Box(o.transform,new Vector3(0,.25f,-6.55f),new Vector3(2.4f,.5f,2.4f));Box(o.transform,new Vector3(0,2.2f,2.3f),new Vector3(9.4f,4,.2f));
    for(int s=-1;s<2;s+=2)for(int i=0;i<3;i++){float w=.9f-.3f*i;Box(o.transform,new Vector3(s*(4.5f+w/2),.08f+.16f*i,1),new Vector3(w,.16f,1.2f));}
   }
   if(m.model=="Aquarium"||m.model=="SalaAcquario")o.AddComponent<Acquario>().Fill(this,m.model!="Aquarium");
   Layer(o,m.place=="palace"?Small:Indoor);o.SetActive(false);mounts.Add((m,o));
  }
  Letters("FORTUNA");
  foreach(var c in plan.cans){var o=Spawn(string.IsNullOrEmpty(c.m)?"Can":c.m,transform,c.Pos,c.x*31,c.m=="Cicca"?1.7f:1.5f);Layer(o,Small);cans.Add(o.transform);}
 }
 static BoxCollider Box(Transform t,Vector3 center,Vector3 size){var b=t.gameObject.AddComponent<BoxCollider>();b.center=center;b.size=size;return b;}
 Door Hang(Layout.Place p){
  var root=new GameObject("Porta "+p.title).transform;root.SetParent(transform,false);
  root.localPosition=new Vector3(p.x,p.y+.16f,p.z);root.localRotation=Quaternion.Euler(0,p.r,0);
  var d=new Door{place=p,leaves=new Transform[2]};
  for(int i=0;i<2;i++){
   var leaf=Spawn("Door",root,new Vector3((i==0?-1:1)*p.w/2,0,0),0).transform;
   leaf.localScale=new Vector3((i==0?1:-1)*p.w/1.48f,p.w>4?1.5f:1,1);d.leaves[i]=leaf;
  }
  d.block=Box(root,new Vector3(0,1.3f,0),new Vector3(p.w,2.6f,.16f));return d;
 }
 /// <summary>Aggiorna gli arredi visibili secondo gli acquisti.</summary>
 public void Furnish(Sim sim){
  for(int i=0;i<Venues.All.Length;i++){int n=sim.Theme(Venues.All[i]);Mat("HallWall"+i).SetColor("_BaseColor",Look.Tone(Venues.Walls[n]));Mat("HallFloor"+i).SetColor("_BaseColor",Look.Tone(Venues.Floors[n]));}
  var used=new Dictionary<string,int>();
  foreach(var (m,o) in mounts){
   bool show;var v=Venues.Find(m.place);
   if(v!=null&&v.Room.ContainsKey(m.kind)){string k=m.place+m.kind;used.TryGetValue(k,out int n);used[k]=n+1;show=n<sim.Number(v,m.kind);}
   else show=m.kind switch{"backdoor"=>!sim.Has(m.place),_ when m.kind.StartsWith("arredo")=>sim.Has(m.place),"desk"=>v!=null&&sim.Hired(v,"Manager")>0,"bed0"=>!sim.Has("bed1"),_=>m.kind.IndexOf(':') is var c0&&c0>0?m.kind[c0+1]-'0'<sim.Crowded&&sim.Has("bed1")==(m.kind[3]=='1'):sim.Has(m.kind)};
   if(o.activeSelf!=show)o.SetActive(show);
  }
  if(lettered!=sim.Sign)Letters(sim.Sign);
 }
 /// <summary>Arredi montati in un locale, nell'ordine d'acquisto.</summary>
 /// <summary>I tre piani del Palace: da dentro si tiene acceso solo quello dove si è, e vicino alle scale anche quello accanto. Da fuori si vede tutto.</summary>
 public static bool Storey(Vector3 eye,float y){
  const float low=4.1f,tall=4.6f;if(Mathf.Abs(eye.x)>14.9f||eye.z<77.3f||eye.z>101||eye.y<low||eye.y>18)return true;
  int apart=Mathf.Abs(Mathf.FloorToInt((eye.y-low)/tall)-Mathf.FloorToInt((y-low+.1f)/tall));return apart==0||apart==1&&Mathf.Abs(eye.x)>7.5f&&eye.z>79.5f&&eye.z<93;
 }
 readonly Dictionary<GameObject,bool> dark=new Dictionary<GameObject,bool>();
 /// <summary>Dentro al Palace, lontani dalle finestre della facciata; back: le finestre sono tutte alle spalle.</summary>
 public static bool Walled(Vector3 eye,Vector3 look,out bool back){bool inside=Mathf.Abs(eye.x)<14.8f&&eye.z>82.5f&&eye.z<100.8f&&eye.y>4.1f&&eye.y<18;look.y=0;back=inside&&look.normalized.z>.8f;return inside;}
 /// <summary>Dalla lampada al pavimento della sua stanza, nel Palace.</summary>
 public const float LampUp=2.6f;
 public IEnumerable<Light> RoomsNear(Vector3 p,float flat){foreach(var l in rooms){var d=l.transform.position-p;if(d.y>0&&d.y<4.4f&&d.x*d.x+d.z*d.z<flat*flat)yield return l;}}
 void Storeys(Vector3 eye){
  foreach(var (m,o) in mounts){if(m.place!="palace"||!o.activeSelf)continue;bool off=!Storey(eye,m.y);if(dark.TryGetValue(o,out bool was)?was==off:!off)continue;dark[o]=off;foreach(var r in o.GetComponentsInChildren<Renderer>(true))r.forceRenderingOff=off;}
  foreach(var l in rooms)if(l.enabled&&Mathf.Abs(l.transform.position.x)<15&&l.transform.position.z>77&&l.transform.position.z<101&&!Storey(eye,l.transform.position.y-LampUp))l.enabled=false;
 }
 public IEnumerable<Transform> Placed(string place,string kind){foreach(var (m,o) in mounts)if(m.place==place&&m.kind==kind&&o.activeSelf)yield return o.transform;}
 /// <summary>Tutti gli arredi montati in un locale, con il loro tipo.</summary>
 public IEnumerable<(string kind,Transform at)> Fitted(string place){foreach(var (m,o) in mounts)if(m.place==place&&o.activeSelf&&m.kind!="backdoor")yield return (m.kind,o.transform);}
 /// <summary>Misure interne: larghezza, profondità, tramezzo e varco sul retro.</summary>
 public (float w,float d,float z,float door) Hall(string id)=>id switch{"laundry"=>(12,13,8,4.3f),"garage"=>(14,16,8,5.2f),"pizzeria"=>(15,18,8,5.6f),"gym"=>(20,17,7,8),"club"=>(20,22,8,8),_=>(30,24,0,0)};
 string lettered;Transform sign;
 /// <summary>Scrive il nome del casinò sulla facciata, una lettera alla volta.</summary>
 public void Letters(string text){
  lettered=text;if(sign)Destroy(sign.gameObject);var p=Array.Find(plan.places,q=>q.id=="palace");if(p==null)return;sign=new GameObject("Insegna").transform;sign.SetParent(transform,false);sign.localPosition=new Vector3(p.x,p.y+.14f+3*4.6f+1.75f,p.z);sign.localRotation=Quaternion.Euler(0,p.r,0);
  var kit=Resources.Load<GameObject>("City/Models/Letters");if(!kit)return;float x=0;var row=new List<Transform>();
  foreach(char c in text){if(c==' '){x+=.7f;continue;}var source=kit.transform.Find("L_"+c);if(!source)continue;var h=new GameObject(c.ToString()).transform;h.SetParent(sign,false);var o=Instantiate(source,h,false);var r=o.GetComponent<Renderer>();r.sharedMaterial=Mat("NeonGold");var b=o.GetComponent<MeshFilter>().sharedMesh.bounds;float w=Mathf.Max(b.size.x,.3f);h.localPosition=new Vector3(x+w/2,0,-.78f);x+=w+.2f;row.Add(h);}
  float k=Mathf.Min(1,14f/Mathf.Max(1,x));foreach(var h in row)h.localPosition=new Vector3((h.localPosition.x-(x-.2f)/2)*k,0,-.78f);foreach(var h in row)h.localScale=new Vector3(k,Mathf.Max(k,.7f),1);
 }
 public Vector3 MountAt(string kind){foreach(var (m,o) in mounts)if(m.kind==kind&&o.activeInHierarchy)return o.transform.position;return Vector3.zero;}
public float TurnAt(string kind){foreach(var (m,o) in mounts)if(m.kind==kind&&o.activeInHierarchy)return o.transform.eulerAngles.y;return 0;}
 /// <summary>Scritta in lettere vere, centrata, rivolta a -z del genitore.</summary>
 public void Write(Transform parent,string text,Vector3 at,float yaw,float height,float width,string tone){
  var kit=Resources.Load<GameObject>("City/Models/Letters");if(!kit)return;var row=new GameObject("Nome").transform;row.SetParent(parent,false);row.localPosition=at;row.localRotation=Quaternion.Euler(0,yaw,0);float x=0,tall=0;var made=new List<Transform>();
  foreach(char c in text.ToUpperInvariant()){if(c==' '){x+=.6f;continue;}var source=kit.transform.Find("L_"+c);if(!source)continue;var h=new GameObject(c.ToString()).transform;h.SetParent(row,false);var o=Instantiate(source,h,false);o.gameObject.layer=Small;o.GetComponent<Renderer>().sharedMaterial=Mat(tone);var b=o.GetComponent<MeshFilter>().sharedMesh.bounds;float w=Mathf.Max(b.size.x,.3f);tall=Mathf.Max(tall,b.size.y);h.localPosition=new Vector3(x+w/2,0,0);x+=w+.16f;made.Add(h);}
  if(made.Count==0){Destroy(row.gameObject);return;}float k=Mathf.Min(height/Mathf.Max(.1f,tall),width/Mathf.Max(.1f,x));row.localScale=Vector3.one*k;foreach(var h in made)h.localPosition-=new Vector3((x-.16f)/2,0,0);
 }
/// <summary>Le porte si spingono: si aprono dal lato opposto a chi arriva, entrando come uscendo.</summary>
 /// <summary>Dentro il locale di quella porta: larghezza e profondità valgono per tutti i negozi.</summary>
 public static bool Indoors(Layout.Place p,Vector3 q){if(Mathf.Abs(q.y-p.y)>2.4f)return false;var o=Quaternion.Inverse(Quaternion.Euler(0,p.r,0))*(q-new Vector3(p.x,q.y,p.z));return Mathf.Abs(o.x)<4.6f&&o.z>.3f&&o.z<10;}
 /// <summary>Un passo che non attraversa muri, vetrine e porte chiuse: se c'è un ostacolo si scivola lungo la parete, o ci si ferma.</summary>
 public static Vector3 Slide(Vector3 from,Vector3 to){
  for(int k=0;k<3;k++){
   var d=to-from;d.y=0;float m=d.magnitude;if(m<1e-4f)return from;var dir=d/m;var n=Vector3.zero;float best=1e9f;
   int hits=Physics.CapsuleCastNonAlloc(from+Vector3.up*.66f,from+Vector3.up*1.2f,Waist,dir,slid,m+.06f,1,QueryTriggerInteraction.Ignore);
   for(int i=0;i<hits;i++){
    var h=slid[i];if(!Firm(h.collider))continue;
    // già a contatto: il motore non dà la direzione, la si ricava dal punto più vicino
    if(h.distance<=0&&h.point==Vector3.zero){if(h.collider is MeshCollider mesh&&!mesh.convex)continue;var c=from+Vector3.up*.95f;var q=c-h.collider.ClosestPoint(c);q.y=0;if(q.sqrMagnitude<1e-8f)continue;h.normal=q.normalized;h.distance=0;}
    if(h.normal.y>.55f)continue;var w=h.normal;w.y=0;if(w.sqrMagnitude<.01f)continue;w.Normalize();if(Vector3.Dot(w,dir)>-.001f||h.distance>=best)continue;best=h.distance;n=w;
   }
   if(best>1e8f)return to;var s=d-n*Vector3.Dot(d,n);to=new Vector3(from.x+s.x,to.y,from.z+s.z);
  }
  return from;
 }
 static Layout.Solid[] walls;
 /// <summary>Strada libera fra due punti per chi è largo il doppio di r: conta solo ciò che sta fra il ginocchio e la testa.</summary>
 public static bool Clear(Vector3 a,Vector3 b,float r){
  if(walls==null)return true;var mid=(a+b)*.5f;float reach=(b-a).magnitude*.5f+r,y=Mathf.Min(a.y,b.y),top=Mathf.Max(a.y,b.y);
  foreach(var s in walls){
   float half=(Mathf.Abs(s.sx)+Mathf.Abs(s.sz))*.5f+reach,mx=mid.x-s.x,mz=mid.z-s.z;if(mx*mx+mz*mz>half*half||s.y+s.sy*.5f<y+.5f||s.y-s.sy*.5f>top+1.7f)continue;
   var inv=Quaternion.Euler(0,-s.r,0);var p=inv*new Vector3(a.x-s.x,0,a.z-s.z);var q=inv*new Vector3(b.x-s.x,0,b.z-s.z);float from=0,to=1;bool miss=false;
   for(int k=0;k<2&&!miss;k++){float o=k==0?p.x:p.z,d=(k==0?q.x:q.z)-o,h=(k==0?s.sx:s.sz)*.5f+r;if(Mathf.Abs(d)<1e-5f){miss=Mathf.Abs(o)>h;continue;}float u=(-h-o)/d,v=(h-o)/d;if(u>v){float w=u;u=v;v=w;}from=Mathf.Max(from,u);to=Mathf.Min(to,v);miss=from>to;}
   if(!miss)return false;}
  return true;
 }
 /// <summary>Mezza larghezza di chi cammina.</summary>
 public const float Waist=.22f;static readonly RaycastHit[] slid=new RaycastHit[16];
 /// <summary>Muri, vetrine e arredi fissi; persone e mezzi in movimento si scansano in altro modo.</summary>
 static bool Firm(Collider c)=>c&&!c.attachedRigidbody&&!(c is CharacterController)&&!(c is CapsuleCollider);
 /// <summary>Locali chiusi da cui qualcuno sta ancora uscendo: la porta si apre per lui.</summary>
 public Discoteca disco;public Varieta palco;
 /// <summary>La luce colorata della pista: cambia di continuo e non proietta ombre, che con la sala piena costerebbero troppo.</summary>
 public Light Plain;
 /// <summary>La luce di stanza più vicina a un punto.</summary>
 public Light RoomLamp(Vector3 p){Light best=null;float d=36;foreach(var l in rooms)if(l&&(l.transform.position-p).sqrMagnitude<d){d=(l.transform.position-p).sqrMagnitude;best=l;}return best;}
 public readonly HashSet<string> leaving=new HashSet<string>();
 static bool Behind(Layout.Place p,Vector3 q){var o=Quaternion.Inverse(Quaternion.Euler(0,p.r,0))*(q-new Vector3(p.x,q.y,p.z));return Mathf.Abs(q.y-p.y)<2.4f&&Mathf.Abs(o.x)<2.5f&&o.z>0&&o.z<3;}
 public void Swing(Sim sim,List<Vector3> people,float dt){
  foreach(var d in doors){
   var own=d.rear?Venues.Find(d.place.id):null;bool allowed=d.rear?sim.Has(own.Id)&&sim.Reopens(own)==0||people.Count>0&&Behind(d.place,people[0]):sim.ShopOpen(d.place.id)||sim.Breach==d.place.id||leaving.Contains(d.place.id)||people.Count>0&&Indoors(d.place,people[0]);float best=6.2f,front=0;var c=new Vector3(d.place.x,0,d.place.z);var n=Quaternion.Euler(0,d.place.r,0)*Vector3.forward;
   foreach(var p in people){float x=p.x-c.x,z=p.z-c.z,q=x*x+z*z;if(q<best&&Mathf.Abs(p.y-d.place.y)<2.5f){best=q;front=x*n.x+z*n.z;}}
   bool near=best<6.2f;d.block.enabled=!allowed;
   // il verso si sceglie a porta chiusa e resta quello finché non si richiude
   if(d.open<.02f&&near)d.way=front>0?-1:1;
   d.open=Mathf.MoveTowards(d.open,allowed&&near?1:0,dt*2.6f);
   float a=Mathf.SmoothStep(0,1,d.open)*96*d.way;
   d.leaves[0].localRotation=Quaternion.Euler(0,-a,0);d.leaves[1].localRotation=Quaternion.Euler(0,a,0);
  }
  Stream(dt);
 }
 Transform splash;float flow;/// <summary>Barche e boe: dondolano sull'acqua.</summary>
 public readonly List<Transform> afloat=new List<Transform>();
 /// <summary>La cascata scorre e la schiuma respira.</summary>
 void Stream(float dt){
  flow=Mathf.Repeat(flow+dt*.55f,1);var fall=Mat("Fall");if(fall.shader.name!="Hustle/Cascata")fall.SetTextureOffset("_BaseMap",new Vector2(0,flow));if(splash)splash.localScale=new Vector3(1+.05f*Mathf.Sin(Time.time*2.1f),1+.3f*Mathf.Sin(Time.time*3.3f),1+.06f*Mathf.Sin(Time.time*2.7f+1));
 }
 readonly List<(Renderer r,Color c)> lanterns=new List<(Renderer,Color)>();int burning=-1;
 /// <summary>I lampioni arancioni del vicolo: si accendono la sera come gli altri, e stanno fra una porta e l'altra.</summary>
 public void Adopt(Transform post){
  var p=post.position;if(Mathf.Abs(p.z)<1){p.z+=3.9f;post.position=p;}
  foreach(var r in post.GetComponentsInChildren<Renderer>()){var m=r.sharedMaterial;if(m&&m.HasProperty("_EmissionColor")&&m.GetColor("_EmissionColor").maxColorComponent>.05f)lanterns.Add((r,m.GetColor("_EmissionColor")));}
 }
 public void Adopt(Light old){var p=old.transform.position;if(Mathf.Abs(p.z)<1){p.z+=3.9f;old.transform.position=p;}lamps.Add(old);}
 public void Lights(Vector3 eye,float dt,Sim sim){
  tick-=dt;if(tick>0)return;tick=.35f;
  if(lanterns.Count>0&&burning!=(night?1:0)){burning=night?1:0;var tint=new MaterialPropertyBlock();foreach(var (r,c) in lanterns)if(r){tint.SetColor("_EmissionColor",c*(night?1:.06f));r.SetPropertyBlock(tint);}}
  foreach(var l in lamps)l.enabled=night&&(l.transform.position-eye).sqrMagnitude<75*75;
  foreach(var l in rooms)l.enabled=(l.transform.position-eye).sqrMagnitude<42*42;
  Storeys(eye);
  // le due luci più vicine proiettano ombre morbide, le altre no
  Light a=null,b=null;float da=22*22,db=da;foreach(var set in new[]{rooms,lamps})foreach(var l in set){if(!l.enabled||l==Plain)continue;float d=(l.transform.position-eye).sqrMagnitude;if(d<da){b=a;db=da;a=l;da=d;}else if(d<db){b=l;db=d;}}
  /* sul palco VIP fa ombra solo il riflettore; una luce con ombra ci vuole sempre, se no URP spegne anche le altre */if(palco&&palco.Live)a=b=null;foreach(var l in cast)if(l&&l!=a&&l!=b)l.shadows=LightShadows.None;if(a&&Plain&&disco&&disco.Live&&(Plain.transform.position-eye).sqrMagnitude<18*18)a=b=null;cast[0]=a;cast[1]=b;foreach(var l in cast)if(l&&l.shadows==LightShadows.None){l.shadows=LightShadows.Soft;l.shadowStrength=.75f;l.shadowBias=.04f;l.shadowNormalBias=.3f;}
 }
/// <summary>Strade, marciapiedi e lotti; oltre comincia la collina, dove si corre bene solo sulla strada bianca.</summary>
 /// <summary>Dove si va forte: la città, e sulla collina la strada bianca.</summary>
 public static bool Paved(Vector3 p){
  if(p.x<East)return true;if(lane==null)return false;for(int i=0;i+3<lane.Length;i+=2){float ax=lane[i],az=lane[i+1],dx=lane[i+2]-ax,dz=lane[i+3]-az,k=Mathf.Clamp01(((p.x-ax)*dx+(p.z-az)*dz)/Mathf.Max(1e-4f,dx*dx+dz*dz)),ex=p.x-ax-dx*k,ez=p.z-az-dz*k;if(ex*ex+ez*ez<5.8f)return true;}return false;
 }
 static float[] lane;static readonly List<Collider> slopes=new List<Collider>();
 /// <summary>Il prato della collina, e solo quello: alberi, tetti e mulino non contano come terreno.</summary>
 static float Hill(float x,float z){var ray=new Ray(new Vector3(x,60,z),Vector3.down);foreach(var c in slopes)if(c&&c.Raycast(ray,out var hit,90))return hit.point.y;return Top;}
 public static bool Soft(Vector3 p)=>Chart.Green(p);
 public const float East=286,Rise=4,Top=5;
 static Layout.Pad[] pads;static Layout.Stair[] stairs;
 /// <summary>Rampa quasi lineare con attacchi dolci, uguale a terrain.ease.</summary>
 static float Ease(float t){const float q=.2f;return t<=0?0:t>=1?1:t<q?t*t/(2*q*(1-q)):t>1-q?1-(1-t)*(1-t)/(2*q*(1-q)):(t-q/2)/(1-q);}
 /// <summary>Quota della carreggiata: il viale sale verso il Palace, a est la rampa unisce porto e città alta.</summary>
 public static float Road(float x,float z){
  if(x>=70&&x<140.3f&&Mathf.Abs(z-22)<6.2f)return Top*Ease((x-70)/72);if(x>74&&x<127.4f&&Mathf.Abs(z-66)<6.2f)return Rise+(Top-Rise)*Ease((x-78)/46);
  return x<100?Rise*Ease((z-27)/34):Top*Ease((z+24)/42);
 }
 static Layout.Pad Lot(float x,float z){if(pads==null)return null;Layout.Pad found=null;foreach(var p in pads)if(p.Holds(x,z)){if(p.k!=1)return p;found=p;}return found;}
 /// <summary>Vero dove si cammina: marciapiedi, lotti, scale, lati del vicolo.</summary>
 public static bool Walk(float x,float z){
  if(Mathf.Abs(x)<5&&z>-25.5f&&z<17.5f)return true;if(x>70&&x<140.3f&&Mathf.Abs(z-22)<6.2f)return Mathf.Abs(z-22)>4.5f;if(x>74&&x<127.4f&&Mathf.Abs(z-66)<6.2f)return Mathf.Abs(z-66)>4.55f;return x>East||Lot(x,z)!=null;
 }
 /// <summary>Suolo più vicino alla quota data: distingue l'impalcato del ponte dalla passeggiata sottostante.</summary>
 public static float Near(Vector3 p){float g=Ground(p.x,p.z);return g-p.y>2.2f&&p.x>125&&p.x<140.3f&&Mathf.Abs(p.z-22)<6.2f?.14f:g;}
 static readonly RaycastHit[] under=new RaycastHit[12];
 /// <summary>Quello che c'è davvero sotto i piedi: rampe anche ripide, pedane, scale. Le persone non contano.</summary>
 public static float Surface(Vector3 p){
  float best=Near(p);int n=Physics.RaycastNonAlloc(p+Vector3.up*.9f,Vector3.down,under,1.9f,1,QueryTriggerInteraction.Ignore);
  for(int i=0;i<n;i++){var h=under[i];if(h.distance<=0||h.rigidbody||h.collider is CharacterController||h.collider is CapsuleCollider||h.normal.y<.3f)continue;best=Mathf.Max(best,h.point.y);}return best;
 }
 /// <summary>Superficie su cui rotola lo skateboard: rampe, gobbe, pedane. Dove non c'è niente sopra resta il suolo.</summary>
 public static float Deck(Vector3 p,float floor,bool climbing){
  if(!Physics.Raycast(p+Vector3.up*.75f,Vector3.down,out var hit,1.7f,1,QueryTriggerInteraction.Ignore)||hit.rigidbody||hit.collider is CharacterController||hit.collider is CapsuleCollider||hit.normal.y<.3f||hit.point.y<floor)return floor;
  // un gradino si sale solo saltando; una rampa, che è una superficie continua, sempre
  return hit.point.y-p.y>.35f&&!climbing&&!(hit.collider is MeshCollider)?floor:hit.point.y;
 }
 /// <summary>Quota del suolo sotto un punto, marciapiede compreso.</summary>
 public static float Ground(float x,float z){
  if(Mathf.Abs(x)<5&&z>-25.5f&&z<17.5f)return Mathf.Abs(x)>3.34f&&Mathf.Abs(z)<12.5f?.14f:0;
  if(x>East)return Hill(x,z);
  bool bridge=x>=70&&x<140.3f&&Mathf.Abs(z-22)<6.2f,pipe=x>74&&x<127.4f&&Mathf.Abs(z-66)<6.2f;if(bridge||pipe)return Road(x,z)+(Mathf.Abs(z-(bridge?22:66))>4.5f?.14f:0);
  var p=Lot(x,z);if(p==null)return Road(x,z);if(p.k==1)return Road(x,z)+.14f;if(p.k==0)return p.y+.14f;
  foreach(var s in stairs)if(x>=s.x0-.05f&&x<=s.x1+.05f&&z>=s.z0-.05f&&z<=s.z1+.05f)return s.h*Mathf.Clamp01((z-s.b)/(s.a-s.b))+.14f;return .14f;
 }
 void OnDestroy(){foreach(var m in mats.Values)if(m)Destroy(m);}
}
}
