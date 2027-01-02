using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Regia della città: simulazione comune, mondo, interazioni, guida, salvataggio e rete.</summary>
[DefaultExecutionOrder(-20)]
public partial class Town:MonoBehaviour {
 /// <summary>Salta la schermata iniziale: usato da test e catture.</summary>
 public static bool SkipLobby;
 public Sim sim=new Sim(System.Environment.TickCount);
 /// <summary>Nel Palace le finestre stanno solo davanti: lontano da lì la città dietro i muri non si disegna.</summary>
 void Walls(){
  if(Arriving)return;var cam=player.eye;float near=City.Walled(cam.transform.position,cam.transform.forward,out bool back)?32:95,wide=back?32:0;var cull=cam.layerCullDistances;if(cull[1]==near&&cull[City.Wide]==wide)return;cull[1]=near;cull[City.Wide]=wide;cam.layerCullDistances=cull;
 }
 public City city;public Street street;public Walker player;public Crowd crowd;public Traffic traffic;public Weather weather;Aria aria;public Coop coop;public Life life;public Sound sound;public Voce voce;
 public Look look;public string nick="Socio";
 public bool Lobbying{get;private set;}
 Puppet model;Light modelLight;
 readonly List<Vector3> people=new List<Vector3>();
 Layout.Act near;string nearCan;Transform canAt;
 Traffic.Car ride;bool driving;float rideSpeed,rideSteer,saveIn=30;Vector3 chase;
 public readonly Phone phone=new Phone();Chart chart;bool map;readonly List<Chart.Pin> pins=new List<Chart.Pin>();float pinIn,storyIn,beltAge=0,turn;string target;int belt=-1,storySeen;Mission letter;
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
  street=s;player=s.player;s.town=this;sim.Who=Pid;
  look=Look.Unpack(PlayerPrefs.GetString("look",Look.Fresh.Pack()));nick=PlayerPrefs.GetString("nick","Socio");
  Clean();
  sound=gameObject.AddComponent<Sound>();sound.Begin();Lingua.Begin();Ui.tick=()=>Sound.Play("tasto",.3f);city=gameObject.AddComponent<City>();city.Build();Lingua.Changed=city.Signs;
  foreach(var t in FindObjectsByType<Transform>()){if(t.parent)continue;if(t.name=="Lamp")city.Adopt(t);else if(t.name=="Ambra"){var l=t.GetComponent<Light>();if(l)city.Adopt(l);}}
  life=gameObject.AddComponent<Life>();life.Begin(city,player.transform);player.landed=v=>life.Puff(player.transform.position,v>7?9:6,v>7?.2f:.14f);
  traffic=gameObject.AddComponent<Traffic>();traffic.Begin(city,player.transform);traffic.obstacles.Add(player.transform);traffic.struck=Struck;
  crowd=gameObject.AddComponent<Crowd>();crowd.Begin(city,traffic,player.transform,34);crowd.Attach(sim);
  var sun=RenderSettings.sun;if(!sun)foreach(var l in FindObjectsByType<Light>())if(l.type==LightType.Directional)sun=l;
  weather=gameObject.AddComponent<Weather>();weather.Begin(city,sun,player.eye.transform);aria=gameObject.AddComponent<Aria>();aria.Begin(city,weather,player.eye.transform);
  Catalogue();RaiseFair();
  coop=gameObject.AddComponent<Coop>();coop.Begin(this);voce=gameObject.AddComponent<Voce>();voce.Begin(this);Diario.Where=Place1;
  chores=new System.Action<float>[]{Together,Tidings,Pins,Errand,_=>Collector(),Trail,Explore,Happen,Foes,Mood,Routes,_=>Cargo(),Sparring,Smoke,Kickabout,Evenings,Baron,Thugs,Heralds,_=>Lessons2(),Lessons,Acts,Piazza,Quartiere,Lanci,Pienone,Balloon};tripsOf=new int[chores.Length];crowd.Eyes=l=>coop.Positions(l);
  var cam=player.eye;cam.farClipPlane=700;cam.nearClipPlane=.05f;
  var cull=new float[32];cull[1]=95;cull[City.Indoor]=City.HallFar;cam.layerCullDistances=cull;cam.layerCullSpherical=true;
  chart=new Chart();var disc=Resources.Load<Shader>("MapDisc");if(disc&&disc.isSupported)chart.Lens=new Material(disc);floor=gameObject.AddComponent<Floor>();floor.Begin(this);phone.Car=(id,paint)=>{Order(id,paint);phone.Toggle();player.busy=false;};phone.Map=()=>{phone.Toggle();player.busy=false;map=true;};phone.Work=k=>{StartJob(Job.Taxi);phone.Toggle();player.busy=false;};phone.Meet=o=>{way=o.Kind=="tavolo"?new Vector3(Spot(sim.TableAt?.Id??"laundry").x,0,Spot(sim.TableAt?.Id??"laundry").z):SpotOf(o.Who);pinIn=0;Tell("Segnato sulla mappa");};phone.Busy=()=>job!=Job.None;phone.Crew=()=>new List<string>(coop.Names());phone.Invite=(a,b,c1,d)=>{if(coop.Guest)return;if(!coop.Hosting){if(Ui.Button(a+6,b+180,c1-12,46,"Apri la partita agli amici",true,Ui.Mint,16))coop.Host();}else Invites(a,b,c1,d);};
  city.Furnish(sim);
  if(SkipLobby||Capture.Enabled){if(Capture.Enabled){sim.Execute("win 500");}sim.Execute("win 100");street.NewHand();}
  else OpenLobby();
 }
 /// <summary>Toglie quinte, recinto e facciate di fondo che chiudevano il vicolo.</summary>
 void Clean(){
  foreach(var r in FindObjectsByType<MeshRenderer>()){
   var t=r.transform;var p=t.position;
   if(t.name.StartsWith("Front")||Mathf.Abs(p.x)>4.55f&&r.bounds.size.y>.05f&&Mathf.Abs(p.z)<13&&r.bounds.size.x<9||p.z>10.9f&&r.bounds.min.z>10.9f&&t.root.name!="Città viva")r.gameObject.SetActive(false);
  }
  // alberi spigolosi e staccionata del primo prototipo: la città nuova ha i suoi
  var old=GameObject.Find("Rione 03");if(old)old.SetActive(false);
 }
 void Start(){if(Lobbying)PlaceModel();}

 // ---------------------------------------------------------------- lobby
 void OpenLobby(){Lobbying=true;player.busy=true;Screens.DoorReset();if(PlayerPrefs.HasKey("look"))lobbyPage=1;Sign();}
 void PlaceModel(){
  var spot=new Vector3(0,.21f,-46.4f);
  model=new GameObject("Il tuo omino").AddComponent<Puppet>();model.mine=true;model.transform.position=spot;model.Build(look);
  modelLight=new GameObject("Luce omino").AddComponent<Light>();modelLight.type=LightType.Point;modelLight.color=new Color(1,.8f,.6f);modelLight.intensity=9;modelLight.range=7;modelLight.transform.position=spot+new Vector3(1.4f,2,1.8f);
 }
 void Launch(){
  LabReset();
  PlayerPrefs.SetString("look",look.Pack());PlayerPrefs.SetString("nick",nick);PlayerPrefs.Save();
  Lobbying=false;if(model)Destroy(model.gameObject);if(modelLight)Destroy(modelLight.gameObject);
  player.busy=false;player.eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);storySeen=sim.Story;letter=sim.Current;alerts.Clear();shownNow=null;if(letter!=null&&sim.Story>0)Call(letter.Who,letter.Text);Curtains();phone.Unread=1;phone.Archive(sim);player.Teleport(new Vector3(0,.25f,-46),0);player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;
  if(Dev.On&&!coop.Guest)Send("dev soldi");city.Furnish(sim);street.NewHand();Tell(sim.Earned>0?"Bentornati nella caverna.":"Parti da zero. Diventi il banco.");FlyIn();
 }
 /// <summary>La partita aperta adesso: chi entra da un amico riceve la stessa etichetta e ne tiene una copia.</summary>
 public World world;
 public bool Play(World w,bool host){
  if(w==null||!Worlds.Open(w,t=>sim.Load(t))){Tell("Questa partita non si apre");return false;}
  world=w;sim.Adopt();sim.Share(w.Online);sim.Roll(new string[0]);LoadHealth(false);if(w.Online&&host)coop.Host();Launch();return true;
 }
 public void Fresh(string name,bool online){world=new World{Id=Worlds.NewId(),Name=Worlds.Tidy(name)==""?(online?"La banda":"Partita di "+nick):Worlds.Tidy(name),Online=online};sim.Share(online);LoadHealth(true);if(online)coop.Host();Launch();Save();}
 public void Save(){
  if(Lobbying||SkipLobby||Capture.Enabled||world==null||coop&&coop.Guest&&!coop.Ready)return;world.Day=sim.Day;world.Cash=sim.Bank;Worlds.Write(world,sim.Save());
 }
 void OnApplicationQuit()=>Save();

 // ---------------------------------------------------------------- stato comune
 /// <summary>Esegue in locale o inoltra all'host.</summary>
 public bool Send(string command){
  if(coop&&coop.Guest){coop.Command(command);return true;}
  bool ok=sim.Execute(command);if(ok)city.Furnish(sim);Drain();return ok;
 }
 /// <summary>Comando arrivato da un altro giocatore: agisce con le sue tasche, non con quelle di chi ospita.</summary>
 public bool SendAs(string key,string command){string mine=sim.Who;sim.Who=key;bool ok=sim.Execute(command);sim.Who=mine;if(ok)city.Furnish(sim);Drain();return ok;}
 public void Drain(){string s;while((s=sim.Notice(out string to))!=null){if(to==null||to==sim.Who)Tell(s);if(!coop)continue;if(to==null)coop.Announce(s);else if(to!=sim.Who)coop.Whisper(to,s);}}
 /// <summary>Invito accettato: si entra nella partita dell'amico, da qualunque schermata.</summary>
 public void Joined(){if(Lobbying){lobbyPage=1;return;}Save();Tell("Invito accettato: raggiungi la partita del tuo amico");}
 public void Synced(){city.Furnish(sim);}

 void Update(){
  float dt=Time.deltaTime;beltAge+=dt;
  if(leaving1){GoToMenu();return;}
  if(SiglaTick(dt))return;
  if(Lobbying){
   var seen=player.Read();if(seen.held&&seen.pointer.x<Screen.width*.6f)turn-=seen.look.x*.45f;else turn=Mathf.MoveTowardsAngle(turn,Mathf.Sin(Time.time*.4f)*14,dt*9);
   if(model)model.transform.rotation=Quaternion.Euler(0,turn,0);
   // volto e capelli da vicino, il resto a figura intera
   // figura intera, volto, busto oppure scarpe: segue ciò che si sta scegliendo
   int aim=lobbyPage==0?Screens.Focus:-1;float k=1-Mathf.Exp(-5*dt);var shot=aim switch{-1=>new Vector3(1.1f,1.5f,-42.9f),1=>new Vector3(-.46f,1.72f,-44.7f),2=>new Vector3(-.58f,1.42f,-44.35f),3=>new Vector3(-.42f,.88f,-45.05f),_=>new Vector3(-1.02f,1.28f,-43.15f)};
   player.eye.transform.position=Vector3.Lerp(player.eye.transform.position,shot,(player.eye.transform.position-shot).sqrMagnitude>9?1:k);player.eye.transform.rotation=Quaternion.Slerp(player.eye.transform.rotation,Quaternion.Euler(aim==3?25:aim==1?4:3,aim<0?188:180,0),k);player.eye.fieldOfView=Mathf.Lerp(player.eye.fieldOfView,aim>0?46:50,k);
   weather.Apply(sim,dt);city.Lights(player.eye.transform.position,dt,sim);Sound.Song("tema");Sound.Loop("goccia",0);return;
  }
  if(!coop.Guest&&(arrival<0||sim.Shared)){sim.Tick(dt);Drain();}if((saveIn-=Time.unscaledDeltaTime)<0){saveIn=30;Save();}
  people.Clear();people.Add(player.transform.position);foreach(var w in crowd.people)if(w.body.gameObject.activeSelf&&!w.clerk)people.Add(w.t.position);coop.Positions(people);
  city.Swing(sim,people,dt);weather.Apply(sim,dt);city.Lights(player.eye.transform.position,dt,sim);Walls();
  crowd.hurry=1+weather.rain*.35f;
  Chores(dt);Laboratory(dt);DoorTick(dt);KnockTick(dt);
  if(player.transform.position.y<-1.1f){Drowned();return;}
  player.pointing=map||phone.Open||lockShop!=null;Reel();
  if(arrival>=0){ArrivalTick(player.Read());return;}
  if(player.paused)return;
  var input=player.Read();Absent(input);DevTick(input,dt);if(party>0)party-=dt;if((layIn-=dt)<0){layIn=.4f;street.Lay(coop.Desks,coop.Desk,coop.Crew);}
  Honours(input,dt);if(honorAge<20&&chat1==null)return;Faint(dt);if(NapTick(input,dt)||PerchTick(input,dt))return;SnackTick(dt);life.Launder(sim.Minute,sim.ShopOpen("laundry"));
  if(game!=null){GameTick(input,dt);return;}if(ponging){PongTick(input,dt);return;}if(arcade){ArcadeTick(input,dt);return;}if(fair!=null){FairTick(input,dt);return;}
  Plates(input);if(plate1)return;if(Intro(input))return;if(TalkTick(input,dt))return;if(DanceTick(input,dt))return;if(HeistTick(input,dt))return;
  if(reel.Count>0&&reel.Peek().kind==3){if(reelAge>.5f&&(input.use||input.escape||input.jump)){reel.Dequeue();reelAge=0;Sound.Play("carta",.6f);}return;}
  if(map){if(input.map||input.escape){map=false;player.busy=driving;}return;}
  if(phone.Open){if(input.phone||input.escape){if(input.phone)phone.Toggle();else phone.Back();if(!phone.Open)player.busy=false;}return;}
  if(input.map&&panel==null&&!player.seated){map=true;player.busy=true;return;}
  if(driving){Drive(input,dt);return;}
  if(panel!=null){if(input.escape){Close();}else PanelTick(dt);return;}
  if(player.seated||player.busy||player.Down){near=null;canAt=null;return;}if(PlaceTick(input,dt))return;if(!Tossing(input,dt))Boxing(input,dt);
  if(input.phone&&!sim.HasPhone)Tell("Niente telefono, per ora: quello dello zio è al banco dei pegni");
  else if(input.phone){phone.Skin=Look.Tone(Look.Skins[look.skin]);phone.Sleeve=Look.Tone(Look.Tops[look.top]);phone.Toggle();player.busy=true;return;}
  if(input.view){Third=!Third;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;Tell(Third?"Terza persona  ·  V per tornare":"Prima persona");}
  if(input.slot>0&&sim.Raid==null)Belt(input.slot-1);
  Seek();Reach(player.transform.position,player.eye.transform);if(input.fire&&liftCmd!=null){Lift1();return;}
  if(!input.use||street.NearTable)return;
  if(canAt){canAt.gameObject.SetActive(false);Sound.Play("moneta",.7f);Send("can "+City.Worth(canAt.name));canAt=null;return;}
  if(ride!=null&&Vector3.Distance(ride.root.position,player.transform.position)<3&&(near==null||near.kind!="fix")){Enter();return;}
  if(hot!=null){hot();return;}if(near!=null)Use(near);else if(thing!=null&&(ClosedDoor() is var shut&&(shut==null||!Offers(shut))))UseThing();
 }
 // ---------------------------------------------------------------- missioni, segnalini, oggetti
 void Tidings(float dt){
  if((storyIn-=dt)<0){storyIn=.4f;
   if(!coop.Guest){string cup=sim.Unlock();if(cup!=null){coop.steam?.Award(cup);News("Traguardo",cup,null,Ui.Gold,"trophy",3.4f);Sound.Play("livello",.7f);}}
   if(sim.Trouble!=troubleSeen){troubleSeen=sim.Trouble;if(troubleSeen!=""){phone.Unread++;if(sim.Pending!=null)Call(sim.Pending.Who,sim.Pending.Title+". "+sim.Pending.Text);}}
   if(!coop.Guest&&sim.Current!=null&&sim.Current.Met(sim))Send("claim");if(!coop.Guest)foreach(var (i,q) in sim.Extra())if(q.Met(sim)&&Send("side "+i)){Sound.Play("missione",.6f);break;}}
  if(sim.Story==storySeen)return;
  if(sim.Story>storySeen&&storySeen<Tale.Missions.Length){var m=Tale.Missions[storySeen];News("Missione compiuta",m.Title,m.Reward>0?"+"+Ui.Money(sim.Prize(m.Reward)):null,Ui.Mint,"trophy");Sound.Play("missione",.8f);Save();}
  storySeen=sim.Story;letter=sim.Current;if(letter!=null){phone.Unread++;Call(letter.Who,letter.Text);}
 }
 Venue hallNow;public Venue HallNow=>hallNow;Vector3? way;System.Action hot;string hotText;
 string troubleSeen="";float finaleAge=99;
 /// <summary>Musica e ambienti secondo il luogo e l'ora.</summary>
 void Mood(float dt){
  finaleAge+=dt;
  var p=Here;bool cave=p.z<-40&&Mathf.Abs(p.x)<6||InLab,royal=p.z>80&&p.z<101&&Mathf.Abs(p.x)<17;hallNow=Inside(p);bool hall=hallNow!=null&&sim.Has(hallNow.Id),roof=cave||royal||Under(p)||hallNow!=null||p.x>-36&&p.x<36&&Mathf.Abs(p.x)>5&&p.z>4&&p.z<13.7f;
  Sound.Song(Raiding||cops.Count>0||sim.Raid!=null?"fuga":plate1?"tema":cave?"grotta":hallNow?.Id=="club"&&city.disco&&city.disco.Live&&(city.disco.transform.position-p).sqrMagnitude<17*17?"disco":hallNow?.Id=="palace"&&city.palco&&city.palco.Live?"disco":party>0||royal||hall&&sim.Back(hallNow)?"casino":sim.Night?"notte":"giorno");
  Sound.Loop("citta",cave?.02f:roof?.06f:.16f);Sound.Loop("grilli",sim.Night&&!roof?.3f:0);Sound.Loop("goccia",cave?.55f:0);Sound.Loop("sala",royal?.6f:hall&&sim.Guests(hallNow)>0?.5f:0);Sound.Loop("folla",Mathf.Clamp01(crowd.Watching/9f)*.55f);
  aria.Blow(sim,roof||Sheltered(p),dt);Around(dt,p,roof);
  Sound.Loop("motore",driving&&ride.model!="Skateboard"?ride.model=="Scooter"?.24f:.35f:0);if(driving)Sound.Pitch("motore",(ride.model=="Scooter"?1.25f:.75f)+Mathf.Abs(rideSpeed)*.075f);
  Vector3? at=null;bool ring=false;if(job!=Job.None){at=loaded?drop:pick;ring=true;}else foreach(var q in pins)if(q.big&&(q.at-p).sqrMagnitude>36)at=q.at;if(at==null&&cave&&bedHint.HasValue)at=bedHint;if(lessonAt.HasValue&&job==Job.None&&sim.Raid==null)life.Point(lessonAt.Value);else life.Mark(at,ring);
 }
 Vector3? FlowerAt(){Vector3? best=null;foreach(var i in city.plan.items)if(i.m=="StallFlower"){var q=new Vector3(i.x,0,i.z);if(best==null||(q-Here).sqrMagnitude<(best.Value-Here).sqrMagnitude)best=q;}return best;}
 public IReadOnlyList<Chart.Pin> Markers=>pins;
 Navigatore nav;
 /// <summary>La strada fino al punto che si è segnato. Solo per quello: le missioni hanno già la loro freccia.</summary>
 Navigatore Route1(){if(!way.HasValue){nav?.Clear();return null;}nav??=new Navigatore(city.plan);if(Event.current.type==EventType.Repaint)nav.Follow(OnMap(Here),way.Value,driving&&ride!=null&&ride.model!="Skateboard",Time.unscaledTime);return nav;}
 void Pins(float dt){
  if((pinIn-=dt)>0)return;pinIn=.5f;pins.Clear();
  foreach(var p in city.plan.places){
   if(System.Array.IndexOf(townIds,p.id)>=0)continue;var v=Venues.Find(p.id);bool mine=p.id=="cave"||v!=null&&sim.Has(v.Id);
   string icon=p.id switch{"cave"=>"m_casa","alley"=>"m_bicchieri","royal"=>"m_dadi","depot"=>"m_cassa","cars"=>"m_auto","cafe"=>"m_tazza","pawn"=>"m_dollaro","market"=>"m_carrello","fashion"=>"m_maglia","jewel"=>"m_gemma","osteria"=>"m_bottiglia","lotto"=>"m_biglietto","robi"=>"m_lampada","farmacia"=>"m_croce","barber"=>"m_forbici","laundry"=>"m_lavatrice","garage"=>"m_chiave","pizzeria"=>"m_pizza","gym"=>"m_guantone","club"=>"m_luna","palace"=>"m_corona",_=>null};
   pins.Add(new Chart.Pin{at=new Vector3(p.x,0,p.z),icon=icon,rank=1,color=mine?(Color)new Color32(38,166,98,255):p.id=="royal"?(Color)new Color32(214,62,62,255):v!=null?(Color)new Color32(232,158,30,255):!sim.ShopOpen(p.id)?new Color(.45f,.45f,.52f):p.id=="alley"?(Color)new Color32(140,84,200,255):(Color)new Color32(66,122,214,255),label=p.title});
  }
  foreach(var f in city.plan.finds)if(sim.Done("f_"+f.id)>0)pins.Add(new Chart.Pin{at=f.Pos,icon="m_lampada",rank=1,color=new Color32(214,105,42,255),label=Tale.Finds[f.id].name});
  foreach(var a in city.plan.acts)if(a.kind=="bus")pins.Add(new Chart.Pin{at=a.Pos,icon="m_autobus",rank=1,color=new Color32(40,160,180,255),label="Fermata del bus"});
  if(sim.Shared)foreach(var a in city.plan.acts)if(a.kind=="atm")pins.Add(new Chart.Pin{at=a.Pos,icon="m_banca",rank=2,color=new Color32(24,132,96,255),label="Sportello  ·  conto comune"});
  LabPins();Sides1();
  foreach(var v0 in sim.Mine)if(sim.Hired(v0,"Manager")==0&&FullIn(v0)>0){var gate=city.plan.rears==null?null:System.Array.Find(city.plan.rears,r=>r.place==v0.Id);var home=Spot(v0.Id);pins.Add(new Chart.Pin{at=gate!=null?new Vector3(gate.x,0,gate.z):new Vector3(home.x,0,home.z),icon="m_dollaro",rank=2,color=new Color32(38,166,98,255),label="Macchine piene  ·  "+Ui.Money(sim.Till(v0))});}
  if(ride!=null&&!driving)pins.Add(new Chart.Pin{at=ride.root.position,icon=ride.model=="Scooter"?"m_scooter":ride.model=="Van"?"m_furgone":"m_auto",rank=2,color=new Color32(110,180,240,255),label="Il tuo mezzo"});
  if(job!=Job.None)pins.Add(new Chart.Pin{at=loaded?drop:pick,icon="",color=new Color32(96,214,232,255),label=loaded?"Destinazione del cliente":"Il cliente ti aspetta",big=true});
  if(baronStage>=0&&sim.Done("baron"+baronStage)==0)pins.Add(new Chart.Pin{at=baronAt,letter="B",rank=2,color=new Color32(124,62,84,255),label="Il Barone vi aspetta"});
  if(sim.DebtDue)pins.Add(new Chart.Pin{at=TanoAt,icon="m_pugno",rank=2,color=Ui.Loss,label="Tano: la rata del Barone"});
foreach(var o in sim.Invites)if(o.State==1||o.State==2||o.State==4){var b=People.Who(o.Who);if(o.Kind=="tavolo"){var v1=sim.TableAt;if(v1==null)continue;var q1=Spot(v1.Id);pins.Add(new Chart.Pin{at=new Vector3(q1.x,0,q1.z),letter=b.Name.Substring(0,1).ToUpperInvariant(),icon="m_dadi",rank=2,color=new Color32(236,120,150,255),label="Tavolo per "+b.Name+"  ·  "+Sim.Hourly(o.From)});continue;}pins.Add(new Chart.Pin{at=SpotOf(o.Who),letter=b.Name.Substring(0,1).ToUpperInvariant(),icon=o.State==4?"m_dollaro":"m_bicchieri",rank=2,color=o.State==4?Ui.Amber:sim.Now>=o.From?new Color32(236,120,150,255):new Color32(150,110,130,255),label=b.Name+"  ·  "+(o.State==4?"ti deve "+Ui.Money(o.Pay):sim.Now<o.From?"dalle "+Sim.Hourly(o.From):"fino alle "+Sim.Hourly(o.To))});}
  if(sim.Plot!=""){var at0=sim.Plot=="champagne"?Where("@duello"):sim.Plot=="soffiata"?FlowerAt():ThugAt();if(at0.HasValue)pins.Add(new Chart.Pin{at=at0.Value,icon="m_pugno",rank=2,color=new Color32(150,70,110,255),label="Il Barone: "+Sim.Schemes[sim.Plot].name.ToLowerInvariant()});}
  coop.Pins(pins);if(job!=Job.None)return;if(sim.Raid!=null||sim.Brawl!=""){var q=Spot(sim.Raid!=null?sim.Raid.Venue:sim.Brawl);pins.Add(new Chart.Pin{at=new Vector3(q.x,0,q.z),icon=sim.Raid!=null?"m_distintivo":"m_pugno",color=Ui.Loss,label=sim.Raid!=null?"Polizia!":"Cliente molesto",big=true});return;}
  if(way.HasValue){if((way.Value-OnMap(Here)).sqrMagnitude<90)way=null;else{pins.Add(new Chart.Pin{at=way.Value,icon="",color=new Color32(96,214,232,255),label="Destinazione",big=true});return;}}
  string goal=target??sim.Current?.Place;if(string.IsNullOrEmpty(goal))return;
  if(goal[0]=='@'){var a=Where(goal);if(a!=null)pins.Add(new Chart.Pin{at=a.Value,color=Ui.Gold,label="Missione",big=true});return;}
  foreach(var p in city.plan.places)if(p.id==goal){var at=new Vector3(p.x,0,p.z);if(target!=null&&(at-player.transform.position).magnitude<7)target=null;pins.Add(new Chart.Pin{at=at,icon=target!=null?"":null,color=Ui.Gold,label=target!=null?"Destinazione":"Missione",big=true});}
 }
 void Belt(int i){
  var own=sim.Belt;if(i<0||i>=own.Count)return;string id=own[i];if(id==Sim.More){sim.BeltPage++;belt=-1;beltAge=0;Stow();Sound.Play("tocco",.5f);return;}belt=i;beltAge=0;if(Sim.Toss.ContainsKey(id)){Arm(id);return;}Stow();if(Sim.Food.Contains(id)){Eat(id);return;}
  switch(id){
   case "cups":Present(id);Tell("Avvicinati a un passante e proponi una mano: il cartone fa da banco");break;case "kit":Medikit();break;
   case "loot":Present(id);target="pawn";Tell("Il banco dei pegni è segnato sulla mappa");break;case "skate":Board();break;case "stampante":case "coloratrice":case "scaffale":case "banchetto":Unwrap(id);break;case "bobina":Tell("Lasciala su uno scaffale del magazzino, o mettila nella stampante: premi E");break;case "vuota":Tell("Lasciala su uno scaffale del magazzino, o riempila lì: premi E");break;case "key":if(sim.HasPhone){phone.Toggle();phone.App=3;player.busy=true;}break;case "fiches":Present(id);Tell("Nella valigetta: "+sim.Carried+" fiches. Vai da un croupier e premi E");break;case "scarti":Present(id);Tell("Si buttano nel cassone verde, sul molo");break;default:Present(id);Tell(Screens.ItemName(id)+": serve per i colpi. Guarda i dettagli sul telefono");break;
  }
 }
 void Struck(Vector3 way,float speed){
  if(player.seated||driving||player.paused||Lobbying)return;if(phone.Open)phone.Toggle();map=false;if(panel!=null){panel=null;}player.busy=false;
  player.Jolt(2.4f);life.Puff(player.transform.position+Vector3.up*.5f,10,.24f,2.2f);player.Knock(way.normalized*Mathf.Clamp(speed*.85f,2.5f,8)+Vector3.up*.5f);Send("bump");
  downText="Ti hanno investito";downTip="Guarda a destra, a sinistra e ancora a destra";health=Vigor.Clamp(health-Vigor.Crash(speed));healthAge=0;calmFor=0;ouch=1;PlayerPrefs.SetFloat("vita",health);if(health<=0)Floored("Ti hanno investito","Si spengono le luci…");
 }
 /// <summary>Consegna l'auto sul marciapiede della strada più vicina.</summary>
 void Order(string id,int paint){
  var me=player.transform.position;float best=1e9f;Vector3 at=me,way=Vector3.forward;
  foreach(var l in city.plan.loops)for(int i=0;i+1<l.p.Length;i++){Vector3 a=l.p[i].Pos,d=l.p[i+1].Pos-a;float m=(a-me).sqrMagnitude;if(m<best&&m>16&&d.sqrMagnitude>.2f){best=m;at=a;way=d.normalized;}}
  at+=Vector3.Cross(Vector3.up,way)*3.5f;at.y=City.Ground(at.x,at.z);Deliver(id,at,Quaternion.LookRotation(way).eulerAngles.y,paint);Tell(id=="Van"?"Furgone al bordo della strada":id=="Apetta"?"Apetta al bordo della strada, frutta compresa":id=="Scooter"?"Motorino al bordo della strada":"L'auto è al bordo della strada, segnata sulla mappa");
 }
 void Seek(){
  var p=player.transform.position;var eye=player.eye.transform;near=null;canAt=null;float best=9;
  foreach(var a in city.plan.acts){if(Dormant(a))continue;
   var d=a.Pos-p;d.y=0;float m=d.magnitude;
   if(m<a.reach&&m<best&&Vector3.Dot(eye.forward,(a.Pos-(p+Vector3.up*1.6f)).normalized)>.35f){best=m;near=a;}
  }
  // azioni che nascono dallo stato: ubriachi e tavoli senza croupier
  hot=null;hotText=null;if(LabSeek(p,eye))return;
  if(sim.Brawl!=""&&(floor.Drunk-p).sqrMagnitude<9&&Inside(p)?.Id==sim.Brawl){hotText="Butta fuori il cliente molesto";hot=()=>{Send("bounce "+sim.Brawl);Sound.Play("urto",.7f);Sound.Play("esulta",.6f);floor.Refresh();};}
  else if(hallNow!=null&&sim.BackOpen(hallNow)&&sim.Raid==null){foreach(var (nth,at,staffed,kind) in TablesBy(p,eye)){if(staffed){if(FeedSeek(nth,at,p))break;continue;}string k=kind;var q=at;hotText=Booked!=null?"Dai le carte a "+People.Who(Booked.Who).Name+" e i suoi":"Fai il croupier  ·  "+Venues.Goods[kind].Name;hot=()=>Deal(k,q);break;}
   if(hotText==null&&sim.Carried>0&&close1.Count>0&&close1[0].staffed){int full=sim.Chips(hallNow,sim.Desks(hallNow).ElementAtOrDefault(close1[0].nth).unit);hotText="Il tavolo è già pieno  ·  ne ha "+full;hot=()=>Tell("A un tavolo ne stanno "+Sim.Tray);}}
  if(Raiding){near=null;Loot(p,eye);return;}Dun(p);
  float close=2.6f;foreach(var c in city.cans)if(c.gameObject.activeSelf&&(c.position-p).sqrMagnitude<close){close=(c.position-p).sqrMagnitude;canAt=c;}
  Audience1(p,eye);Company(p,eye);Bouncer(p,eye);Decoy(p,Time.deltaTime);Meddle(p,eye);Cone(p,eye);Hawk(p,eye);Greet1(p,eye);Feast1(p,eye);Waiting(p,eye);QuaySeek(p,eye);Reopen1();
 }
 /// <summary>Punti che adesso non servono: non devono rubare il tasto E a quello che c'è vicino.</summary>
 bool Dormant(Layout.Act a)=>a.kind switch{"atm"=>!sim.Shared,"dock"=>!sim.Has(a.place)||!sim.Has("Van")&&sim.Crates(a.place)==0,"bed"=>Lone(a),_=>false};
 string Prompt(){
  if(Perched||nap>=0||fair!=null||ponging||arcade)return null;if(placing!=null)return placeOk?"Posa qui  ·  "+Screens.ItemName(placing):"Qui non ci sta";
  if(canAt)return (canAt.name switch{"CanBent"=>"Raccogli la lattina piegata","CanFlat"=>"Raccogli la lattina schiacciata","Cicca"=>"Raccogli la sigaretta","Pacchetto"=>"Raccogli il pacchetto",_=>"Raccogli la lattina"})+"  ·  $"+City.Worth(canAt.name);
  if(ride!=null&&Vector3.Distance(ride.root.position,player.transform.position)<3&&(near==null||near.kind!="fix"))return ride.model=="Scooter"?"Sali sul motorino":ride.model=="Van"?"Sali sul furgone":"Sali in auto";if(hotText!=null)return hotText;
  if(near==null){var shut=ClosedDoor();if(shut!=null&&Offers(shut))return null;return ThingText();}if(near.place==target)target=null;
  bool open=sim.ShopOpen(near.place);
  switch(near.kind){
   case "bed":return Lone(near)?null:sim.Night||sim.Minute>=17*60||sim.Minute<7*60?"Dormi fino alle 7":"Letto  ·  si dorme dalle 17";
   case "desk":return "Migliora la caverna";
   case "venue":{var v=Venues.Find(near.place);return !sim.Has(v.Id)?"Compra: "+v.Name:"Gestisci: "+v.Name;}
   case "atm":return sim.Shared?"Sportello  ·  versa o preleva":null;case "fix":return FixText();case "ring":return RingText();
   case "dock":return !sim.Has(near.place)?null:sim.Has("Van")||sim.Crates(near.place)>0?"Carico e scarico":null;case "depot":return "Magazzino all'ingrosso";case "bus":return "Prendi l'autobus  ·  $5";
   case "market":return open?"Minimarket  ·  cassa":"Svaligia il minimarket";case "osteria":return open?"Osteria  ·  ordina":null;case "lotto":return open?"Lotto e tabacchi":null;case "robi":return open?"Robivecchi  ·  curiosa":null;case "farmacia":return open?"Farmacia  ·  banco":null;case "barber":return open?"Siediti dal barbiere":null;
   case "jewel":return open?"Gioielleria  ·  vetrina":"Svaligia la gioielleria";
   case "fashion":return open?"Vestiti":"Svaligia il negozio";
   case "pawn":return "Banco dei pegni";case "cafe":return "Caffè Luna  ·  ordina";
   case "cars":return "Scegli un mezzo";case "ferris":return Uses.All["ferris"].Verb;case "fiera":return "Dolcezze  ·  scegli";case "forza":return "Prova la tua forza  ·  $3";case "tiro":return "Tiro ai barattoli  ·  $4";
   case "slot":return "Gioca alle slot";case "blackjack":return Duelling?"Sfida il Barone  ·  posta "+Ui.Money(Sim.DuelStake):"Siediti al blackjack";case "roulette":return "Gioca alla roulette";case "baccarat":return "Gioca a baccarat";
  }
  return null;
 }
 void Use(Layout.Act a){near=a;
  switch(a.kind){
   case "bed":if(!Lone(a))Sleep();break;case "atm":if(sim.Shared)Show("atm");break;case "fix":Mend();break;case "ring":Step();break;case "ferris":Ride();break;case "fiera":Show("shop:fiera");break;case "forza":case "tiro":Attend(a.kind,a);break;
   case "cafe":case "osteria":case "lotto":case "farmacia":if(sim.ShopOpen(a.place))Show("shop:"+a.place);break;case "robi":if(sim.ShopOpen("robi"))Show("shop:robi");break;case "barber":if(sim.ShopOpen("barber"))Fit("barber");break;
   case "venue":Show("venue:"+a.place);break;case "dock":if(sim.Has(a.place))Show("dock:"+a.place);break;case "depot":Show("dock:depot");break;case "bus":Show("bus:"+a.place);break;
   case "market":case "jewel":if(sim.ShopOpen(a.place))Show("shop:"+a.place);else Show("rob:"+a.place);break;
   case "fashion":if(sim.ShopOpen("fashion"))Fit("fashion");else Show("rob:fashion");break;
   case "slot":Play("slot",city.Nearest("SlotMachine",Here));break;case "blackjack":if(Duelling)Challenge1(floor.BaronTable?floor.BaronTable:city.Nearest("BlackjackTable",Here));else Play("blackjack",city.Nearest("BlackjackTable",Here));break;case "roulette":Play("roulette",city.Nearest("RouletteTable",Here));break;case "baccarat":Play("baccarat",city.Nearest("BaccaratTable",Here));break;
   default:Show(a.kind);break;
  }
 }
 // ---------------------------------------------------------------- guida
 Puppet rider;
 public void Deliver(string id,Vector3 at,float yaw,int paint){
  if(driving)Leave();if(ride!=null)Destroy(ride.root.gameObject);rider=null;
  ride=Traffic.Dress(city,id,transform,Phone.Paint(paint));Paint1=paint;ride.root.name="Mezzo personale";Batter();
  ride.root.SetPositionAndRotation(at,Quaternion.Euler(0,yaw,0));rideSpeed=0;
  if(id!="Skateboard"){var b=ride.root.gameObject.AddComponent<BoxCollider>();b.center=Vector3.up*.75f;b.size=new Vector3(Traffic.Width(id),1.4f,ride.length);ride.root.gameObject.layer=1;}Probe();traffic.ride=null;traffic.mine=id=="Skateboard"?null:ride;cargoSeen=-1;
 }
 /// <summary>Skateboard: esce dalla borsa e ci si sale subito.</summary>
 void Board(){if(Inside(player.transform.position)!=null){Tell("Non sul pavimento buono");return;}var p=player.transform.position;p.y=City.Surface(p);float yaw=player.transform.eulerAngles.y;Deliver("Skateboard",p,yaw,0);/* già inclinati come la rampa */var way=Quaternion.Euler(0,yaw,0)*Vector3.forward*ride.length*.32f;rideSlope=Mathf.Clamp((City.Surface(p+way)-City.Surface(p-way))/(2*way.magnitude),-1.5f,1.5f);Enter();}
 /// <summary>Alla guida senza schermate aperte: Esc mette in pausa.</summary>
 public bool Riding=>driving&&!phone.Open&&!map&&panel==null;
 void Enter(){
  driving=true;aloft=false;windup=hopV=tilt=0;traffic.ride=ride.root;traffic.rideLong=ride.length;traffic.rideModel=ride.model;traffic.mine=null;player.busy=player.driving=true;player.GetComponent<CharacterController>().enabled=false;chase=player.eye.transform.position;
  rider=Traffic.Seat(ride,look);if(rider)rider.mine=true;cockpit=false;glance=Vector2.zero;stroll=0;
 }
 void Leave(){
  driving=false;aloft=false;rideSpeed=0;traffic.ride=null;traffic.mine=ride.model=="Skateboard"?null:ride;if(rider)Destroy(rider.gameObject);rider=null;bool board=ride.model=="Skateboard";var p=ride.root.position-ride.root.right*(board?.2f:1.9f);p.y=(board?City.Surface(p):City.Near(p))+.1f;
  if(!board&&Physics.CheckCapsule(p+Vector3.up*.4f,p+Vector3.up*1.5f,.28f,1))p=ride.root.position+ride.root.right*1.9f;
  player.busy=player.driving=false;player.Teleport(p,ride.root.eulerAngles.y);if(board){Destroy(ride.root.gameObject);ride=null;}
  player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;player.eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);
 }
 float layIn;
 // ---------------------------------------------------------------- salto con lo skateboard
 bool aloft;float hopV,windup,tilt;
 /// <summary>Spazio: si carica sulle ginocchia per un attimo e poi si stacca, anche in corsa.</summary>
 void Ollie(Controls input,float dt){
  if(input.jump&&!aloft&&windup<=0)windup=.11f;
  if(windup>0&&(windup-=dt)<=0){aloft=true;hopV=4.8f;Sound.Play("urto",.35f);}
  float goal=windup>0?-6:aloft?Mathf.Lerp(-26,9,Mathf.Clamp01((4.8f-hopV)/6.2f)):0;tilt=Mathf.Lerp(tilt,goal,1-Mathf.Exp(-(aloft?20:14)*dt));
 }
 /// <summary>In volo decide la gravità; se il suolo sparisce sotto le ruote si cade invece di scivolare giù.</summary>
 bool Fly(ref Vector3 p,float floor,float dt){
  if(!aloft&&p.y-floor>.32f&&windup<=0){aloft=true;hopV=0;}
  if(!aloft)return false;hopV-=13*dt;p.y+=hopV*dt;if(hopV>0||p.y>floor)return true;
  p.y=floor;aloft=false;life.Puff(p,5,.11f,.9f);Sound.Play("striscio",.8f);Sound.Play("passo1",.5f);if(rider)rider.move.Touch(Mathf.Clamp01(-hopV/6));return false;
 }
 /// <summary>Panchine, muretti e gradini: ci si può atterrare sopra.</summary>
 float Ledge(Vector3 p,float floor)=>Physics.Raycast(p+Vector3.up*.35f,Vector3.down,out var hit,.8f,1,QueryTriggerInteraction.Ignore)&&hit.normal.y>.8f&&!hit.rigidbody&&!(hit.collider is CharacterController)&&!(hit.collider is CapsuleCollider)?hit.point.y:floor;
 // ---------------------------------------------------------------- proporre una mano per strada
 static readonly string[] nope={"No grazie, ci sono già cascato","Ho il gas acceso","Mia madre mi ha avvertito","Un'altra volta, forse","Con quelle mani? No","Sto al verde, amico"},sure={"E va bene, una sola","Facile, guarda e impara","Cinque minuti ce li ho","Tanto vinco io"};
 /// <summary>Il banco si porta dalla gente: si guarda un passante e ci si propone.</summary>
 void Hawk(Vector3 p,Transform eye){
  if(Street.Fixed||hot!=null||near!=null)return;
  var w=crowd.Facing(p,eye.forward,2.5f);if(w==null)return;crowd.Hold(w);
  hotText="Proponi una mano";hot=()=>Propose(w);
 }
 void Propose(Crowd.Walker w){
  if(sim.Cash<2){Tell("Servono almeno $2 per tenere banco: raccogli qualcosa in giro");return;}
  if(w.refused>Time.time){crowd.Speak(w,"Ho già detto di no");return;}
  float yes=.6f+Mathf.Min(.18f,sim.Done("won")*.01f)-sim.Heat*.3f+Mathf.Clamp(sim.Heart*.015f,-.1f,.12f);
  if(dice.NextDouble()>yes){w.refused=Time.time+75;w.held=0;crowd.Speak(w,nope[dice.Next(nope.Length)]);Sound.Play("delusione",.3f);return;}
  if(!street.Pitch(w))Tell("Qui non c'è posto per il cartone: spostati di qualche passo");else crowd.Say(street.milo,sure[dice.Next(sure.Length)]);
 }
 float rideSlope,stroll;bool cockpit;
 /// <summary>Cosa vedono gli amici: mezzo guidato, seduto, in salto.</summary>
 public int Paint1{get;private set;}
 public string Mode=>driving&&ride!=null?ride.model:nap>=0?"=lie:"+(sim.Has("bed1")?"66":"24"):perchSit&&Perched?(lounging?"=lounge:":"=sit:")+Pose1:dancing>=0?"=dance":ponging?"=pong":arcade?"=use":game!=null?game=="slot"?"=use":game=="deal"?"=deal":"=stool":player.seated?street.Pitched?"=carton":"=use":phone.Open?"=phone":snack!=null?"=eat:"+snack:Boxed?guarding?"=guard":"=box":player.Down?"=lie:12":!player.Grounded?"=air":player.Low?"=low":"";
 /// <summary>Dove sta davvero il corpo: sulla panchina, nel letto, sullo sgabello.</summary>
 public Vector3 BodyAt=>nap>=0?napBed:perchSit&&Perched?perchFeet:game!=null&&place?W(Chair):player.transform.position;
 public float Facing=>driving&&ride!=null?ride.root.eulerAngles.y:nap>=0?napYaw:perchSit&&Perched?perchBase:game!=null&&place?place.eulerAngles.y+(game=="deal"?180:0):Third&&self?self.transform.eulerAngles.y:player.transform.eulerAngles.y;
 // ---------------------------------------------------------------- skateboard: pendenze e ostacoli
 /// <summary>La tavola rotola: la discesa la tira giù, la salita la frena, l'aria la ferma. Spingendo si arriva solo alla velocità di crociera.</summary>
 void Roll(float wish,float top,bool road,float dt){
  if(aloft)return;float grade=-rideSlope/Mathf.Sqrt(1+rideSlope*rideSlope);if(Mathf.Abs(grade)<.012f)grade=0;
  if(wish>0&&rideSpeed<top)rideSpeed=Mathf.Min(top,rideSpeed+top*.42f*dt);else if(wish<0)rideSpeed=Mathf.MoveTowards(rideSpeed,wish,dt*(rideSpeed>0?9:3));
  rideSpeed+=grade*14f*dt;float drag=(road?.3f:2.4f)+.0032f*rideSpeed*rideSpeed;if(wish<=0||rideSpeed>top)rideSpeed=Mathf.MoveTowards(rideSpeed,0,drag*dt);rideSpeed=Mathf.Clamp(rideSpeed,-6,20);
 }
 static readonly RaycastHit[] shins=new RaycastHit[8];static readonly Collider[] inside=new Collider[6];
 static bool Hard(Collider c,Transform own)=>c&&!(c is CharacterController)&&!(c is CapsuleCollider)&&!c.attachedRigidbody&&!c.transform.IsChildOf(own);
 /// <summary>Quello che sta sotto il ginocchio: panchine, corrimano, fianchi delle rampe. Una superficie su cui si può salire non conta.</summary>
 bool Low(Vector3 p,Vector3 dir,float step){
  float from=aloft?.16f:.34f;int n=Physics.SphereCastNonAlloc(p+Vector3.up*from-dir*.12f,.14f,dir,shins,step+.46f,1,QueryTriggerInteraction.Ignore);
  for(int i=0;i<n;i++){var h=shins[i];if(h.distance<=0||!Hard(h.collider,ride.root)||h.normal.y>.42f||h.point.y<p.y+.15f)continue;if(h.point.y>City.Near(p)+.05f)return true;}return false;
 }
 /// <summary>Se la tavola è finita dentro qualcosa si torna al fotogramma prima; se ci è passata sotto di poco, ci si sale sopra.</summary>
 bool Buried(ref Vector3 p,Vector3 back,ref float floor){
  int n=Physics.OverlapSphereNonAlloc(p+Vector3.up*.5f,.16f,inside,1,QueryTriggerInteraction.Ignore);bool stuck=false;for(int i=0;i<n;i++)stuck|=Hard(inside[i],ride.root);
  if(Physics.Raycast(p+Vector3.up*1.7f,Vector3.down,out var top,1.66f,1,QueryTriggerInteraction.Ignore)&&Hard(top.collider,ride.root)&&top.collider is MeshCollider&&top.normal.y>.4f&&top.point.y>floor+.02f){if(top.point.y-p.y<.55f){floor=top.point.y;if(p.y<floor-.08f)p.y=floor-.08f;return false;}stuck|=top.point.y-p.y<1.5f&&!aloft;}
  if(!stuck)return false;/* già sotto una pedana: si torna sopra, invece di restare incastrati */if(top.collider&&top.collider is MeshCollider&&top.normal.y>.8f&&Mathf.Abs(back.y-p.y)<.05f&&(back-p).sqrMagnitude<.04f){p.y=floor=top.point.y;return false;}p=back;floor=Mathf.Max(City.Near(back),Mathf.Min(floor,back.y+.02f));return true;
 }
 /// <summary>Chi sta davanti al muso, o dietro in retromarcia, ferma il mezzo: a qualunque velocità, anche a passo d'uomo. Torna quanto ci si può muovere.</summary>
 float Pedestrians(float move,float dt){
  if(move==0)return 0;var t=ride.root;float way=Mathf.Sign(move),wide=Traffic.Width(ride.model)*.5f+.26f,along=ride.length*.5f+.3f,free=99;var back=Quaternion.Inverse(t.rotation);
  foreach(var p in Puppet.All){
   var q=p.transform;if(p==rider||q.IsChildOf(t)||q.parent&&q.parent.GetComponent<Rigidbody>())continue;var d=back*(q.position-t.position);if(Mathf.Abs(d.y)>1.7f||Mathf.Abs(d.x)>=wide)continue;float ahead=d.z*way;if(ahead<=0)continue;free=Mathf.Min(free,ahead-along);}
  if(free>90)return move;float v=Mathf.Abs(rideSpeed);if(free<.35f+v*v/60)rideSpeed=Mathf.MoveTowards(rideSpeed,0,dt*60);
  if(Mathf.Abs(move)<free)return move;rideSpeed=0;return way*Mathf.Max(0,free);
 }
 static float Pace(string m)=>m=="Skateboard"?9:m=="Scooter"?15:m=="Van"?17:m=="CarSport"?30:m=="CarClassic"?22:m=="CarSpider"?26:m=="CarLimo"?23:m=="Apetta"?13.5f:19;
 void Drive(Controls input,float dt){
  bool board=ride.model=="Skateboard",light=board||ride.model=="Scooter";
  if((input.use||board&&input.slot>0&&input.slot-1==sim.Belt.IndexOf("skate")&&sim.Raid==null)&&Mathf.Abs(rideSpeed)<(board?20:2.5f)){Leave();return;}if(input.phone&&sim.HasPhone&&Mathf.Abs(rideSpeed)<.5f&&!phone.Open){phone.Toggle();return;}
  // fuori strada si va più piano, tranne col fuoristrada
  bool road=City.Paved(ride.root.position);float top=Pace(ride.model)*Limp*(road||ride.model=="CarClassic"?1:board?.35f:.55f),wish=input.move.y>0?top:input.move.y<0?-(light?2:5):0;
  if(board)Ollie(input,dt);
  // in discesa la tavola prende velocità da sola, in salita la perde
  if(board)Roll(wish,top,road,dt);else rideSpeed=Mathf.MoveTowards(rideSpeed,input.jump?0:wish,dt*(input.move.y==0?4:rideSpeed*wish<0?16:rideSpeed>top?9:top*.42f));
  rideSteer=Mathf.MoveTowards(rideSteer,input.move.x,dt*4);
  var t=ride.root;t.rotation=Quaternion.Euler(0,t.eulerAngles.y,0);float turn1=rideSteer*Mathf.Clamp(rideSpeed/(light?3:5),-1,1)*Mathf.Lerp(light?118:88,46,Mathf.Abs(rideSpeed)/Mathf.Max(18,top))*dt;t.Rotate(0,turn1,0);
  var before1=t.position;float move=rideSpeed*dt/(board?Mathf.Sqrt(1+rideSlope*rideSlope):1);var dir=t.forward*Mathf.Sign(move);float half=light?.26f:Traffic.Width(ride.model)*.5f-.1f,nose=light?ride.length*.42f:ride.length*.5f-.12f;var climb=(dir+Vector3.up*rideSlope*Mathf.Sign(move)).normalized;
  if(Mathf.Abs(move)>0&&Physics.BoxCast(t.position+Vector3.up*.9f,new Vector3(half,.45f,nose),climb,out var hit,Quaternion.LookRotation(t.forward+Vector3.up*rideSlope),Mathf.Abs(move)+(light?.25f:.16f),1,QueryTriggerInteraction.Ignore)&&!(board&&hit.collider is MeshCollider&&hit.normal.y>.25f)){Crash(hit.point,hit.normal,Mathf.Abs(rideSpeed));move=0;rideSpeed*=-.16f;}
  if(board&&Mathf.Abs(move)>0&&Low(t.position,dir,Mathf.Abs(move))){Crash(t.position+dir*.4f+Vector3.up*.3f,-dir,Mathf.Abs(rideSpeed));move=0;rideSpeed*=-.2f;}
  move=Pedestrians(move,dt);t.position+=t.forward*move;if(Unstick())rideSpeed*=.3f;if(Doorstep(t.position,ride.length*.48f)){t.position=before1;rideSpeed*=-.2f;}
  var p=t.position;float reach=ride.length*.32f,fy=City.Near(p+t.forward*reach),by=City.Near(p-t.forward*reach);float steep=.6f,was=rideSlope;
  if(board){bool up=Mathf.Abs(rideSlope)>.35f;steep=1.5f;fy=City.Deck(p+t.forward*reach,fy,up);by=City.Deck(p-t.forward*reach,by,up);}
  rideSlope=Mathf.Lerp(rideSlope,Mathf.Clamp((fy-by)/(2*reach),-steep,steep),1-Mathf.Exp(-(board?20:12)*dt));float floor=(fy+by)*.5f;if(board){floor=Mathf.Max(floor,Ledge(p,floor));if(Buried(ref p,before1,ref floor)){rideSpeed*=-.15f;aloft=false;hopV=0;rideSlope=0;}}
  // in cima alla rampa, se si arriva forte, ci si stacca
  if(board&&!aloft&&windup<=0&&rideSpeed>4.2f&&was>.75f&&(fy-by)/(2*reach)<was-.45f){aloft=true;hopV=Mathf.Min(6.2f,rideSpeed*.72f);Sound.Play("soffio",.5f);}
if(board&&Fly(ref p,floor,dt))rideSlope=Mathf.Lerp(rideSlope,0,dt*8);else p.y=Mathf.MoveTowards(p.y,floor,dt*(1.8f+Mathf.Abs(rideSpeed)*(board?1.7f:.6f)));t.position=p;t.rotation=Quaternion.LookRotation(t.forward+Vector3.up*rideSlope);Traffic.Spin(ride,rideSpeed*dt,rideSteer*28);ride.shell.localRotation=Quaternion.Slerp(ride.shell.localRotation,Quaternion.Euler(board?tilt:0,0,light?-rideSteer*Mathf.Clamp(rideSpeed,0,14)*(board?1.5f:1f):rideSteer*Mathf.Clamp(rideSpeed,0,20)*.12f),dt*8);
  // chi guida il motorino si piega insieme al mezzo, attorno alle ruote: resta incollato alla sella
  if(rider&&ride.model=="Scooter"){rider.transform.localRotation=ride.shell.localRotation;rider.transform.localPosition=ride.shell.localPosition;}
  // spinge finché accelera e ogni tanto per mantenere la velocità
  if(rider){rider.move.steer=Mathf.MoveTowards(rider.move.steer,rideSteer,dt*6);stroll+=dt;if(board){rider.move.leap=aloft?Mathf.Clamp01(.5f-hopV/9.6f):-1;rider.move.brace=windup>0?1:0;rider.move.tilt=tilt;}if(board)rider.move.push=!aloft&&windup<=0&&wish>0&&(rideSpeed<top*.86f||stroll%4.6f<1.7f)?1:0;}
  player.transform.position=p;bool cargoRide=ride.model=="Van"||ride.model=="CarLimo";
  var want=p-t.forward*(light?3.7f:cargoRide?7:5.8f)+Vector3.up*(light?2.1f:cargoRide?3.2f:2.6f);var from=p+Vector3.up*1.6f;
  if(Physics.SphereCast(from,.25f,want-from,out var wall,(want-from).magnitude,1,QueryTriggerInteraction.Ignore))want=from+(want-from).normalized*wall.distance;
  if(input.view&&!light&&rider){cockpit=!cockpit;rider.Headless(cockpit);glance=Vector2.zero;Tell(cockpit?"Dal posto di guida  ·  V per uscire":"Da dietro");}
  if(cockpit){
   glance.x=Mathf.Lerp(Mathf.Clamp(glance.x+input.look.x*player.sensitivity,-120,120),0,Mathf.Abs(rideSpeed)>2&&input.look.sqrMagnitude<.01f?dt*1.4f:0);glance.y=Mathf.Clamp(glance.y-input.look.y*player.sensitivity,-40,35);
   player.eye.transform.SetPositionAndRotation(rider.transform.TransformPoint(rider.move.Eyes+new Vector3(0,.02f,.06f)),t.rotation*Quaternion.Euler(6+glance.y,glance.x,0));player.eye.fieldOfView=68;chase=want;return;
  }
  chase=Vector3.Lerp(chase,want,1-Mathf.Exp(-7*dt));player.eye.transform.position=chase;player.eye.transform.LookAt(p+Vector3.up*1.25f+t.forward*2);player.eye.fieldOfView=Mathf.Lerp(player.eye.fieldOfView,PlayerPrefs.GetFloat("fov",60)+(board?Mathf.Max(0,Mathf.Abs(rideSpeed)-4)*1.15f:Mathf.Abs(rideSpeed)*.35f),dt*3);
 }
}
public partial class Street {
 public Town town;
 public bool NearTable=>near;
}
}
