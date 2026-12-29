using System.Collections.Generic;
using System.IO;
using UnityEngine;
namespace Hustle {
/// <summary>Regia della città: simulazione comune, mondo, interazioni, guida, salvataggio e rete.</summary>
[DefaultExecutionOrder(-20)]
public partial class Town:MonoBehaviour {
 /// <summary>Salta la schermata iniziale: usato da test e catture.</summary>
 public static bool SkipLobby;
 public Sim sim=new Sim(System.Environment.TickCount);
 public City city;public Street street;public Walker player;public Crowd crowd;public Traffic traffic;public Weather weather;public Monte monte;public Coop coop;
 public Look look;public string nick="Socio";
 public bool Lobbying{get;private set;}
 Puppet model;Light modelLight;
 readonly List<Vector3> people=new List<Vector3>();
 Layout.Act near;string nearCan;Transform canAt;
 Traffic.Car ride;bool driving;float rideSpeed,rideSteer,saveIn=30;Vector3 chase;
 string note;float noteAge=9;
 string File_=>Path.Combine(Application.persistentDataPath,"hustle.sav");
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
 static void Boot(){
  UnityEngine.SceneManagement.SceneManager.sceneLoaded-=Loaded;UnityEngine.SceneManagement.SceneManager.sceneLoaded+=Loaded;Attach();
 }
 static void Loaded(UnityEngine.SceneManagement.Scene a,UnityEngine.SceneManagement.LoadSceneMode b)=>Attach();
 static void Attach(){
  var s=FindAnyObjectByType<Street>();if(!s||s.town)return;
  var t=new GameObject("Città viva").AddComponent<Town>();t.Begin(s);
 }
 void Begin(Street s){
  street=s;player=s.player;s.town=this;
  look=Look.Unpack(PlayerPrefs.GetString("look","0.0.0.0.0.0.0.0"));nick=PlayerPrefs.GetString("nick","Socio");
  Clean();
  city=gameObject.AddComponent<City>();city.Build();
  traffic=gameObject.AddComponent<Traffic>();traffic.Begin(city);traffic.obstacles.Add(player.transform);
  crowd=gameObject.AddComponent<Crowd>();crowd.Begin(city,traffic,player.transform,34);crowd.Attach(sim);
  var sun=RenderSettings.sun;if(!sun)foreach(var l in FindObjectsByType<Light>())if(l.type==LightType.Directional)sun=l;
  weather=gameObject.AddComponent<Weather>();weather.Begin(city,sun,player.eye.transform);
  monte=gameObject.AddComponent<Monte>();monte.Begin(this);
  coop=gameObject.AddComponent<Coop>();coop.Begin(this);
  var cam=player.eye;cam.farClipPlane=700;cam.nearClipPlane=.05f;
  var cull=new float[32];cull[1]=95;cam.layerCullDistances=cull;cam.layerCullSpherical=true;
  city.Furnish(sim);
  if(SkipLobby||Capture.Enabled){sim.Execute("win 100");street.NewHand();}
  else OpenLobby();
 }
 /// <summary>Toglie quinte, recinto e facciate di fondo che chiudevano il vicolo.</summary>
 void Clean(){
  foreach(var r in FindObjectsByType<MeshRenderer>()){
   var t=r.transform;var p=t.position;
   if(t.name.StartsWith("Front")&&Mathf.Abs(Mathf.Abs(p.z)-12)<.6f&&Mathf.Abs(p.x)<5.6f&&Mathf.Abs(t.right.x)>.7f||p.z>10.9f&&r.bounds.min.z>10.9f&&t.root.name!="Città viva")r.gameObject.SetActive(false);
  }
  var old=GameObject.Find("Rione 03");if(old){var b=old.GetComponent<BoxCollider>();if(b)b.enabled=false;}
 }
 void Start(){if(Lobbying)PlaceModel();}

 // ---------------------------------------------------------------- lobby
 void OpenLobby(){Lobbying=true;player.busy=true;}
 void PlaceModel(){
  var spot=new Vector3(0,.21f,-46.4f);
  model=new GameObject("Il tuo omino").AddComponent<Puppet>();model.transform.position=spot;model.transform.rotation=Quaternion.Euler(0,0,0);model.Build(look);
  modelLight=new GameObject("Luce omino").AddComponent<Light>();modelLight.type=LightType.Point;modelLight.color=new Color(1,.8f,.6f);modelLight.intensity=9;modelLight.range=7;modelLight.transform.position=spot+new Vector3(1.4f,2,1.8f);
 }
 void Launch(){
  PlayerPrefs.SetString("look",look.Pack());PlayerPrefs.SetString("nick",nick);PlayerPrefs.Save();
  Lobbying=false;if(model)Destroy(model.gameObject);if(modelLight)Destroy(modelLight.gameObject);
  player.busy=false;player.Teleport(new Vector3(0,.2f,-46),0);player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;
  city.Furnish(sim);street.NewHand();Tell(sim.Earned>0?"Bentornati nella caverna.":"Parti da zero. Diventi il banco.");
 }
 bool Resume(){try{if(File.Exists(File_)&&sim.Load(File.ReadAllText(File_)))return true;if(File.Exists(File_+".bak"))return sim.Load(File.ReadAllText(File_+".bak"));}catch(IOException){}return false;}
 public void Save(){
  if(Lobbying||SkipLobby||Capture.Enabled||coop&&coop.Guest)return;
  try{File.WriteAllText(File_+".tmp",sim.Save());if(File.Exists(File_))File.Copy(File_,File_+".bak",true);File.Copy(File_+".tmp",File_,true);File.Delete(File_+".tmp");}
  catch(IOException e){Debug.LogWarning("Salvataggio non riuscito: "+e.Message);}
 }
 void OnApplicationQuit()=>Save();

