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
 public City city;public Street street;public Walker player;public Crowd crowd;public Traffic traffic;public Weather weather;public Monte monte;public Coop coop;public Life life;public Sound sound;
 public Look look;public string nick="Socio";
 public bool Lobbying{get;private set;}
 Puppet model;Light modelLight;
 readonly List<Vector3> people=new List<Vector3>();
 Layout.Act near;string nearCan;Transform canAt;
 Traffic.Car ride;bool driving;float rideSpeed,rideSteer,saveIn=30;Vector3 chase;
 string note;float noteAge=9;
 public readonly Phone phone=new Phone();Chart chart;bool map;readonly List<Chart.Pin> pins=new List<Chart.Pin>();float pinIn,storyIn,letterAge=99,curtainAge=99,beltAge=9,turn;string curtain="",prize="",target;int belt=-1,storySeen;Mission letter;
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
  sound=gameObject.AddComponent<Sound>();sound.Begin();city=gameObject.AddComponent<City>();city.Build();life=gameObject.AddComponent<Life>();life.Begin(city,player.transform);
  traffic=gameObject.AddComponent<Traffic>();traffic.Begin(city,player.transform);traffic.obstacles.Add(player.transform);traffic.struck=Struck;
  crowd=gameObject.AddComponent<Crowd>();crowd.Begin(city,traffic,player.transform,34);crowd.Attach(sim);
  var sun=RenderSettings.sun;if(!sun)foreach(var l in FindObjectsByType<Light>())if(l.type==LightType.Directional)sun=l;
  weather=gameObject.AddComponent<Weather>();weather.Begin(city,sun,player.eye.transform);
  monte=gameObject.AddComponent<Monte>();monte.Begin(this);
  coop=gameObject.AddComponent<Coop>();coop.Begin(this);
  var cam=player.eye;cam.farClipPlane=700;cam.nearClipPlane=.05f;
  var cull=new float[32];cull[1]=95;cam.layerCullDistances=cull;cam.layerCullSpherical=true;
  chart=new Chart(city.plan);phone.Car=(id,paint)=>{Order(id,paint);phone.Toggle();player.busy=false;};phone.Map=()=>{phone.Toggle();player.busy=false;map=true;};phone.Work=k=>{StartJob((Job)k);phone.Toggle();player.busy=false;};phone.Busy=()=>job!=Job.None;phone.Crew=()=>new List<string>(coop.Names());
  city.Furnish(sim);
  if(SkipLobby||Capture.Enabled){sim.Execute("win 100");street.NewHand();}
  else OpenLobby();
 }
 /// <summary>Toglie quinte, recinto e facciate di fondo che chiudevano il vicolo.</summary>
 void Clean(){
  foreach(var r in FindObjectsByType<MeshRenderer>()){
   var t=r.transform;var p=t.position;
   if(t.name.StartsWith("Front")||Mathf.Abs(p.x)>4.55f&&r.bounds.size.y>.05f&&Mathf.Abs(p.z)<13&&r.bounds.size.x<9||p.z>10.9f&&r.bounds.min.z>10.9f&&t.root.name!="Città viva")r.gameObject.SetActive(false);
  }
  var old=GameObject.Find("Rione 03");if(old){var b=old.GetComponent<BoxCollider>();if(b)b.enabled=false;}
 }
 void Start(){if(Lobbying)PlaceModel();}

 // ---------------------------------------------------------------- lobby
 void OpenLobby(){Lobbying=true;player.busy=true;}
 void PlaceModel(){
  var spot=new Vector3(0,.21f,-46.4f);
  model=new GameObject("Il tuo omino").AddComponent<Puppet>();model.transform.position=spot;model.Build(look);
  modelLight=new GameObject("Luce omino").AddComponent<Light>();modelLight.type=LightType.Point;modelLight.color=new Color(1,.8f,.6f);modelLight.intensity=9;modelLight.range=7;modelLight.transform.position=spot+new Vector3(1.4f,2,1.8f);
 }
 void Launch(){
  PlayerPrefs.SetString("look",look.Pack());PlayerPrefs.SetString("nick",nick);PlayerPrefs.Save();
  Lobbying=false;if(model)Destroy(model.gameObject);if(modelLight)Destroy(modelLight.gameObject);
  player.busy=false;player.eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);storySeen=sim.Story;letter=sim.Current;letterAge=-2.5f;phone.Unread=1;player.Teleport(new Vector3(0,.25f,-46),0);player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;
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
  float dt=Time.deltaTime;noteAge+=dt;letterAge+=dt;curtainAge+=dt;beltAge+=dt;
  if(Lobbying){
   var seen=player.Read();if(seen.held&&seen.pointer.x<Screen.width*.6f)turn-=seen.look.x*.45f;else turn=Mathf.MoveTowardsAngle(turn,Mathf.Sin(Time.time*.4f)*14,dt*9);
   if(model)model.transform.rotation=Quaternion.Euler(0,turn,0);
   // volto e capelli da vicino, il resto a figura intera
   bool close=lobbyPage==0&&tab!=2;float k=1-Mathf.Exp(-5*dt);var shot=lobbyPage==1?new Vector3(1.1f,1.5f,-42.9f):close?new Vector3(-.42f,1.7f,-44.75f):new Vector3(-.92f,1.28f,-43.15f);
   player.eye.transform.position=Vector3.Lerp(player.eye.transform.position,shot,(player.eye.transform.position-shot).sqrMagnitude>9?1:k);player.eye.transform.rotation=Quaternion.Slerp(player.eye.transform.rotation,Quaternion.Euler(close?4:3,lobbyPage==1?188:180,0),k);player.eye.fieldOfView=Mathf.Lerp(player.eye.fieldOfView,close?46:50,k);
   weather.Apply(sim,dt);city.Lights(player.eye.transform.position,dt,sim);Sound.Song("grotta");Sound.Loop("goccia",.4f);return;
  }
  if(!coop.Guest){sim.Tick(dt);Drain();if((saveIn-=Time.unscaledDeltaTime)<0){saveIn=30;Save();}}
  people.Clear();people.Add(player.transform.position);foreach(var w in crowd.people)if(w.body.gameObject.activeSelf&&!w.clerk)people.Add(w.t.position);coop.Positions(people);
  city.Swing(sim,people,dt);weather.Apply(sim,dt);city.Lights(player.eye.transform.position,dt,sim);
  crowd.hurry=1+weather.rain*.35f;
  Tidings(dt);Pins(dt);Errand(dt);Mood(dt);
  if(player.paused)return;
  var input=player.Read();
  if(map){if(input.map||input.escape){map=false;player.busy=driving;}return;}
  if(phone.Open){if(input.phone||input.escape){if(input.phone)phone.Toggle();else phone.Back();if(!phone.Open)player.busy=false;}return;}
  if(input.map&&panel==null&&!player.seated&&!monte.Seated){map=true;player.busy=true;return;}
  if(driving){Drive(input,dt);return;}
  if(panel!=null){if(input.escape)Close();else PanelTick(dt);return;}
  if(player.seated||player.busy||player.Down){near=null;canAt=null;return;}
  if(input.phone){phone.Toggle();player.busy=true;return;}
  if(input.slot>0)Belt(input.slot-1);
  Seek();
  if(!input.use||street.NearTable)return;
  if(canAt){canAt.gameObject.SetActive(false);Sound.Play("moneta",.7f);Send("can");canAt=null;return;}
  if(ride!=null&&Vector3.Distance(ride.root.position,player.transform.position)<3){Enter();return;}
  if(near!=null)Use(near);
 }
 // ---------------------------------------------------------------- missioni, segnalini, oggetti
 void Tidings(float dt){
  if((storyIn-=dt)<0){storyIn=.4f;
   if(!coop.Guest){string cup=sim.Unlock();if(cup!=null){Tell("Traguardo: "+cup);Sound.Play("livello",.7f);}}
   if(sim.Level>levelSeen){if(levelSeen>=0){Sound.Play("livello",.9f);levelAge=0;}levelSeen=sim.Level;}
   if(sim.Trouble!=troubleSeen){troubleSeen=sim.Trouble;if(troubleSeen!=""){troubleAge=0;phone.Unread++;Sound.Play("telefono",.9f);}}
   if(!coop.Guest&&sim.Current!=null&&sim.Current.Met(sim))Send("claim");}
  if(sim.Story==storySeen)return;
  if(sim.Story>storySeen&&storySeen<Tale.Missions.Length){var m=Tale.Missions[storySeen];curtain=m.Title;prize=m.Reward>0?"+"+Ui.Money(m.Reward):"";curtainAge=0;noteAge=9;Sound.Play("missione",.9f);life.Burst(player.transform.position+player.eye.transform.forward*1.6f+Vector3.up*1.3f,26,8);Save();if(sim.Current==null)finaleAge=-4;}
  storySeen=sim.Story;letter=sim.Current;letterAge=-4.2f;if(letter!=null){phone.Unread++;rang=false;}
 }
 int levelSeen=-1;string troubleSeen="";float troubleAge=99,levelAge=99,finaleAge=99;bool rang=true;
 /// <summary>Musica e ambienti secondo il luogo e l'ora.</summary>
 void Mood(float dt){
  troubleAge+=dt;levelAge+=dt;finaleAge+=dt;if(!rang&&letterAge>0){rang=true;Sound.Play("telefono",.8f);}
  var p=driving?ride.root.position:player.transform.position;bool cave=p.z<-40&&Mathf.Abs(p.x)<6,royal=p.z>80&&Mathf.Abs(p.x)<17,hall=sim.Has("fortuna")&&p.x>8&&p.x<28&&p.z>30&&p.z<47,roof=cave||royal||hall||Mathf.Abs(p.x)>5&&p.z>4&&p.z<13.7f||p.z>30.3f&&p.z<43&&p.x<-24;
  Sound.Song(cave?"grotta":royal||hall?"casino":sim.Night?"notte":"giorno");
  Sound.Loop("citta",cave?.04f:roof?.12f:.34f);Sound.Loop("grilli",sim.Night&&!roof?.3f:0);Sound.Loop("goccia",cave?.55f:0);Sound.Loop("sala",royal?.6f:hall&&sim.FortunaOpen?.5f:0);Sound.Loop("folla",Mathf.Clamp01(crowd.Watching/9f)*.55f);
  Sound.Loop("motore",driving?.35f:0);if(driving)Sound.Pitch("motore",.75f+Mathf.Abs(rideSpeed)*.075f);
  Vector3? at=null;bool ring=false;if(job!=Job.None){at=loaded?drop:pick;ring=true;}else foreach(var q in pins)if(q.big&&(q.at-p).sqrMagnitude>36)at=q.at;life.Mark(at,ring);
 }
 public IReadOnlyList<Chart.Pin> Markers=>pins;
 void Pins(float dt){
  if((pinIn-=dt)>0)return;pinIn=.5f;pins.Clear();
  foreach(var p in city.plan.places){
   if(p.id=="alley")continue;bool mine=(p.id=="laundry"||p.id=="fortuna")&&sim.Has(p.id)||p.id=="cave";
   pins.Add(new Chart.Pin{at=new Vector3(p.x,0,p.z),color=mine?Ui.Mint:p.id=="royal"?Ui.Loss:p.id=="laundry"||p.id=="fortuna"?Ui.Gold:sim.ShopOpen(p.id)?Ui.Ivory:new Color(.5f,.5f,.56f),label=p.title});
  }
  if(ride!=null&&!driving)pins.Add(new Chart.Pin{at=ride.root.position,color=new Color32(110,180,240,255),label="La tua auto"});
  if(job!=Job.None)pins.Add(new Chart.Pin{at=loaded?drop:pick,color=new Color32(96,214,232,255),label=loaded?"Consegna":"Ritiro",big=true});
  coop.Pins(pins);if(job!=Job.None)return;string goal=target??sim.Current?.Place;if(string.IsNullOrEmpty(goal))return;
  foreach(var p in city.plan.places)if(p.id==goal){var at=new Vector3(p.x,0,p.z);if(target!=null&&(at-player.transform.position).magnitude<7)target=null;pins.Add(new Chart.Pin{at=at,color=Ui.Gold,label=target!=null?"Destinazione":"Missione",big=true});}
 }
 void Belt(int i){
  belt=i;beltAge=0;if(sim.Held(Sim.Slots[i])==0){Tell(i==5?"Nessuna auto: passa da Auto Sprint o dal Garage sul telefono":Screens.SlotNames[i]+": non ne hai");return;}
  switch(Sim.Slots[i]){
   case "cups":target="alley";Tell("Banco nel vicolo segnato sulla mappa");break;case "coffee":if(Send("drink"))Tell("Un sorso, un respiro. Il sospetto cala.");break;
   case "loot":target="pawn";Tell("Il banco dei pegni è segnato sulla mappa");break;case "key":phone.Toggle();phone.App=4;player.busy=true;break;default:Tell(Screens.SlotNames[i]+": serve per i colpi. Guarda i dettagli sul telefono");break;
  }
 }
 void Struck(Vector3 way,float speed){
  if(player.seated||driving||player.paused||Lobbying)return;if(phone.Open)phone.Toggle();map=false;if(panel!=null){panel=null;}player.busy=false;
  player.Knock(way.normalized*Mathf.Clamp(speed*.85f,2.5f,8)+Vector3.up*.5f);Send("hurt");
 }
 /// <summary>Consegna l'auto sul marciapiede della strada più vicina.</summary>
 void Order(string id,int paint){
  var me=player.transform.position;float best=1e9f;Vector3 at=me,way=Vector3.forward;
  foreach(var l in city.plan.loops)for(int i=0;i+1<l.p.Length;i++){Vector3 a=l.p[i].Pos,d=l.p[i+1].Pos-a;float m=(a-me).sqrMagnitude;if(m<best&&m>16&&d.sqrMagnitude>.2f){best=m;at=a;way=d.normalized;}}
  at+=Vector3.Cross(Vector3.up,way)*3.5f;at.y=City.Ground(at.x,at.z);Deliver(id,at,Quaternion.LookRotation(way).eulerAngles.y,paint);Tell("L'auto è al bordo della strada, segnata sulla mappa");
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
  if(near==null)return null;if(near.place==target)target=null;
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
   case "pawn":return "Banco dei pegni";case "cafe":return "Prendi un caffè da asporto  ·  $3";
   case "cars":return "Scegli un'auto";case "cards":return "Apri il banco  ·  tre carte";
   case "slot":return "Gioca alle slot";case "blackjack":return "Siediti al blackjack";case "roulette":return "Gioca alla roulette";case "baccarat":return "Gioca a baccarat";
  }
  return null;
 }
 void Use(Layout.Act a){
  switch(a.kind){
   case "cards":monte.Sit();break;
   case "bed":if(Send("sleep")){foreach(var c in city.cans)c.gameObject.SetActive(true);Save();Tell(sim.Paper.Title+": "+sim.Paper.Text);}break;
   case "cafe":if(Send("buy coffee"))Tell("Caffè nella borsa: premi 2 per berlo");else Tell(sim.Held("coffee")>=5?"Ne hai già cinque":"Servono $3");break;
   case "backroom":if(sim.Has("backroom"))Show("laundry");break;
   case "fortuna":if(sim.Has("fortuna"))Show("fortuna");break;
   case "market":case "jewel":if(sim.ShopOpen(a.place))Show("shop:"+a.place);else Show("rob:"+a.place);break;
   case "fashion":Show(sim.ShopOpen("fashion")?"fashion":"rob:fashion");break;
   default:Show(a.kind);break;
  }
 }
 // ---------------------------------------------------------------- guida
 public void Deliver(string id,Vector3 at,float yaw,int paint){
  if(ride!=null)Destroy(ride.root.gameObject);
  ride=Traffic.Dress(city,id,transform,Phone.Paint(paint));ride.root.name="Auto personale";
  ride.root.SetPositionAndRotation(at,Quaternion.Euler(0,yaw,0));rideSpeed=0;
  var b=ride.root.gameObject.AddComponent<BoxCollider>();b.center=Vector3.up*.75f;b.size=new Vector3(1.8f,1.4f,ride.length);ride.root.gameObject.layer=1;traffic.ride=null;
 }
 void Enter(){driving=true;traffic.ride=ride.root;player.busy=player.driving=true;player.GetComponent<CharacterController>().enabled=false;chase=player.eye.transform.position;}
 void Leave(){
  driving=false;rideSpeed=0;traffic.ride=null;var p=ride.root.position-ride.root.right*1.9f;p.y=City.Ground(p.x,p.z)+.1f;
  if(Physics.CheckCapsule(p+Vector3.up*.4f,p+Vector3.up*1.5f,.28f,1))p=ride.root.position+ride.root.right*1.9f;
  player.busy=player.driving=false;player.Teleport(p,ride.root.eulerAngles.y);
  player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;
 }
 void Drive(Controls input,float dt){
  if((input.use||input.escape)&&Mathf.Abs(rideSpeed)<2.5f){Leave();return;}
  float top=(ride.model=="CarSport"?24:ride.model=="CarClassic"?18:14)*(1+.08f*sim.Rank("volante")),wish=input.move.y>0?top:input.move.y<0?-5:0;
  rideSpeed=Mathf.MoveTowards(rideSpeed,input.jump?0:wish,dt*(input.move.y==0?4:rideSpeed*wish<0?16:top*.42f));
  rideSteer=Mathf.MoveTowards(rideSteer,input.move.x,dt*4);
  var t=ride.root;float turn=rideSteer*Mathf.Clamp(rideSpeed/5,-1,1)*Mathf.Lerp(88,46,Mathf.Abs(rideSpeed)/top)*dt;
  t.Rotate(0,turn,0);
  float move=rideSpeed*dt;var dir=t.forward*Mathf.Sign(move);
  if(Mathf.Abs(move)>0&&Physics.BoxCast(t.position+Vector3.up*.9f,new Vector3(.82f,.45f,ride.length*.42f),dir,out var hit,t.rotation,Mathf.Abs(move)+.25f,1,QueryTriggerInteraction.Ignore)){if(Mathf.Abs(rideSpeed)>5)Sound.Play("urto",.7f);move=0;rideSpeed*=-.16f;}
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
