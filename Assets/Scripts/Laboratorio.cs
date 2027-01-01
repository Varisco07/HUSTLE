using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// La stanza del Principale, dietro l'unica porta del molo: trono in fondo, le sue macchine ai lati, quattro uomini di guardia. Lui vende e basta.
/// Le macchine comprate si montano nel vecchio magazzino in fondo al molo, che va comprato: da fuori sembra abbandonato e la polizia non ci guarda mai.
/// Le due stanze stanno in un posto loro, lontano dalla città: la porta ci porta dentro con una dissolvenza.
/// Qui si vede e si tocca; quanto si stampa e cosa resta lo decide Sim.
/// </summary>
public partial class Town {
 /// <summary>Angolo delle due stanze: la porta è a z zero. Quella del Principale è profonda otto, il magazzino dieci.</summary>
 static readonly Vector3 Room0=new Vector3(600,City.Top,0),Room2=new Vector3(660,City.Top,0);
 public static readonly Vector3 BlueDoor=new Vector3(139.3f,.14f,7),Skip1=new Vector3(138.75f,.14f,11.2f);
 /// <summary>La porta laterale del vecchio magazzino, sul fianco verso il mare, e il suo cassone.</summary>
 public static readonly Quaternion DepotTurn=Quaternion.Euler(0,328,0);public static readonly Vector3 DepotDoor=new Vector3(110.22f,.14f,-21.26f),Skip2=DepotDoor+DepotTurn*new Vector3(2.6f,0,.75f);
 static readonly Vector3 Throne=new Vector3(0,.2f,7.02f),Before1=new Vector3(0,0,6.1f),Mixer=new Vector3(4.8f,0,2.0f),Racks=new Vector3(5.02f,0,5.6f),Waste=new Vector3(-3.1f,0,9.2f);
 /// <summary>Le macchine del Principale: si guardano e non si toccano.</summary>
 static readonly Vector3 HisMixer=new Vector3(3.84f,0,2.0f),HisRacks=new Vector3(4.2f,0,5.35f);static Vector3 HisPress(int i)=>new Vector3(-3.82f,0,1.5f+i*1.62f);
 public const string Chief="Il Principale",Guard1="La guardia";
 static Vector3 Press(int i)=>new Vector3(-4.75f,0,1.7f+i*1.75f);
 public bool InLab=>Here.x>560;public bool InDepot=>Here.x>630;public bool AtBoss=>InLab&&!InDepot;
 /// <summary>Sulla carta le due stanze stanno dove c'è la loro porta.</summary>
 public static Vector3 OnMap(Vector3 p)=>p.x>630?DepotDoor:p.x>560?BlueDoor:p;
 sealed class Machine {public Transform root,head,tip,reel,raw;public float at,turn;public bool was;}
 Transform lab1,depot1,heap,rawPile,outPile,skip1,crate1,crate2;readonly List<Machine> machines=new List<Machine>(),his=new List<Machine>();readonly List<GameObject> blocks=new List<GameObject>();readonly List<Puppet> gorillas=new List<Puppet>();GameObject mixer1;Puppet boss1,guard1;float doorAge=-1,labIn,printerIn;Vector3 doorTo;float doorYaw;bool doorDone;
 Vector3 L1(Vector3 p)=>Room0+p;Vector3 D1(Vector3 p)=>Room2+p;
 static void Wall1(Transform room,Vector3 c,Vector3 s){var b=new GameObject("Muro").AddComponent<BoxCollider>();b.transform.SetParent(room,false);b.center=c;b.size=s;}
 Transform Room1(string name,string model,Vector3 at,float w,float d,float h){
  var t=new GameObject(name).transform;t.SetParent(transform,false);t.position=at;foreach(var r in city.Spawn(model,t,Vector3.zero,0).GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.TwoSided;
  Wall1(t,new Vector3(0,-.25f,d/2),new Vector3(w+3,.5f,d+3));foreach(int s in new[]{-1,1})Wall1(t,new Vector3(s*(w/2+.25f),2,d/2),new Vector3(.5f,5,d+2));Wall1(t,new Vector3(0,2,-.2f),new Vector3(w+1,5,.5f));Wall1(t,new Vector3(0,2,d+.25f),new Vector3(w+1,5,.5f));Wall1(t,new Vector3(0,h+.5f,d/2),new Vector3(w+1,.4f,d+2));return t;
 }
 static void Lamp1(Transform room,float x,float z,float y,float range){var l=new GameObject("Lampada").AddComponent<Light>();l.transform.SetParent(room,false);l.transform.localPosition=new Vector3(x,y,z);l.type=LightType.Point;l.range=range;l.intensity=9;l.color=new Color(1,.9f,.76f);l.shadows=LightShadows.None;}
 void Stand1(Transform room,string model,Vector3 p,float yaw,Vector3 size){city.Spawn(model,room,p,yaw);Wall1(room,p+Vector3.up*size.y/2,size);}
 Machine Printer1(Transform room,Vector3 p,float turn){
  var m=new Machine{root=city.Spawn("Stampante",room,p,-90).transform,turn=turn};m.head=city.Spawn("StampanteTesta",m.root,new Vector3(0,.79f,0),0).transform;m.tip=city.Spawn("StampanteUgello",m.head,Vector3.zero,0).transform;m.reel=city.Spawn("Bobina",m.root,new Vector3(-.58f,1.3f,0),0).transform;m.raw=city.Spawn("FichesGrezze",m.root,new Vector3(0,.785f,0),0).transform;
  var b=m.root.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,.9f,0);b.size=new Vector3(1.1f,1.8f,.9f);return m;
 }
 /// <summary>Macchina del colore con le fiches nella tramoggia e sul nastro d'uscita.</summary>
 GameObject Painter1(Transform room,Vector3 p,out Transform raw,out Transform done){
  var o=city.Spawn("Coloratrice",room,p,90);var b=o.AddComponent<BoxCollider>();b.center=new Vector3(0,.8f,0);b.size=new Vector3(1.94f,1.6f,.92f);raw=city.Spawn("FichesGrezze",o.transform,new Vector3(-.66f,1.313f,0),0,.6f).transform;done=city.Spawn("FichesPronte",o.transform,new Vector3(.75f,.93f,0),0,.7f).transform;return o;
 }
 List<GameObject> Shelves1(Transform room,Vector3 at,int count){
  for(int i=0;i<2;i++)Stand1(room,"ScaffaleFiches",at+Vector3.forward*(i*2-1),90,new Vector3(.5f,2,1.9f));var l=new List<GameObject>();
  for(int i=0;i<count;i++){int side=i/4%2,row=i/8;l.Add(city.Spawn("FichesPronte",room,at+new Vector3(-.02f,.205f+row*.5f,(side*2-1)-.66f+i%4*.44f),90));}return l;
 }
 void BuildBoss(){
  if(lab1)return;lab1=Room1("Stanza del Principale","LabStanza",Room0,9,8,3.7f);
  Wall1(lab1,new Vector3(0,.09f,6.95f),new Vector3(2.9f,.18f,2));Wall1(lab1,new Vector3(0,1,7.3f),new Vector3(1.2f,2.2f,.9f));
  foreach(var (x,z) in new[]{(-2.3f,2.7f),(2.3f,2.7f),(-2.3f,5.4f),(2.3f,5.4f)})Lamp1(lab1,x,z,2.3f,7.5f);
  city.Spawn("Trono",lab1,new Vector3(0,.18f,7.15f),0);boss1=new GameObject("Principale").AddComponent<Puppet>();boss1.transform.SetParent(lab1,false);boss1.transform.localPosition=Throne;boss1.transform.localRotation=Quaternion.Euler(0,180,0);boss1.Build(Look.Role("Principale",new System.Random(5)));
  // le sue macchine: quattro stampanti sempre accese, il colore, gli scaffali pieni
  his.Clear();for(int i=0;i<4;i++)his.Add(Printer1(lab1,HisPress(i),i*1.7f));Painter1(lab1,HisMixer,out _,out _);Shelves1(lab1,HisRacks,24);
  // due uomini ai lati del trono, due ai lati della porta: guardano chi entra
  gorillas.Clear();foreach(var (x,z,yaw) in new[]{(-1.95f,6.3f,172f),(1.95f,6.3f,188f),(-1.75f,.75f,35f),(1.75f,.75f,-35f)}){var g=new GameObject("Uomo del Principale").AddComponent<Puppet>();g.transform.SetParent(lab1,false);g.transform.localPosition=new Vector3(x,0,z);g.transform.localRotation=Quaternion.Euler(0,yaw,0);g.Build(Look.Role("Bodyguard",new System.Random(40+gorillas.Count)));g.pose=Motion.Pose.Cross;Wall1(lab1,new Vector3(x,.9f,z),new Vector3(.46f,1.8f,.46f));gorillas.Add(g);}
 }
 void BuildDepot(){
  if(depot1)return;depot1=Room1("Vecchio magazzino","DepositoStanza",Room2,11,10,4.2f);foreach(float x in new[]{-2.6f,2.6f})foreach(float z in new[]{2.6f,6.8f})Lamp1(depot1,x,z,2.6f,9);
  blocks.Clear();blocks.AddRange(Shelves1(depot1,Racks,Lab.Shelf/Lab.Batch));Stand1(depot1,"BidoneScarti",Waste,0,new Vector3(.66f,.84f,.66f));heap=city.Spawn("MucchioScarti",depot1,Waste+Vector3.up*.3f,0).transform;
  // quello che ha lasciato il vecchio padrone
  Stand1(depot1,"Crates",new Vector3(4.3f,0,9.1f),12,new Vector3(1.4f,.9f,1.0f));Stand1(depot1,"Barrel",new Vector3(2.7f,0,9.4f),0,new Vector3(.6f,.95f,.6f));
  crate1=Crated();crate2=Crated();
 }
 Transform Crated(){var o=city.Spawn("CassaMacchina",depot1,Vector3.zero,0);var b=o.AddComponent<BoxCollider>();b.center=new Vector3(0,.48f,0);b.size=new Vector3(1.04f,.96f,.84f);o.SetActive(false);return o.transform;}
 void FillDepot(){
  var w=sim.Works;while(machines.Count<w.Jobs.Count)machines.Add(Printer1(depot1,Press(machines.Count),machines.Count*1.7f));
  if(w.Colour&&!mixer1)mixer1=Painter1(depot1,Mixer,out rawPile,out outPile);
  // le casse aspettano sulla piazzola dove la macchina andrà montata
  Show1(crate1.gameObject,w.Crates>0);if(w.Crates>0){crate1.localPosition=Press(Mathf.Min(3,w.Jobs.Count));crate1.localRotation=Quaternion.Euler(0,-90,0);}Show1(crate2.gameObject,w.Tint);crate2.localPosition=Mixer;crate2.localRotation=Quaternion.Euler(0,90,0);
  for(int i=0;i<blocks.Count;i++)Show1(blocks[i],w.Stock>i*Lab.Batch);Show1(heap.gameObject,w.Bin>0);heap.localPosition=Waste+Vector3.up*(.16f+.17f*w.Bin);
  if(mixer1){Show1(rawPile.gameObject,w.Mix>0);Show1(outPile.gameObject,w.Done>0);}
 }
 /// <summary>Una stampante al lavoro: il piano si riempie, la testa va avanti e indietro, la bobina gira.</summary>
 void Press1(Machine m,float done,bool runs,float dt,float loud){
  Show1(m.raw.gameObject,done>.02f);m.raw.localScale=new Vector3(1,Mathf.Max(.05f,done),1);m.head.localPosition=Vector3.MoveTowards(m.head.localPosition,new Vector3(0,.79f+.07f*done+(runs?0:.34f),runs?.2f*Mathf.Sin(m.turn*.43f):.24f),dt*.6f);if(!runs)return;
  m.turn+=dt*3.1f;m.tip.localPosition=new Vector3(.27f*Mathf.Sin(m.turn*1.9f),0,0);m.reel.Rotate(dt*36,0,0);if((m.at-=dt)<0){m.at=.42f+m.root.GetSiblingIndex()%5*.05f;Sound.At("tasto",m.root.position,Here,loud,9);}
 }
 static void Show1(GameObject o,bool on){if(o.activeSelf!=on)o.SetActive(on);}
 /// <summary>I cassoni sul molo e la porta del vecchio magazzino ci sono sempre: fanno parte della città.</summary>
 void Laboratory(float dt){
  if(!skip1){foreach(var (at,yaw) in new[]{(Skip1,90f),(Skip2,148f)}){skip1=city.Spawn("CassoneScarti",transform,at,yaw).transform;var b=skip1.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,.55f,0);b.size=new Vector3(1.6f,1.1f,1.05f);}city.Spawn("PortaDeposito",transform,DepotDoor,148);}
  if((labIn-=dt)<0){labIn=.25f;Listen1();bool boss=AtBoss,mine=InDepot;if(sim.LabOpen&&(boss||coop.Anyone(q=>q.x>560&&q.x<630)))BuildBoss();if(sim.Works.Home&&(mine||coop.Anyone(q=>q.x>630)))BuildDepot();if(lab1)Show1(lab1.gameObject,boss);if(depot1){Show1(depot1.gameObject,mine);if(mine)FillDepot();}}
  if(!InLab)return;
  if(AtBoss&&lab1){
   foreach(var m in his)Press1(m,Mathf.Repeat(m.turn*.011f,1),true,dt,.03f);if(boss1){boss1.speed=0;boss1.pose=Motion.Pose.Sit;boss1.move.seat=.48f;}
   if(boss1&&chat1==null&&doorAge<0&&panel==null&&!phone.Open){if(!Seen1("principale")){if(Here.z>1.2f)Hello1();}else if(sim.Works.Crates+(sim.Works.Tint?1:0)>0&&!Seen1("magazzino"))Away1();}return;}
  if(!depot1)return;var w=sim.Works;
  for(int i=0;i<machines.Count&&i<w.Jobs.Count;i++){var m=machines[i];float job=w.Jobs[i];bool runs=job>0;Press1(m,job<0?1:runs?1-job/Lab.Print:0,runs,dt,.07f);if(m.was&&job==-1)Sound.At("livello",m.root.position,Here,.4f,14);m.was=runs;}
  if(mixer1&&w.Mix>0){var s=.01f*Mathf.Sin(Time.time*31);mixer1.transform.localPosition=Mixer+new Vector3(0,Mathf.Abs(s)*.4f,0);if((printerIn-=dt)<0){printerIn=.9f;Sound.At("striscio",D1(Mixer),Here,.1f,9);}}
 }
 // ---------------------------------------------------------------- la porta
 void Cross(Vector3 to,float yaw){if(doorAge>=0)return;doorAge=0;doorTo=to;doorYaw=yaw;doorDone=false;player.busy=true;Sound.Play("porta",.8f);}
 void DoorTick(float dt){
  if(doorAge<0)return;doorAge+=dt;if(!doorDone&&doorAge>.35f){doorDone=true;if(doorTo.x>630){BuildDepot();depot1.gameObject.SetActive(true);FillDepot();}else if(doorTo.x>560){BuildBoss();lab1.gameObject.SetActive(true);}player.Teleport(doorTo,doorYaw);labIn=0;}
  if(doorAge>.8f){doorAge=-1;player.busy=false;}
 }
 void DoorFade(){if(doorAge>=0)Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.015f,.02f,Mathf.Clamp01(doorAge<.4f?doorAge*3.2f:(.8f-doorAge)*3)),0);}
 // ---------------------------------------------------------------- si bussa
 static readonly string[] goAway={"Che vuoi? Qui non c'è niente. Sparisci.","Sei ancora qui? Gira al largo.","Il Principale non riceve i poveracci.","Bussa un'altra volta e ti faccio vedere il mare da sotto."},comeIn={"Ah, siete voi. Passate pure.","Il Principale vi aspetta. Pulitevi le scarpe.","Dentro, svelti. E niente domande."},lateIn={"A quest'ora? Per voi sempre. Passate pure.","Di notte il Principale ragiona meglio. Entrate."};
 float knock=-1;int knocks;Transform gate1;Transform leaf1;bool letIn;
 void Knock1(){
  if(knock>=0)return;knock=0;hot=null;hotText=null;letIn=sim.LabOpen;Sound.Play("bussa",.8f);player.busy=letIn;
 }
 /// <summary>L'anta si apre di uno spiraglio, la guardia si affaccia: o vi caccia, o vi fa passare.</summary>
 void KnockTick(float dt){
  if(knock<0)return;float was=knock;knock+=dt;const float open=.75f;float end=letIn?2.1f:4.2f;
  if(was<open&&knock>=open){
   var at=new Vector3(140.22f,BlueDoor.y,BlueDoor.z);gate1=city.Spawn("PortaBoss",transform,at,90).transform;leaf1=city.Spawn("AntaBoss",gate1,new Vector3(-1.12f,0,-.24f),0).transform;city.Spawn("AntaBossB",gate1,new Vector3(1.12f,0,-.24f),0);
   guard1=Cast1(Guard1,Look.Role("Guardia",new System.Random(5)),at+new Vector3(-.3f,0,.52f));guard1.transform.rotation=Quaternion.Euler(0,-90,0);guard1.pose=Motion.Pose.Cross;Sound.At("porta",at,Here,.7f,20);
   string line=letIn?(sim.Night?lateIn[knocks%lateIn.Length]:comeIn[knocks%comeIn.Length]):goAway[knocks%goAway.Length];knocks++;crowd.Say(guard1.transform,line);
  }
  if(leaf1){float k=Mathf.SmoothStep(0,1,(knock-open)*3.5f)*(1-Mathf.SmoothStep(0,1,(knock-end+.45f)*(letIn?0:2.6f)));leaf1.localRotation=Quaternion.Euler(0,(letIn&&knock>1.5f?Mathf.Lerp(38,82,(knock-1.5f)*2.5f):38*k),0);}
  if(knock<end)return;knock=-1;if(letIn)player.busy=false;if(letIn&&!player.Down)Cross(L1(new Vector3(0,.05f,1.3f)),0);else if(!letIn){Sound.At("porta",BlueDoor,Here,.8f,20);Tell("Non ti conoscono. Torna quando avrai il secondo locale: l'officina");}
  if(gate1)Destroy(gate1.gameObject,letIn?.5f:0);if(guard1)Destroy(guard1.gameObject,letIn?.5f:0);gate1=leaf1=null;guard1=null;
 }
 void Hello1(){
  Act("principale");Speak(With((Chief,boss1)),null,
   L(Chief,"Ah. Quelli dell'officina. Vieni avanti, che la voce non la spreco."),
   L(Chief,"Quelle che vedi sono le mie macchine, e quelli i miei uomini. Le prime non si toccano, i secondi nemmeno."),
   L(Chief,"Ne vendo di uguali, e vendo pure il filo. Una stampante e una macchina del colore, per cominciare. Poi ve le portate via: qui dentro lavoro solo io."),
   L(Chief,"Le fiches vanno ai tavoli, col croupier o con te che dai le carte. Finché ce ne sono, quando perdi paghi in plastica. Finite quelle, paghi di tasca tua."),
   L(Chief,"E quando avrete anche la palestra, vi presto due dei miei. Gente che non fa domande."));
 }
 /// <summary>Al primo acquisto: le macchine vanno al sicuro, nel vecchio magazzino.</summary>
 void Away1(){
  Act("magazzino");if(sim.Works.Home)return;Speak(With((Chief,boss1)),null,
   L(Chief,"Affare fatto. La roba ve la faccio imballare, ma non la lasciate in giro."),
   L(Chief,"In fondo al molo c'è il vecchio magazzino. Porta di lato, cartello giallo, finestre inchiodate. È in vendita, e lo vendo io."),
   L(Chief,"Sembra abbandonato da vent'anni. La polizia ci passa davanti ogni giorno e non si è mai fermata. Mettete tutto lì."));
 }
 // ---------------------------------------------------------------- tasto E
 static readonly string[] handsOff={"Giù le mani.","Si guarda e basta.","Quella roba è del Principale."};
 /// <summary>Dentro le due stanze: la cosa più vicina fra quelle guardate. Vero se si è dentro.</summary>
 bool LabSeek(Vector3 p,Transform eye){
  if(!InLab)return false;near=null;canAt=null;thing=null;var w=sim.Works;float best=9;var flat=eye.forward;flat.y=0;flat.Normalize();
  var room=InDepot?Room2:Room0;void Try(Vector3 at,float reach,string text,System.Action act){var d=room+at-p;d.y=0;float m=d.magnitude;if(m>reach||m>best||m>.5f&&Vector3.Dot(flat,d.normalized)<.45f)return;best=m;hotText=text;hot=act;}
  void Do1(string cmd,string sound,string say=null){if(!Send(cmd))return;Sound.Play(sound,.7f);if(say!=null)Tell(say);labIn=0;}
  if(!InDepot){
   Try(new Vector3(0,0,.1f),1.9f,"Esci sul molo",()=>Cross(BlueDoor+new Vector3(-1.1f,.05f,0),-90));Try(Before1,2.2f,"Parla col Principale  ·  macchine, filo e uomini",()=>Show("lab"));
   void Hands1(){var g=gorillas.OrderBy(q=>(q.transform.position-p).sqrMagnitude).FirstOrDefault();if(g)crowd.Say(g.transform,handsOff[knocks++%handsOff.Length]);}
   for(int i=0;i<4;i++)Try(HisPress(i),1.7f,"Le macchine del Principale",Hands1);Try(HisMixer,1.9f,"Le macchine del Principale",Hands1);Try(HisRacks,2,"Le fiches del Principale",Hands1);return true;}
  Try(new Vector3(0,0,.1f),1.9f,"Esci sul molo",()=>Cross(DepotDoor+DepotTurn*new Vector3(0,.05f,1.2f),328));
  if(w.Crates>0)Try(Press(Mathf.Min(3,w.Jobs.Count)),2.3f,"Monta qui la stampante",()=>Do1("lab place printer","missione",w.Spools>0?"Montata. Carica una bobina":"Montata. Il filo lo vende il Principale"));
  if(w.Tint)Try(Mixer,2.4f,"Monta qui la macchina del colore",()=>Do1("lab place colour","missione","Montata. Aspetta solo le fiches grezze"));
  for(int i=0;i<w.Jobs.Count;i++){int k=i;float j=w.Jobs[i];
   if(j==-1)Try(Press(i),1.9f,"Ritira le fiches grezze  ·  "+Lab.Batch,()=>{Do1("lab take "+k,"carta","Grezze. Ora vanno nella macchina del colore");life.Puff(D1(Press(k))+Vector3.up*1.1f,6,.08f,.5f);});
   else if(j>0)Try(Press(i),1.9f,"Stampa in corso  ·  "+Mathf.CeilToInt(j)+" minuti",()=>Tell("Ci mette un'ora di gioco, cioè un minuto vero"));
   else Try(Press(i),1.9f,w.Bin>=Lab.Bins?"Bidone degli scarti pieno":w.Spools>0?"Carica una bobina e stampa":"Manca il filo",()=>{if(w.Bin>=Lab.Bins)Tell("Svuota il bidone, poi butta il sacco nel cassone sul molo");else if(w.Spools<1)Tell("Il filo lo vende il Principale");else Do1("lab load "+k,"timbro");});}
  if(w.Colour){
   if(w.Done>0)Try(Mixer,2.2f,"Metti sullo scaffale  ·  "+w.Done+" fiches",()=>Do1("lab rack","moneta","Sullo scaffale. Da lì riempi la valigetta"));
   else if(w.Mix>0)Try(Mixer,2.2f,"Si asciugano  ·  "+Mathf.CeilToInt(w.Dry)+" minuti",()=>Tell("Mezz'ora di gioco, mezzo minuto vero"));
   else Try(Mixer,2.2f,w.Raw>0?"Colora  ·  "+Mathf.Min(w.Raw,Lab.Hopper)+" fiches grezze":"Macchina del colore  ·  vuota",()=>{if(w.Raw>0)Do1("lab mix","timbro");else Tell("Servono fiches grezze: escono dalla stampante");});}
  if(w.Stock>0&&sim.Carried<Sim.Case)Try(Racks,2.3f,"Riempi la valigetta  ·  "+Mathf.Min(w.Stock,Sim.Case-sim.Carried)+" fiches",()=>Do1("lab pack","moneta","Portale ai croupier: avvicinati al tavolo e premi E"));
  else if(sim.Carried>0)Try(Racks,2.3f,"Rimetti le fiches sullo scaffale",()=>Do1("lab store","carta"));
  if(w.Bin>0)Try(Waste,1.8f,sim.Sacks>=Lab.Sacks?"Hai già quattro sacchi":"Svuota il bidone",()=>{if(sim.Sacks>=Lab.Sacks)Tell("Prima buttali nel cassone qui fuori");else Do1("lab bin","striscio","Un sacco di scarti: buttalo nel cassone sul molo");});
  return true;
 }
 /// <summary>Sul molo: la porta del Principale, quella del vecchio magazzino e i cassoni.</summary>
 void QuaySeek(Vector3 p,Transform eye){
  if(hot!=null||near!=null)return;var flat=eye.forward;flat.y=0;flat.Normalize();
  bool At(Vector3 q,float reach){var d=q-p;if(Mathf.Abs(d.y)>2)return false;d.y=0;return d.magnitude<reach&&(d.magnitude<.6f||Vector3.Dot(flat,d.normalized)>.45f);}
  var skip=(p-Skip1).sqrMagnitude<(p-Skip2).sqrMagnitude?Skip1:Skip2;
  if(At(skip,2.1f)&&sim.Sacks>0){hotText="Butta gli scarti  ·  "+sim.Sacks;hot=()=>{if(Send("lab dump")){Sound.Play("urto",.5f);life.Puff(skip+Vector3.up*1.2f,8,.14f,.9f);Tell("Spariti");}};}
  else if(At(BlueDoor,2.2f)&&knock<0&&doorAge<0){hotText="Bussa";hot=Knock1;}
  else if(At(DepotDoor,2.3f)&&doorAge<0){if(sim.Works.Home){hotText="Entra nel vecchio magazzino";hot=()=>Cross(D1(new Vector3(0,.05f,1.3f)),0);}else if(!sim.LabOpen){hotText="Vecchio magazzino";hot=()=>Tell("Chiuso da anni, pare. Qualcuno al molo saprà di chi è");}else{hotText="Vecchio magazzino  ·  in vendita, "+Ui.Money(Lab.Home1);hot=()=>Show("deposito");}}
 }
 /// <summary>Al tavolo: si consegnano le fiches a chi dà le carte.</summary>
 bool FeedSeek(int index,Transform at,Vector3 p){
  var d=sim.Desks(hallNow).ElementAtOrDefault(index);if(d.unit==null||d.dealer==null&&sim.Carried<1)return false;int left=sim.Chips(hallNow,d.unit);if(sim.Carried>0?left>Sim.Tray-20:left>0)return false;
  string id=hallNow.Id,unit=d.unit,who=d.dealer!=null?d.dealer.Name:null;if(sim.Carried<1){hotText=who+" è senza fiches";hot=()=>Tell(Hint1);return true;}
  hotText=who!=null?"Dai le fiches a "+who+"  ·  ne ha "+left:"Metti le fiches sul tavolo  ·  ce ne sono "+left;hot=()=>{int n=Mathf.Min(sim.Carried,Sim.Tray-left);if(!Send("lab feed "+id+" "+unit))return;Sound.Play("moneta",.9f);life.Burst(at.position+Vector3.up*1.1f,14,0);Tell(who!=null?n+" fiches a "+who:n+" fiches sul tavolo: se perdi, paghi con quelle");floor.Refresh();};return true;
 }
 string Hint1=>sim.Works.Stock>0?"Al vecchio magazzino ce ne sono "+sim.Works.Stock+": riempi la valigetta allo scaffale":sim.Works.Jobs.Count>0?"Stampale al vecchio magazzino, sul molo. O comprale usate dal telefono, app Fiches":"Compra una stampante dal Principale, dietro la porta del molo. O prendile usate dal telefono, app Fiches";
 // ---------------------------------------------------------------- la prima volta, un passo alla volta
 string LabStep(){
  var w=sim.Works;if(w.Owned==0)return "Comincia dal Principale: compra una stampante";if(!w.Home)return "Metti le macchine al sicuro: compra il vecchio magazzino, in fondo al molo";if(w.Crates>0&&w.Jobs.Count==0)return "Monta la stampante nel vecchio magazzino: premi E sulla cassa";if(w.Tint)return "Monta la macchina del colore: premi E sulla cassa";
  if(w.Done>0)return "Asciutte. Mettile sullo scaffale con E";if(w.Mix>0)return "La macchina le sta colorando: mezzo minuto";if(w.Raw>0)return w.Colour?"Porta le fiches grezze alla macchina del colore: premi E":"Serve la macchina del colore: la vende il Principale";
  if(w.Jobs.Any(j=>j==-1))return "Stampata finita: ritira le fiches grezze con E";if(w.Jobs.Any(j=>j>0))return w.Colour?"La stampante lavora: un minuto e sono pronte":"Mentre stampa, compra la macchina del colore dal Principale";return w.Spools>0?"Carica la bobina nella stampante: premi E":"Ora compra una bobina di filo dal Principale";
 }
 /// <summary>La freccia porta alla stanza giusta: il punto se ci si è già, altrimenti la porta per arrivarci.</summary>
 Vector3 Toward(bool depot,Vector3 p,float h)=>(depot?InDepot:AtBoss)?Up((depot?Room2:Room0)+p,h):InLab?Up((InDepot?Room2:Room0)+new Vector3(0,0,.3f),2.2f):Up(depot?DepotDoor:BlueDoor,2.7f);
 Vector3? LabAt(){
  var w=sim.Works;if(w.Owned==0)return Toward(false,Throne,2.5f);if(!w.Home)return Toward(true,Vector3.zero,2.5f);if(w.Crates>0&&w.Jobs.Count==0)return Toward(true,Press(0),1.5f);if(w.Tint)return Toward(true,Mixer,1.5f);
  if(w.Done>0||w.Mix>0||w.Raw>0&&w.Colour)return Toward(true,Mixer,2);if(w.Raw>0||!w.Colour&&w.Jobs.Any(j=>j>0)||w.Spools==0&&w.Jobs.All(j=>j==0))return Toward(false,Throne,2.5f);return Toward(true,Press(Mathf.Max(0,w.Jobs.IndexOf(-1))),2.1f);
 }
 Vector3? LowDesk(){
  if(hallNow!=null){int i=0;foreach(var d in sim.Desks(hallNow)){if(i>=floor.tables.Count)break;var at=floor.tables[i++].at;if(d.dealer!=null&&at&&sim.Chips(hallNow,d.unit)<Sim.Tray-20)return Up(at.position,2.3f);}}
  var v=sim.Mine.FirstOrDefault(q=>sim.Desks(q).Any(d=>d.dealer!=null&&sim.Chips(q,d.unit)<=Sim.Low));return v==null?(Vector3?)null:Rear1(v.Id)??ActAt("venue",v.Id);
 }
 // ---------------------------------------------------------------- messaggi e livelli
 float roomHeard=-1;int levelSeen=-1;
 void Listen1(){
  float last=sim.Chats.Where(c=>c.Room==Sim.Floor1).Select(c=>c.At).DefaultIfEmpty(0).Max();if(roomHeard<0||last<roomHeard)roomHeard=last;
  else if(last>roomHeard){var m=sim.Chats.Last(c=>c.Room==Sim.Floor1);roomHeard=last;News(m.From+"  ·  croupier",m.Text,null,Ui.Amber,"fiches",6);Sound.Play("telefono",.7f);}
  int now=sim.Level;if(levelSeen<0||now<levelSeen)levelSeen=now;else if(now>levelSeen){levelSeen=now;string open=Lab.Printers.Skip(1).Any(q=>q.level==now)?"Il Principale ha una stampante in più per voi":now%5==0?"Adesso vi chiamano: «"+Sim.Rank(now)+"»":null;News(null,"Livello "+now,open,Ui.Gold,"trophy",open==null?2.4f:5);Sound.Play("livello",.7f);}
 }
 void LabPins(){
  if(sim.LabOpen)pins.Add(new Chart.Pin{at=BlueDoor,icon="m_cassa",rank=1,color=new Color32(196,150,60,255),label="Il Principale"});
  if(sim.Works.Home||sim.Works.Owned>0)pins.Add(new Chart.Pin{at=DepotDoor,icon="m_casa",rank=1,color=new Color32(150,112,78,255),label="Vecchio magazzino"});
  foreach(var v in sim.Mine){int low=sim.Desks(v).Count(d=>d.dealer!=null&&sim.Chips(v,d.unit)<=Sim.Low);if(low<1)continue;var gate=city.plan.rears==null?null:System.Array.Find(city.plan.rears,r=>r.place==v.Id);var home=Spot(v.Id);pins.Add(new Chart.Pin{at=gate!=null?new Vector3(gate.x,0,gate.z):new Vector3(home.x,0,home.z),icon="m_dadi",rank=2,color=Ui.Amber,label="Fiches in esaurimento  ·  "+v.Name});}
 }
 void LabReset(){roomHeard=-1;levelSeen=-1;doorAge=knock=-1;if(gate1)Destroy(gate1.gameObject);if(guard1)Destroy(guard1.gameObject);if(lab1){Destroy(lab1.gameObject);lab1=null;boss1=null;his.Clear();gorillas.Clear();}if(depot1){Destroy(depot1.gameObject);depot1=null;machines.Clear();blocks.Clear();mixer1=null;}}
 /// <summary>Fiches rimaste, scritte sopra ogni tavolo con un croupier.</summary>
 void DeskTags(Camera cam){
  if(hallNow==null||!sim.Has(hallNow.Id))return;int i=0;foreach(var d in sim.Desks(hallNow)){if(i>=floor.tables.Count)break;var at=floor.tables[i++].at;if(d.unit==null||d.dealer==null&&sim.Chips(hallNow,d.unit)<1||!at)continue;
   var q=cam.WorldToScreenPoint(at.position+Vector3.up*1.92f);if(q.z<.5f||q.z>9)continue;int n=sim.Chips(hallNow,d.unit);float a=Mathf.Clamp01((9-q.z)*.6f);var c=n==0?Ui.Loss:n<=Sim.Low?Ui.Amber:Ui.Ivory;string s=n==0?"senza fiches":n+" fiches";float w=Ui.Measure(s,14,true)+44,x=q.x/Ui.Scale-w/2,y=Ui.H-q.y/Ui.Scale;if(n<=Sim.Low)y+=3*Mathf.Sin(Time.time*4);
   Ui.Panel(x,y-13,w,26,Ui.A(Ui.Night,.88f*a),9);Ui.Picture(x+5,y-12,24,24,"fiches",a);Ui.Text(x+32,y-14,s,14,Ui.A(c,a),true,TextAnchor.MiddleLeft,w,false);}
 }
 // ---------------------------------------------------------------- finestre
 void LabPage(){
  var w=sim.Works;int n=w.Owned;var list=new List<Ware1>();bool max=n>=Lab.Printers.Length;var next=Lab.Printers[Mathf.Min(n,Lab.Printers.Length-1)];bool high=sim.Level>=next.level;
  list.Add(new Ware1{icon="Bobina",name="Bobina di filo",text="Basta per "+Lab.Batch+" fiches. In magazzino: "+w.Spools+" su "+Lab.Reels,price=Lab.Reel,can=w.Spools<Lab.Reels,common=true,have=w.Spools,buy=()=>{if(Send("lab reel 1"))Sound.Play("cassa",.6f);}});
  list.Add(new Ware1{icon="Bobina",name="Quattro bobine",text="La scorta per una giornata di stampe",price=Lab.Reel*4,can=w.Spools+4<=Lab.Reels,common=true,buy=()=>{if(Send("lab reel 4"))Sound.Play("cassa",.6f);}});
  list.Add(new Ware1{icon="Stampante",name="Stampante 3D",own=max?"Quattro su quattro":null,text=max?"Di più nel magazzino non ci stanno":!high?"La prossima arriva al livello "+next.level+". Adesso siete al livello "+sim.Level:"Si monta nel vecchio magazzino del molo. Una bobina alla volta, e ogni stampata lascia un sacco di scarti",price=next.price,can=high,common=true,have=n,stats=new[]{("Fiches all'ora",Lab.Batch.ToString(),.5f),("Macchine vostre",n+"/"+Lab.Printers.Length,n/(float)Lab.Printers.Length)},buy=()=>{if(Send("lab printer")){Sound.Play("missione",.7f);labIn=0;Sold1();}}});
  list.Add(new Ware1{icon="Coloratrice",name="Macchina del colore",own=w.Colour?"Già montata":w.Tint?"Da montare al magazzino":null,text="Dà alle fiches grezze i colori del vostro casinò. Si monta nel vecchio magazzino",price=Lab.Painter,can=true,common=true,buy=()=>{if(Send("lab colour")){Sound.Play("missione",.7f);labIn=0;Sold1();}}});
  Counter1("Il Principale","«Scegli. Il conto lo tengo io.»  ·  sullo scaffale "+w.Stock+" fiches",list,"I suoi uomini",true,()=>Show("operai"));
 }
 /// <summary>Comprata la prima macchina si chiude il listino, così il Principale può dire dove portarla.</summary>
 void Sold1(){if(!Seen1("magazzino")&&!sim.Works.Home){panel=null;player.busy=false;}else Tell(sim.Works.Home?"Imballata. Ti aspetta al vecchio magazzino, da montare":"Imballata. Prima però serve il vecchio magazzino, in fondo al molo");}
 void DepotPage(){
  Window("Vecchio magazzino","In fondo al molo, porta di lato",700,330,2);float x=px+34,w=pw-68;
  float h=Ui.Block(x,py,"Finestre inchiodate, cartello di pericolo, nemmeno i gabbiani si fermano. La polizia non lo controlla mai: sembra abbandonato.",18,Ui.Ivory,w);Ui.Block(x,py+h+12,"Dentro ci stanno quattro stampanti, la macchina del colore e gli scaffali delle fiches.",16,Ui.Soft,w);
  if(Ui.Button(x,py+162,w,54,"Compra  ·  "+Ui.Money(Lab.Home1),sim.Bank>=Lab.Home1,Ui.Gold,19)&&Send("lab depot")){Sound.Play("missione",.8f);panel=null;player.busy=false;Tell("È vostro. Premi E sulla porta per entrare");}
 }
 void YardPage(){
  bool high=sim.HandsOpen;Window("Gli uomini del Principale","Poi si gestiscono dal telefono, app Fiches",760,high?430:270,2);float x=px+34,w=pw-68;
  if(!high){Ui.Block(x,py,"«I miei uomini li presto a chi ha già tre locali e una palestra. Fate i bravi, ci arrivate.»",19,Ui.Ivory,w);Ui.Text(x,py+96,"Si sbloccano con la palestra",15,Ui.Gold,true);return;}
  for(int i=0;i<Sim.Yard.Length;i++){
   var q=Sim.Yard[i];var h=sim.Hand(q.role);float y=py+i*142;Ui.Panel(x,y,w,130,Fill,14);Ui.Picture(x+14,y+20,112,88,i==0?"Stampante":"fiches");Ui.Text(x+144,y+12,q.name+"  ·  "+q.role,20,Ui.Gold,true);Ui.Block(x+144,y+44,q.text+".",15,Ui.Ivory,330);Ui.Text(x+144,y+96,Ui.Money(q.wage)+" al giorno",14,Ui.Soft,true);int k=i;
   if(h==null){if(Ui.Button(x+w-166,y+42,150,46,"Assumi "+Ui.Money(q.price),sim.Bank>=q.price,Ui.Gold,15)&&Send("lab hire "+k))Sound.Play("missione",.7f);}
   else Ui.Text(x+w-166,y+50,h.Owed>0?"Da pagare":"Al lavoro",17,h.Owed>0?Ui.Loss:Ui.Mint,true,TextAnchor.MiddleCenter,150);}
 }
}
}
