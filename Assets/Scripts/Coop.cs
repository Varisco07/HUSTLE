using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using UnityEngine;
namespace Hustle {
/// <summary>Un collegamento a righe di testo: rete locale o Steam, il gioco non fa differenza.</summary>
public abstract class Link:IDisposable {
 public int Id;public string Name="Socio",Look="",Key="";public bool Greeted;
 public abstract bool Closed{get;}public abstract void Send(string line);public abstract string Take();public abstract void Dispose();
}
/// <summary>
/// Collegamento a righe di testo su TCP, senza dipendenze da Unity. I thread leggono, il gioco consuma da Take.
/// </summary>
public sealed class Wire:Link {
 public const int Port=27815,Limit=65536;
 readonly TcpClient socket;readonly StreamWriter writer;readonly Queue<string> inbox=new Queue<string>();readonly Queue<string> outbox=new Queue<string>();readonly AutoResetEvent ready=new AutoResetEvent(false);
 volatile bool closed;public override bool Closed=>closed;
 public Wire(TcpClient s){
  socket=s;s.NoDelay=true;s.SendTimeout=4000;var stream=s.GetStream();writer=new StreamWriter(stream,new UTF8Encoding(false)){NewLine="\n"};
  Run(()=>{
   var b=new StringBuilder();var data=new byte[2048];var text=new char[2048];var utf=Encoding.UTF8.GetDecoder();int n;
   while((n=stream.Read(data,0,data.Length))>0){
    int k=utf.GetChars(data,0,n,text,0);
    for(int i=0;i<k;i++){
     if(text[i]=='\n'){lock(inbox){if(inbox.Count<512)inbox.Enqueue(b.ToString());}b.Clear();}
     else if(b.Length<Limit)b.Append(text[i]);else return; // riga anomala: si chiude
    }
   }
  });
  Run(()=>{while(!closed){ready.WaitOne(500);while(true){string l;lock(outbox){if(outbox.Count==0)break;l=outbox.Dequeue();}writer.WriteLine(l);}writer.Flush();}});
 }
 void Run(Action work)=>new Thread(()=>{try{work();}catch(Exception e) when(e is IOException||e is SocketException||e is ObjectDisposedException||e is InvalidOperationException){}Dispose();}){IsBackground=true}.Start();
 public override void Send(string line){if(closed)return;lock(outbox){if(outbox.Count>256)return;outbox.Enqueue(line.Replace("\n"," "));}ready.Set();}
 public override string Take(){lock(inbox)return inbox.Count>0?inbox.Dequeue():null;}
 public override void Dispose(){closed=true;try{socket.Close();}catch(SocketException){}try{ready.Set();}catch(ObjectDisposedException){}}
}
/// <summary>Comandi che un ospite può inviare all'host. Le vincite restano limitate.</summary>
public static class Guard {
 static readonly HashSet<string> known=new HashSet<string>{"dev","crew","lab","end","rush","toss","gag","tombola","ballo","chat","gig","collect","baron","foil","duel","settle","can","hand","bet","win","buy","sell","pay","hire","fire","move","rob","fence","choose","taxi","turf","drink","bump","ko","mend","fight","claim","side","bribe","sleep","venue","till","bank","dent","fix","rise","fit","style","open","raid","bounce","deal","name","order","pack","set","load","unload","see","bus","use","eat","meet","debt","street","find","note","cone","ledger","breach","grab","alarm","flee"};
 public static bool Allow(string line){
  if(string.IsNullOrEmpty(line)||line.Length>64)return false;var a=line.Split(' ');if(!known.Contains(a[0]))return false;
  if(a[0]=="win"||a[0]=="hand"||a[0]=="bet"||a[0]=="deal")return a.Length>1&&int.TryParse(a[1],NumberStyles.Integer,CultureInfo.InvariantCulture,out int v)&&v>=(a[0]=="hand"?-Sim.GigLimit:-19999)&&v<=(a[0]=="hand"?Sim.GigLimit:a[0]=="deal"?4000:30000);
  return true;
 }
}
/// <summary>Cooperativa locale da 1 a 4: l'host esegue Sim, gli altri inviano comandi e ricevono lo stato.</summary>
public class Coop:MonoBehaviour {
 /// <summary>Personaggi e mezzi che esistono per colpa di un giocatore: il suo cliente, chi lo insegue, l'auto lasciata al bordo.</summary>
 class Extra {public Puppet body;public Traffic.Car car;public string look="";public Vector3 goal;public float yaw,seen;}
 class Ghost {public int paint;public readonly Dictionary<string,Extra> extras=new Dictionary<string,Extra>();public GameObject prop;public Traffic.Car car;public string mode="";public Puppet body;public Vector3 goal;public float yaw;public string look="",name="";public float seen,pace;}
 Town town;TcpListener listener;readonly List<Link> wires=new List<Link>();Link host;readonly Dictionary<int,Ghost> ghosts=new Dictionary<int,Ghost>();
 float next,state,beat,stage;int ids=1,me;volatile string failed;volatile TcpClient dialed;bool dialing;
 public string Error{get;private set;}
 public bool Guest=>host!=null;public bool Hosting{get;private set;}public bool Online=>Hosting||host!=null;
 public Steam steam{get;private set;}public bool Ready{get;private set;}
 public string Label=>Hosting?"In squadra "+(wires.Count(w=>w.Greeted)+1)+"/4":host!=null?(Ready?"Collegato all'host":"Collegamento…"):"";
 /// <summary>Tavolini nel vicolo: uno per ogni persona in partita, e quale è il mio.</summary>
 public int Desks{get;private set;}=1;public int Desk{get;private set;}float knock;
 /// <summary>Quello che si detta a voce per far entrare un amico: il codice della stanza. Mai un indirizzo.</summary>
 public string Ticket=>Online&&steam!=null&&steam.On?steam.Code:"";
 /// <summary>Partite aperte nella stessa casa, per chi gioca senza Steam.</summary>
 public readonly Vicini nearby=new Vicini();
 public void JoinNear(Vicini.Party p){if(p!=null)Join(p.where);}
 /// <summary>Nomi sui banchetti, nello stesso ordine per tutti.</summary>
 public string[] Crew{get{if(Hosting)return new[]{town.nick}.Concat(wires.Where(w=>w.Greeted).Select(w=>w.Name)).ToArray();return host!=null&&crew.Length>0?crew:new[]{town.nick};}}string[] crew=new string[0];
 void Seats(){if(!Hosting)return;Present();int n=1;foreach(var w in wires)if(w.Greeted)n++;Desks=n;Desk=0;int i=1;foreach(var w in wires)if(w.Greeted)w.Send("T;"+n+";"+i+++";"+string.Join(";",Crew));}
 public void Begin(Town t){
  town=t;Application.runInBackground=true;if(Capture.Enabled||Town.SkipLobby)return;Wake();
 }
 void Wake(){
  steam=Steam.Shared;steam.Arrived=l=>{if(wires.Count>=3){l.Dispose();return;}l.Id=ids++;wires.Add(l);};
  steam.Leaving=()=>Stop();steam.Reached=l=>{host=l;Error=null;Hello();town.Joined();};steam.Failed=s=>{Error=s;town.Tell(s);};
 }
 void Hello()=>host.Send("H;"+town.nick+";"+town.look.Pack()+";"+Town.Pid);
 /// <summary>Chi c'è adesso: serve ai soldi personali, ai premi a testa e a chi deve andare a letto.</summary>
 void Present(){town.sim.Roll(Hosting?new[]{Town.Pid}.Concat(wires.Where(w=>w.Greeted).Select(w=>w.Key)):new string[0]);}
 public IEnumerable<string> Names(){yield return town.nick+" (tu)";if(Hosting)foreach(var w in wires)if(w.Greeted)yield return w.Name;if(host!=null)foreach(var g in ghosts.Values)yield return g.name;}
 public void Host(){
  Stop();Error=null;Hosting=true;town.sim.Share(true);town.sim.Enter(Town.Pid,town.nick);if(steam!=null)steam.World=town.world?.Id??"";steam?.Host();try{listener=new TcpListener(IPAddress.Any,Wire.Port);listener.Start(4);}catch(SocketException e){listener=null;if(steam==null||!steam.On){Hosting=false;Error="Porta "+Wire.Port+" non disponibile: "+e.SocketErrorCode;}}
 }
 /// <summary>Cinque lettere sono un codice stanza Steam, il resto è una partita nella stessa casa.</summary>
 public void Join(string address){
  address=(address??"").Trim();if(steam!=null&&steam.On&&address.Length==5&&address.IndexOf('.')<0){Error="Cerco la stanza…";steam.Find(address);return;}
  if(dialing)return;Stop();Error=null;failed=null;dialed=null;dialing=true;
  new Thread(()=>{var c=new TcpClient();try{if(!c.ConnectAsync(address.Trim(),Wire.Port).Wait(5000))throw new TimeoutException();dialed=c;}
   catch(Exception e) when(e is AggregateException||e is SocketException||e is TimeoutException||e is ArgumentException||e is FormatException){c.Close();failed="La partita non risponde: chiedi se è ancora aperta";}}){IsBackground=true}.Start();
 }
 public void Stop(){
  bool was=Hosting;
  listener?.Stop();listener=null;Hosting=false;steam?.Quit();foreach(var w in wires)w.Dispose();wires.Clear();host?.Dispose();host=null;Ready=false;Desks=1;Desk=0;foreach(var g in ghosts.Values)Drop(g);ghosts.Clear();if(town.crowd){town.crowd.Ask=null;town.crowd.Self=0;}if(town.traffic)town.traffic.Remote=false;if(was)Present();
 }
 void Drop(Ghost g){if(g.prop)Destroy(g.prop);if(g.body)Destroy(g.body.gameObject);if(g.car!=null)Destroy(g.car.root.gameObject);foreach(var e in g.extras.Values)Drop(e);g.extras.Clear();}
 void Drop(Extra e){if(e.body)Destroy(e.body.gameObject);if(e.car!=null)Destroy(e.car.root.gameObject);}
 /// <summary>I personaggi al seguito degli altri giocatori, visti da qui.</summary>
 void Troupe(string[] a){
  if(a.Length<3||!int.TryParse(a[1],out int id)||id==me&&host!=null||!ghosts.TryGetValue(id,out var g))return;float now=Time.unscaledTime;int n=0;
  foreach(var s in a[2].Split('|')){
   var q=s.Split('~');if(q.Length<9||n++>9)continue;float N(int i)=>float.TryParse(q[i],NumberStyles.Float,CultureInfo.InvariantCulture,out float v)&&!float.IsNaN(v)&&!float.IsInfinity(v)?Mathf.Clamp(v,-400,400):0;var at=new Vector3(N(2),N(3),N(4));
   if(!g.extras.TryGetValue(q[0],out var e))g.extras[q[0]]=e=new Extra();e.seen=now;e.goal=at;e.yaw=N(5);
   if(q[0].StartsWith("car")){if(e.look!=q[1]){e.look=q[1];Drop(e);var m=q[1].Split(':');e.car=Traffic.Known(m[0])?Traffic.Dress(town.city,m[0],transform,Phone.Paint(m.Length>1&&int.TryParse(m[1],out int p)?p:1)):null;if(e.car!=null)e.car.root.SetPositionAndRotation(at,Quaternion.Euler(0,e.yaw,0));}continue;}
   if(!e.body||e.look!=q[1]){bool fresh=!e.body;if(fresh){e.body=new GameObject("Comparsa").AddComponent<Puppet>();e.body.transform.SetParent(transform,false);e.body.transform.position=at;}e.look=q[1];e.body.Build(Look.Unpack(q[1]),q[8]=="1"?"Polizia":"");}
   e.body.pose=(Motion.Pose)Mathf.Clamp((int)N(6),0,Enum.GetValues(typeof(Motion.Pose)).Length-1);e.body.speed=Mathf.Clamp(N(7),0,6);
  }
 }
 void Move(Ghost g){
  float k=1-Mathf.Exp(-9*Time.deltaTime);foreach(var q in g.extras.ToArray()){var e=q.Value;if(Time.unscaledTime-e.seen>1.2f){Drop(e);g.extras.Remove(q.Key);continue;}var t=e.car!=null?e.car.root:e.body?e.body.transform:null;if(!t)continue;t.position=(t.position-e.goal).sqrMagnitude>36?e.goal:Vector3.Lerp(t.position,e.goal,k);t.rotation=Quaternion.Slerp(t.rotation,Quaternion.Euler(0,e.yaw,0),k);}
 }
 /// <summary>Un personaggio che esiste nella partita di un altro, ma che riguarda tutti.</summary>
 public Puppet Actor(string key){foreach(var g in ghosts.Values)if(g.extras.TryGetValue(key,out var e)&&e.body)return e.body;return null;}
 /// <summary>Amici a piedi e liberi, con il loro nome.</summary>
 public IEnumerable<(Vector3 at,string name)> Strollers(){foreach(var g in ghosts.Values)if(g.body&&g.car==null&&(g.mode==""||g.mode==null))yield return (g.goal,g.name);}
 string Mine(int id){var b=new StringBuilder("E;"+id+";");foreach(var (key,look,p,yaw,pose,speed,law) in town.Cast2())b.Append(key).Append('~').Append(look).Append('~').Append(F(p.x)).Append('~').Append(F(p.y)).Append('~').Append(F(p.z)).Append('~').Append((int)yaw).Append('~').Append((int)pose).Append('~').Append(F(speed)).Append('~').Append(law?1:0).Append('|');return b.ToString();}
 /// <summary>Messaggio per una persona sola.</summary>
 public void Whisper(string key,string s){foreach(var w in wires)if(w.Greeted&&w.Key==key)w.Send("N;"+s);}
 void OnDestroy(){nearby.Dispose();Stop();steam?.Detach();}
 /// <summary>Gesto e colpo fra amici: passano dall'host, che controlla distanza e ritmo.</summary>
 public void Swing(int hand,int kind){if(!Online)return;string l="J;"+(host!=null?me:0)+";"+hand+";"+kind;if(host!=null)host.Send(l);else foreach(var w in wires)if(w.Greeted)w.Send(l);}
 public bool Punch(Vector3 from,Vector3 view,float reach,out Vector3 at){
  at=default;int best=-1;foreach(var q in ghosts){var g=q.Value;if(!g.body||g.car!=null)continue;var d=g.body.transform.position-from;if(Mathf.Abs(d.y)>1.1f)continue;d.y=0;float m=d.magnitude;if(m>=reach||m>.35f&&Vector3.Dot(view,d/m)<.68f)continue;reach=m;best=q.Key;at=g.body.transform.position;}
  if(best<0)return false;string l="F;"+best+";"+F(view.x)+";"+F(view.z);if(host!=null)host.Send(l);else Strike(0,l.Split(';'));return true;
 }
 readonly Dictionary<int,float> lastHit=new Dictionary<int,float>();
 /// <summary>Solo sull'host: il pugno di from arriva a chi è davvero lì vicino, dieci danni e non più di quattro al secondo.</summary>
 void Strike(int from,string[] a){
  if(a.Length<4||!int.TryParse(a[1],out int to)||to==from||lastHit.TryGetValue(from,out float t)&&Time.unscaledTime-t<.22f)return;
  Vector3? Where(int id)=>id==0?town.BodyAt:ghosts.TryGetValue(id,out var g)?g.goal:(Vector3?)null;var p=Where(from);var q=Where(to);if(p==null||q==null||(p.Value-q.Value).sqrMagnitude>9)return;lastHit[from]=Time.unscaledTime;
  string l="F;"+from+";"+a[2]+";"+a[3];if(to==0)Hurt(l.Split(';'));else foreach(var w in wires)if(w.Id==to&&w.Greeted)w.Send(l);
 }
 void Hurt(string[] a){if(a.Length<4)return;float N(string s)=>float.TryParse(s,NumberStyles.Float,CultureInfo.InvariantCulture,out float v)&&!float.IsNaN(v)?Mathf.Clamp(v,-1,1):0;town.Punched(new Vector3(N(a[2]),0,N(a[3])));}
 void Gesture(string[] a){if(a.Length>3&&int.TryParse(a[1],out int id)&&int.TryParse(a[2],out int h)&&int.TryParse(a[3],out int k)&&ghosts.TryGetValue(id,out var g)&&g.body)g.body.move.Throw(Mathf.Clamp(h,0,1),Mathf.Clamp(k,0,2),.03f);}
 /// <summary>La pallina del ping pong: dall'uno all'altro, senza passare dai conti.</summary>
 public void Rally(string s){if(host!=null)host.Send("B;"+s);else Ball(0,("B;"+s).Split(';'));}
 void Ball(int from,string[] a){string l="B;"+from+";"+string.Join(";",a.Skip(1));if(from!=0)town.Rally(l.Split(';'));foreach(var w in wires)if(w.Greeted&&w.Id!=from)w.Send(l);}
 /// <summary>L'amico più vicino che sta giocando: gli si può dare una mano distraendo chi ha davanti.</summary>
 public int Busy(Vector3 p,float reach,out string name){int best=-1;name="";float d=reach*reach;foreach(var q in ghosts){var g=q.Value;if(!g.body||g.mode!="=carton"&&g.mode!="=deal"&&g.mode!="=stool")continue;var v=g.body.transform.position-p;if(Mathf.Abs(v.y)>2)continue;v.y=0;if(v.sqrMagnitude<d){d=v.sqrMagnitude;best=q.Key;name=g.name;}}return best;}
 public void Decoy(int to,int kind){if(host!=null)host.Send("X;"+to+";"+kind);else foreach(var w in wires)if(w.Greeted&&w.Id==to)w.Send("X;0;"+kind);}
 void Cover(int from,int kind){ghosts.TryGetValue(from,out var g);town.Covered(g?.name??"Socio",g?.body?g.body.transform:null,kind);}
 public int Me1=>host!=null?me:0;
 public string NameOf(int id)=>ghosts.TryGetValue(id,out var g)?g.name:"Socio";
 public void Command(string c)=>host?.Send("C;"+c);
 public void Announce(string s){foreach(var w in wires)if(w.Greeted)w.Send("N;"+s);}
 public void Positions(List<Vector3> list){foreach(var g in ghosts.Values)if(g.body)list.Add(g.body.transform.position);}
 public bool Anyone(System.Func<Vector3,bool> where){foreach(var g in ghosts.Values)if(g.body&&where(g.body.transform.position))return true;return false;}
 public void Pins(List<Chart.Pin> list){foreach(var g in ghosts.Values)if(g.body)list.Add(new Chart.Pin{at=Town.OnMap(g.body.transform.position),icon="m_socio",rank=2,color=new Color32(170,92,230,255),label=g.name});}
 static string F(float v)=>v.ToString("F2",CultureInfo.InvariantCulture);
 string Me(int id){var p=town.BodyAt;return "P;"+id+";"+F(p.x)+";"+F(p.y)+";"+F(p.z)+";"+F(town.Facing)+";"+town.look.Pack()+";"+town.nick+";"+town.Mode+";"+town.Paint1;}
 void Place(string[] a){
  if(a.Length<8||!int.TryParse(a[1],out int id)||id==me&&host!=null)return;
  float N(int i)=>float.TryParse(a[i],NumberStyles.Float,CultureInfo.InvariantCulture,out float v)&&!float.IsNaN(v)&&!float.IsInfinity(v)?Mathf.Clamp(v,-400,400):0;
  if(!ghosts.TryGetValue(id,out var g)){if(ghosts.Count>=3)return;g=new Ghost{body=new GameObject("Socio "+id).AddComponent<Puppet>()};ghosts[id]=g;town.traffic.obstacles.Add(g.body.transform);}
  g.goal=new Vector3(N(2),N(3),N(4));g.yaw=N(5);g.name=a[7].Length>14?a[7].Substring(0,14):a[7];g.seen=Time.unscaledTime;
  if(a.Length>9)int.TryParse(a[9],out g.paint);Travel(g,a.Length>8?a[8]:"");
  if(g.look!=a[6]){g.look=a[6];g.body.Build(Look.Unpack(a[6]));g.body.transform.position=g.goal;}
 }
 /// <summary>L'amico alla guida si vede col suo mezzo; in auto l'omino resta dentro.</summary>
 void Travel(Ghost g,string mode){
  if(g.mode==mode)return;g.mode=mode;if(g.prop){Destroy(g.prop);g.prop=null;}if(g.car!=null){Destroy(g.car.root.gameObject);g.car=null;}
  if(Traffic.Known(mode)){g.car=Traffic.Dress(town.city,mode,transform,Phone.Paint(g.paint));g.car.root.SetPositionAndRotation(g.goal,Quaternion.Euler(0,g.yaw,0));}
  if(!g.body)return;string act=mode.Split(':')[0],thing=mode.Contains(':')?mode.Substring(mode.IndexOf(':')+1):"";var b=g.body;b.pose=Motion.Pose.Stand;b.phoning=act=="=phone";b.eating=act=="=eat"?.85f:0;b.low=act=="=low";b.move.push=0;b.Hold(null);
  if(g.car!=null)Traffic.Settle(b,mode);
  else switch(act){case "=box":case "=guard":b.pose=Motion.Pose.Box;b.move.cover=act=="=guard";break;case "=sit":b.pose=Motion.Pose.Sit;Town.Settle(b,thing);break;case "=lounge":b.pose=Motion.Pose.Lounge;Town.Settle(b,thing);break;case "=stool":b.pose=Motion.Pose.Stool;break;case "=lie":b.pose=Motion.Pose.Lie;b.move.seat=thing=="66"?.66f:.24f;break;case "=dance":b.pose=Motion.Pose.Dance;break;case "=use":b.pose=Motion.Pose.Use;break;case "=carton":b.pose=Motion.Pose.Use;g.prop=town.city.Spawn("Cartone",transform,g.goal+Vector3.forward*1.1f,0);break;case "=deal":b.pose=Motion.Pose.Deal;break;case "=pong":b.pose=Motion.Pose.Box;break;case "=phone":b.Hold(town.city.Spawn("Food_telefono",transform,Vector3.zero,0,.09f));break;case "=eat":if(Sim.Food.Contains(thing))b.Hold(town.city.Spawn("Food_"+thing,transform,Vector3.zero,0,HandPair.Ways.TryGetValue(thing,out var w)?w.size*.9f:.07f));break;}
 }
 /// <summary>Quanti amici ci sono adesso.</summary>
 public int Company=>ghosts.Count;
 /// <summary>Una notizia per tutti gli altri, che non passa dai conti: lanci, bucce, urla.</summary>
 public void Cast(string s){if(!Online)return;if(host!=null)host.Send("G;"+me+";"+s);else Pass(0,"G;0;"+s);}
 /// <summary>Un pezzetto di voce.</summary>
 public void Talk(string s){if(!Online)return;if(host!=null)host.Send("V;"+me+";"+s);else Pass(0,"V;0;"+s);}
 void Pass(int from,string line){foreach(var w in wires)if(w.Greeted&&w.Id!=from)w.Send(line);}
 void Gossip1(string[] a){if(a.Length<3||!int.TryParse(a[1],out int from))return;if(a[0]=="G")town.Heard(from,a[2]);else if(ghosts.TryGetValue(from,out var g)&&g.body)town.voce.Hear(from,a,g.body,g.name);}
 /// <summary>Un oggetto in volo tocca un amico?</summary>
 public bool Touch(Vector3 p,int but,out Puppet who){who=null;foreach(var q in ghosts){var g=q.Value;if(q.Key==but||!g.body||g.car!=null&&g.mode!="Skateboard")continue;var f=g.body.transform.position;float y=p.y-f.y;if(y<.05f||y>1.95f)continue;f.y=p.y;if((f-p).sqrMagnitude<.14f){who=g.body;return true;}}return false;}
 int trips;
 void Update(){try{Beat();}catch(Exception e) when(!(e is OutOfMemoryException)){if(trips++<5)Debug.LogException(e);}}
 void Beat(){
  if(town==null)return;steam?.Tick();if(steam!=null&&!steam.On&&town.Lobbying&&!Online&&(knock-=Time.unscaledDeltaTime)<0){knock=3;Wake();}
  if(Hosting&&listener!=null)nearby.Call(town.world?.Name??"La banda",town.nick,wires.Count(w=>w.Greeted)+1,Time.unscaledTime);else if(town.Lobbying&&!Online)nearby.Listen(Time.unscaledTime);
  if(dialing&&(dialed!=null||failed!=null)){dialing=false;if(dialed!=null){host=new Wire(dialed);dialed=null;Hello();}else Error=failed;}
  if(Hosting){
   while(listener!=null&&listener.Pending()){var c=listener.AcceptTcpClient();if(wires.Count>=3){c.Close();continue;}wires.Add(new Wire(c){Id=ids++});}
   for(int i=wires.Count-1;i>=0;i--){
    var w=wires[i];string l;
    while((l=w.Take())!=null){
     var a=l.Split(';');
     if(a[0]=="H"&&!w.Greeted){w.Greeted=true;w.Name=a.Length>1&&a[1].Length>0?a[1].Substring(0,Math.Min(14,a[1].Length)):"Socio";string key=a.Length>3&&a[3].Length>0?a[3]:"ospite"+w.Id;if(key==Town.Pid||wires.Any(o=>o!=w&&o.Greeted&&o.Key==key))key+=w.Id;w.Key=town.sim.Enter(key,w.Name);w.Send("W;"+w.Id+";"+w.Key+";"+(town.world?.Id??"")+";"+(town.world?.Name??""));w.Send("S;"+town.sim.Save());town.Tell(w.Name+" si è unito alla banda");Seats();}
     else if(!w.Greeted)continue;
     else if(a[0]=="C"&&a.Length>1){if(Guard.Allow(a[1])){town.SendAs(w.Key,a[1]);state=0;}}
     else if(a[0]=="F")Strike(w.Id,a);
     else if(a[0]=="X"&&a.Length>2&&int.TryParse(a[1],out int to1)&&int.TryParse(a[2],out int what1)){if(to1==0)Cover(w.Id,what1);else foreach(var o in wires)if(o.Greeted&&o.Id==to1)o.Send("X;"+w.Id+";"+what1);}
     else if(a[0]=="E"&&a.Length>2){a[1]=w.Id.ToString();Troupe(a);string line=string.Join(";",a);foreach(var o in wires)if(o!=w&&o.Greeted)o.Send(line);}
     else if((a[0]=="G"||a[0]=="V")&&a.Length>2){a[1]=w.Id.ToString();string line=string.Join(";",a);Pass(w.Id,line);Gossip1(a);}
     else if(a[0]=="M"&&a.Length>2)town.crowd.Serve(w.Id,a.Skip(1).ToArray());
     else if(a[0]=="B"&&a.Length>1)Ball(w.Id,a);
     else if(a[0]=="J"&&a.Length>3){a[1]=w.Id.ToString();Gesture(a);string line=string.Join(";",a);foreach(var o in wires)if(o!=w&&o.Greeted)o.Send(line);}
     else if(a[0]=="P"&&a.Length>7){a[1]=w.Id.ToString();Place(a);string line=string.Join(";",a);foreach(var o in wires)if(o!=w&&o.Greeted)o.Send(line);}
    }
    if(w.Closed){wires.RemoveAt(i);if(ghosts.TryGetValue(w.Id,out var g)){Drop(g);ghosts.Remove(w.Id);}town.crowd.Gone(w.Id);foreach(var o in wires)if(o.Greeted)o.Send("L;"+w.Id);if(w.Greeted)town.Tell(w.Name+" ha lasciato la città");Seats();}
   }
  }
  if(host!=null){
   string l;while((l=host.Take())!=null){
    var a=l.Split(new[]{';'},2);if(a.Length<2)continue;
    if(a[0]=="W"){var q=a[1].Split(';');int.TryParse(q[0],out me);if(q.Length>1)town.sim.Who=q[1];if(q.Length>3&&q[2]!="")town.world=new World{Id=q[2],Name=Worlds.Tidy(q[3]),Online=true};town.crowd.Self=me;town.crowd.Ask=s=>host?.Send("M;"+s);town.traffic.Remote=true;}
    else if(a[0]=="Q")town.crowd.Unpack(a[1]);else if(a[0]=="U")town.traffic.flow.Unpack(a[1]);else if(a[0]=="E")Troupe(l.Split(';'));else if(a[0]=="B")town.Rally(l.Split(';'));
    else if(a[0]=="S"){if(town.sim.Load(a[1])){Ready=true;town.Synced();if(town.Lobbying)town.Welcome();}}
    else if(a[0]=="G"||a[0]=="V")Gossip1(l.Split(';'));else if(a[0]=="N")town.Tell(a[1]);else if(a[0]=="L"){if(int.TryParse(a[1],out int gone)&&ghosts.TryGetValue(gone,out var left)){Drop(left);ghosts.Remove(gone);}}
    else if(a[0]=="X"){var q=a[1].Split(';');if(q.Length>1&&int.TryParse(q[0],out int who1)&&int.TryParse(q[1],out int what1))Cover(who1,what1);}
    else if(a[0]=="P")Place(l.Split(';'));else if(a[0]=="F")Hurt(l.Split(';'));else if(a[0]=="J")Gesture(l.Split(';'));
    else if(a[0]=="T"){var q=a[1].Split(';');if(q.Length>1&&int.TryParse(q[0],out int n)&&int.TryParse(q[1],out int k)){Desks=n;Desk=k;crew=q.Skip(2).Take(4).ToArray();}}
   }
   if(host.Closed){if(!town.Lobbying)town.Save();Stop();Error="Chi ospitava ha chiuso la partita";if(!town.Lobbying)town.ToMenu(false);}
  }
  float now=Time.unscaledTime;
  if(Online&&now>next){
   next=now+.08f;if(host!=null&&!town.Lobbying&&now>beat){beat=now+2;host.Send("K;");}
   if(host!=null&&!town.Lobbying)host.Send(Me(me));
   if(now>stage){stage=now+.2f;if(host!=null&&!town.Lobbying)host.Send(Mine(me));if(Hosting&&wires.Any(w=>w.Greeted)&&!town.Lobbying){string m=Mine(0),c="Q;"+town.crowd.Pack(),u="U;"+town.traffic.flow.Pack();foreach(var w in wires)if(w.Greeted){w.Send(m);w.Send(c);w.Send(u);}}}
   if(Hosting){if(!town.Lobbying){string p=Me(0);foreach(var w in wires)if(w.Greeted)w.Send(p);}if(now>state){state=now+.5f;string s="S;"+town.sim.Save();foreach(var w in wires)if(w.Greeted)w.Send(s);}}
  }
  foreach(var g in ghosts.Values){
   Move(g);if(!g.body)continue;var t=g.body.transform;var before=t.position;t.position=Vector3.Distance(before,g.goal)>6?g.goal:Vector3.Lerp(before,g.goal,1-Mathf.Exp(-11*Time.deltaTime));
   t.rotation=Quaternion.Slerp(t.rotation,Quaternion.Euler(0,g.yaw,0),1-Mathf.Exp(-11*Time.deltaTime));var d=t.position-before;d.y=0;float pace=Time.deltaTime>0?d.magnitude/Time.deltaTime:0;if(g.car!=null){g.pace=Mathf.Lerp(g.pace,pace,Time.deltaTime*5);g.body.move.steer=Mathf.Lerp(g.body.move.steer,Mathf.Clamp(Mathf.DeltaAngle(t.eulerAngles.y,g.yaw)/14,-1,1),Time.deltaTime*6);g.body.move.push=g.mode=="Skateboard"&&g.pace>1&&(g.pace<7.6f||Time.time%4.6f<1.7f)?1:0;}if(g.mode=="Skateboard"){bool up=t.position.y-City.Near(t.position)>.14f;if(!up&&g.body.move.leap>=0)g.body.move.Touch(.7f);g.body.move.leap=up?.5f:-1;}g.body.speed=g.car!=null?0:Mathf.Clamp(pace,0,6);g.body.air=g.mode=="=air";
   if(g.car!=null){float s=City.Near(t.position+t.forward)-City.Near(t.position-t.forward);g.car.root.SetPositionAndRotation(t.position,Quaternion.LookRotation(t.forward+Vector3.up*Mathf.Clamp(s*.5f,-.5f,.5f)));Traffic.Spin(g.car,pace*Time.deltaTime,0);t.position+=Vector3.zero;}
  }
 }
}
}
