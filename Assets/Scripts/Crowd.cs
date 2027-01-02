using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Passanti: scelgono una meta, attraversano, entrano, usano il locale, escono.</summary>
public class Crowd:MonoBehaviour {
 public class Walker {public Puppet body;public Transform t;public List<int> path=new List<int>();public int step,at,spot=-1;public float wait,side,pace,stuck;public bool inside,clerk,here,lent;public float held,refused,dodge;public int watch=-1;public Vector3 stand,stage;public Layout.Spot post;public bool loose;public int id,gen,owner;public Vector3 goal;public float turn,flow;public readonly Spazio.Body room=new Spazio.Body();}
 public readonly List<Walker> people=new List<Walker>();
 City city;Traffic traffic;Sim sim;Transform player;
 Layout.Place[] shopAt;List<int>[] near;int[] zone;List<int>[] spotsIn,nodesIn;float herd;
 bool[] taken;Vector3[] nodes;System.Random random=new System.Random(77);
 public float hurry=1;
 public void Begin(City c,Traffic cars,Transform me,int count){
  city=c;traffic=cars;player=me;
  nodes=System.Array.ConvertAll(c.plan.nodes,n=>n.Pos);taken=new bool[c.plan.spots.Length];
  near=new List<int>[nodes.Length];for(int i=0;i<nodes.Length;i++)near[i]=new List<int>();
  foreach(var l in c.plan.links){near[l.a].Add(l.b);near[l.b].Add(l.a);}
  // cittadine: gruppi di marciapiedi collegati fra loro
  zone=new int[nodes.Length];for(int i=0;i<zone.Length;i++)zone[i]=-1;int zones=0;var todo=new Stack<int>();
  for(int i=0;i<nodes.Length;i++){if(zone[i]>=0)continue;todo.Push(i);zone[i]=zones;while(todo.Count>0)foreach(int m in near[todo.Pop()])if(zone[m]<0){zone[m]=zones;todo.Push(m);}zones++;}
  spotsIn=new List<int>[zones];nodesIn=new List<int>[zones];for(int i=0;i<zones;i++){spotsIn[i]=new List<int>();nodesIn[i]=new List<int>();}
  // chi passeggia a caso non finisce mai dentro un locale: ci si entra solo con una meta, e solo se è aperto
  shopAt=new Layout.Place[nodes.Length];for(int i=0;i<nodes.Length;i++)foreach(var p in c.plan.places)if(p.w>0&&City.Indoors(p,nodes[i]))shopAt[i]=p;
  for(int i=0;i<nodes.Length;i++)if(near[i].Count>1&&shopAt[i]==null)nodesIn[zone[i]].Add(i);for(int i=0;i<c.plan.spots.Length;i++)spotsIn[zone[c.plan.spots[i].node]].Add(i);
  for(int i=0;i<c.plan.spots.Length;i++){
   var s=c.plan.spots[i];if(s.kind!="clerk")continue;taken[i]=true;
   var w=Make(Look.Clerk(s.place,random),nodes[s.node]);
   if(s.place=="fiera")w.t.position+=Vector3.up*.32f; // sulla pedana della bancarella
   w.clerk=true;w.post=s;w.t.rotation=Quaternion.Euler(0,s.r+180,0);w.body.pose=i%3==0?Motion.Pose.Use:i%3==1?Motion.Pose.Host:Motion.Pose.Cross;
  }
  for(int i=0;i<count;i++){
   int z0=zone[0];int n;do n=nodesIn[z0][random.Next(nodesIn[z0].Count)];while(nodes[n].x>74);
   var w=Make(i%13==5?Look.Role("Polizia",random):Look.Any(random),nodes[n],i%13==5?"Polizia":"");w.at=n;w.id=walkers.Count;walkers.Add(w);
  }
 }
 Walker Make(Look look,Vector3 p,string livery=""){
  var o=new GameObject("Passante");o.transform.SetParent(transform,false);p.y=City.Near(p);o.transform.position=p;
  var w=new Walker{t=o.transform,body=o.AddComponent<Puppet>(),side=(float)random.NextDouble()*1.1f-.55f,pace=1.05f+(float)random.NextDouble()*.6f};
  w.body.Build(look,livery);w.pace*=Motion.Tempo[look.walk];
  var c=o.AddComponent<CapsuleCollider>();c.radius=.24f;c.height=1.8f;c.center=Vector3.up*.9f;o.layer=1;
  people.Add(w);traffic.obstacles.Add(o.transform);return w;
 }
 public void Attach(Sim s)=>sim=s;
 // ---------------------------------------------------------------- in compagnia la folla è una sola: la muove chi ospita
 readonly List<Walker> walkers=new List<Walker>();
 /// <summary>Impostata negli ospiti: le richieste (gente attorno al tavolo, cliente preso) vanno all'host.</summary>
 public System.Action<string> Ask;public bool Remote=>Ask!=null;public int Self;
 /// <summary>Dove sono tutti i giocatori, per non far sparire la gente davanti a nessuno.</summary>
 public System.Action<List<Vector3>> Eyes;readonly List<Vector3> eyes=new List<Vector3>();
 float Away2(Vector3 p){float d=1e9f;foreach(var e in eyes)d=Mathf.Min(d,(p-e).sqrMagnitude);return d;}
 /// <summary>L'aspetto dipende solo da chi è e da quante volte è rientrato a casa: uguale su ogni computer.</summary>
 void Redress(Walker w,int gen){w.gen=gen;w.body.Build(Look.Any(new System.Random(w.id*977+gen*31+5)));}
 public string Pack(){
  var b=new System.Text.StringBuilder();foreach(var w in walkers){var p=w.t.position;b.Append((int)(p.x*20)).Append(',').Append((int)(p.y*10)).Append(',').Append((int)(p.z*20)).Append(',').Append((int)w.t.eulerAngles.y).Append(',').Append((int)w.body.pose).Append(',').Append((int)(w.body.speed*10)).Append(',').Append(w.gen).Append(',').Append((w.inside?1:0)|(w.lent?2:0)|(w.here?4:0)|(w.watch>=0?8:0)|w.owner<<4).Append('|');}
  return b.ToString();
 }
 public void Unpack(string text){
  var l=text.Split('|');for(int i=0;i<walkers.Count&&i<l.Length;i++){
   var a=l[i].Split(',');if(a.Length<8)continue;var v=new int[8];bool ok=true;for(int k=0;k<8;k++)ok&=int.TryParse(a[k],out v[k]);if(!ok)continue;var w=walkers[i];
   w.goal=new Vector3(Mathf.Clamp(v[0]/20f,-400,400),Mathf.Clamp(v[1]/10f,-20,60),Mathf.Clamp(v[2]/20f,-400,400));w.turn=v[3];w.body.pose=(Motion.Pose)Mathf.Clamp(v[4],0,System.Enum.GetValues(typeof(Motion.Pose)).Length-1);w.flow=Mathf.Clamp(v[5]/10f,0,6);if(w.gen!=v[6]&&w.body.uniform=="")Redress(w,v[6]);
   bool wasIn=w.inside;w.inside=(v[7]&1)!=0;if(!mineLent.Contains(w.id))w.lent=(v[7]&2)!=0;w.here=(v[7]&4)!=0;w.owner=v[7]>>4;w.watch=(v[7]&8)!=0?0:-1;if(wasIn&&!w.inside)w.t.position=w.goal;
  }
 }
 readonly HashSet<int> mineLent=new HashSet<int>();float leaveIn,holdIn;
 void Follow(float dt,Vector3 eye){
  if((leaveIn-=dt)<0){leaveIn=.3f;city.leaving.Clear();foreach(var w in walkers)if(!w.inside&&!w.lent)foreach(var p in city.plan.places)if(p.w>0&&(p.x-w.goal.x)*(p.x-w.goal.x)+(p.z-w.goal.z)*(p.z-w.goal.z)<140&&City.Indoors(p,w.goal))city.leaving.Add(p.id);}
  foreach(var w in walkers){
   bool on=!w.inside&&!w.lent;if(w.body.gameObject.activeSelf!=on)w.body.gameObject.SetActive(on);if(!on)continue;
   var d=w.goal-w.t.position;w.t.position=d.sqrMagnitude>36?w.goal:w.t.position+d*(1-Mathf.Exp(-7*dt));w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.Euler(0,w.turn,0),1-Mathf.Exp(-9*dt));w.body.speed=w.flow;
   bool far=(w.t.position-eye).sqrMagnitude>85*85;if(w.body.enabled==far)w.body.enabled=!far;
  }
 }
 /// <summary>Il nodo di marciapiede più vicino in linea d'aria libera: chi riparte da un punto qualsiasi non taglia per i muri.</summary>
 int Closest(Vector3 p){int best=0;float score=1e9f;for(int i=0;i<nodes.Length;i++){if(near[i].Count<1||shopAt[i]!=null)continue;var d=nodes[i]-p;if(Mathf.Abs(d.y)>2.5f)continue;d.y=0;float m=d.sqrMagnitude;if(m>=score||m>1600)continue;if(Physics.Raycast(p+Vector3.up,d.normalized,d.magnitude,1,QueryTriggerInteraction.Ignore))m+=400;if(m<score){score=m;best=i;}}return best;}
 /// <summary>Strada sui marciapiedi fra due punti, per corrieri e furgoni.</summary>
 public List<Vector3> Trail(Vector3 a,Vector3 b){var path=new List<int>();int i=Closest(a);Route(i,Closest(b),path);var l=new List<Vector3>{a,nodes[i]};foreach(int n in path)l.Add(nodes[n]);l.Add(b);for(int k=0;k<l.Count;k++){var q=l[k];q.y=City.Near(q);l[k]=q;}return l;}
 /// <summary>Un punto di marciapiede tranquillo vicino a un luogo, fuori dalle porte.</summary>
 public Vector3 Corner(float x,float z){int best=0;float score=1e9f;for(int i=0;i<nodes.Length;i++){if(near[i].Count<2||shopAt[i]!=null)continue;float d=(nodes[i].x-x)*(nodes[i].x-x)+(nodes[i].z-z)*(nodes[i].z-z);if(d<6)d+=30;if(d<score){score=d;best=i;}}var p=nodes[best];p.y=City.Near(p);return p;}
 /// <summary>Un passante si ferma ad ascoltare chi gli parla.</summary>
 public void Hold(Walker w){w.held=Time.time+.25f;if(Remote&&Time.time>holdIn){holdIn=Time.time+.2f;Ask("O;"+w.id);}}
 /// <summary>Richiesta di un ospite, eseguita da chi muove la folla.</summary>
 public void Serve(int who,string[] a){
  float N(int i)=>a.Length>i&&float.TryParse(a[i],System.Globalization.NumberStyles.Float,System.Globalization.CultureInfo.InvariantCulture,out float v)&&!float.IsNaN(v)&&!float.IsInfinity(v)?Mathf.Clamp(v,-400,400):0;int I(int i)=>(int)N(i);
  if(a[0]=="T"){Table(who,I(1)==1?new Vector3(N(2),N(3),N(4)):(Vector3?)null);return;}if(a[0]=="G"){Gather(new Vector3(N(1),N(2),N(3)),Mathf.Clamp(I(4),0,12),who);return;}if(a[0]=="D"){Disperse(who);return;}if(a[0]=="R"){React(I(1)==1,who);return;}
  int id=I(1);if(id<0||id>=walkers.Count||a.Length<2)return;var w=walkers[id];
  if(a[0]=="O")w.held=Time.time+.5f;else if(a[0]=="L"){if(I(2)==1){if(!w.lent)Lend(w);}else if(w.lent)Return(w,new Vector3(N(3),N(4),N(5)));}
 }
 static string P(Vector3 p)=>System.FormattableString.Invariant($"{p.x:F2};{p.y:F2};{p.z:F2}");
 public Vector3 Node(int i)=>nodes[Mathf.Clamp(i,0,nodes.Length-1)];
 /// <summary>Fra gli incroci vicini, quello che allontana di più da chi insegue.</summary>
 public int Away(int from,Vector3 hunter){int best=from;float score=-1e9f;foreach(int n in near[from]){float s=(nodes[n]-hunter).magnitude+(float)random.NextDouble()*3-(near[n].Count<2?14:0);if(s>score){score=s;best=n;}}return best;}
 /// <summary>Un punto di marciapiede alla distanza voluta, possibilmente davanti a chi guarda.</summary>
 public int Spot(Vector3 p,Vector3 view,float least,float most){int best=-1;float score=1e9f;view.y=0;for(int i=0;i<nodes.Length;i++){if(near[i].Count<2||shopAt[i]!=null)continue;var d=nodes[i]-p;if(Mathf.Abs(d.y)>2.5f)continue;d.y=0;float m=d.magnitude;if(m<least||m>most)continue;float s=-Vector3.Dot(d/m,view.normalized)*6+(float)random.NextDouble()*5;if(s<score){score=s;best=i;}}return best;}
 /// <summary>Il passante che si ha davanti e a cui si può rivolgere la parola.</summary>
 public Walker Facing(Vector3 p,Vector3 view,float range){
  Walker best=null;view.y=0;view.Normalize();foreach(var w in people){if(w.clerk||w.inside||w.lent||w.watch>=0||w.body.uniform!=""||!w.t.gameObject.activeInHierarchy)continue;var d=w.t.position-p;if(Mathf.Abs(d.y)>1)continue;d.y=0;float m=d.magnitude;if(m<range&&m>.2f&&Vector3.Dot(view,d/m)>.75f){range=m;best=w;}}
  return best;
 }
 /// <summary>Un passante diventa il cliente al banco, poi torna per la sua strada da dove si trova.</summary>
 public void Lend(Walker w){if(Remote){mineLent.Add(w.id);w.lent=true;w.body.gameObject.SetActive(false);Ask("L;"+w.id+";1");return;}if(w.spot>=0){taken[w.spot]=false;w.spot=-1;}w.lent=true;w.body.gameObject.SetActive(false);}
 public void Return(Walker w,Vector3 p){w.lent=false;p.y=City.Near(p);w.t.position=p;w.loose=true;w.at=Closest(p);if(Remote){mineLent.Remove(w.id);w.goal=p;Ask("L;"+w.id+";0;"+P(p));return;}w.body.pose=Motion.Pose.Stand;w.path.Clear();w.step=0;w.wait=.6f;w.held=0;w.body.gameObject.SetActive(true);}
 // ---------------------------------------------------------------- curiosi attorno a un banco
 readonly Dictionary<int,(float left,bool joy)> moods=new Dictionary<int,(float,bool)>();float Mooded(int who)=>moods.TryGetValue(who,out var m)?m.left:0;
 static readonly float[] ring={-58,58,-34,34,-74,74,-48,48,-20,20,-62,62},depth={1.72f,1.72f,1.95f,1.95f,2.35f,2.35f,2.6f,2.6f,2.75f,2.75f,3.05f,3.05f};
 public int Watching{get;private set;}
 /// <summary>Chiama i passanti più vicini: arrivano a piedi, uno alla volta.</summary>
 public void Gather(Vector3 center,int count){if(Remote)Ask("G;"+P(center)+";"+count);else Gather(center,count,0);}
 void Gather(Vector3 center,int count,int who){
  var free=new List<Walker>();foreach(var w in people)if(!w.clerk&&!w.lent&&w.watch<0&&w.body.uniform=="")free.Add(w);
  free.Sort((a,b)=>(a.t.position-center).sqrMagnitude.CompareTo((b.t.position-center).sqrMagnitude));
  int start=0;foreach(var w in people)if(w.watch>=0&&w.owner==who)start=Mathf.Max(start,w.watch+1);
  int near0=0;for(int i=1;i<nodes.Length;i++)if(near[i].Count>0&&(nodes[i]-center).sqrMagnitude<(nodes[near0]-center).sqrMagnitude)near0=i;
  for(int i=0;i<free.Count&&start<Mathf.Min(count,ring.Length);i++,start++){
   var w=free[i];if(w.spot>=0){taken[w.spot]=false;w.spot=-1;}
   if(w.inside||(w.t.position-center).magnitude>26)Bring(w,center);
   float a=ring[start]*Mathf.Deg2Rad;w.stand=center+new Vector3(Mathf.Sin(a),0,Mathf.Cos(a))*(depth[start]+(float)random.NextDouble()*.15f);
   w.watch=start;w.owner=who;w.stage=center;w.here=false;w.wait=0;w.stuck=0;w.body.pose=Motion.Pose.Stand;Route(w.at,near0,w.path);w.step=0;
  }
 }
 /// <summary>C'è già qualcuno lì: due persone non compaiono nello stesso punto.</summary>
 bool Busy(Vector3 p,Walker me){foreach(var o in people){if(o==me||o.inside||o.lent||!o.t.gameObject.activeSelf)continue;var d=o.t.position-p;if(Mathf.Abs(d.y)<2&&d.x*d.x+d.z*d.z<.7f)return true;}return false;}
 // chi è lontano riappare dietro l'angolo, mai davanti agli occhi
 void Bring(Walker w,Vector3 center){
  int best=-1;float score=99;for(int i=0;i<nodes.Length;i++){
   if(near[i].Count<2||shopAt[i]!=null)continue;float d=(nodes[i]-center).magnitude;if(d<13||d>30||Busy(nodes[i],w))continue;var look=nodes[i]-player.position;look.y=0;float q=Mathf.Abs(d-17)+(Vector3.Dot(look.normalized,player.forward)>.35f?14:0)+(float)random.NextDouble()*6;if(q<score){score=q;best=i;}}
  if(best<0)return;w.at=best;var p=nodes[best];p.y=City.Near(p);w.t.position=p;if(w.inside){w.inside=false;w.body.gameObject.SetActive(true);Redress(w,w.gen+1);}w.body.enabled=true;
 }
 public void Disperse(){Watching=0;if(Remote)Ask("D;0");else Disperse(0);}
 public void Gone(int who){tables.Remove(who);Disperse(who);}
 public void Disperse(int who){foreach(var w in people)if(w.watch>=0&&w.owner==who){w.watch=-1;w.here=false;w.wait=.2f+(float)random.NextDouble()*2.5f;w.path.Clear();w.step=0;w.owner=0;}}
 /// <summary>Reazione breve: esultano se il banco perde.</summary>
 public void React(bool cheer){if(Remote)Ask("R;"+(cheer?1:0));React(cheer,Self);Chatter(cheer?3:2);gossip=1.1f;}
 void React(bool cheer,int who)=>moods[who]=(2.4f,cheer);
 /// <summary>Tavolini aperti in strada, uno per giocatore: ci si gira attorno, non ci si passa dentro.</summary>
 readonly Dictionary<int,Vector3> tables=new Dictionary<int,Vector3>();
 /// <summary>Spazio occupato dal cartone con chi gioca davanti e dietro: un rettangolo allungato lungo z.</summary>
 const float TableX=.85f,TableZ=1.45f;
 public void Table(Vector3? at){if(Remote)Ask(at.HasValue?"T;1;"+P(at.Value):"T;0");else Table(0,at);}
 void Table(int who,Vector3? at){if(at.HasValue)tables[who]=at.Value;else tables.Remove(who);}
 /// <summary>Corregge la direzione prima di urtare il tavolo e, se ci si è finiti dentro, spinge fuori dal lato più vicino.</summary>
 /// <summary>Chi è solo di passaggio gira largo: non taglia fra il banco e chi guarda.</summary>
 const float PassX=1.1f,PassFar=2.1f;
 Vector3 Around(ref Vector3 pos,Vector3 dir,bool passing=false){
  foreach(var c in tables.Values){
   float wx=passing?PassX:TableX,wz=passing?(TableZ+PassFar)/2:TableZ,x=pos.x-c.x,z=pos.z-c.z-(wz-TableZ);if(Mathf.Abs(pos.y-c.y)>2||x*x+z*z>16)continue;float ax=wx-Mathf.Abs(x),az=wz-Mathf.Abs(z);
   if(ax>0&&az>0){if(ax<az)pos.x+=(x<0?-1:1)*Mathf.Min(ax,.06f);else pos.z+=(z<0?-1:1)*Mathf.Min(az,.06f);}
   // la strada davanti attraversa il tavolo: si scivola di lato, sempre dalla stessa parte
   bool cross=false;for(float k=.2f;k<1.7f&&!cross;k+=.3f)cross=Mathf.Abs(x+dir.x*k)<wx+.1f&&Mathf.Abs(z+dir.z*k)<wz+.1f;if(!cross)continue;
   var side=Vector3.Cross(Vector3.up,dir);if(side.x*x+side.z*z<0)side=-side;dir=(dir*.25f+side).normalized;
  }
  return dir;
 }
 /// <summary>Tutti quelli in strada, per la distanza fra le persone. Si sposta solo chi sta camminando, e solo dove la folla è nostra.</summary>
 public void Bodies(List<Spazio.Body> list,HashSet<Transform> known,Vector3 eye){
  foreach(var w in people){if(w.inside||w.lent||!w.t.gameObject.activeSelf||(w.t.position-eye).sqrMagnitude>50*50)continue;var b=w.room;b.T=w.t;b.At=w.t.position;b.Free=!Remote&&!w.clerk&&!w.here&&w.wait<=0&&w.held<Time.time&&w.body.speed>.1f;b.Close=w.watch>=0&&(w.stand-b.At).sqrMagnitude<.3f;b.Head=w.t.forward;known.Add(w.t);list.Add(b);}
 }
 bool Watch(Walker w,float dt){
  if(w.step<w.path.Count)return false;var pos=w.t.position;var d=w.stand-pos;d.y=0;
  if(d.sqrMagnitude>.02f){w.here=false;var dir=Around(ref pos,d.normalized);pos=City.Slide(pos,pos+dir*Mathf.Min(d.magnitude,w.pace*1.15f*dt));pos.y=City.Near(pos);w.t.position=pos;w.body.speed=w.pace;w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.LookRotation(dir),dt*7);return true;}
  w.here=true;w.body.speed=0;w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.LookRotation(w.stage-pos+Vector3.forward*.001f),dt*5);
  w.body.pose=Mooded(w.owner)>0?(moods[w.owner].joy==(w.watch%3!=0)?Motion.Pose.Cheer:Motion.Pose.Stand):w.watch%4==1?Motion.Pose.Bar:Motion.Pose.Stand;return true;
 }
 // ---------------------------------------------------------------- voci
 public class Line {public Transform who;public string text;public float age,life;}
 public readonly List<Line> lines=new List<Line>();float gossip=3;
 static readonly string[] arrive={"Che succede?","Fate largo!","Io questo lo conosco","Punta anche lei?","Ah, i tre bicchieri!","Mio cugino ha perso l'auto così","Guarda che mani"},
  follow={"È a destra. No, a sinistra!","L'ho visto, l'ho visto!","Più piano!","Non sbattete le palpebre","È sempre quello in mezzo","Shhh!","Ma come fa?"},
  bankWins={"Impossibile!","Ero sicurissimo…","Ancora una e smetto","Mia moglie mi uccide","C'è il trucco!","Bravo, però"},
  bankPays={"Lo sapevo io!","Offro da bere a tutti!","Paga, paga!","Che occhio, eh?","Stasera bistecca!"},
  street={"Il Royal? Ci ho lasciato la tredicesima","Hanno riaperto la lavanderia","Che tempo, eh?","Bella giornata per perdere soldi","Ma l'ispettrice Bruni dorme mai?","I piccioni mi giudicano","Una volta qui era tutta campagna","Sai che ore sono? Neanch'io","Dicono che nella grotta ci abiti qualcuno","Il caffè del Luna è peggiorato","Hai visto la nuova Sprint GT?"},
  wetTalk={"Piove, governo ladro","Avevo steso i panni!","Bel tempo per i funghi"};
 void Voice(Transform t,string text){if(!t)return;var p=t.GetComponentInParent<Puppet>();if(!p)p=t.GetComponentInChildren<Puppet>();float d=(t.position-player.position).magnitude,v=.62f*Mathf.Clamp01(1-(d-2)/15);Sound.Speak(text,p?p.name:null,p&&p.look.sex==1,p?1+(p.look.Voice-1)*.15f:1,v*v+v*.2f);}
 public void Speak(Walker w,string text,float life=2.8f){Voice(w.t,text);lines.RemoveAll(l=>l.who==w.t);if(lines.Count<5)lines.Add(new Line{who=w.t,text=text,life=life});}
 /// <summary>Una battuta dal gruppo attorno al tavolo.</summary>
 public void Chatter(int kind){var here=people.FindAll(w=>w.here&&w.owner==Self);if(here.Count==0)return;var set=kind==0?arrive:kind==1?follow:kind==2?bankWins:bankPays;Speak(here[random.Next(here.Count)],set[random.Next(set.Length)]);}
 void Gossip(float dt,Vector3 eye){
  for(int i=lines.Count-1;i>=0;i--){lines[i].age+=dt;if(!lines[i].who||lines[i].age>lines[i].life||!lines[i].who.gameObject.activeInHierarchy)lines.RemoveAt(i);}
  if((gossip-=dt)>0)return;gossip=Watching>0?1.9f+(float)random.NextDouble()*2:4+(float)random.NextDouble()*6;
  if(Watching>0){Chatter(Mooded(Self)>0?(moods[Self].joy?3:2):random.Next(4)==0?0:1);return;}
  Walker near1=null;float best=64;foreach(var w in people){if(w.clerk||w.inside||!w.t.gameObject.activeSelf)continue;float d=(w.t.position-eye).sqrMagnitude;if(d<best&&d>4){best=d;near1=w;}}
  if(near1!=null)Speak(near1,hurry>1.15f&&random.Next(2)==0?wetTalk[random.Next(wetTalk.Length)]:street[random.Next(street.Length)],3.6f);
 }
 bool Useful(int i){var s=city.plan.spots[i];return !taken[i]&&s.kind!="clerk"&&Serving(s);}
 bool Serving(Layout.Spot s){
  if(s.place=="home"||s.place=="park")return true;
  var v=Venues.Find(s.place);return v!=null&&!v.Palace?sim.ShopOpen(s.place)&&sim.Minute>=v.From*60&&sim.Minute<v.To*60:sim.ShopOpen(s.place);
 }
 void Plan(Walker w){
  if(w.spot>=0){taken[w.spot]=false;w.spot=-1;}
  int goal=-1;
  for(int k=0;k<14&&goal<0;k++){var pool=spotsIn[zone[w.at]];if(pool.Count==0)break;int i=pool[random.Next(pool.Count)];if((nodes[city.plan.spots[i].node]-w.t.position).sqrMagnitude>85*85)continue;if(Useful(i)&&(city.plan.spots[i].kind!="home"||k>5||random.Next(3)==0)){w.spot=i;goal=city.plan.spots[i].node;}}
  if(goal<0){var pool=nodesIn[zone[w.at]];goal=w.at;for(int k=0;k<20;k++){int n=pool[random.Next(pool.Count)];if((nodes[n]-w.t.position).sqrMagnitude<80*80){goal=n;break;}}}else taken[w.spot]=true;
  Route(w.at,goal,w.path);w.step=0;
  if(w.path.Count==0&&w.at!=goal){if(w.spot>=0)taken[w.spot]=false;w.spot=-1;w.wait=1;}
 }
 /// <summary>Via dal locale: verso il marciapiede più vicino, o una meta nuova se si è già fuori.</summary>
 void Way(Walker w){w.path.Clear();w.step=0;if(shopAt[w.at]==null){Plan(w);return;}int best=-1;float score=1e9f;foreach(int n in nodesIn[zone[w.at]]){float d=(nodes[n]-w.t.position).sqrMagnitude;if(d<score){score=d;best=n;}}if(best>=0)Route(w.at,best,w.path);}
 // Dijkstra su poche centinaia di nodi, chiamato solo al cambio di meta
 /// <summary>Quanto ci si può scostare a destra e a sinistra su ogni tratto senza finire dentro un muro.</summary>
 readonly Dictionary<(int,int),(float left,float right)> room=new Dictionary<(int,int),(float,float)>();
 float Room(int a,int b,float side){if(!room.TryGetValue((a,b),out var r)){r=(Lane(nodes[a],nodes[b],-1),Lane(nodes[a],nodes[b],1));room[(a,b)]=r;}return Mathf.Clamp(side,-r.left,r.right);}
 float Lane(Vector3 a,Vector3 b,int s){var d=b-a;d.y=0;var right=Vector3.Cross(Vector3.up,d.normalized);for(float w=.55f;w>.05f;w-=.11f)if(City.Clear(a+right*s*w,b+right*s*w,.24f))return w;return 0;}
 float[] cost;int[] from;readonly List<int> open=new List<int>();
 void Route(int a,int b,List<int> path){
  path.Clear();cost??=new float[nodes.Length];from??=new int[nodes.Length];
  for(int i=0;i<nodes.Length;i++){cost[i]=float.MaxValue;from[i]=-1;}
  cost[a]=0;open.Clear();open.Add(a);
  while(open.Count>0){
   int k=0;for(int i=1;i<open.Count;i++)if(cost[open[i]]<cost[open[k]])k=i;
   int n=open[k];open.RemoveAt(k);if(n==b)break;
   foreach(int m in near[n]){float c=cost[n]+(nodes[n]-nodes[m]).magnitude;if(c<cost[m]){if(from[m]<0&&m!=a)open.Add(m);cost[m]=c;from[m]=n;}}
  }
  if(from[b]<0)return;for(int n=b;n!=a;n=from[n])path.Add(n);path.Reverse();
 }
 public void Say(Transform t,string text){Voice(t,text);lines.RemoveAll(l=>l.who==t);if(lines.Count<6)lines.Add(new Line{who=t,text=text,life=3});}
 /// <summary>La folla vive dove c'è il giocatore: chi resta indietro ricompare nella cittadina giusta, fuori vista.</summary>
 void Herd(Vector3 eye){
  int best=-1;float score=110*110;for(int i=0;i<nodes.Length;i+=3){float d=(nodes[i]-eye).sqrMagnitude;if(d<score&&nodesIn[zone[i]].Count>20){score=d;best=zone[i];}}if(best<0)return;int moved=0;
  foreach(var w in people){
   if(w.clerk||w.lent||w.watch>=0||Away2(w.t.position)<105*105)continue;if(moved++>5)break;
   for(int k=0;k<12;k++){int n=nodesIn[best][random.Next(nodesIn[best].Count)];float d=(nodes[n]-eye).magnitude;var look=nodes[n]-eye;look.y=0;if(d<18||d>95||d<45&&Vector3.Dot(look.normalized,player.forward)>.3f||Away2(nodes[n])<18*18||Busy(nodes[n],w))continue;
    if(w.spot>=0){taken[w.spot]=false;w.spot=-1;}w.path.Clear();w.step=0;w.at=n;w.wait=.1f;if(w.inside){w.inside=false;w.body.gameObject.SetActive(true);}w.body.pose=Motion.Pose.Stand;var p=nodes[n];p.y=City.Near(p);w.t.position=p;break;}
  }
 }
 Vector3 Nearest(Vector3 p){var b=player.position;foreach(var e in eyes)if((e-p).sqrMagnitude<(b-p).sqrMagnitude)b=e;return b;}
 /// <summary>Chi si siede va fino alla panchina: prima gli ultimi passi, poi ci si posa sopra, con lo schienale dietro. Se è occupata resta in piedi.</summary>
 void ToBench(Walker w,float dt){
  var p=w.t.position;Vector3 seat=p;float yaw=0,best=4.6f*4.6f;foreach(var i in city.plan.items)if(i.m=="ParkBench"){var q=new Vector3(i.x,p.y,i.z);float d=(q-p).sqrMagnitude;if(d<best){best=d;yaw=i.r;seat=q+Quaternion.Euler(0,i.r,0)*new Vector3(-.38f,0,-.06f);}}
  if(best>=4.6f*4.6f||(Nearest(seat)-seat).sqrMagnitude<.5f){w.body.pose=Motion.Pose.Stand;return;}
  var go=seat-p;go.y=0;if(w.body.pose==Motion.Pose.Sit||go.magnitude<.55f){w.body.move.seat=.46f;w.body.pose=Motion.Pose.Sit;w.t.position=Vector3.MoveTowards(p,seat,dt*1.6f);w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.Euler(0,yaw+180,0),dt*7);return;}
  w.body.pose=Motion.Pose.Stand;w.body.speed=1.3f;w.t.position=p+go.normalized*1.3f*dt;w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.LookRotation(go),dt*7);if(w.wait<4)w.wait=4;
 }
 void Update(){
  if(sim==null)return;float dt=Time.deltaTime;var eye=player.position;eyes.Clear();eyes.Add(eye);Eyes?.Invoke(eyes);
  if(!Remote){if((herd-=dt)<0){herd=.7f;Herd(eyes[random.Next(eyes.Count)]);}city.leaving.Clear();}
  foreach(var k in new List<int>(moods.Keys))if(moods[k].left>0)moods[k]=(moods[k].left-dt,moods[k].joy);
  int count=0;foreach(var w in people)if(w.here&&w.owner==Self)count++;Watching=count;Gossip(dt,eye);if(Remote)Follow(dt,eye);
  foreach(var w in people){
   bool far=(w.t.position-eye).sqrMagnitude>85*85;
   if(w.clerk){
    var v=Venues.Find(w.post.place);bool on=(v==null||!sim.Has(v.Id)||sim.Served(v))&&(v!=null?sim.Minute>=v.From*60&&sim.Minute<v.To*60&&sim.Reopens(v)==0:sim.ShopOpen(w.post.place))&&!far;
    if(w.body.gameObject.activeSelf!=on)w.body.gameObject.SetActive(on);continue;
   }
   if(w.lent||Remote)continue;
   if(w.watch>=0&&Watch(w,dt))continue;
   if(w.held>Time.time&&!w.inside){w.body.speed=0;var g0=Nearest(w.t.position)-w.t.position;g0.y=0;if(g0.sqrMagnitude>.01f&&w.body.pose!=Motion.Pose.Sit)w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.LookRotation(g0),dt*6);continue;}
   // il locale ha chiuso: chi sta arrivando cambia idea, chi è dentro esce
   if(w.spot>=0&&!w.inside&&!Serving(city.plan.spots[w.spot])){taken[w.spot]=false;w.spot=-1;w.wait=0;w.body.pose=Motion.Pose.Stand;Way(w);}
   if(w.spot<0&&shopAt[w.at]!=null&&!w.inside&&w.step>=w.path.Count)Way(w);
   if(shopAt[w.at]!=null)city.leaving.Add(shopAt[w.at].id);
   if(w.wait>0){
    w.wait-=dt;w.body.speed=0;
    if(w.spot>=0&&!w.inside){var s=city.plan.spots[w.spot];if(s.kind=="sit")ToBench(w,dt);else w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.Euler(0,s.r,0),dt*5);}
    if(w.wait<=0){
     if(w.inside){w.inside=false;w.body.gameObject.SetActive(true);Redress(w,w.gen+1);}
     w.body.pose=Motion.Pose.Stand;Plan(w);
    }
    continue;
   }
   if(w.step>=w.path.Count){
    if(w.spot<0){Plan(w);if(w.path.Count==0)w.wait=1;continue;}
    string kind=city.plan.spots[w.spot].kind;w.wait=6+(float)random.NextDouble()*14;
    if(kind=="home"){w.inside=true;w.body.gameObject.SetActive(false);}
    w.body.pose=kind switch{"wash"=>Motion.Pose.Use,"slot"=>Motion.Pose.Use,"table"=>Motion.Pose.Bar,"bar"=>Motion.Pose.Bar,"fortuna"=>Motion.Pose.Use,"buy"=>Motion.Pose.Use,_=>Motion.Pose.Stand};
    continue;
   }
   int next=w.path[w.step];Vector3 a=nodes[w.at],b=nodes[next],pos=w.t.position,along=b-a;along.y=0;
   float len=along.magnitude;along=len>.01f?along/len:Vector3.forward;
   // scarto laterale solo sui tratti larghi, si annulla presso porte e arredi
   float wide=near[w.at].Count>1&&near[next].Count>1&&len>3?1:0;
   var target=b+Vector3.Cross(Vector3.up,along)*(wide>0&&w.stuck<1.5f?Room(w.at,next,w.side):0);target.y=pos.y;
   var step=target-pos;step.y=0;
   bool blocked=false;foreach(var c in tables.Values)blocked|=Mathf.Abs(target.x-c.x)<PassX+.3f&&target.z-c.z>-TableZ-.3f&&target.z-c.z<PassFar+.3f;
   if(step.magnitude<(blocked?2.2f:wide>0?.4f:.24f)){w.at=next;w.step++;w.stuck=0;w.loose=false;continue;}
   var dir=step.normalized;float speed=w.pace*hurry*(w.watch>=0?1.55f:1);
   bool kerb=City.Walk(pos.x,pos.z)&&!City.Walk(pos.x+dir.x*1.1f,pos.z+dir.z*1.1f);
   if(kerb&&Mathf.Abs(pos.x)>5.2f&&traffic.Danger(pos+dir*3)){w.body.speed=0;continue;}
   var gap=eye-pos;gap.y=0;
   if(gap.sqrMagnitude<.9f&&Vector3.Dot(gap,dir)>0){dir=(dir+Vector3.Cross(Vector3.up,dir)*1.3f).normalized;w.stuck+=dt;if(w.stuck<.8f)speed*=.3f;}
   // si scansano fra loro: chi viene incontro passa a destra, chi segue rallenta
   bool close1=false;foreach(var o in people){if(o==w||o.inside||!o.t.gameObject.activeSelf)continue;var g=o.t.position-pos;g.y=0;float q=g.sqrMagnitude;if(q>1.1f||q<.0001f)continue;float ahead1=Vector3.Dot(g,dir);if(ahead1>0){var right=Vector3.Cross(Vector3.up,dir);if(w.dodge==0)w.dodge=Vector3.Dot(g,right)>.05f?-1:1;close1=true;dir=(dir+right*w.dodge*(1.15f-Mathf.Sqrt(q))*1.2f).normalized;if(q<.3f&&o.body.speed>.1f&&Vector3.Dot(o.t.forward,dir)>.3f)speed*=.35f;}if(q<.2f)pos-=g.normalized*Mathf.Min(.5f*dt,.45f-Mathf.Sqrt(q));}
   if(!close1)w.dodge=0; // il lato scelto per scansarsi non cambia a metà
   dir=Around(ref pos,dir,w.watch<0);if(!far&&w.stuck<5){var from1=w.t.position;var moved=City.Slide(from1,pos+dir*speed*dt);moved.y=pos.y;if((moved-from1).sqrMagnitude<speed*speed*dt*dt*.1f)w.stuck+=dt;pos=moved;}else pos+=dir*speed*dt;pos.y=Mathf.MoveTowards(pos.y,City.Near(pos),dt*1.6f);
   w.t.position=pos;w.t.rotation=Quaternion.Slerp(w.t.rotation,Quaternion.LookRotation(dir),1-Mathf.Exp(-8*dt));
   w.body.speed=speed;
   if(w.body.enabled==far)w.body.enabled=!far;
  }
 }
}
}
