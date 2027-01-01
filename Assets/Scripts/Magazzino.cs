using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Il vecchio magazzino in fondo al molo: un posto vero, si entra dal portone. Le macchine comprate si portano con sé e si posano dove si vuole.
/// Cosa si può posare e dove lo decide Lab; qui si vede l'anteprima, si aprono le ante e si fanno camminare gli operai.
/// </summary>
public partial class Town {
 /// <summary>Angolo del magazzino: il portone è a z zero, il fondo a dieci.</summary>
 public static readonly Vector3 DepotAt=new Vector3(118.2f,.14f,-24.6f);public static readonly Quaternion DepotTurn=Quaternion.Euler(0,238,0);
 public static readonly Vector3 DepotDoor=D1(new Vector3(0,0,-.9f)),Skip2=D1(new Vector3(5.6f,0,-.85f));
 static readonly Vector3 Waste=new Vector3(6.1f,0,9.1f);
 public static Vector3 D1(Vector3 p)=>DepotAt+DepotTurn*p;static Vector3 Local1(Vector3 p)=>Quaternion.Inverse(DepotTurn)*(p-DepotAt);
 static Vector3 Spot1(Bay b)=>new Vector3(b.X,.015f,b.Z);
 static bool Under(Vector3 p){var q=Local1(p);return Mathf.Abs(q.x)<6.9f&&q.z>.1f&&q.z<9.9f&&q.y>-1&&q.y<6;}
 public bool InDepot=>Under(Here);
 sealed class Hand1 {public Puppet body;public readonly List<Vector3> path=new List<Vector3>();public float wait,yaw,gone;public int step;public bool striking;}
 Transform depot1,heap,rawPile,outPile,leafA,leafB;GameObject mixer1;float gateOpen,laneIn;readonly List<Machine> machines=new List<Machine>();readonly List<Transform> racks=new List<Transform>();readonly List<GameObject> blocks=new List<GameObject>();readonly Hand1[] hands1={new Hand1(),new Hand1()};
 void BuildDepot(){
  if(depot1)return;depot1=new GameObject("Dentro il magazzino").transform;depot1.SetParent(transform,false);depot1.SetPositionAndRotation(DepotAt,DepotTurn);
  foreach(float x in new[]{-2.9f,2.9f})foreach(float z in new[]{2.8f,7.2f})Lamp1(depot1,x,z,3.5f,9.5f);
  Stand1(depot1,"BidoneScarti",Waste,0,new Vector3(.66f,.84f,.66f));heap=city.Spawn("MucchioScarti",depot1,Waste+Vector3.up*.3f,0).transform;
  Stand1(depot1,"Crates",new Vector3(-5.9f,0,9.1f),0,new Vector3(1.4f,.9f,1.0f));
 }
 static void Seat1(Transform t,Bay b){var p=Spot1(b);if((t.localPosition-p).sqrMagnitude>1e-6f||Mathf.Abs(Mathf.DeltaAngle(t.localEulerAngles.y,b.Turn))>.1f){t.localPosition=p;t.localRotation=Quaternion.Euler(0,b.Turn,0);}}
 void FillDepot(){
  var w=sim.Works;while(machines.Count>w.Bays.Count){Destroy(machines[machines.Count-1].root.gameObject);machines.RemoveAt(machines.Count-1);}
  while(machines.Count<w.Bays.Count)machines.Add(Printer1(depot1,Spot1(w.Bays[machines.Count]),machines.Count*1.7f,w.Bays[machines.Count].Turn));for(int i=0;i<machines.Count;i++)Seat1(machines[i].root,w.Bays[i]);
  if(w.Colour&&!mixer1)mixer1=Painter1(depot1,Spot1(w.Tone),w.Tone.Turn,out rawPile,out outPile);if(mixer1){Show1(mixer1,w.Colour);if(w.Colour)Seat1(mixer1.transform,w.Tone);}
  while(racks.Count>w.Shelves.Count){Destroy(racks[racks.Count-1].gameObject);racks.RemoveAt(racks.Count-1);blocks.RemoveRange(racks.Count*12,12);}
  while(racks.Count<w.Shelves.Count)racks.Add(Rack1(depot1,Spot1(w.Shelves[racks.Count]),w.Shelves[racks.Count].Turn,blocks));for(int i=0;i<racks.Count;i++)Seat1(racks[i],w.Shelves[i]);
  for(int i=0;i<blocks.Count;i++)Show1(blocks[i],w.Stock>i*Lab.Batch);Show1(heap.gameObject,w.Bin>0);heap.localPosition=Waste+Vector3.up*(.16f+.17f*w.Bin);
  if(mixer1&&w.Colour){Show1(rawPile.gameObject,w.Mix>0);Show1(outPile.gameObject,w.Done>0);}
 }
 // ---------------------------------------------------------------- portone
 void GateTick(float dt){
  if(!leafA){foreach(int s in new[]{-1,1}){var o=city.Spawn("PortoneMagazzino",transform,Vector3.zero,0).transform;o.rotation=DepotTurn*Quaternion.Euler(0,s<0?0:180,0);var b=o.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,1.83f,0);b.size=new Vector3(2.2f,3.66f,.14f);if(s<0)leafA=o;else leafB=o;}gateOpen=-1;}
  bool Close(Vector3 p){var q=Local1(p);return Mathf.Abs(q.x)<4.2f&&Mathf.Abs(q.z)<4.4f&&q.y>-2&&q.y<4;}
  bool open=sim.Works.Home&&(Close(Here)||coop.Anyone(Close)||hands1.Any(h=>h.body&&h.gone<=0&&Mathf.Abs(h.body.transform.localPosition.z)<2.2f&&Mathf.Abs(h.body.transform.localPosition.x)<2));
  float was=gateOpen,goal=open?1:0;gateOpen=was<0?goal:Mathf.MoveTowards(was,goal,dt*.9f);if(was==gateOpen)return;if(was==0||was==1)Sound.At("striscio",D1(Vector3.up),Here,.6f,22);
  float k=Mathf.SmoothStep(0,1,gateOpen),x=Mathf.Lerp(1.1f,3.2f,k);leafA.position=D1(new Vector3(-x,0,-.32f));leafB.position=D1(new Vector3(x,0,-.32f));
 }
 void DepotTick(float dt){
  GateTick(dt);if(!depot1||!depot1.gameObject.activeSelf)return;var w=sim.Works;
  for(int i=0;i<machines.Count&&i<w.Jobs.Count;i++){var m=machines[i];float job=w.Jobs[i];bool runs=job>0;Press1(m,job<0?1:runs?1-job/Lab.Print:0,runs,dt,.07f);if(m.was&&job==-1)Sound.At("livello",m.root.position,Here,.4f,14);m.was=runs;}
  if(mixer1&&w.Colour&&w.Mix>0){mixer1.transform.localPosition=Spot1(w.Tone)+new Vector3(0,Mathf.Abs(.004f*Mathf.Sin(Time.time*31)),0);if((printerIn-=dt)<0){printerIn=.9f;Sound.At("striscio",mixer1.transform.position,Here,.1f,9);}}
  for(int i=0;i<2;i++)Work1(i,dt);
 }
 // ---------------------------------------------------------------- gli operai
 static readonly string[] busy1={"La bobina va cambiata prima che finisca","Se vibra è normale. Se smette, no","Le fiches rosse escono meglio","Non toccare il piano, scotta"},away2={"Un giro e torno","Ai tavoli ci penso io","Palestra, poi officina. Strada breve"},noPay={"Prima i soldi, poi le fiches","Senza paga non muovo un dito"};
 /// <summary>Ulisse gira fra le macchine, Zeno fa la spola fra scaffale e locali. Senza paga stanno a braccia conserte.</summary>
 void Work1(int i,float dt){
  var h=hands1[i];var man=sim.Hand(Sim.Yard[i].role);if(man==null){if(h.body)Destroy(h.body.gameObject);h.body=null;h.path.Clear();h.gone=0;return;}
  float side=i==0?-1:1;if(!h.body){h.body=new GameObject(man.Name).AddComponent<Puppet>();h.body.transform.SetParent(depot1,false);h.body.transform.localPosition=new Vector3(side*.6f,.015f,-3);h.body.transform.localRotation=Quaternion.identity;h.body.Build(Floor.Person(man));h.path.Clear();h.path.Add(new Vector3(side*.6f,.015f,.8f));h.step=i;h.wait=.5f;h.gone=0;h.striking=false;}
  var t=h.body.transform;if(h.gone>0){if((h.gone-=dt)>0)return;Show1(h.body.gameObject,true);h.path.Clear();h.path.Add(new Vector3(side*.6f,.015f,.8f));}
  if(man.Idle!=h.striking){h.striking=man.Idle;h.path.Clear();h.wait=0;}
  if(h.path.Count>0){
   var d=h.path[0]-t.localPosition;d.y=0;float far=d.magnitude;if(far<.05f){h.path.RemoveAt(0);return;}var dir=d/far;
   // davanti a qualcuno ci si ferma
   var me=Local1(Here)-t.localPosition;me.y=0;if(me.magnitude<.75f&&Vector3.Dot(me.normalized,dir)>.3f){h.body.speed=0;h.body.pose=Motion.Pose.Stand;return;}
   h.body.pose=Motion.Pose.Stand;h.body.speed=1.35f;t.localPosition=Vector3.MoveTowards(t.localPosition,h.path[0],dt*1.35f);t.localRotation=Quaternion.Slerp(t.localRotation,Quaternion.LookRotation(dir),dt*8);return;}
  h.body.speed=0;
  if(t.localPosition.z<-2.5f){h.gone=10+Random.value*10;Show1(h.body.gameObject,false);h.step=0;h.wait=0;return;}
  t.localRotation=Quaternion.Slerp(t.localRotation,Quaternion.Euler(0,h.yaw,0),dt*6);h.body.pose=h.striking?Motion.Pose.Cross:h.step==9?Motion.Pose.Stand:Motion.Pose.Use;if((h.wait-=dt)>0)return;
  if((laneIn-=dt)>0)return;laneIn=.15f;var w=sim.Works;h.wait=3.5f+Random.value*3.5f;
  void Go((float x,float z) at,float yaw){h.yaw=yaw;h.path.Clear();foreach(var (x,z) in w.Route((t.localPosition.x,t.localPosition.z),at))h.path.Add(new Vector3(x,.015f,z));}
  if(h.striking){Go((side*2.7f,2.9f),180);h.wait=30;return;}
  if(i==1){ // Zeno: prende dallo scaffale, esce, torna
   if(h.step==0&&w.Shelves.Count>0){var b=w.Shelves[Random.Range(0,w.Shelves.Count)];Go(Lab.Before("shelf",b),b.Turn);h.step=1;}
   else if(h.step==1&&w.Stock>0){Go((.5f,.8f),180);h.path.Add(new Vector3(.5f,.015f,-3.2f));h.step=0;h.wait=0;}
   else{Go((2.6f,3.2f),200);h.step=w.Stock>0?0:9;if(h.step==9)h.wait=12;if(h.step==9&&w.Stock>0)h.step=0;}return;}
  int ready=w.Jobs.IndexOf(-1);int n=w.Bays.Count+(w.Colour?1:0)+w.Shelves.Count;if(n==0){Go((-2.6f,3.2f),160);h.step=9;h.wait=10;return;}h.step=0;
  int pick=ready>=0?ready:w.Done>0&&w.Colour?w.Bays.Count:Random.Range(0,n);string kind=pick<w.Bays.Count?"printer":pick==w.Bays.Count&&w.Colour?"colour":"shelf";var bay=kind=="printer"?w.Bays[pick]:kind=="colour"?w.Tone:w.Shelves[Mathf.Min(w.Shelves.Count-1,pick-w.Bays.Count-(w.Colour?1:0))];Go(Lab.Before(kind,bay),bay.Turn);
 }
 // ---------------------------------------------------------------- posare le macchine
 static readonly Dictionary<string,(string kind,string model)> movable=new Dictionary<string,(string,string)>{{"stampante",("printer","Stampante")},{"coloratrice",("colour","Coloratrice")},{"scaffale",("shelf","ScaffaleFiches")}};
 string placing;Transform shape1,pad;readonly List<(Renderer r,Material[] own)> shell1=new List<(Renderer,Material[])>();Material[] padInk;int spin;float placeAge;bool placeOk,placeRed;Bay placeAt;string liftCmd,liftItem;
 public bool Placing=>placing!=null;
 /// <summary>Dalla barra: dentro il magazzino si sceglie il punto, fuori si dice dove andare.</summary>
 void Unwrap(string id){
  if(placing==id){PutAway();return;}PutAway();if(!sim.Works.Home){Tell("Serve un posto sicuro: il vecchio magazzino, in fondo al molo");return;}if(!InDepot){Tell("Portala nel vecchio magazzino, sul molo: lì scegli tu dove metterla");return;}
  Hold1(id);
 }
 void Hold1(string id){
  BuildDepot();placing=id;placeAge=0;spin=0;placeRed=false;var (kind,model)=movable[id];shape1=city.Spawn(model,depot1,Vector3.zero,0).transform;if(kind=="printer")city.Spawn("StampanteTesta",shape1,new Vector3(0,1.13f,.24f),0);
  shell1.Clear();foreach(var r in shape1.GetComponentsInChildren<Renderer>()){r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;shell1.Add((r,r.sharedMaterials));}
  var o=GameObject.CreatePrimitive(PrimitiveType.Cube);Destroy(o.GetComponent<Collider>());pad=o.transform;pad.name="Piazzola";pad.SetParent(shape1,false);var (w,d)=Lab.Size(kind);pad.localPosition=new Vector3(0,.012f,0);pad.localScale=new Vector3(w*2+.14f,.012f,d*2+.14f);o.GetComponent<Renderer>().shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;o.GetComponent<Renderer>().sharedMaterial=city.Mat("NeonGreen");Sound.Play("tocco",.5f);
 }
 void PutAway(){if(shape1)Destroy(shape1.gameObject);shape1=pad=null;placing=null;shell1.Clear();}
 /// <summary>Con la macchina in mano: segue lo sguardo, si appoggia ai muri, diventa rossa dove non ci sta.</summary>
 bool PlaceTick(Controls input,float dt){
  if(placing==null)return false;placeAge+=dt;if(!InDepot||!shape1||sim.Held(placing)<1&&placeAge>1.5f||input.lift||input.phone||input.slot>0){PutAway();return input.slot>0&&belt==input.slot-1;}
  if(input.pulse||input.wheel!=0){spin+=input.wheel<0?-90:90;Sound.Play("tocco",.3f);}
  hot=null;hotText=null;near=null;thing=null;canAt=null;liftCmd=null;var (kind,_)=movable[placing];var eye=player.eye.transform;var me=Local1(Here);var look1=Quaternion.Inverse(DepotTurn)*(Third?player.transform.forward*1.6f+Vector3.down:eye.forward);var flat=new Vector3(look1.x,0,look1.z);
  float reach=look1.y<-.05f?Mathf.Clamp(1.55f/-look1.y*flat.magnitude,1.35f,5):5;var at=me+flat.normalized*reach;
  // vicino a un muro gli dà le spalle; in mezzo alla sala guarda chi la posa
  float l=at.x+Lab.Side,r=Lab.Side-at.x,b=Lab.Back-at.z,f=at.z-Lab.Front,least=Mathf.Min(Mathf.Min(l,r),Mathf.Min(b,f));int turn=least>1.1f?Mathf.RoundToInt(Mathf.Atan2(flat.x,flat.z)*Mathf.Rad2Deg/90)*90:least==b?0:least==r?90:least==l?270:180;
  var bay=new Bay(0,0,turn+spin);var h=bay.Half(kind);bay.X=Mathf.Clamp(Mathf.Round(at.x*10)/10,-Lab.Side+h.x+.02f,Lab.Side-h.x-.02f);bay.Z=Mathf.Clamp(Mathf.Round(at.z*10)/10,Lab.Front+h.z+.02f,Lab.Back-h.z-.02f);
  /* mai addosso a qualcuno: né a chi posa né agli amici */bool On(Vector3 who){var q=Local1(who);return q.y>-1&&q.y<3&&Mathf.Abs(q.x-placeAt.X)<h.x+.36f&&Mathf.Abs(q.z-placeAt.Z)<h.z+.36f;}
  int cx=Mathf.RoundToInt(bay.X*100),cz=Mathf.RoundToInt(bay.Z*100);placeAt=new Bay(cx/100f,cz/100f,bay.Turn);placeOk=sim.Works.Fits(kind,placeAt)&&!On(Here)&&!coop.Anyone(On);
  shape1.localPosition=Vector3.Lerp(shape1.localPosition,Spot1(placeAt),placeAge<.1f?1:1-Mathf.Exp(-22*dt));shape1.localRotation=Quaternion.Slerp(shape1.localRotation,Quaternion.Euler(0,placeAt.Turn,0),placeAge<.1f?1:1-Mathf.Exp(-18*dt));
  if(placeRed==placeOk){placeRed=!placeOk;var red=city.Mat("NeonRed");foreach(var (q,own) in shell1)q.sharedMaterials=placeRed?own.Select(_=>red).ToArray():own;pad.GetComponent<Renderer>().sharedMaterial=city.Mat(placeRed?"NeonRed":"NeonGreen");}
  if(input.use||input.press){if(!placeOk){Tell("Qui non ci sta: spostala un po'");Sound.Play("delusione",.3f);return true;}
   if(Send("lab place "+kind+" "+cx+" "+cz+" "+placeAt.Turn)){Sound.Play("missione",.6f);life.Puff(D1(Spot1(placeAt))+Vector3.up*.2f,8,.14f,.9f);Tell(kind=="shelf"?"Montato. Ci stanno "+Lab.Board+" fiches":kind=="colour"?"Montata. Aspetta solo le fiches grezze":sim.Works.Spools>0?"Montata. Carica una bobina":"Montata. Il filo lo vende Fichanos");labIn=0;PutAway();}}
  return true;
 }
 void PlaceHud(){
  if(placing!=null){Ui.Key(Ui.W/2-170,Ui.H-236,"Q","Gira");Ui.Key(Ui.W/2+20,Ui.H-236,"DX","Rimetti via");}else if(liftCmd!=null&&hotText!=null)Ui.Key(Ui.W/2-40,Ui.H-236,"F","Sposta");
 }
 /// <summary>F: si riprende in mano una macchina ferma per metterla altrove.</summary>
 void Lift1(){string id=liftItem;if(!Send(liftCmd)){Tell(id=="scaffale"?"Prima svuotalo: le fiches non stanno sugli altri":"Prima deve finire, e restare vuota");return;}labIn=0;liftCmd=null;Hold1(id);}
 // ---------------------------------------------------------------- tasto E, dentro il magazzino
 void DepotSeek(Vector3 p,Vector3 flat){
  var w=sim.Works;float best=9;liftCmd=null;
  void Try(Vector3 at,float reach,string text,System.Action act,string lift=null,string item=null){var d=D1(at)-p;d.y=0;float m=d.magnitude;if(m>reach||m>best||m>.5f&&Vector3.Dot(flat,d.normalized)<.45f)return;best=m;hotText=text;hot=act;liftCmd=lift;liftItem=item;}
  void Do1(string cmd,string sound,string say=null){if(!Send(cmd))return;Sound.Play(sound,.7f);if(say!=null)Tell(say);labIn=0;}
  for(int i=0;i<w.Jobs.Count;i++){int k=i;float j=w.Jobs[i];var at=Spot1(w.Bays[i]);
   if(j==-1)Try(at,1.9f,"Ritira le fiches grezze  ·  "+Lab.Batch,()=>{Do1("lab take "+k,"carta","Grezze. Ora vanno nella macchina del colore");life.Puff(D1(at)+Vector3.up*1.1f,6,.08f,.5f);});
   else if(j>0)Try(at,1.9f,"Stampa in corso  ·  "+Mathf.CeilToInt(j)+" minuti",()=>Tell("Ci mette un'ora di gioco, cioè un minuto vero"));
   else Try(at,1.9f,w.Bin>=Lab.Bins?"Bidone degli scarti pieno":w.Spools>0?"Carica una bobina e stampa":"Manca il filo",()=>{if(w.Bin>=Lab.Bins)Tell("Svuota il bidone, poi butta il sacco nel cassone sul molo");else if(w.Spools<1)Tell("Il filo lo vende Fichanos");else Do1("lab load "+k,"timbro");},"lab lift printer "+k,"stampante");}
  if(w.Colour){var at=Spot1(w.Tone);
   if(w.Done>0)Try(at,2.2f,"Metti sullo scaffale  ·  "+w.Done+" fiches",()=>{if(w.Room<=w.Stock)Tell(w.Shelves.Count==0?"Serve uno scaffale: lo vende Fichanos":"Scaffali pieni: svuotali, o comprane un altro");else Do1("lab rack","moneta","Sullo scaffale. Da lì riempi la valigetta");});
   else if(w.Mix>0)Try(at,2.2f,"Si asciugano  ·  "+Mathf.CeilToInt(w.Dry)+" minuti",()=>Tell("Mezz'ora di gioco, mezzo minuto vero"));
   else Try(at,2.2f,w.Raw>0?"Colora  ·  "+Mathf.Min(w.Raw,Lab.Hopper)+" fiches grezze":"Macchina del colore  ·  vuota",()=>{if(w.Raw>0)Do1("lab mix","timbro");else Tell("Servono fiches grezze: escono dalla stampante");},"lab lift colour","coloratrice");}
  for(int i=0;i<w.Shelves.Count;i++){var at=Spot1(w.Shelves[i]);string lift="lab lift shelf "+i;
   if(w.Stock>0&&sim.Carried<Sim.Case)Try(at,2,"Riempi la valigetta  ·  "+Mathf.Min(w.Stock,Sim.Case-sim.Carried)+" fiches",()=>Do1("lab pack","moneta","Portale ai croupier: avvicinati al tavolo e premi E"),lift,"scaffale");
   else if(sim.Carried>0)Try(at,2,"Rimetti le fiches sullo scaffale",()=>{if(w.Room<=w.Stock)Tell("Scaffali pieni: svuotali, o comprane un altro");else Do1("lab store","carta");},lift,"scaffale");
   else Try(at,2,"Scaffale vuoto",()=>Tell("Qui vanno le fiches colorate"),lift,"scaffale");}
  if(w.Bin>0)Try(Waste,1.8f,sim.Sacks>=Lab.Sacks?"Hai già quattro sacchi":"Svuota il bidone",()=>{if(sim.Sacks>=Lab.Sacks)Tell("Prima buttali nel cassone qui fuori");else Do1("lab bin","striscio","Un sacco di scarti: buttalo nel cassone sul molo");});
  for(int i=0;i<2;i++){var h=hands1[i];var man=sim.Hand(Sim.Yard[i].role);if(man==null||!h.body||h.gone>0)continue;int n=i;
   if(man.Owed>0)Try(h.body.transform.localPosition,1.7f,"Paga "+man.Name+"  ·  "+Ui.Money(man.Settle),()=>{if(!sim.CanPay(man.Settle))Tell("Non bastano i soldi");else Do1("settle "+sim.Staff.IndexOf(man),"cassa");});
   else Try(h.body.transform.localPosition,1.2f,"Parla con "+man.Name,()=>{var lines=man.Idle?noPay:n==0?busy1:away2;crowd.Say(h.body.transform,lines[knocks++%lines.Length]);});}
 }
 void DepotReset(){PutAway();if(depot1)Destroy(depot1.gameObject);depot1=null;mixer1=null;machines.Clear();blocks.Clear();racks.Clear();foreach(var h in hands1){h.body=null;h.path.Clear();h.gone=0;}}
 // ---------------------------------------------------------------- sale chiuse
 string shutSeen;
 /// <summary>Alla porta sul retro o dentro la sala chiusa da voi: E e si riapre, senza cercare il telefono.</summary>
 void Reopen1(){
  if(hot!=null||near!=null)return;var v=hallNow;if(v==null&&city.plan.rears!=null){var r=System.Array.Find(city.plan.rears,q=>(new Vector3(q.x,q.y,q.z)-Here).sqrMagnitude<12&&sim.Has(q.place));if(r!=null)v=Venues.Find(r.place);}
  if(v==null||!sim.Closed.Contains(v.Id)||sim.Reopens(v)>0)return;hotText="Riapri "+v.Name;hot=()=>{if(Send("open "+v.Id+" 1")){Sound.Play("porta",.6f);Tell("Riaperto: la squadra e i clienti stanno arrivando");floor.Refresh();}};
 }
 /// <summary>Se la sala è ferma lo si dice: i croupier non arrivano finché non riapre.</summary>
 void ShutNews(){
  var v=hallNow;if(v==null&&city.plan.rears!=null){var r=System.Array.Find(city.plan.rears,q=>(new Vector3(q.x,q.y,q.z)-Here).sqrMagnitude<36&&sim.Has(q.place));if(r!=null)v=Venues.Find(r.place);}
  if(v==null||!sim.Has(v.Id)){shutSeen=null;return;}int day=sim.Reopens(v);string s=day>0?"Sigillato dalla polizia: croupier e clienti tornano il giorno "+day:sim.Closed.Contains(v.Id)?"L'avete chiuso voi: premete E qui per riaprirlo":!v.Palace&&sim.Back(v)&&sim.Minute<360?"La sala apre alle 6: fino ad allora i croupier sono a casa":null;
  string key=s==null?null:v.Id+s;if(key==shutSeen)return;shutSeen=key;if(s!=null)News(v.Name,s,null,Ui.Amber,"m_dadi",7);
 }
}
}
