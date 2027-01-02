using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// La stanza del Principale, dietro l'unica porta del molo: trono in fondo, le sue macchine ai lati, quattro uomini di guardia. Lui vende e basta.
/// Le macchine comprate finiscono in borsa e si posano nel vecchio magazzino in fondo al molo (Magazzino.cs), che va comprato.
/// Questa stanza sta in un posto suo, lontano dalla città: la porta ci porta dentro con una dissolvenza.
/// Qui si vede e si tocca; quanto si stampa e cosa resta lo decide Sim.
/// </summary>
public partial class Town {
 /// <summary>Angolo della stanza del Principale: la porta è a z zero, il fondo a otto.</summary>
 static readonly Vector3 Room0=new Vector3(600,City.Top,0);
 public static readonly Vector3 BlueDoor=new Vector3(139.3f,.14f,7),Skip1=new Vector3(138.75f,.14f,11.2f);
 static readonly Vector3 Throne=new Vector3(0,.18f,7.02f),Before1=new Vector3(0,0,5.6f);
 /// <summary>Le macchine del Principale: si guardano e non si toccano.</summary>
 static readonly Vector3 HisMixer=new Vector3(3.84f,0,2.0f),HisRacks=new Vector3(4.2f,0,5.35f);static Vector3 HisPress(int i)=>new Vector3(-3.82f,0,1.5f+i*1.62f);
 public const string Chief="Chipnos",Guard1="La guardia";
 public bool InLab=>Here.x>560;
 /// <summary>Sulla carta la stanza sta dove c'è la sua porta.</summary>
 public static Vector3 OnMap(Vector3 p)=>p.x>560?BlueDoor:p;
 sealed class Machine {public Transform root,head,tip,reel,raw;public float at,turn;public bool was;}
 Transform lab1,skip1;readonly List<Machine> his=new List<Machine>();readonly List<Puppet> gorillas=new List<Puppet>();Puppet boss1,guard1;float doorAge=-1,labIn,printerIn;Vector3 doorTo;float doorYaw;bool doorDone;
 Vector3 L1(Vector3 p)=>Room0+p;
 static void Wall1(Transform room,Vector3 c,Vector3 s){var b=new GameObject("Muro").AddComponent<BoxCollider>();b.transform.SetParent(room,false);b.center=c;b.size=s;}
 Transform Room1(string name,string model,Vector3 at,float w,float d,float h){
  var t=new GameObject(name).transform;t.SetParent(transform,false);t.position=at;foreach(var r in city.Spawn(model,t,Vector3.zero,0).GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.TwoSided;
  Wall1(t,new Vector3(0,-.25f,d/2),new Vector3(w+3,.5f,d+3));foreach(int s in new[]{-1,1})Wall1(t,new Vector3(s*(w/2+.25f),2,d/2),new Vector3(.5f,5,d+2));Wall1(t,new Vector3(0,2,-.2f),new Vector3(w+1,5,.5f));Wall1(t,new Vector3(0,2,d+.25f),new Vector3(w+1,5,.5f));Wall1(t,new Vector3(0,h+.5f,d/2),new Vector3(w+1,.4f,d+2));return t;
 }
 static void Lamp1(Transform room,float x,float z,float y,float range){var l=new GameObject("Lampada").AddComponent<Light>();l.transform.SetParent(room,false);l.transform.localPosition=new Vector3(x,y,z);l.type=LightType.Point;l.range=range;l.intensity=9;l.color=new Color(1,.9f,.76f);l.shadows=LightShadows.None;}
 void Stand1(Transform room,string model,Vector3 p,float yaw,Vector3 size){city.Spawn(model,room,p,yaw);Wall1(room,p+Vector3.up*size.y/2,size);}
 Machine Printer1(Transform room,Vector3 p,float turn,float yaw=-90){
  var m=new Machine{root=city.Spawn("Stampante",room,p,yaw).transform,turn=turn};m.head=city.Spawn("StampanteTesta",m.root,new Vector3(0,.79f,0),0).transform;m.tip=city.Spawn("StampanteUgello",m.head,Vector3.zero,0).transform;m.reel=city.Spawn("Bobina",m.root,new Vector3(-.58f,1.3f,0),0).transform;m.raw=city.Spawn("FichesGrezze",m.root,new Vector3(0,.785f,0),0).transform;
  var b=m.root.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,.9f,0);b.size=new Vector3(1.1f,1.8f,.9f);return m;
 }
 /// <summary>Macchina del colore con le fiches nella tramoggia e sul nastro d'uscita.</summary>
 GameObject Painter1(Transform room,Vector3 p,float yaw,out Transform raw,out Transform done){
  var o=city.Spawn("Coloratrice",room,p,yaw);var b=o.AddComponent<BoxCollider>();b.center=new Vector3(0,.8f,0);b.size=new Vector3(1.94f,1.6f,.92f);raw=city.Spawn("FichesGrezze",o.transform,new Vector3(-.66f,1.313f,0),0,.6f).transform;done=city.Spawn("FichesPronte",o.transform,new Vector3(.75f,.93f,0),0,.7f).transform;return o;
 }
 /// <summary>Uno scaffale coi suoi dodici blocchi di fiches, aggiunti in coda alla lista.</summary>
 static readonly string[] stored={"FichesPronte","BobinePosate","ValigetteVuote","ValigettaPiena"};
 Transform Rack1(Transform room,Vector3 p,float yaw,List<GameObject[]> list){
  var t=city.Spawn("ScaffaleFiches",room,p,yaw).transform;var b=t.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,1,0);b.size=new Vector3(1.9f,2,.5f);for(int i=0;i<Lab.Places;i++){var at=new Vector3(-.66f+i%4*.44f,.205f+i/4*.5f,-.02f);var set=new GameObject[4];for(int k=0;k<4;k++){set[k]=city.Spawn(stored[k],t,at,0);if(k>0)set[k].SetActive(false);}list.Add(set);}return t;
 }
 /// <summary>Il capo è un modello suo, corpo e testa: niente pezzi del guardaroba, nessuno lo può comprare, sbloccare o indossare.</summary>
 public static readonly string[] Regalia={"BossCorpo","BossTesta"};
 static readonly Vector3 BossNeck=new Vector3(0,1.795f,.07f);Transform bossHead;Vector3 bossLook;
 /// <summary>L'omino sotto non si vede: tiene la parte nei dialoghi, il gigante sopra fa la figura.</summary>
 void Crown1(Puppet p){
  p.Build(Look.Role("Principale",new System.Random(5)));foreach(var r in p.GetComponentsInChildren<Renderer>(true))r.forceRenderingOff=true;
  city.Spawn(Regalia[0],p.transform,Vector3.zero,0);bossHead=city.Spawn(Regalia[1],p.transform,BossNeck,0).transform;bossLook=Vector3.zero;
 }
 /// <summary>Segue con la testa chi entra, e quando parla la muove a tempo.</summary>
 void BossTick(float dt){
  if(!bossHead)return;var d=boss1.transform.InverseTransformPoint(player.eye.transform.position)-BossNeck-Vector3.up*.25f;bool speaks=chat1!=null&&told!=null&&told.who==Chief&&lineAge<told.text.Length/letters1;float t=Time.time;
  var goal=new Vector3(Mathf.Clamp(-Mathf.Atan2(d.y,Mathf.Max(.5f,d.z))*Mathf.Rad2Deg,-8,11),Mathf.Clamp(Mathf.Atan2(d.x,Mathf.Max(.3f,d.z))*Mathf.Rad2Deg,-34,34),0);
  if(speaks)goal+=new Vector3(2.6f*Mathf.Sin(t*7.3f)+1.4f*Mathf.Sin(t*11.9f),0,2.2f*Mathf.Sin(t*2.7f));else goal.x+=.7f*Mathf.Sin(t*1.5f);
  bossLook=Vector3.Lerp(bossLook,goal,1-Mathf.Exp(-(speaks?11:4)*dt));bossHead.localRotation=Quaternion.Euler(bossLook);
 }
 /// <summary>Torta o pomodoro nella stanza del capo: si prende la persona, non il muro invisibile che le sta intorno.</summary>
 bool LabHit(Vector3 p,Flying f){
  if(!InLab||!lab1)return false;foreach(var g in gorillas)if(g&&Touches(p,g.transform.position,.42f)){Smear(g,f.id,f.v);Send("gag hit");crowd.Say(g.transform,handsOff[0]);return true;}
  if(!bossHead)return false;var q=boss1.transform.InverseTransformPoint(p);if(q.y<.9f||q.y>2.75f||Mathf.Abs(q.x)>.55f||q.z>.6f||q.z<-.5f)return false;
  Stain1(bossHead,new Vector3(0,.37f,.345f),Quaternion.Euler(90,0,0),f.id,Creamy(f.id)?.34f:.24f,Creamy(f.id)?11:8);bossLook.x-=16;Sound.At("striscio",p,Here,.8f,24);Sound.At("urto",p,Here,.5f,24);Send("gag hit");var near1=gorillas.OrderBy(g=>(g.transform.position-Here).sqrMagnitude).FirstOrDefault();if(near1)crowd.Say(near1.transform,handsOff[0]);return true;
 }
 void BuildBoss(){
  if(lab1)return;lab1=Room1("Stanza del Principale","LabStanza",Room0,9,8,3.7f);
  Wall1(lab1,new Vector3(0,.09f,6.95f),new Vector3(2.9f,.18f,2));Wall1(lab1,new Vector3(0,.65f,7.05f),new Vector3(2.3f,1.1f,1.9f));Wall1(lab1,new Vector3(0,1.7f,7.7f),new Vector3(2.2f,3,.45f));
  foreach(var (x,z) in new[]{(-2.3f,2.7f),(2.3f,2.7f),(-2.3f,5.4f),(2.3f,5.4f)})Lamp1(lab1,x,z,2.3f,7.5f);
  city.Spawn("TronoGrande",lab1,Throne,180);boss1=new GameObject("Principale").AddComponent<Puppet>();boss1.transform.SetParent(lab1,false);boss1.transform.localPosition=Throne;boss1.transform.localRotation=Quaternion.Euler(0,180,0);Crown1(boss1);
  // le sue macchine: quattro stampanti sempre accese, il colore, gli scaffali pieni
  his.Clear();for(int i=0;i<4;i++)his.Add(Printer1(lab1,HisPress(i),i*1.7f));Painter1(lab1,HisMixer,90,out _,out _);foreach(int s in new[]{-1,1})Rack1(lab1,HisRacks+Vector3.forward*s,90,new List<GameObject[]>());
  // due uomini ai lati del trono, due ai lati della porta: guardano chi entra
  gorillas.Clear();foreach(var (x,z,yaw) in new[]{(-1.95f,6.3f,172f),(1.95f,6.3f,188f),(-1.75f,.75f,35f),(1.75f,.75f,-35f)}){var g=new GameObject("Uomo del Principale").AddComponent<Puppet>();g.transform.SetParent(lab1,false);g.transform.localPosition=new Vector3(x,0,z);g.transform.localRotation=Quaternion.Euler(0,yaw,0);g.Build(Look.Role("Bodyguard",new System.Random(40+gorillas.Count)));g.pose=Motion.Pose.Cross;Wall1(lab1,new Vector3(x,.9f,z),new Vector3(.46f,1.8f,.46f));gorillas.Add(g);}
 }
 /// <summary>Una stampante al lavoro: il piano si riempie, la testa va avanti e indietro, la bobina gira.</summary>
 void Press1(Machine m,float done,bool runs,float dt,float loud){
  Show1(m.raw.gameObject,done>.02f);m.raw.localScale=new Vector3(1,Mathf.Max(.05f,done),1);m.head.localPosition=Vector3.MoveTowards(m.head.localPosition,new Vector3(0,.79f+.07f*done+(runs?0:.34f),runs?.2f*Mathf.Sin(m.turn*.43f):.24f),dt*.6f);if(!runs)return;
  m.turn+=dt*3.1f;m.tip.localPosition=new Vector3(.27f*Mathf.Sin(m.turn*1.9f),0,0);m.reel.Rotate(dt*36,0,0);if((m.at-=dt)<0){m.at=.42f+m.root.GetSiblingIndex()%5*.05f;Sound.At("tasto",m.root.position,Here,loud,9);}
 }
 static void Show1(GameObject o,bool on){if(o.activeSelf!=on)o.SetActive(on);}
 /// <summary>I cassoni sul molo e il portone del magazzino ci sono sempre: fanno parte della città.</summary>
 void Laboratory(float dt){
  if(!skip1){foreach(var (at,yaw) in new[]{(Skip1,90f),(Skip2,238f)}){skip1=city.Spawn("CassoneScarti",transform,at,yaw).transform;var b=skip1.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,.55f,0);b.size=new Vector3(1.6f,1.1f,1.05f);}}
  if((labIn-=dt)<0){labIn=.25f;Listen1();ShutNews();bool boss=InLab,mine=sim.Works.Home&&!InLab&&(Here-DepotAt).sqrMagnitude<70*70;if(sim.LabOpen&&(boss||coop.Anyone(q=>q.x>560)))BuildBoss();if(mine)BuildDepot();if(lab1)Show1(lab1.gameObject,boss);if(depot1){Show1(depot1.gameObject,mine);if(mine)FillDepot();}}
  DepotTick(dt);if(!InLab)return;
  if(lab1){
   foreach(var m in his)Press1(m,Mathf.Repeat(m.turn*.011f,1),true,dt,.03f);if(boss1){boss1.speed=0;boss1.pose=Motion.Pose.Sit;boss1.move.seat=.48f;BossTick(dt);}
   if(boss1&&chat1==null&&doorAge<0&&panel==null&&!phone.Open){if(!Seen1("principale")){if(Here.z>1.2f)Hello1();}else if(sim.Works.Crates+(sim.Works.Tint?1:0)>0&&!Seen1("magazzino"))Away1();}return;}
 }
 // ---------------------------------------------------------------- la porta
 void Cross(Vector3 to,float yaw){if(doorAge>=0)return;doorAge=0;doorTo=to;doorYaw=yaw;doorDone=false;player.busy=true;Sound.Play("porta",.8f);}
 void DoorTick(float dt){
  if(doorAge<0)return;doorAge+=dt;if(!doorDone&&doorAge>.35f){doorDone=true;if(doorTo.x>560){BuildBoss();lab1.gameObject.SetActive(true);}player.Teleport(doorTo,doorYaw);labIn=0;}
  if(doorAge>.8f){doorAge=-1;player.busy=false;}
 }
 void DoorFade(){if(doorAge>=0)Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.015f,.02f,Mathf.Clamp01(doorAge<.4f?doorAge*3.2f:(.8f-doorAge)*3)),0);}
 // ---------------------------------------------------------------- si bussa
 static readonly string[] goAway={"Che vuoi? Qui non c'è niente. Sparisci.","Sei ancora qui? Gira al largo.","Chipnos non riceve i poveracci.","Bussa un'altra volta e ti faccio vedere il mare da sotto."},comeIn={"Ah, siete voi. Passate pure.","Chipnos vi aspetta. Pulitevi le scarpe.","Dentro, svelti. E niente domande."},lateIn={"A quest'ora? Per voi sempre. Passate pure.","Di notte Chipnos ragiona meglio. Entrate."};
 float knock=-1;int knocks;Transform gate1;Transform leaf1;bool letIn;
 void Knock1(){
  if(knock>=0)return;knock=0;hot=null;hotText=null;letIn=sim.LabOpen;Sound.Play("bussa",.8f);player.busy=letIn;
 }
 /// <summary>L'anta si spalanca, poi la guardia viene avanti dal buio: o vi caccia, o vi fa passare. Chi rientra lo fa prima che l'anta si muova.</summary>
 void KnockTick(float dt){
  if(knock<0)return;float was=knock;knock+=dt;const float open=.75f,Dark=.55f,Front=-.44f;float end=letIn?2.5f:4.6f;
  if(was<open&&knock>=open){
   var at=new Vector3(140.22f,BlueDoor.y,BlueDoor.z);gate1=city.Spawn("PortaBoss",transform,at,90).transform;leaf1=city.Spawn("AntaBoss",gate1,new Vector3(-1.12f,0,-.24f),0).transform;city.Spawn("AntaBossB",gate1,new Vector3(1.12f,0,-.24f),0);
   guard1=Cast1(Guard1,Look.Role("Guardia",new System.Random(5)),at+new Vector3(Dark,0,.38f));guard1.transform.rotation=Quaternion.Euler(0,-90,0);guard1.pose=Motion.Pose.Cross;Sound.At("porta",at,Here,.7f,20);
   string line=letIn?(sim.Night?lateIn[knocks%lateIn.Length]:comeIn[knocks%comeIn.Length]):goAway[knocks%goAway.Length];knocks++;crowd.Say(guard1.transform,line);
  }
  if(leaf1){float k=Mathf.SmoothStep(0,1,(knock-open)*3.5f)*(1-Mathf.SmoothStep(0,1,(knock-end+.45f)*(letIn?0:2.6f)));leaf1.localRotation=Quaternion.Euler(0,94*k,0);}
  // fuori solo ad anta spalancata, dentro prima che si richiuda
  if(guard1){float k=Mathf.SmoothStep(0,1,(knock-open-.35f)*1.9f)*(1-Mathf.SmoothStep(0,1,(knock-end+(letIn?.55f:1.05f))*1.9f));var p=guard1.transform.position;p.x=140.22f+Mathf.Lerp(Dark,Front,k);guard1.transform.position=p;}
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
   L(Chief,"Affare fatto. La roba è vostra, ve la portate via voi. Ma non la lasciate in giro."),
   L(Chief,"In fondo al molo c'è il vecchio magazzino. Mattoni rossi, portone verde. È in vendita, e lo vendo io."),
   L(Chief,"Sembra abbandonato da vent'anni. La polizia ci passa davanti ogni giorno e non si è mai fermata. Mettete tutto lì, dove vi pare."));
 }
 // ---------------------------------------------------------------- tasto E
 static readonly string[] handsOff={"Giù le mani.","Si guarda e basta.","Quella roba è di Chipnos."};
 /// <summary>Dal Principale o nel magazzino: la cosa più vicina fra quelle guardate. Vero se si è dentro.</summary>
 bool LabSeek(Vector3 p,Transform eye){
  bool inside=InDepot;liftCmd=null;if(!InLab&&!inside)return false;near=null;canAt=null;thing=null;float best=9;var flat=eye.forward;flat.y=0;flat.Normalize();if(inside){DepotSeek(p,flat);return true;}
  void Try(Vector3 at,float reach,string text,System.Action act){var d=Room0+at-p;d.y=0;float m=d.magnitude;if(m>reach||m>best||m>.5f&&Vector3.Dot(flat,d.normalized)<.45f)return;best=m;hotText=text;hot=act;}
  Try(new Vector3(0,0,.1f),1.9f,"Esci sul molo",()=>Cross(BlueDoor+new Vector3(-1.1f,.05f,0),-90));Try(Before1,2.2f,"Parla con Chipnos  ·  macchine, filo e uomini",()=>Show("lab"));
  void Hands1(){var g=gorillas.OrderBy(q=>(q.transform.position-p).sqrMagnitude).FirstOrDefault();if(g)crowd.Say(g.transform,handsOff[knocks++%handsOff.Length]);}
  for(int i=0;i<4;i++)Try(HisPress(i),1.7f,"Le macchine di Chipnos",Hands1);Try(HisMixer,1.9f,"Le macchine di Chipnos",Hands1);Try(HisRacks,2,"Le fiches di Chipnos",Hands1);return true;
 }
 /// <summary>Sul molo: la porta del Principale, il portone del magazzino ancora in vendita e i cassoni.</summary>
 void QuaySeek(Vector3 p,Transform eye){
  if(hot!=null||near!=null)return;var flat=eye.forward;flat.y=0;flat.Normalize();
  bool At(Vector3 q,float reach){var d=q-p;if(Mathf.Abs(d.y)>2)return false;d.y=0;return d.magnitude<reach&&(d.magnitude<.6f||Vector3.Dot(flat,d.normalized)>.45f);}
  var skip=(p-Skip1).sqrMagnitude<(p-Skip2).sqrMagnitude?Skip1:Skip2;
  if(At(skip,2.1f)&&sim.Sacks>0){hotText="Butta gli scarti  ·  "+sim.Sacks;hot=()=>{if(Send("lab dump")){Sound.Play("urto",.5f);life.Puff(skip+Vector3.up*1.2f,8,.14f,.9f);Tell("Spariti");}};}
  else if(At(BlueDoor,2.2f)&&knock<0&&doorAge<0){hotText="Bussa";hot=Knock1;}
  else if(!sim.Works.Home&&At(DepotDoor+DepotTurn*Vector3.forward*.5f,3)&&doorAge<0){if(!sim.LabOpen){hotText="Vecchio magazzino";hot=()=>Tell("Chiuso da anni, pare. Qualcuno al molo saprà di chi è");}else{hotText="Vecchio magazzino  ·  in vendita, "+Ui.Money(Lab.Home1);hot=()=>Show("deposito");}}
 }
 /// <summary>Al tavolo: si consegnano le fiches a chi dà le carte.</summary>
 bool FeedSeek(int index,Transform at,Vector3 p){
  var d=sim.Desks(hallNow).ElementAtOrDefault(index);if(d.unit==null||d.dealer==null&&sim.Carried<1)return false;int left=sim.Chips(hallNow,d.unit);if(sim.Carried>0?left>Sim.Tray-20:left>0)return false;
  string id=hallNow.Id,unit=d.unit,who=d.dealer!=null?d.dealer.Name:null;if(sim.Carried<1){hotText=who+" è senza fiches";hot=()=>Tell(Hint1);return true;}
  hotText=who!=null?"Dai le fiches a "+who+"  ·  ne ha "+left:"Metti le fiches sul tavolo  ·  ce ne sono "+left;hot=()=>{int n=Mathf.Min(sim.Carried,Sim.Tray-left);if(!Send("lab feed "+id+" "+unit))return;Sound.Play("moneta",.9f);life.Burst(at.position+Vector3.up*1.1f,14,0);Tell(who!=null?n+" fiches a "+who:n+" fiches sul tavolo: se perdi, paghi con quelle");floor.Refresh();};return true;
 }
 string Hint1=>sim.Works.Stock>0?"Al vecchio magazzino ce ne sono "+sim.Works.Stock+": riempi le valigette allo scaffale":sim.Works.Jobs.Count>0?"Stampale al vecchio magazzino, sul molo. O comprale usate dal telefono, app Fiches":"Compra una stampante da Chipnos, dietro la porta del molo. O prendile usate dal telefono, app Fiches";
 // ---------------------------------------------------------------- la prima volta, un passo alla volta
 string LabStep(){
  var w=sim.Works;if(w.Owned==0)return "Comincia da Chipnos: compra una stampante";if(!w.Home)return "Metti le macchine al sicuro: compra il vecchio magazzino, in fondo al molo";if(w.Crates>0&&w.Jobs.Count==0)return InDepot?"Scegli la stampante dalla barra in basso, col suo numero, e posala dove vuoi":"Porta la stampante nel vecchio magazzino: si entra dal portone";if(w.Tint)return InDepot?"Scegli la macchina del colore dalla barra in basso e posala dove vuoi":"Porta la macchina del colore nel vecchio magazzino";if(w.Shelves.Count==0&&w.Done+w.Raw+w.Mix>0)return w.Planks>0?"Monta lo scaffale: lì vanno le fiches pronte":"Serve uno scaffale per le fiches: lo vende Chipnos";
  if(w.Done>0)return "Asciutte. Mettile sullo scaffale con E";if(w.Mix>0)return "La macchina le sta colorando: mezzo minuto";if(w.Raw>0)return w.Colour?"Porta le fiches grezze alla macchina del colore: premi E":"Serve la macchina del colore: la vende Chipnos";
  if(w.Jobs.Any(j=>j==-1))return "Stampata finita: ritira le fiches grezze con E";if(w.Jobs.Any(j=>j>0))return w.Colour?"La stampante lavora: un minuto e sono pronte":"Mentre stampa, compra la macchina del colore da Chipnos";return w.Spools+sim.Reels>0?"Carica la bobina nella stampante: premi E":"Ora compra una bobina di filo da Chipnos";
 }
 /// <summary>La freccia porta alla stanza giusta: il punto se ci si è già, altrimenti la porta per arrivarci.</summary>
 Vector3 Toward(bool depot,Vector3 p,float h)=>depot&&InDepot?Up(D1(p),h):!depot&&InLab?Up(Room0+p,h):InLab?Up(Room0+new Vector3(0,0,.3f),2.2f):Up(depot?DepotDoor:BlueDoor,2.7f);
 static readonly Vector3 Middle1=new Vector3(0,0,5);
 Vector3? LabAt(){
  var w=sim.Works;if(w.Owned==0)return Toward(false,Throne,2.5f);if(!w.Home)return Toward(true,Vector3.zero,2.5f);if(w.Crates>0&&w.Jobs.Count==0)return Toward(true,Middle1,1.5f);if(w.Tint)return Toward(true,Middle1,1.5f);if(w.Shelves.Count==0&&w.Done+w.Raw+w.Mix>0)return w.Planks>0?Toward(true,Middle1,1.5f):Toward(false,Throne,2.5f);
  if(w.Done>0||w.Mix>0||w.Raw>0&&w.Colour)return Toward(true,w.Colour?Spot1(w.Tone):Middle1,2);if(w.Raw>0||!w.Colour&&w.Jobs.Any(j=>j>0)||w.Spools+sim.Reels==0&&w.Jobs.All(j=>j==0))return Toward(false,Throne,2.5f);return Toward(true,w.Bays.Count>0?Spot1(w.Bays[Mathf.Max(0,w.Jobs.IndexOf(-1))]):Middle1,2.1f);
 }
 Vector3? LowDesk(){
  if(hallNow!=null){int i=0;foreach(var d in sim.Desks(hallNow)){if(i>=floor.tables.Count)break;var at=floor.tables[i++].at;if(d.dealer!=null&&at&&sim.Chips(hallNow,d.unit)<Sim.Tray-20)return Up(at.position,2.3f);}}
  var v=sim.Mine.FirstOrDefault(q=>sim.Desks(q).Any(d=>d.dealer!=null&&sim.Chips(q,d.unit)<=Sim.Low));return v==null?(Vector3?)null:Rear1(v.Id)??ActAt("venue",v.Id);
 }
 // ---------------------------------------------------------------- messaggi e livelli
 float roomHeard=-1;int levelSeen=-1;
 void Listen1(){
  float last=sim.Chats.Where(c=>c.Room==Sim.Floor1).Select(c=>c.At).DefaultIfEmpty(0).Max();if(roomHeard<0||last<roomHeard)roomHeard=last;
  else if(last>roomHeard){var m=sim.Chats.Last(c=>c.Room==Sim.Floor1);roomHeard=last;News(Sim.Yard.Any(y=>y.name==m.From)?m.From+"  ·  magazzino":m.From+"  ·  croupier",m.Text,null,Ui.Amber,"fiches",6);Sound.Play("telefono",.7f);}
  int now=sim.Level;if(levelSeen<0||now<levelSeen)levelSeen=now;else if(now>levelSeen){levelSeen=now;string open=Lab.Printers.Skip(1).Any(q=>q.level==now)?"Chipnos ha una stampante in più per voi":now%5==0?"Adesso vi chiamano: «"+Sim.Rank(now)+"»":null;News(null,"Livello "+now,open,Ui.Gold,"trophy",open==null?2.4f:5);Sound.Play("livello",.7f);}
 }
 void LabPins(){
  if(sim.LabOpen)pins.Add(new Chart.Pin{at=BlueDoor,icon="m_cassa",rank=1,color=new Color32(196,150,60,255),label="Chipnos"});
  if(sim.Works.Home||sim.Works.Owned>0)pins.Add(new Chart.Pin{at=DepotDoor,icon="m_casa",rank=1,color=new Color32(150,112,78,255),label="Vecchio magazzino"});
  foreach(var v in sim.Mine){int low=sim.Desks(v).Count(d=>d.dealer!=null&&sim.Chips(v,d.unit)<=Sim.Low);if(low<1)continue;var gate=city.plan.rears==null?null:System.Array.Find(city.plan.rears,r=>r.place==v.Id);var home=Spot(v.Id);pins.Add(new Chart.Pin{at=gate!=null?new Vector3(gate.x,0,gate.z):new Vector3(home.x,0,home.z),icon="m_dadi",rank=2,color=Ui.Amber,label="Fiches in esaurimento  ·  "+v.Name});}
 }
 void LabReset(){roomHeard=-1;levelSeen=-1;doorAge=knock=-1;if(gate1)Destroy(gate1.gameObject);if(guard1)Destroy(guard1.gameObject);if(lab1){Destroy(lab1.gameObject);lab1=null;boss1=null;his.Clear();gorillas.Clear();}DepotReset();}
 /// <summary>Fiches rimaste, scritte sopra ogni tavolo con un croupier.</summary>
 void DeskTags(Camera cam){
  if(hallNow==null||!sim.Has(hallNow.Id))return;int i=0;foreach(var d in sim.Desks(hallNow)){if(i>=floor.tables.Count)break;var at=floor.tables[i++].at;if(d.unit==null||d.dealer==null&&sim.Chips(hallNow,d.unit)<1||!at)continue;
   var q=cam.WorldToScreenPoint(at.position+Vector3.up*1.92f);if(q.z<.5f||q.z>9)continue;int n=sim.Chips(hallNow,d.unit);float a=Mathf.Clamp01((9-q.z)*.6f);var c=n==0?Ui.Loss:n<=Sim.Low?Ui.Amber:Ui.Ivory;string s=n==0?"senza fiches":n+" fiches";float w=Ui.Measure(s,14,true)+44,x=q.x/Ui.Scale-w/2,y=Ui.H-q.y/Ui.Scale;if(n<=Sim.Low)y+=3*Mathf.Sin(Time.time*4);
   Ui.Panel(x,y-13,w,26,Ui.A(Ui.Night,.88f*a),9);Ui.Picture(x+5,y-12,24,24,"fiches",a);Ui.Text(x+32,y-14,s,14,Ui.A(c,a),true,TextAnchor.MiddleLeft,w,false);}
 }
 // ---------------------------------------------------------------- finestre
 void LabPage(){
  var w=sim.Works;int n=w.Owned;var list=new List<Ware1>();bool max=n>=Lab.Printers.Length;var next=Lab.Printers[Mathf.Min(n,Lab.Printers.Length-1)];bool high=sim.Level>=next.level;
  list.Add(new Ware1{icon="Bobina",name="Bobina di filo",text="Basta per "+Lab.Batch+" fiches. Va lasciata su uno scaffale: da lì la prende chi stampa. Sugli scaffali: "+w.Spools,price=Lab.Reel,can=sim.Reels<Lab.Reels,common=true,have=sim.Reels,buy=()=>{if(Send("lab reel 1"))Sound.Play("cassa",.6f);}});
  list.Add(new Ware1{icon="Bobina",name="Otto bobine",text="La scorta per chi ha più di una stampante",price=Lab.Reel*8,can=sim.Reels+8<=Lab.Reels,common=true,buy=()=>{if(Send("lab reel 8"))Sound.Play("cassa",.6f);}});
  list.Add(new Ware1{icon="ValigettaVuota",name="Valigetta vuota",text="Ci stanno "+Lab.Box+" fiches. Resta al tavolo con le fiches, quindi ne servono sempre. Sugli scaffali: "+w.Empties,price=Lab.CasePrice,can=sim.Bare<Lab.Cases,common=true,have=sim.Bare,buy=()=>{if(Send("lab cases 1"))Sound.Play("cassa",.6f);}});
  list.Add(new Ware1{icon="ValigettaVuota",name="Otto valigette",text="Per chi consegna sul serio",price=Lab.CasePrice*8,can=sim.Bare+8<=Lab.Cases,common=true,buy=()=>{if(Send("lab cases 8"))Sound.Play("cassa",.6f);}});
  list.Add(new Ware1{icon="Stampante",name="Stampante 3D",own=max?"Sei su sei":null,text=max?"Di più nel magazzino non ci stanno":!high?"La prossima arriva al livello "+next.level+". Adesso siete al livello "+sim.Level:"Ve la portate via e la posate nel magazzino, dove volete. Una bobina alla volta, e ogni stampata lascia un sacco di scarti",price=next.price,can=high,common=true,have=n,stats=new[]{("Fiches all'ora",Lab.Batch.ToString(),.5f),("Macchine vostre",n+"/"+Lab.Printers.Length,n/(float)Lab.Printers.Length)},buy=()=>{if(Send("lab printer")){Sound.Play("missione",.7f);labIn=0;Sold1();}}});
int tubs=w.Pots.Count+w.Tints;bool max2=tubs>=Lab.Painters.Length;var next2=Lab.Painters[Mathf.Min(tubs,Lab.Painters.Length-1)];bool high2=sim.Level>=next2.level;
  list.Add(new Ware1{icon="Coloratrice",name="Macchina del colore",own=max2?"Quattro su quattro":null,text=max2?"Di più nel magazzino non ci stanno":!high2?"La prossima arriva al livello "+next2.level+". Adesso siete al livello "+sim.Level:"Dà alle fiches grezze i colori del vostro casinò. Una basta per due stampanti",price=next2.price,can=high2,common=true,have=tubs,buy=()=>{if(Send("lab colour")){Sound.Play("missione",.7f);labIn=0;Sold1();}}});
  list.Add(new Ware1{icon="BancoValigette",name="Banco delle valigette",own=w.Bench!=null?"Già montato":w.Flat?"È nella vostra borsa":null,text="Qui il confezionatore riempie le valigette e le rimette sullo scaffale",price=Lab.Desk1,can=true,common=true,buy=()=>{if(Send("lab benchbuy")){Sound.Play("missione",.7f);labIn=0;Sold1();}}});
  int planks=w.Shelves.Count+w.Planks;bool full1=planks>=Lab.Boards;list.Add(new Ware1{icon="ScaffaleFiches",name="Scaffale",own=full1?"Otto su otto":null,text="Dodici posti per filo, fiches e valigette. Senza scaffali gli operai non trovano niente",price=Lab.Rack,can=!full1,common=true,have=planks,buy=()=>{if(Send("lab rackbuy")){Sound.Play("missione",.7f);labIn=0;Sold1();}}});
  Counter1("Chipnos","«Scegli. Il conto lo tengo io.»  ·  sullo scaffale "+w.Stock+" fiches",list,"I suoi uomini",true,()=>Show("operai"));
 }
 /// <summary>Comprata la prima macchina si chiude il listino, così il Principale può dire dove portarla.</summary>
 void Sold1(){if(!Seen1("magazzino")&&!sim.Works.Home){panel=null;player.busy=false;}else Tell(sim.Works.Home?"È nella barra in basso: portala al magazzino e posala dove vuoi":"È nella barra in basso. Prima però serve il vecchio magazzino, in fondo al molo");}
 void DepotPage(){
  Window("Vecchio magazzino","In fondo al molo, portone verde",700,330,2);float x=px+34,w=pw-68;
  float h=Ui.Block(x,py,"Mattoni vecchi, portone scorrevole, tanto spazio. La polizia ci passa davanti e non si ferma mai: sembra abbandonato.",18,Ui.Ivory,w);Ui.Block(x,py+h+12,"Dentro ci stanno sei stampanti, quattro macchine del colore, otto scaffali e il banco delle valigette. Decidete voi dove mettere ogni cosa.",16,Ui.Soft,w);
  if(Ui.Button(x,py+162,w,54,"Compra  ·  "+Ui.Money(Lab.Home1),sim.Bank>=Lab.Home1,Ui.Gold,19)&&Send("lab depot")){Sound.Play("missione",.8f);panel=null;player.busy=false;Tell("È vostro. Il portone si apre da solo quando arrivate");}
 }
 void YardPage(){
  bool high=sim.HandsOpen;Window("Gli uomini di Chipnos","Poi si gestiscono dal telefono, app Fiches",820,high?Sim.Yard.Length*104+96:270,2);float x=px+34,w=pw-68;
  if(!high){Ui.Block(x,py,"«I miei uomini li presto a chi ha già tre locali e una palestra. Fate i bravi, ci arrivate.»",19,Ui.Ivory,w);Ui.Text(x,py+96,"Si sbloccano con la palestra",15,Ui.Gold,true);return;}
  for(int i=0;i<Sim.Yard.Length;i++){
   var q=Sim.Yard[i];var h=sim.Hand(q.role);float y=py+i*104;Ui.Panel(x,y,w,96,Fill,14);Ui.Picture(x+14,y+12,92,72,i==0?"Stampante":i==2?"Coloratrice":i==3?"ScaffaleFiches":i==4?"BancoValigette":"fiches");Ui.Text(x+122,y+8,q.name+"  ·  "+q.role,19,Ui.Gold,true);Ui.Block(x+122,y+34,q.text+".",14,Ui.Ivory,w-310);Ui.Text(x+w-166,y+62,Ui.Money(q.wage)+" al giorno",13,Ui.Soft,true,TextAnchor.MiddleCenter,150);int k=i;
   if(h==null){if(Ui.Button(x+w-166,y+14,150,44,"Assumi "+Ui.Money(q.price),sim.Bank>=q.price,Ui.Gold,15)&&Send("lab hire "+k))Sound.Play("missione",.7f);}
   else Ui.Text(x+w-166,y+24,h.Owed>0?"Da pagare":"Al lavoro",17,h.Owed>0?Ui.Loss:Ui.Mint,true,TextAnchor.MiddleCenter,150);}
 }
}
}
