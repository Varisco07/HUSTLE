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
 public int Id;public string Name="Socio",Look="";public bool Greeted;
 public abstract bool Closed{get;}public abstract void Send(string line);public abstract string Take();public abstract void Dispose();
}
/// <summary>
/// Collegamento a righe di testo su TCP, senza dipendenze da Unity. I thread leggono, il gioco consuma da Take.
/// </summary>
public sealed class Wire:Link {
 public const int Port=27815,Limit=16384;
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
 static readonly HashSet<string> known=new HashSet<string>{"can","hand","bet","win","buy","sell","pay","hire","fire","move","rob","fence","talent","dare","choose","job","taxi","turf","drink","bump","ko","mend","fight","claim","side","bribe","sleep","venue","back","fit","style","open","raid","bounce","deal","name","order","pack","set","load","unload","see","bus","use","eat","meet","debt","street","find","note","cone","ledger","breach","grab","alarm","flee"};
 public static bool Allow(string line){
  if(string.IsNullOrEmpty(line)||line.Length>64)return false;var a=line.Split(' ');if(!known.Contains(a[0]))return false;
  if(a[0]=="win"||a[0]=="hand"||a[0]=="bet"||a[0]=="deal")return a.Length>1&&int.TryParse(a[1],NumberStyles.Integer,CultureInfo.InvariantCulture,out int v)&&v>=(a[0]=="hand"?-Punters.Limit:-19999)&&v<=(a[0]=="hand"?Punters.Limit:a[0]=="deal"?4000:30000);
  return true;
 }
}
/// <summary>Cooperativa locale da 1 a 4: l'host esegue Sim, gli altri inviano comandi e ricevono lo stato.</summary>
public class Coop:MonoBehaviour {
 class Ghost {public GameObject prop;public Traffic.Car car;public string mode="";public Puppet body;public Vector3 goal;public float yaw;public string look="",name="";public float seen,pace;}
 Town town;TcpListener listener;readonly List<Link> wires=new List<Link>();Link host;readonly Dictionary<int,Ghost> ghosts=new Dictionary<int,Ghost>();
 float next,state,beat;int ids=1,me;volatile string failed;volatile TcpClient dialed;bool dialing;
 public string Error{get;private set;}
 public bool Guest=>host!=null;public bool Hosting{get;private set;}public bool Online=>Hosting||host!=null;
 public Steam steam{get;private set;}public bool Ready{get;private set;}
 public string Label=>Hosting?"In squadra "+(wires.Count(w=>w.Greeted)+1)+"/4":host!=null?(Ready?"Collegato all'host":"Collegamento…"):"";
 public string LocalAddress{get{
  try{using var s=new Socket(AddressFamily.InterNetwork,SocketType.Dgram,0);s.Connect("192.0.2.1",9);return ((IPEndPoint)s.LocalEndPoint).Address.ToString();}catch(SocketException){return "127.0.0.1";}}}
 /// <summary>Tavolini nel vicolo: uno per ogni persona in partita, e quale è il mio.</summary>
 public int Desks{get;private set;}=1;public int Desk{get;private set;}float knock;
 /// <summary>Nomi sui banchetti, nello stesso ordine per tutti.</summary>
 public string[] Crew{get{if(Hosting)return new[]{town.nick}.Concat(wires.Where(w=>w.Greeted).Select(w=>w.Name)).ToArray();return host!=null&&crew.Length>0?crew:new[]{town.nick};}}string[] crew=new string[0];
 void Seats(){if(!Hosting)return;int n=1;foreach(var w in wires)if(w.Greeted)n++;Desks=n;Desk=0;int i=1;foreach(var w in wires)if(w.Greeted)w.Send("T;"+n+";"+i+++";"+string.Join(";",Crew));}
 public void Begin(Town t){
  town=t;Application.runInBackground=true;if(Capture.Enabled||Town.SkipLobby)return;Wake();
 }
 void Wake(){
  steam=new Steam();steam.Arrived=l=>{if(wires.Count>=3){l.Dispose();return;}l.Id=ids++;wires.Add(l);};
  steam.Leaving=()=>Stop();steam.Reached=l=>{host=l;Error=null;host.Send("H;"+town.nick+";"+town.look.Pack());town.Joined();};steam.Failed=s=>{Error=s;town.Tell(s);};
 }
 public IEnumerable<string> Names(){yield return town.nick+" (tu)";if(Hosting)foreach(var w in wires)if(w.Greeted)yield return w.Name;if(host!=null)foreach(var g in ghosts.Values)yield return g.name;}
 public void Host(){
  Stop();Error=null;Hosting=true;steam?.Host();try{listener=new TcpListener(IPAddress.Any,Wire.Port);listener.Start(4);}catch(SocketException e){listener=null;if(steam==null||!steam.On){Hosting=false;Error="Porta "+Wire.Port+" non disponibile: "+e.SocketErrorCode;}}
 }
 /// <summary>Cinque lettere sono un codice stanza Steam, il resto è un indirizzo di rete.</summary>
 public void Join(string address){
  address=(address??"").Trim();if(steam!=null&&steam.On&&address.Length==5&&address.IndexOf('.')<0){Error="Cerco la stanza…";steam.Find(address);return;}
  if(dialing)return;Stop();Error=null;failed=null;dialed=null;dialing=true;
  new Thread(()=>{var c=new TcpClient();try{if(!c.ConnectAsync(address.Trim(),Wire.Port).Wait(5000))throw new TimeoutException();dialed=c;}
   catch(Exception e) when(e is AggregateException||e is SocketException||e is TimeoutException||e is ArgumentException||e is FormatException){c.Close();failed="Nessuna partita a questo indirizzo";}}){IsBackground=true}.Start();
 }
 public void Stop(){
  listener?.Stop();listener=null;Hosting=false;steam?.Quit();foreach(var w in wires)w.Dispose();wires.Clear();host?.Dispose();host=null;Ready=false;Desks=1;Desk=0;foreach(var g in ghosts.Values){if(g.prop)Destroy(g.prop);if(g.body)Destroy(g.body.gameObject);if(g.car!=null)Destroy(g.car.root.gameObject);}ghosts.Clear();
 }
 void OnDestroy(){Stop();steam?.Dispose();}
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
 public void Command(string c)=>host?.Send("C;"+c);
 public void Announce(string s){foreach(var w in wires)if(w.Greeted)w.Send("N;"+s);}
 public void Positions(List<Vector3> list){foreach(var g in ghosts.Values)if(g.body)list.Add(g.body.transform.position);}
 public void Pins(List<Chart.Pin> list){foreach(var g in ghosts.Values)if(g.body)list.Add(new Chart.Pin{at=g.body.transform.position,icon="m_socio",rank=2,color=new Color32(170,92,230,255),label=g.name});}
 static string F(float v)=>v.ToString("F2",CultureInfo.InvariantCulture);
 string Me(int id){var p=town.BodyAt;return "P;"+id+";"+F(p.x)+";"+F(p.y)+";"+F(p.z)+";"+F(town.Facing)+";"+town.look.Pack()+";"+town.nick+";"+town.Mode;}
 void Place(string[] a){
  if(a.Length<8||!int.TryParse(a[1],out int id)||id==me&&host!=null)return;
  float N(int i)=>float.TryParse(a[i],NumberStyles.Float,CultureInfo.InvariantCulture,out float v)&&!float.IsNaN(v)&&!float.IsInfinity(v)?Mathf.Clamp(v,-400,400):0;
  if(!ghosts.TryGetValue(id,out var g)){if(ghosts.Count>=3)return;g=new Ghost{body=new GameObject("Socio "+id).AddComponent<Puppet>()};ghosts[id]=g;town.traffic.obstacles.Add(g.body.transform);}
  g.goal=new Vector3(N(2),N(3),N(4));g.yaw=N(5);g.name=a[7].Length>14?a[7].Substring(0,14):a[7];g.seen=Time.unscaledTime;
  Travel(g,a.Length>8?a[8]:"");
  if(g.look!=a[6]){g.look=a[6];g.body.Build(Look.Unpack(a[6]));g.body.transform.position=g.goal;}
 }
 /// <summary>L'amico alla guida si vede col suo mezzo; in auto l'omino resta dentro.</summary>
 void Travel(Ghost g,string mode){
  if(g.mode==mode)return;g.mode=mode;if(g.prop){Destroy(g.prop);g.prop=null;}if(g.car!=null){Destroy(g.car.root.gameObject);g.car=null;}
  if(Traffic.Known(mode)){g.car=Traffic.Dress(town.city,mode,transform,"CarB");g.car.root.SetPositionAndRotation(g.goal,Quaternion.Euler(0,g.yaw,0));}
  if(!g.body)return;string act=mode.Split(':')[0],thing=mode.Contains(':')?mode.Substring(mode.IndexOf(':')+1):"";var b=g.body;b.pose=Motion.Pose.Stand;b.phoning=act=="=phone";b.eating=act=="=eat"?.85f:0;b.low=act=="=low";b.move.push=0;b.Hold(null);
  if(g.car!=null)Traffic.Settle(b,mode);
  else switch(act){case "=box":case "=guard":b.pose=Motion.Pose.Box;b.move.cover=act=="=guard";break;case "=sit":b.pose=Motion.Pose.Sit;b.move.seat=.46f;break;case "=lounge":b.pose=Motion.Pose.Lounge;b.move.seat=.4f;break;case "=stool":b.pose=Motion.Pose.Stool;break;case "=lie":b.pose=Motion.Pose.Lie;b.move.seat=thing=="66"?.66f:.24f;break;case "=use":b.pose=Motion.Pose.Use;break;case "=carton":b.pose=Motion.Pose.Use;g.prop=town.city.Spawn("Cartone",transform,g.goal+Vector3.forward*1.1f,0);break;case "=deal":b.pose=Motion.Pose.Deal;break;case "=phone":b.Hold(town.city.Spawn("Food_telefono",transform,Vector3.zero,0,.09f));break;case "=eat":if(Sim.Food.Contains(thing))b.Hold(town.city.Spawn("Food_"+thing,transform,Vector3.zero,0,HandPair.Ways.TryGetValue(thing,out var w)?w.size*.9f:.07f));break;}
 }
 void Update(){
  if(town==null)return;steam?.Tick();if(steam!=null&&!steam.On&&town.Lobbying&&!Online&&(knock-=Time.unscaledDeltaTime)<0){knock=3;Wake();}
  if(dialing&&(dialed!=null||failed!=null)){dialing=false;if(dialed!=null){host=new Wire(dialed);dialed=null;host.Send("H;"+town.nick+";"+town.look.Pack());}else Error=failed;}
  if(Hosting){
   while(listener!=null&&listener.Pending()){var c=listener.AcceptTcpClient();if(wires.Count>=3){c.Close();continue;}wires.Add(new Wire(c){Id=ids++});}
   for(int i=wires.Count-1;i>=0;i--){
    var w=wires[i];string l;
    while((l=w.Take())!=null){
     var a=l.Split(';');
     if(a[0]=="H"&&!w.Greeted){w.Greeted=true;w.Name=a.Length>1&&a[1].Length>0?a[1].Substring(0,Math.Min(14,a[1].Length)):"Socio";w.Send("W;"+w.Id);w.Send("S;"+town.sim.Save());town.Tell(w.Name+" si è unito alla banda");Seats();}
     else if(!w.Greeted)continue;
     else if(a[0]=="C"&&a.Length>1){if(Guard.Allow(a[1])){town.Send(a[1]);state=0;}}
     else if(a[0]=="F")Strike(w.Id,a);
     else if(a[0]=="J"&&a.Length>3){a[1]=w.Id.ToString();Gesture(a);string line=string.Join(";",a);foreach(var o in wires)if(o!=w&&o.Greeted)o.Send(line);}
     else if(a[0]=="P"&&a.Length>7){a[1]=w.Id.ToString();Place(a);string line=string.Join(";",a);foreach(var o in wires)if(o!=w&&o.Greeted)o.Send(line);}
    }
    if(w.Closed){wires.RemoveAt(i);if(ghosts.TryGetValue(w.Id,out var g)){if(g.prop)Destroy(g.prop);if(g.body)Destroy(g.body.gameObject);if(g.car!=null)Destroy(g.car.root.gameObject);ghosts.Remove(w.Id);}if(w.Greeted)town.Tell(w.Name+" ha lasciato la città");Seats();}
   }
  }
  if(host!=null){
   string l;while((l=host.Take())!=null){
    var a=l.Split(new[]{';'},2);if(a.Length<2)continue;
    if(a[0]=="W"){int.TryParse(a[1],out me);}
    else if(a[0]=="S"){if(town.sim.Load(a[1])){Ready=true;town.Synced();}}
    else if(a[0]=="N")town.Tell(a[1]);
    else if(a[0]=="P")Place(l.Split(';'));else if(a[0]=="F")Hurt(l.Split(';'));else if(a[0]=="J")Gesture(l.Split(';'));
    else if(a[0]=="T"){var q=a[1].Split(';');if(q.Length>1&&int.TryParse(q[0],out int n)&&int.TryParse(q[1],out int k)){Desks=n;Desk=k;crew=q.Skip(2).Take(4).ToArray();}}
   }
   if(host.Closed){Stop();Error="Collegamento chiuso";town.Tell("Collegamento con l'host interrotto: la partita continua in locale");}
  }
  float now=Time.unscaledTime;
  if(Online&&now>next){
   next=now+.08f;if(host!=null&&!town.Lobbying&&now>beat){beat=now+2;host.Send("K;");}
   if(host!=null&&!town.Lobbying)host.Send(Me(me));
   if(Hosting){if(!town.Lobbying){string p=Me(0);foreach(var w in wires)if(w.Greeted)w.Send(p);}if(now>state){state=now+.5f;string s="S;"+town.sim.Save();foreach(var w in wires)if(w.Greeted)w.Send(s);}}
  }
  foreach(var g in ghosts.Values){
   if(!g.body)continue;var t=g.body.transform;var before=t.position;t.position=Vector3.Distance(before,g.goal)>6?g.goal:Vector3.Lerp(before,g.goal,1-Mathf.Exp(-11*Time.deltaTime));
   t.rotation=Quaternion.Slerp(t.rotation,Quaternion.Euler(0,g.yaw,0),1-Mathf.Exp(-11*Time.deltaTime));var d=t.position-before;d.y=0;float pace=Time.deltaTime>0?d.magnitude/Time.deltaTime:0;if(g.car!=null){g.pace=Mathf.Lerp(g.pace,pace,Time.deltaTime*5);g.body.move.steer=Mathf.Lerp(g.body.move.steer,Mathf.Clamp(Mathf.DeltaAngle(t.eulerAngles.y,g.yaw)/14,-1,1),Time.deltaTime*6);g.body.move.push=g.mode=="Skateboard"&&g.pace>1&&(g.pace<7.6f||Time.time%4.6f<1.7f)?1:0;}if(g.mode=="Skateboard"){bool up=t.position.y-City.Near(t.position)>.14f;if(!up&&g.body.move.leap>=0)g.body.move.Touch(.7f);g.body.move.leap=up?.5f:-1;}g.body.speed=g.car!=null?0:Mathf.Clamp(pace,0,6);g.body.air=g.mode=="=air";
   if(g.car!=null){float s=City.Near(t.position+t.forward)-City.Near(t.position-t.forward);g.car.root.SetPositionAndRotation(t.position,Quaternion.LookRotation(t.forward+Vector3.up*Mathf.Clamp(s*.5f,-.5f,.5f)));Traffic.Spin(g.car,pace*Time.deltaTime,0);t.position+=Vector3.zero;}
  }
 }
}
}
