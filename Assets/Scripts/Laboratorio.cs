using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// La stanza del Principale, dietro l'unica porta del molo: trono in fondo, macchine ai lati. Si bussa, una guardia apre. La stanza sta in un posto suo, lontano dalla città: la porta ci porta dentro con una dissolvenza.
/// Qui si vede e si tocca; quanto si stampa e cosa resta lo decide Sim.
/// </summary>
public partial class Town {
 /// <summary>Angolo della stanza: la porta è a z zero, il fondo a z otto.</summary>
 static readonly Vector3 Room0=new Vector3(600,City.Top,0);
 public static readonly Vector3 BlueDoor=new Vector3(139.3f,.14f,7),Skip1=new Vector3(138.75f,.14f,11.2f);
 static readonly Vector3 Throne=new Vector3(0,.2f,7.02f),Before1=new Vector3(0,0,6.1f),Mixer=new Vector3(3.84f,0,2.0f),Racks=new Vector3(4.2f,0,5.35f),Waste=new Vector3(-2.6f,0,7.5f);
 public const string Chief="Il Principale",Guard1="La guardia";
 static Vector3 Press(int i)=>new Vector3(-3.82f,0,1.5f+i*1.62f);
 public bool InLab=>Here.x>560;
 /// <summary>Sulla carta il laboratorio sta dove c'è la sua porta.</summary>
 public static Vector3 OnMap(Vector3 p)=>p.x>560?BlueDoor:p;
 sealed class Machine {public Transform root,head,tip,reel,raw;public float at,turn;public bool was;}
 Transform lab1,heap,rawPile,outPile,skip1;readonly List<Machine> machines=new List<Machine>();readonly List<GameObject> blocks=new List<GameObject>();GameObject mixer1;Puppet boss1,guard1;float doorAge=-1,labIn,printerIn;Vector3 doorTo;float doorYaw;bool doorDone;
 Vector3 L1(Vector3 p)=>Room0+p;
 void BuildLab(){
  if(lab1)return;lab1=new GameObject("Laboratorio").transform;lab1.SetParent(transform,false);lab1.position=Room0;
  var shell=city.Spawn("LabStanza",lab1,Vector3.zero,0);foreach(var r in shell.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.TwoSided;
  void Wall(Vector3 c,Vector3 s){var b=new GameObject("Muro").AddComponent<BoxCollider>();b.transform.SetParent(lab1,false);b.center=c;b.size=s;}
  Wall(new Vector3(0,-.25f,4),new Vector3(12,.5f,11));Wall(new Vector3(-4.75f,2,4),new Vector3(.5f,5,10));Wall(new Vector3(4.75f,2,4),new Vector3(.5f,5,10));Wall(new Vector3(0,2,-.2f),new Vector3(10,5,.5f));Wall(new Vector3(0,2,8.25f),new Vector3(10,5,.5f));Wall(new Vector3(0,4.2f,4),new Vector3(10,.4f,10));
  Wall(new Vector3(0,.09f,6.95f),new Vector3(2.9f,.18f,2));Wall(new Vector3(0,1,7.3f),new Vector3(1.2f,2.2f,.9f));
  foreach(var (x,z) in new[]{(-2.3f,2.7f),(2.3f,2.7f),(-2.3f,5.4f),(2.3f,5.4f)}){var l=new GameObject("Lampada").AddComponent<Light>();l.transform.SetParent(lab1,false);l.transform.localPosition=new Vector3(x,2.3f,z);l.type=LightType.Point;l.range=7.5f;l.intensity=9;l.color=new Color(1,.9f,.76f);l.shadows=LightShadows.None;}
  void Stand(string model,Vector3 p,float yaw,Vector3 size){city.Spawn(model,lab1,p,yaw);Wall(p+Vector3.up*size.y/2,size);}
  for(int i=0;i<2;i++)Stand("ScaffaleFiches",Racks+Vector3.forward*(i*2-1),90,new Vector3(.5f,2,1.9f));Stand("BidoneScarti",Waste,0,new Vector3(.66f,.84f,.66f));
  city.Spawn("Trono",lab1,new Vector3(0,.18f,7.15f),0);boss1=new GameObject("Principale").AddComponent<Puppet>();boss1.transform.SetParent(lab1,false);boss1.transform.localPosition=Throne;boss1.transform.localRotation=Quaternion.Euler(0,180,0);boss1.Build(Look.Role("Principale",new System.Random(5)));
  heap=city.Spawn("MucchioScarti",lab1,Waste+Vector3.up*.3f,0).transform;
  for(int i=0;i<Lab.Shelf/Lab.Batch;i++){int side=i/4%2,row=i/8;blocks.Add(city.Spawn("FichesPronte",lab1,Racks+new Vector3(-.02f,.205f+row*.5f,(side*2-1)-.66f+i%4*.44f),90));}
 }
 void FillLab(){
  var w=sim.Works;
  while(machines.Count<w.Jobs.Count){int i=machines.Count;var p=Press(i);var m=new Machine{root=city.Spawn("Stampante",lab1,p,-90).transform,turn=i*1.7f};
   m.head=city.Spawn("StampanteTesta",m.root,new Vector3(0,.79f,0),0).transform;m.tip=city.Spawn("StampanteUgello",m.head,Vector3.zero,0).transform;m.reel=city.Spawn("Bobina",m.root,new Vector3(-.58f,1.3f,0),0).transform;m.raw=city.Spawn("FichesGrezze",m.root,new Vector3(0,.785f,0),0).transform;
   var b=m.root.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,.9f,0);b.size=new Vector3(1.1f,1.8f,.9f);machines.Add(m);}
  if(w.Colour&&!mixer1){mixer1=city.Spawn("Coloratrice",lab1,Mixer,90);var b=mixer1.AddComponent<BoxCollider>();b.center=new Vector3(0,.8f,0);b.size=new Vector3(1.94f,1.6f,.92f);rawPile=city.Spawn("FichesGrezze",mixer1.transform,new Vector3(-.66f,1.4f,0),0,.62f).transform;outPile=city.Spawn("FichesPronte",mixer1.transform,new Vector3(.75f,.93f,0),0,.7f).transform;}
  for(int i=0;i<blocks.Count;i++)Show1(blocks[i],w.Stock>i*Lab.Batch);Show1(heap.gameObject,w.Bin>0);heap.localPosition=Waste+Vector3.up*(.16f+.17f*w.Bin);
  if(mixer1){Show1(rawPile.gameObject,w.Mix>0);Show1(outPile.gameObject,w.Done>0);}
 }
 static void Show1(GameObject o,bool on){if(o.activeSelf!=on)o.SetActive(on);}
 /// <summary>Il cassone sul molo c'è sempre: fa parte della città.</summary>
 void Laboratory(float dt){
  if(!skip1){skip1=city.Spawn("CassoneScarti",transform,Skip1,90).transform;var b=skip1.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,.55f,0);b.size=new Vector3(1.6f,1.1f,1.05f);}
  if((labIn-=dt)<0){labIn=.25f;Listen1();if(sim.LabOpen&&(InLab||coop.Anyone(q=>q.x>560)))BuildLab();if(lab1){bool on=InLab;if(lab1.gameObject.activeSelf!=on)lab1.gameObject.SetActive(on);if(on)FillLab();}}
  if(!lab1||!InLab)return;var w=sim.Works;
  for(int i=0;i<machines.Count&&i<w.Jobs.Count;i++){
   var m=machines[i];float job=w.Jobs[i];bool runs=job>0;float done=job<0?1:runs?1-job/Lab.Print:0;Show1(m.raw.gameObject,done>.02f);m.raw.localScale=new Vector3(1,Mathf.Max(.05f,done),1);m.head.localPosition=Vector3.MoveTowards(m.head.localPosition,new Vector3(0,.79f+.07f*done+(runs?0:.34f),runs?.2f*Mathf.Sin(m.turn*.43f):.24f),dt*.6f);
   if(runs){m.turn+=dt*3.1f;m.tip.localPosition=new Vector3(.27f*Mathf.Sin(m.turn*1.9f),0,0);m.reel.Rotate(dt*36,0,0);if((m.at-=dt)<0){m.at=.42f+i*.05f;Sound.At("tasto",m.root.position,Here,.07f,9);}}
   if(m.was&&job==-1)Sound.At("livello",m.root.position,Here,.4f,14);m.was=runs;}
  if(mixer1&&w.Mix>0){var s=.01f*Mathf.Sin(Time.time*31);mixer1.transform.localPosition=Mixer+new Vector3(0,Mathf.Abs(s)*.4f,0);if((printerIn-=dt)<0){printerIn=.9f;Sound.At("striscio",L1(Mixer),Here,.1f,9);}}
  if(boss1){boss1.speed=0;boss1.pose=Motion.Pose.Sit;boss1.move.seat=.48f;}
  if(boss1&&!Seen1("principale")&&chat1==null&&doorAge<0&&panel==null&&!phone.Open&&Here.z>1.2f)Hello1();
 }
 // ---------------------------------------------------------------- la porta
 void Cross(Vector3 to,float yaw){if(doorAge>=0)return;doorAge=0;doorTo=to;doorYaw=yaw;doorDone=false;player.busy=true;Sound.Play("porta",.8f);}
 void DoorTick(float dt){
  if(doorAge<0)return;doorAge+=dt;if(!doorDone&&doorAge>.35f){doorDone=true;if(doorTo.x>560){BuildLab();lab1.gameObject.SetActive(true);FillLab();}player.Teleport(doorTo,doorYaw);labIn=0;}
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
   L(Chief,"Qui sotto si stampano le fiches. Le macchine le vendo io, il filo pure. La stanza potete usarla. Il trono no."),
   L(Chief,"Comincia con una stampante e con la macchina del colore. Carichi il filo, colori, riempi la valigetta."),
   L(Chief,"Le fiches vanno ai tavoli, col croupier o con te che dai le carte. Finché ce ne sono, quando perdi paghi in plastica. Finite quelle, paghi di tasca tua."),
   L(Chief,"E quando avrete anche la palestra, vi presto due dei miei. Gente che non fa domande."));
 }
 // ---------------------------------------------------------------- tasto E
 /// <summary>Dentro il laboratorio: la cosa più vicina fra quelle guardate. Vero se si è dentro.</summary>
 bool LabSeek(Vector3 p,Transform eye){
  if(!InLab)return false;near=null;canAt=null;thing=null;var w=sim.Works;float best=9;var flat=eye.forward;flat.y=0;flat.Normalize();
  void Try(Vector3 at,float reach,string text,System.Action act){var d=L1(at)-p;d.y=0;float m=d.magnitude;if(m>reach||m>best||m>.5f&&Vector3.Dot(flat,d.normalized)<.45f)return;best=m;hotText=text;hot=act;}
  void Do1(string cmd,string sound,string say=null){if(!Send(cmd))return;Sound.Play(sound,.7f);if(say!=null)Tell(say);labIn=0;}
  Try(new Vector3(0,0,.1f),1.9f,"Esci sul molo",()=>Cross(BlueDoor+new Vector3(-1.1f,.05f,0),-90));
  Try(Before1,2.2f,"Parla col Principale  ·  macchine, filo e uomini",()=>Show("lab"));
  for(int i=0;i<w.Jobs.Count;i++){int k=i;float j=w.Jobs[i];
   if(j==-1)Try(Press(i),1.9f,"Ritira le fiches grezze  ·  "+Lab.Batch,()=>{Do1("lab take "+k,"carta","Grezze. Ora vanno nella macchina del colore");life.Puff(L1(Press(k))+Vector3.up*1.1f,6,.08f,.5f);});
   else if(j>0)Try(Press(i),1.9f,"Stampa in corso  ·  "+Mathf.CeilToInt(j)+" minuti",()=>Tell("Ci mette un'ora di gioco, cioè un minuto vero"));
   else Try(Press(i),1.9f,w.Bin>=Lab.Bins?"Bidone degli scarti pieno":w.Spools>0?"Carica una bobina e stampa":"Manca il filo",()=>{if(w.Bin>=Lab.Bins)Tell("Svuota il bidone, poi butta il sacco nel cassone sul molo");else if(w.Spools<1)Tell("Il filo lo vende il Principale");else Do1("lab load "+k,"timbro");});}
  if(w.Colour){
   if(w.Done>0)Try(Mixer,2.2f,"Metti sullo scaffale  ·  "+w.Done+" fiches",()=>Do1("lab rack","moneta","Sullo scaffale. Da lì riempi la valigetta"));
   else if(w.Mix>0)Try(Mixer,2.2f,"Si asciugano  ·  "+Mathf.CeilToInt(w.Dry)+" minuti",()=>Tell("Mezz'ora di gioco, mezzo minuto vero"));
   else Try(Mixer,2.2f,w.Raw>0?"Colora  ·  "+Mathf.Min(w.Raw,Lab.Hopper)+" fiches grezze":"Macchina del colore  ·  vuota",()=>{if(w.Raw>0)Do1("lab mix","timbro");else Tell("Servono fiches grezze: escono dalla stampante");});}
  if(w.Stock>0&&sim.Carried<Sim.Case)Try(Racks,2.3f,"Riempi la valigetta  ·  "+Mathf.Min(w.Stock,Sim.Case-sim.Carried)+" fiches",()=>Do1("lab pack","moneta","Portale ai croupier: avvicinati al tavolo e premi E"));
  else if(sim.Carried>0)Try(Racks,2.3f,"Rimetti le fiches sullo scaffale",()=>Do1("lab store","carta"));
  if(w.Bin>0)Try(Waste,1.8f,sim.Sacks>=Lab.Sacks?"Hai già quattro sacchi":"Svuota il bidone",()=>{if(sim.Sacks>=Lab.Sacks)Tell("Prima buttali nel cassone fuori dalla porta");else Do1("lab bin","striscio","Un sacco di scarti: buttalo nel cassone sul molo");});
  return true;
 }
 /// <summary>Sul molo: la porta del Principale e il cassone.</summary>
 void QuaySeek(Vector3 p,Transform eye){
  if(hot!=null||near!=null)return;var flat=eye.forward;flat.y=0;flat.Normalize();
  bool At(Vector3 q,float reach){var d=q-p;if(Mathf.Abs(d.y)>2)return false;d.y=0;return d.magnitude<reach&&(d.magnitude<.6f||Vector3.Dot(flat,d.normalized)>.45f);}
  if(At(Skip1,2.1f)&&sim.Sacks>0){hotText="Butta gli scarti  ·  "+sim.Sacks;hot=()=>{if(Send("lab dump")){Sound.Play("urto",.5f);life.Puff(Skip1+Vector3.up*1.2f,8,.14f,.9f);Tell("Spariti");}};}
  else if(At(BlueDoor,2.2f)&&knock<0&&doorAge<0){hotText="Bussa";hot=Knock1;}
 }
 /// <summary>Al tavolo: si consegnano le fiches a chi dà le carte.</summary>
 bool FeedSeek(int index,Transform at,Vector3 p){
  var d=sim.Desks(hallNow).ElementAtOrDefault(index);if(d.unit==null||d.dealer==null&&sim.Carried<1)return false;int left=sim.Chips(hallNow,d.unit);if(sim.Carried>0?left>Sim.Tray-20:left>0)return false;
  string id=hallNow.Id,unit=d.unit,who=d.dealer!=null?d.dealer.Name:null;if(sim.Carried<1){hotText=who+" è senza fiches";hot=()=>Tell(Hint1);return true;}
  hotText=who!=null?"Dai le fiches a "+who+"  ·  ne ha "+left:"Metti le fiches sul tavolo  ·  ce ne sono "+left;hot=()=>{int n=Mathf.Min(sim.Carried,Sim.Tray-left);if(!Send("lab feed "+id+" "+unit))return;Sound.Play("moneta",.9f);life.Burst(at.position+Vector3.up*1.1f,14,0);Tell(who!=null?n+" fiches a "+who:n+" fiches sul tavolo: se perdi, paghi con quelle");floor.Refresh();};return true;
 }
 string Hint1=>sim.Works.Stock>0?"Dal Principale ce ne sono "+sim.Works.Stock+": riempi la valigetta allo scaffale":"Vanno stampate dal Principale, dietro la porta del molo. O comprale usate dal telefono, app Fiches";
 // ---------------------------------------------------------------- la prima volta, un passo alla volta
 string LabStep(){
  var w=sim.Works;if(w.Done>0)return "Asciutte. Mettile sullo scaffale con E";if(w.Mix>0)return "La macchina le sta colorando: mezzo minuto";if(w.Raw>0)return w.Colour?"Porta le fiches grezze alla macchina del colore: premi E":"Serve la macchina del colore: la vende il Principale";
  if(w.Jobs.Count==0)return "Comincia dal Principale: compra una stampante";if(w.Jobs.Any(j=>j==-1))return "Stampata finita: ritira le fiches grezze con E";if(w.Jobs.Any(j=>j>0))return w.Colour?"La stampante lavora: un minuto e sono pronte":"Mentre stampa, compra la macchina del colore dal Principale";return w.Spools>0?"Carica la bobina nella stampante: premi E":"Ora compra una bobina di filo dal Principale";
 }
 Vector3? LabAt(){
  var w=sim.Works;if(w.Done>0||w.Mix>0||w.Raw>0&&w.Colour)return Up(L1(Mixer),2);if(w.Raw>0||w.Jobs.Count==0||!w.Colour&&w.Jobs.Any(j=>j>0)||w.Spools==0&&w.Jobs.All(j=>j==0))return Up(L1(Throne),2.5f);return Up(L1(Press(Mathf.Max(0,w.Jobs.IndexOf(-1)))),2.1f);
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
  foreach(var v in sim.Mine){int low=sim.Desks(v).Count(d=>d.dealer!=null&&sim.Chips(v,d.unit)<=Sim.Low);if(low<1)continue;var gate=city.plan.rears==null?null:System.Array.Find(city.plan.rears,r=>r.place==v.Id);var home=Spot(v.Id);pins.Add(new Chart.Pin{at=gate!=null?new Vector3(gate.x,0,gate.z):new Vector3(home.x,0,home.z),icon="m_dadi",rank=2,color=Ui.Amber,label="Fiches in esaurimento  ·  "+v.Name});}
 }
 void LabReset(){roomHeard=-1;levelSeen=-1;doorAge=knock=-1;if(gate1)Destroy(gate1.gameObject);if(guard1)Destroy(guard1.gameObject);if(lab1){Destroy(lab1.gameObject);lab1=null;machines.Clear();blocks.Clear();mixer1=null;boss1=null;}}
 /// <summary>Fiches rimaste, scritte sopra ogni tavolo con un croupier.</summary>
 void DeskTags(Camera cam){
  if(hallNow==null||!sim.Has(hallNow.Id))return;int i=0;foreach(var d in sim.Desks(hallNow)){if(i>=floor.tables.Count)break;var at=floor.tables[i++].at;if(d.unit==null||d.dealer==null&&sim.Chips(hallNow,d.unit)<1||!at)continue;
   var q=cam.WorldToScreenPoint(at.position+Vector3.up*1.92f);if(q.z<.5f||q.z>9)continue;int n=sim.Chips(hallNow,d.unit);float a=Mathf.Clamp01((9-q.z)*.6f);var c=n==0?Ui.Loss:n<=Sim.Low?Ui.Amber:Ui.Ivory;string s=n==0?"senza fiches":n+" fiches";float w=Ui.Measure(s,14,true)+44,x=q.x/Ui.Scale-w/2,y=Ui.H-q.y/Ui.Scale;if(n<=Sim.Low)y+=3*Mathf.Sin(Time.time*4);
   Ui.Panel(x,y-13,w,26,Ui.A(Ui.Night,.88f*a),9);Ui.Picture(x+5,y-12,24,24,"fiches",a);Ui.Text(x+32,y-14,s,14,Ui.A(c,a),true,TextAnchor.MiddleLeft,w,false);}
 }
 // ---------------------------------------------------------------- finestre
 void LabPage(){
  var w=sim.Works;int n=w.Jobs.Count;var list=new List<Ware1>();bool max=n>=Lab.Printers.Length;var next=Lab.Printers[Mathf.Min(n,Lab.Printers.Length-1)];bool high=sim.Level>=next.level;
  list.Add(new Ware1{icon="Bobina",name="Bobina di filo",text="Basta per "+Lab.Batch+" fiches. In magazzino: "+w.Spools+" su "+Lab.Reels,price=Lab.Reel,can=w.Spools<Lab.Reels,common=true,have=w.Spools,buy=()=>{if(Send("lab reel 1"))Sound.Play("cassa",.6f);}});
  list.Add(new Ware1{icon="Bobina",name="Quattro bobine",text="La scorta per una giornata di stampe",price=Lab.Reel*4,can=w.Spools+4<=Lab.Reels,common=true,buy=()=>{if(Send("lab reel 4"))Sound.Play("cassa",.6f);}});
  list.Add(new Ware1{icon="Stampante",name="Stampante 3D",own=max?"Quattro su quattro":null,text=max?"Di più qui non ci stanno":!high?"La prossima arriva al livello "+next.level+". Adesso siete al livello "+sim.Level:"Una bobina alla volta. Ogni stampata lascia un sacco di scarti da buttare",price=next.price,can=high,common=true,have=n,stats=new[]{("Fiches all'ora",Lab.Batch.ToString(),.5f),("Macchine montate",n+"/"+Lab.Printers.Length,n/(float)Lab.Printers.Length)},buy=()=>{if(Send("lab printer")){Sound.Play("missione",.7f);labIn=0;}}});
  list.Add(new Ware1{icon="Coloratrice",name="Macchina del colore",own=w.Colour?"Già montata":null,text="Dà alle fiches grezze i colori del vostro casinò. Senza, i croupier non le vogliono",price=Lab.Painter,can=true,common=true,buy=()=>{if(Send("lab colour")){Sound.Play("missione",.7f);labIn=0;}}});
  Counter1("Il Principale","«Scegli. Il conto lo tengo io.»  ·  sullo scaffale "+w.Stock+" fiches",list,"I suoi uomini",true,()=>Show("operai"));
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