 // ---------------------------------------------------------------- stato comune
 public void Tell(string s){note=s;noteAge=0;}
 /// <summary>Esegue in locale o inoltra all'host.</summary>
 public bool Send(string command){
  if(coop&&coop.Guest){coop.Command(command);return true;}
  bool ok=sim.Execute(command);if(ok)city.Furnish(sim);Drain();return ok;
 }
 public void Drain(){string s;while((s=sim.Notice())!=null){Tell(s);if(coop)coop.Announce(s);}}
 public void Synced(){city.Furnish(sim);}

 void Update(){
  float dt=Time.deltaTime;noteAge+=dt;
  if(Lobbying){
   if(model)model.transform.rotation=Quaternion.Euler(0,Mathf.Sin(Time.time*.4f)*22,0);
   player.eye.transform.SetPositionAndRotation(new Vector3(.62f,1.42f,-43.6f),Quaternion.Euler(3,186,0));
   weather.Apply(sim,dt);city.Lights(player.eye.transform.position,dt,sim);return;
  }
  if(!coop.Guest){sim.Tick(dt);Drain();if((saveIn-=Time.unscaledDeltaTime)<0){saveIn=30;Save();}}
  people.Clear();people.Add(player.transform.position);foreach(var w in crowd.people)if(w.body.gameObject.activeSelf&&!w.clerk)people.Add(w.t.position);coop.Positions(people);
  city.Swing(sim,people,dt);weather.Apply(sim,dt);city.Lights(player.eye.transform.position,dt,sim);
  crowd.hurry=1+weather.rain*.35f;
  if(player.paused)return;
  var input=player.Read();
  if(driving){Drive(input,dt);return;}
  if(panel!=null){if(input.escape)Close();else PanelTick(dt);return;}
  if(player.seated||player.busy){near=null;canAt=null;return;}
  Seek();
  if(!input.use||street.NearTable)return;
  if(canAt){canAt.gameObject.SetActive(false);Send("can");Tell("+$2  lattina");canAt=null;return;}
  if(ride!=null&&Vector3.Distance(ride.root.position,player.transform.position)<3){Enter();return;}
  if(near!=null)Use(near);
 }
 void Seek(){
  var p=player.transform.position;var eye=player.eye.transform;near=null;canAt=null;float best=9;
  foreach(var a in city.plan.acts){
   var d=a.Pos-p;d.y=0;float m=d.magnitude;
   if(m<a.reach&&m<best&&Vector3.Dot(eye.forward,(a.Pos-eye.position).normalized)>.35f&&(a.kind!="cards"||monte.Ready)){best=m;near=a;}
  }
  foreach(var c in city.cans)if(c.gameObject.activeSelf&&(c.position-p).sqrMagnitude<2.6f)canAt=c;
 }
 string Prompt(){
  if(canAt)return "Raccogli la lattina  ·  $2";
  if(ride!=null&&Vector3.Distance(ride.root.position,player.transform.position)<3)return "Sali in auto";
  if(near==null)return null;
  bool open=sim.ShopOpen(near.place);
  switch(near.kind){
   case "bed":return sim.Night||sim.Minute>=17*60||sim.Minute<7*60?"Dormi fino alle 7":"Letto  ·  si dorme dalle 17";
   case "desk":return "Migliora la caverna";
   case "laundry":return sim.Has("laundry")?"Gestisci la lavanderia":"Compra la lavanderia";
   case "backroom":return sim.Has("backroom")?"Controlla la sala sul retro":null;
   case "fortuna":return sim.Has("fortuna")?"Gestisci Sala Fortuna":null;
   case "market":return open?"Minimarket  ·  cassa":"Svaligia il minimarket";
   case "jewel":return open?"Gioielleria  ·  vetrina":"Svaligia la gioielleria";
   case "fashion":return open?"Vestiti":"Svaligia il negozio";
   case "pawn":return "Banco dei pegni";case "cafe":return "Bevi un caffè  ·  $3";
   case "cars":return "Scegli un'auto";case "cards":return "Apri il banco  ·  tre carte";
   case "slot":return "Gioca alle slot";case "blackjack":return "Siediti al blackjack";case "roulette":return "Gioca alla roulette";case "baccarat":return "Gioca a baccarat";
  }
  return null;
 }
 void Use(Layout.Act a){
  switch(a.kind){
   case "cards":monte.Sit();break;
   case "bed":if(Send("sleep")){foreach(var c in city.cans)c.gameObject.SetActive(true);Save();Tell("Giorno "+sim.Day+". Si ricomincia.");}break;
   case "cafe":if(Send("coffee"))Tell("Un caffè e due chiacchiere. Il sospetto cala.");break;
   case "backroom":if(sim.Has("backroom"))Show("laundry");break;
   case "fortuna":if(sim.Has("fortuna"))Show("fortuna");break;
   case "market":case "jewel":if(sim.ShopOpen(a.place))Show("shop:"+a.place);else Show("rob:"+a.place);break;
   case "fashion":Show(sim.ShopOpen("fashion")?"fashion":"rob:fashion");break;
   default:Show(a.kind);break;
  }
 }
 // ---------------------------------------------------------------- guida
 public void Deliver(string id,Vector3 at,float yaw){
  if(ride!=null)Destroy(ride.root.gameObject);
  ride=Traffic.Dress(city,id,transform,id=="CarSport"?"CarG":id=="CarClassic"?"CarF":"CarA");ride.root.name="Auto personale";
  ride.root.SetPositionAndRotation(at,Quaternion.Euler(0,yaw,0));rideSpeed=0;
  var b=ride.root.gameObject.AddComponent<BoxCollider>();b.center=Vector3.up*.75f;b.size=new Vector3(1.8f,1.4f,ride.length);ride.root.gameObject.layer=1;
  traffic.obstacles.Add(ride.root);
 }
 void Enter(){driving=true;player.busy=player.driving=true;player.GetComponent<CharacterController>().enabled=false;chase=player.eye.transform.position;}
 void Leave(){
  driving=false;rideSpeed=0;var p=ride.root.position-ride.root.right*1.9f;p.y=City.Ground(p.x,p.z)+.1f;
  if(Physics.CheckCapsule(p+Vector3.up*.4f,p+Vector3.up*1.5f,.28f,1))p=ride.root.position+ride.root.right*1.9f;
  player.busy=player.driving=false;player.Teleport(p,ride.root.eulerAngles.y);
  player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;
 }
 void Drive(Controls input,float dt){
  if((input.use||input.escape)&&Mathf.Abs(rideSpeed)<2.5f){Leave();return;}
  float top=ride.model=="CarSport"?22:ride.model=="CarClassic"?16:13,wish=input.move.y>0?top:input.move.y<0?-5:0;
  rideSpeed=Mathf.MoveTowards(rideSpeed,input.jump?0:wish,dt*(input.move.y==0?4:rideSpeed*wish<0?16:top*.42f));
  rideSteer=Mathf.MoveTowards(rideSteer,input.move.x,dt*4);
  var t=ride.root;float turn=rideSteer*Mathf.Clamp(rideSpeed/5,-1,1)*Mathf.Lerp(88,46,Mathf.Abs(rideSpeed)/top)*dt;
  t.Rotate(0,turn,0);
  float move=rideSpeed*dt;var dir=t.forward*Mathf.Sign(move);
  if(Mathf.Abs(move)>0&&Physics.BoxCast(t.position+Vector3.up*.9f,new Vector3(.82f,.45f,ride.length*.42f),dir,out var hit,t.rotation,Mathf.Abs(move)+.25f,1,QueryTriggerInteraction.Ignore)){move=0;rideSpeed*=-.16f;}
  t.position+=t.forward*move;
  foreach(var w in crowd.people){var d=w.t.position-t.position;d.y=0;if(d.sqrMagnitude<6.5f&&Mathf.Abs(rideSpeed)>1&&Vector3.Dot(d,dir)>0)rideSpeed=Mathf.MoveTowards(rideSpeed,0,dt*60);}
  var p=t.position;p.y=Mathf.MoveTowards(p.y,City.Ground(p.x,p.z),dt*1.6f);t.position=p;Traffic.Spin(ride,rideSpeed*dt,rideSteer*28);
  player.transform.position=p;
  var want=p-t.forward*5.6f+Vector3.up*2.5f;var from=p+Vector3.up*1.6f;
  if(Physics.SphereCast(from,.25f,want-from,out var wall,(want-from).magnitude,1,QueryTriggerInteraction.Ignore))want=from+(want-from).normalized*wall.distance;
  chase=Vector3.Lerp(chase,want,1-Mathf.Exp(-7*dt));player.eye.transform.position=chase;player.eye.transform.LookAt(p+Vector3.up*1.25f+t.forward*2);
 }
}
public partial class Street {
 public Town town;
 public bool NearTable=>near;
}
}
