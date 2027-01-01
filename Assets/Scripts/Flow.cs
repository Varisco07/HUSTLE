using System;
using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Circolazione: corsie, semafori a turno, distanze di sicurezza e frenate d'emergenza.
/// Non tocca la scena, così può essere simulata e verificata fuori da Unity.
/// </summary>
public sealed class Flow {
 public sealed class Unit {
  public string Model;public float Length=4.3f,Width=1.8f,S,Speed,Cruise=8,Wait,Panic;public Vector3[] Path;public List<Stop> Stops;
  public Vector3 Position,Forward=Vector3.forward;public int Cross=-1,Phase=-1;/// <summary>Dove deve accostare, se deve.</summary>
  public float Halt=-1;public bool Honk;public float HonkIn=2;
 }
 public struct Stop {public float S;public int Cross,Phase;}
 public struct Body {public Vector3 Position,Velocity;}
 public const float Green=6,Amber=1.4f,Clear=1.5f,Period=Green+Amber+Clear;
 public readonly List<Unit> Units=new List<Unit>();
 public readonly List<Body> Bodies=new List<Body>();
 public float Clock{get;private set;}
 readonly Vector3[] centers;readonly int[] phases,turn;readonly float[] since;readonly bool[,] asked;readonly Layout.Signal[] signals;
 public Flow(Layout plan){
  signals=plan.signals;int n=0;foreach(var s in signals)n=Math.Max(n,s.cross+1);centers=new Vector3[n];phases=new int[n];turn=new int[n];since=new float[n];asked=new bool[n,4];for(int i=0;i<n;i++)since[i]=i*1.7f%Period;
  foreach(var s in signals){centers[s.cross]=new Vector3(s.cx,0,s.cz);phases[s.cross]=Math.Max(phases[s.cross],s.phase+1);}
 }
 /// <summary>0 rosso, 1 giallo, 2 verde.</summary>
 public int Light(int cross,int phase){
  if(turn[cross]!=phase)return 0;float t=since[cross];return t>=Green+Amber?0:t<Green?2:1;
 }
 /// <summary>Il verde passa al prossimo braccio con auto in arrivo; se non c'è nessuno, si ruota comunque.</summary>
 void Turns(float dt){
  Array.Clear(asked,0,asked.Length);foreach(var u in Units)foreach(var s in u.Stops){float d=s.S-(u.S+u.Length*.5f);d%=u.Path.Length;if(d<-u.Path.Length*.5f)d+=u.Path.Length;if(d>u.Path.Length*.5f)d-=u.Path.Length;if(d>-1&&d<30)asked[s.Cross,s.Phase]=true;}
  for(int c=0;c<turn.Length;c++){since[c]+=dt;if(since[c]<Period)continue;since[c]=0;int next=(turn[c]+1)%phases[c];for(int k=1;k<=phases[c];k++){int q=(turn[c]+k)%phases[c];if(asked[c,q]){next=q;break;}}turn[c]=next;}
 }
 /// <summary>Percorso chiuso ricampionato a un metro: S diventa una distanza vera.</summary>
 public static Vector3[] Even(Vector3[] p){
  var o=new List<Vector3>();float left=0;
  for(int i=0;i<p.Length;i++){Vector3 a=p[i],b=p[(i+1)%p.Length];float len=(b-a).magnitude;while(left<len){o.Add(a+(b-a)*(left/len));left+=1;}left-=len;}
  return o.ToArray();
 }
 public Unit Add(string model,Vector3[] path,float s,float cruise,float length,float width){
  var u=new Unit{Model=model,Path=path,S=s,Cruise=cruise,Length=length,Width=width,Stops=new List<Stop>()};
  foreach(var g in signals){
   var h=new Vector3(g.hx,0,g.hz);var right=new Vector3(g.hz,0,-g.hx);var l=new Vector3(g.lx,0,g.lz);
   for(int i=0;i<path.Length;i++){
    Vector3 a=path[i]-l,b=path[(i+1)%path.Length]-l;float side=Vector3.Dot(a,right);
    if(Vector3.Dot(a,h)<=0&&Vector3.Dot(b,h)>0&&side>.6f&&side<3.8f&&(b-a).sqrMagnitude<9)u.Stops.Add(new Stop{S=i,Cross=g.cross,Phase=g.phase});
   }
  }
  // si parte dal primo tratto libero dell'anello
  Place(u);for(int k=0;k<path.Length;k+=2){bool free=true;foreach(var o in Units)if((o.Position-u.Position).sqrMagnitude<(o.Length+u.Length)*(o.Length+u.Length)*.42f){free=false;break;}if(free)break;u.S=(u.S+2)%path.Length;Place(u);}
  Units.Add(u);return u;
 }
 public static Vector3 At(Vector3[] p,float s){s%=p.Length;if(s<0)s+=p.Length;int i=(int)s;Vector3 a=p[i%p.Length];return a+(p[(i+1)%p.Length]-a)*(s-i);}
 /// <summary>Strada da fare per arrivare a un punto dell'anello: negativa se è già passato.</summary>
 public static float Gap(float from,float to,int length){float d=(to-from)%length;if(d<-length*.5f)d+=length;if(d>length*.5f)d-=length;return d;}
 void Place(Unit u){float h=u.Length*.3f;Vector3 a=At(u.Path,u.S+h),b=At(u.Path,u.S-h),d=a-b;u.Position=(a+b)*.5f;if(d.sqrMagnitude>.01f)u.Forward=d*(1/d.magnitude);}
 static bool Inside(Unit u,Vector3 p,float grow){
  var d=p-u.Position;float f=d.x*u.Forward.x+d.z*u.Forward.z,r=d.x*u.Forward.z-d.z*u.Forward.x;return Mathf.Abs(f)<u.Length*.5f+grow&&Mathf.Abs(r)<u.Width*.5f+grow;
 }
 /// <summary>L'auto che sta toccando il punto a velocità pericolosa, se esiste.</summary>
 public Unit Striking(Vector3 p){foreach(var u in Units)if(u.Speed>2.2f&&Inside(u,p,.32f)&&Vector3.Dot(p-u.Position,u.Forward)>u.Length*.3f)return u;return null;}
 public bool Danger(Vector3 p){
  foreach(var u in Units){var d=p-u.Position;if(d.sqrMagnitude>400||u.Speed<.8f)continue;float f=d.x*u.Forward.x+d.z*u.Forward.z,r=d.x*u.Forward.z-d.z*u.Forward.x;if(f>-u.Length*.5f&&f<u.Speed*1.8f+u.Length*.5f&&Mathf.Abs(r)<3.2f)return true;}
  return false;
 }
 float Ahead(Unit u,out bool person){
  person=false;float nose=u.Length*.5f,best=99;const int reach=20;
  foreach(var o in Units){
   if(o==u||(o.Position-u.Position).sqrMagnitude>900)continue;
   for(int k=0;k<=reach;k++){
    var q=At(u.Path,u.S+nose+k);if(!Inside(o,q,k<2?.25f:.55f))continue;
    // due auto che si puntano a vicenda: passa quella ferma da meno
    float same=o.Forward.x*u.Forward.x+o.Forward.z*u.Forward.z;if(same<.2f&&u.Wait>4&&u.Wait>o.Wait&&k>0)break;
    best=Mathf.Min(best,k);break;
   }
  }
  foreach(var b in Bodies){
   if((b.Position-u.Position).sqrMagnitude>900)continue;
   for(int k=0;k<=reach;k++){
    float eta=k/Mathf.Max(3,u.Speed);var q=At(u.Path,u.S+nose+k)-b.Position;var later=q-b.Velocity*Mathf.Min(1.1f,eta);
    float w=u.Width*.5f+.55f;
    if(q.x*q.x+q.z*q.z<w*w||later.x*later.x+later.z*later.z<w*w){if(k<best){best=k;person=true;}break;}
   }
  }
  return best;
 }
 public void Step(float dt){
  Clock+=dt;Turns(dt);
  foreach(var u in Units){
   float gap=Ahead(u,out bool person),room=gap-(person?1.6f:1.9f);
   // semaforo: si ferma se non è verde, o se l'incrocio non si libera
   foreach(var s in u.Stops){
    float d=s.S-(u.S+u.Length*.5f);d%=u.Path.Length;if(d<-u.Path.Length*.5f)d+=u.Path.Length;if(d>u.Path.Length*.5f)d-=u.Path.Length;
    if(d<-1.2f||d>26)continue;int light=Light(s.Cross,s.Phase);bool go=light==2||light==1&&d<u.Speed*u.Speed/12;
    if(go&&d<7)foreach(var o in Units)if(o!=u&&(o.Cross==s.Cross&&o.Phase!=s.Phase||Blocks(u,o,s))){go=false;break;}
    if(!go)room=Mathf.Min(room,d-.3f);
   }
   if(u.Halt>=0){float d=Gap(u.S,u.Halt,u.Path.Length);if(d>-3&&d<45)room=Mathf.Min(room,d);}
   float aim=room<=0?0:Mathf.Min(u.Cruise,Mathf.Sqrt(2*4.2f*room));
   Vector3 a=At(u.Path,u.S+7)-At(u.Path,u.S+5),b=At(u.Path,u.S+2)-At(u.Path,u.S);
   float bend=(a.x*b.x+a.z*b.z)/Mathf.Max(.01f,a.magnitude*b.magnitude);if(bend<.97f)aim=Mathf.Min(aim,4.6f);
   bool hard=person&&u.Speed>2&&u.Speed*u.Speed/(2*5.5f)>room;
   u.Panic=hard?1:Mathf.MoveTowards(u.Panic,0,dt*2.2f);
   u.Speed=Mathf.MoveTowards(u.Speed,aim,dt*(aim>=u.Speed?3.2f:hard?24:u.Speed*u.Speed/(2*Mathf.Max(.4f,room))>7?14:7.5f));
   if(person&&room<.4f&&hard)u.Speed=Mathf.Min(u.Speed,1);
   u.Wait=u.Speed<.25f?u.Wait+dt:0;u.Honk=false;
   if(person&&u.Wait>u.HonkIn){u.Honk=true;u.HonkIn=u.Wait+4;}if(u.Wait==0)u.HonkIn=2.4f;
   u.S+=u.Speed*dt;if(u.S>=u.Path.Length)u.S-=u.Path.Length;Place(u);
   foreach(var s in u.Stops){float d=u.S+u.Length*.5f-s.S;if(d<0)d+=u.Path.Length;if(d>=0&&d<3&&u.Cross<0){u.Cross=s.Cross;u.Phase=s.Phase;}}
   if(u.Cross>=0){var d=u.Position-centers[u.Cross];if(Mathf.Abs(d.x)>8.4f+u.Length*.5f||Mathf.Abs(d.z)>8.4f+u.Length*.5f)u.Cross=-1;}
  }
 }
 // ---------------------------------------------------------------- stessa strada per tutti: decide chi ospita, gli altri seguono
 public string Pack(){var b=new System.Text.StringBuilder();foreach(var u in Units)b.Append((int)(u.S*20)).Append(',').Append((int)(u.Speed*20)).Append(u.Panic>.5f?"!|":"|");b.Append('#');for(int i=0;i<turn.Length;i++)b.Append(turn[i]).Append(',').Append((int)(since[i]*50)).Append('|');return b.ToString();}
 float[] drift;
 public void Unpack(string text){
  var a=text.Split('#');if(a.Length<2)return;var l=a[0].Split('|');drift??=new float[Units.Count];
  for(int i=0;i<Units.Count&&i<l.Length;i++){var q=l[i].Split(',');if(q.Length<2)continue;var u=Units[i];bool hard=q[1].EndsWith("!");if(!int.TryParse(q[0],out int s)||!int.TryParse(q[1].TrimEnd('!'),out int v))continue;float goal=Mathf.Clamp(s/20f,0,u.Path.Length),d=goal-u.S;if(d>u.Path.Length*.5f)d-=u.Path.Length;if(d<-u.Path.Length*.5f)d+=u.Path.Length;u.Speed=Mathf.Clamp(v/20f,0,30);if(hard)u.Panic=1;if(Mathf.Abs(d)>12){u.S=goal;d=0;}drift[i]=d;}
  l=a[1].Split('|');for(int i=0;i<turn.Length&&i<l.Length;i++){var q=l[i].Split(',');if(q.Length>1&&int.TryParse(q[0],out int t)&&int.TryParse(q[1],out int s)&&t>=0&&t<phases[i]){turn[i]=t;since[i]=s/50f;}}
 }
 /// <summary>Chi è ospite: le auto proseguono alla velocità ricevuta e recuperano piano lo scarto.</summary>
 public void Glide(float dt){
  Clock+=dt;for(int i=0;i<since.Length;i++)since[i]+=dt;float k=1-Mathf.Exp(-3*dt);
  for(int i=0;i<Units.Count;i++){var u=Units[i];float fix=drift==null?0:drift[i]*k;if(drift!=null)drift[i]-=fix;u.Honk=false;u.Panic=Mathf.MoveTowards(u.Panic,0,dt*2.2f);u.S+=Mathf.Max(u.Speed*dt+fix,0);if(u.S>=u.Path.Length)u.S-=u.Path.Length;Place(u);}
 }
 /// <summary>Non si impegna l'incrocio se la coda in uscita è ferma.</summary>
 static bool Blocks(Unit u,Unit o,Stop s){
  if(o.Speed>1.2f)return false;for(int k=15;k<=21+(int)u.Length;k+=2)if(Inside(o,At(u.Path,s.S+k),.4f))return true;return false;
 }
}
}
