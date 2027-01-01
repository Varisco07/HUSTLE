using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>La festa messa in scena: luminarie, banda sulla Rotonda, coppie che ballano, banco della tombola, fuochi. Il calendario e i soldi stanno in Sim.</summary>
public partial class Town {
 public static readonly Vector3 Rotonda1=new Vector3(211.6f,.14f,-11.6f);
 sealed class Pair {public Puppet a,b;public Vector3 at;public float turn,pace;}
 Transform fest;readonly List<Pair> pairs=new List<Pair>();readonly List<Puppet> band=new List<Puppet>(),table1=new List<Puppet>();Puppet caller;Transform festLeft,festRight,festBellows;float festIn;int called;Tombola heard;
 readonly List<ParticleSystem> sparks=new List<ParticleSystem>();float rocketIn;Light blaze;
 readonly HashSet<int> beans=new HashSet<int>();int beansFor=-1;float wrong=9;int wrongAt=-1;
 Vector3 Fest(float x,float z)=>Ground1(Rotonda1+new Vector3(x,.3f,z))+Vector3.up*(x*x+z*z<25?.06f:0);
 static Vector3 Ground1(Vector3 p){p.y=City.Ground(p.x,p.z);return p;}
 Vector3 Bench1=>Fest(-12.4f,5.2f);
 bool InFesta=>fest&&(Rotonda1-player.transform.position).sqrMagnitude<16*16;
 float FestaSound(Vector3 p,bool roof){var d=Rotonda1-p;d.y*=2;float v=sim.Festa?Mathf.Pow(Mathf.Clamp01(1-d.magnitude/62),1.4f)*(roof?.4f:1):0;Sound.Loop("festa",v*.62f);return Mathf.Clamp01(v*2.2f);}
 void Piazza(float dt){
  if(sim.Game!=null&&beansFor!=sim.Game.Seed){beansFor=sim.Game.Seed;beans.Clear();}wrong+=dt;
  bool on=sim.Festa&&(Rotonda1-player.transform.position).sqrMagnitude<(fest?130*130:115*115);if(on&&!fest)Raise();else if(!on&&fest)Lower();if(!fest)return;
  Play1(dt);Dancers(dt);Caller();Sky(dt);
 }
 void Raise(){
  fest=new GameObject("Festa").transform;fest.SetParent(transform,false);
  Transform Solid1(string kind,Vector3 at,float yaw,params (Vector3 c,Vector3 s)[] boxes){var t=city.Spawn(kind,fest,at,yaw).transform;foreach(var (c,s) in boxes){var b=t.gameObject.AddComponent<BoxCollider>();b.center=c;b.size=s;}return t;}
  var feet=new[]{(new Vector3(-3.62f,1.5f,0),new Vector3(.8f,3,.3f)),(new Vector3(3.62f,1.5f,0),new Vector3(.8f,3,.3f))};Solid1("Luminaria",Fest(-17,.8f),90,feet);
  // la Rotonda, un prato tondo, sta fra le case e il muro della terrazza: la festa si allarga a ponente, verso la scalinata
  void Wire(string kind,Vector3 a,Vector3 b){var d=b-a;var t=city.Spawn(kind,fest,(a+b)/2,0).transform;t.rotation=Quaternion.LookRotation(d)*Quaternion.Euler(0,-90,0);t.localScale=new Vector3(d.magnitude/(kind=="FiloLuci"?9:5),1,1);}
  Solid1("PaloFesta",Fest(0,-3.7f),0,(new Vector3(0,2,0),new Vector3(.3f,4,.3f)));Solid1("Batteria",Fest(2.5f,1.5f),150);var top=Rotonda1+new Vector3(0,4.5f,-3.7f);foreach(float z in new[]{-2.6f,.8f,4.2f}){float q=Mathf.Min(3.4f,Mathf.Abs(z-.8f));Wire("FiloLuci",top,Rotonda1+new Vector3(-17,4.35f+(3.4f-q)*.55f,.8f+(z-.8f)*.95f));}
  foreach(float wx in new[]{-9.6f,-3.8f,3.4f})Wire("FiloLuci",top,Rotonda1+new Vector3(wx,5.75f,6.05f));
  Solid1("BancoTombola",Bench1,0,(new Vector3(0,.42f,0),new Vector3(2.3f,.84f,.86f)));
  foreach(var (p,c,r) in new[]{(new Vector3(0,3.4f,0),new Color(1,.8f,.55f),13f),(new Vector3(-11,3.6f,2),new Color(1,.7f,.45f),11f)}){var l=new GameObject("Luce festa").AddComponent<Light>();l.transform.SetParent(fest,false);l.transform.position=Rotonda1+p;l.type=LightType.Point;l.color=c;l.range=r;l.intensity=11;l.shadows=LightShadows.None;}
  // la banda: fisarmonica, tromba, contrabbasso e chi batte il tempo alla batteria della Rotonda
  Puppet Player1(string who,int seed,int sex,float x,float z,float yaw){var l=Look.Any(new System.Random(seed),sex);l.tool=0;l.extra=0;l.style=2;l.top=5;l.pants=0;l.neck=5;l.walk=0;var b=Cast1(who,l,Fest(x,z));b.transform.SetParent(fest,true);b.transform.rotation=Quaternion.Euler(0,yaw,0);band.Add(b);return b;}
  var acc=Player1("Fisarmonica",812,0,-1.5f,-2.4f,10).transform;festLeft=city.Spawn("FisarFianco",acc,Vector3.zero,180).transform;festRight=city.Spawn("FisarFianco",acc,Vector3.zero,0).transform;festBellows=city.Spawn("FisarMantice",acc,Vector3.zero,0).transform;
  var horn=Player1("Tromba",833,1,-.2f,-2.75f,0).transform;city.Spawn("Tromba",horn,new Vector3(0,1.38f,.2f),0).transform.localRotation=Quaternion.Euler(-6,0,0);
  var low=Player1("Contrabbasso",845,0,1.15f,-2.6f,-12).transform;city.Spawn("Contrabbasso",low,new Vector3(-.12f,0,.36f),180);
  var beat1=Player1("Batteria",858,1,2.87f,.85f,330);beat1.pose=Motion.Pose.Sit;beat1.move.seat=.5f;
  // coppie: tre in pista, tre sul selciato
  var r1=new System.Random(sim.Day*13+5);foreach(var (x,z) in new[]{(-1.9f,.3f),(.3f,-.2f),(-.9f,2.2f),(-9.6f,2.3f),(-12.6f,-.6f),(-9.4f,-2.6f)}){var q=new Pair{at=Fest(x,z),turn=(float)r1.NextDouble()*360,pace=52+r1.Next(26)};for(int i=0;i<2;i++){var l=Look.Any(r1,i);l.tool=0;var b=Cast1("Chi balla",l,q.at);b.transform.SetParent(fest,true);if(i==0)q.a=b;else q.b=b;}pairs.Add(q);}
  caller=Cast1(Tale.Rosa,Look.Role("Rosa",new System.Random(5)),Bench1+Quaternion.identity*new Vector3(1.55f,0,.1f));caller.transform.SetParent(fest,true);caller.transform.rotation=Quaternion.Euler(0,180,0);
  for(int i=0;i<Tombola.Rivals;i++){var l=Look.Any(new System.Random(sim.Day*31+i*7));l.tool=0;var b=Cast1(Tombola.Neighbours[i],l,Ground1(Bench1+Vector3.up*.2f+Quaternion.identity*new Vector3(i<2?-1.75f+i*.62f:.75f+(i-2)*.62f,0,-1.15f-.25f*(i%2))));b.transform.SetParent(fest,true);b.transform.rotation=Quaternion.identity;table1.Add(b);}
 }
 void Lower(){Destroy(fest.gameObject);fest=null;pairs.Clear();band.Clear();table1.Clear();caller=null;sparks.Clear();blaze=null;heard=null;if(dancing>=0)Rest1();if(panel=="tombola")Close();}
 void Play1(float dt){
  if((Rotonda1-player.transform.position).sqrMagnitude>70*70)return;float b=Time.time*Mathf.PI*2.2f;
  {var m=band[0].move;float open=.17f+.07f*Mathf.Sin(b*.5f),y=m.at.y+.88f,z=.37f;festLeft.localPosition=new Vector3(-open,y,z);festRight.localPosition=new Vector3(open,y,z);festBellows.localPosition=new Vector3(0,y,z);festBellows.localScale=new Vector3(open*2,1,1);m.hold[0]=m.hold[1]=1;m.grab[0]=new Vector3(-open-.12f,y+.16f,z+.02f);m.grab[1]=new Vector3(open+.12f,y+.16f+.03f*Mathf.Sin(b*3),z+.02f);}
  {var m=band[1].move;m.hold[0]=m.hold[1]=1;m.grab[0]=new Vector3(-.05f,1.33f,.42f);m.grab[1]=new Vector3(.05f,1.42f+.012f*Mathf.Sin(b*6),.42f);}
  {var m=band[2].move;m.hold[0]=m.hold[1]=1;m.grab[0]=new Vector3(-.16f,1.36f-.1f*Mathf.Abs(Mathf.Sin(b*.25f)),.32f);m.grab[1]=new Vector3(.02f,.74f+.05f*Mathf.Abs(Mathf.Sin(b)),.5f);}
  {var m=band[3].move;m.hold[0]=m.hold[1]=1;m.grab[0]=new Vector3(-.3f,.86f+.12f*Mathf.Abs(Mathf.Sin(b)),.44f);m.grab[1]=new Vector3(.34f,.98f+.12f*Mathf.Abs(Mathf.Sin(b*1.5f)),.4f);}
 }
 void Dancers(float dt){
  if((Rotonda1-player.transform.position).sqrMagnitude>70*70)return;
  foreach(var q in pairs){q.turn+=q.pace*dt*(Mathf.Sin(Time.time*.21f+q.pace)>-.2f?1:-1);var way=Quaternion.Euler(0,q.turn,0)*Vector3.forward;for(int i=0;i<2;i++){var b=i==0?q.a:q.b;var side=i==0?-way:way;b.speed=0;b.pose=Motion.Pose.Dance;b.transform.position=q.at+side*.37f;b.transform.rotation=Quaternion.LookRotation(-side);
    // per mano: i palmi si incontrano a metà strada
    b.move.hold[0]=b.move.hold[1]=1;float lift=1.12f+.1f*Mathf.Sin(Time.time*Mathf.PI*1.1f+q.pace);b.move.grab[0]=new Vector3(-.3f,lift,.36f);b.move.grab[1]=new Vector3(.3f,lift,.36f);}}
 }
 // ---------------------------------------------------------------- si balla
 float dancing=-1;bool danceBack;float danceYaw;
 bool DanceTick(Controls input,float dt){
  if(dancing<0)return false;dancing+=dt;if(input.use||input.escape||input.jump||input.move.sqrMagnitude>.2f&&dancing>.6f||!fest||player.Down){Rest1();return true;}
  if(dancing>9&&sim.Done("ballo")!=sim.Day&&!coop.Guest||dancing>9&&coop.Guest&&dancing-dt<=9&&sim.Done("ballo")!=sim.Day){if(Send("ballo")){Tell("Chi balla non ha niente da nascondere: il sospetto cala");Sound.Play("esulta",.6f);foreach(var b in table1)if(b)b.pose=Motion.Pose.Cheer;}}
  return true;
 }
 void Dance1(){dancing=0;danceBack=!Third;Third=true;danceYaw=player.transform.eulerAngles.y;player.busy=true;near=null;hot=null;hotText=null;Sound.Play("tocco",.6f);}
 void Rest1(){dancing=-1;player.busy=false;if(danceBack)Third=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;}
 /// <summary>La camera gira piano attorno a chi balla, alla larga dalle colonne.</summary>
 void DanceShot(Vector3 feet,Transform eye){
  var head=feet+Vector3.up*1.15f;var turn=Quaternion.Euler(11,danceYaw+dancing*14,0);var want=head-turn*Vector3.forward*3.1f;if(Physics.SphereCast(head,.18f,want-head,out var hit,(want-head).magnitude,1,QueryTriggerInteraction.Ignore))want=head+(want-head).normalized*Mathf.Max(1.1f,hit.distance);
  eye.SetPositionAndRotation(want,Quaternion.LookRotation(head-want));if(self){self.transform.rotation=Quaternion.Euler(0,danceYaw+28*Mathf.Sin(dancing*1.7f),0);self.Reveal(true);}
 }
 void Feast1(Vector3 p,Transform eye){
  if(!fest||hot!=null||near!=null||canAt)return;var d=Bench1-p;d.y=0;
  if(d.sqrMagnitude<9&&Vector3.Dot(eye.forward,d.normalized)>.35f){hotText=sim.AtTombola?"La tua cartella":sim.CardsOpen?"Tombola  ·  una cartella "+Ui.Money(sim.Game?.Stake??sim.CardPrice):"Guarda la tombola";hot=()=>Show("tombola");return;}
  var c=p-Rotonda1;c.y=0;if(c.sqrMagnitude<3.4f*3.4f||c.x>-15&&c.x<-7.4f&&c.z>-4.4f&&c.z<3.4f){hotText="Balla";hot=Dance1;}
 }
 // ---------------------------------------------------------------- tombola
 void Caller(){
  var g=sim.Game;if(g==null){heard=null;called=0;foreach(var b in table1)if(b)b.pose=Motion.Pose.Stand;return;}if(heard==null||heard.Seed!=g.Seed){called=0;}heard=g;int n=g.Drawn(sim.Now);bool here=(Bench1-player.transform.position).sqrMagnitude<18*18;
  if(n>called){bool fresh=n-called<4;called=n;if(fresh&&here&&g.Next<5){int k=g.Order[n-1];crowd.Say(caller.transform,k+"!  "+Tombola.Names[k]);Sound.Play("dado",.35f);}}
  for(int i=0;i<table1.Count;i++)if(table1[i])table1[i].pose=g.Won.Contains("@"+i)&&g.Next>4&&g.Won[4]=="@"+i?Motion.Pose.Cheer:Motion.Pose.Host;
 }
 void TombolaPage(){
  var g=sim.Game;bool mine=sim.AtTombola;int n=g?.Drawn(sim.Now)??0;Window("La tombola","Rosa estrae, tu copri i numeri. Chi fa il premio lo deve gridare, e in fretta",980,612,1);float x=px+34,y=py;
  if(g==null||!mine){
   var t1="Sulla cartella ci sono quindici numeri. Quando esce uno dei tuoi, cliccalo. Due sulla stessa riga fanno ambo, tre terno, quattro quaterna, cinque cinquina, tutti e quindici tombola. Il primo che lo grida si prende il premio.";
   Ui.Block(x,y+4,t1,18,Ui.Soft,560);float q=y+132;int st=g?.Stake??sim.CardPrice;Ui.Text(x,q,"Cartella "+Ui.Money(st),26,Ui.Gold,true);Ui.Text(x,q+42,g!=null&&g.Begun(sim.Now)?"Partita in corso: la prossima fra poco":g!=null?"Si parte fra "+Mathf.CeilToInt(g.Start-sim.Now)+" secondi":sim.CardsOpen?"Si parte venti secondi dopo la prima cartella: chiama gli amici":"Per stasera le cartelle sono finite",17,Ui.Ivory,true);
   if(Ui.Primary(x,q+88,300,56,"Prendi una cartella",sim.CardsOpen&&sim.Cash>=st,20)&&Send("tombola buy"))Sound.Play("carta",.8f);Prizes1(px+pw-330,y,g,st);
   // com'è fatta una cartella, per chi non l'ha mai vista
   if(!mine&&g==null){var show=new Tombola{Seed=sim.Day*7+1}.Card("prova");float gy=q+196;const float e=42;Ui.Over(x,gy-26,"Una cartella è così",Ui.Gold);Ui.Panel(x-4,gy-4,e*9+8,e*3+8,Ui.Blood,9);Ui.Panel(x-1,gy-1,e*9+2,e*3+2,Ui.Ivory,6);for(int r=0;r<3;r++)for(int k=0;k<9;k++){int v=show[r,k];Ui.Panel(x+k*e+1.5f,gy+r*e+1.5f,e-3,e-3,v==0?new Color32(214,190,146,255):new Color32(255,248,230,255),5);if(v>0)Ui.Text(x+k*e,gy+r*e+6,v.ToString(),18,new Color32(58,34,30,255),true,TextAnchor.MiddleCenter,e,false);if(r==1&&v>0)Ui.Panel(x+k*e+11,gy+r*e+10,20,22,Ui.A(new Color32(120,34,36,255),.8f),10);}Ui.Text(x+e*9+18,gy+e+8,"cinque sulla riga: cinquina",14,Ui.Soft,true);}
   return;
  }
  // l'ultimo numero grande, i cinque prima piccoli
  bool begun=n>0;int last=begun?g.Order[n-1]:0;Ui.Panel(x,y,150,150,Ui.Night,75);Ui.Panel(x+5,y+5,140,140,Ui.Ivory,70);Ui.Text(x,y+34,begun?last.ToString():"…",70,Ui.Blood,true,TextAnchor.MiddleCenter,150,false);
  Ui.Text(x+176,y+8,begun?Tombola.Names[last]:"Si parte fra "+Mathf.Max(0,Mathf.CeilToInt(g.Start-sim.Now)),28,Ui.Gold,true);for(int i=1;i<=7&&i<n;i++){float cx=x+176+(i-1)*56;Ui.Panel(cx,y+66,46,46,Ui.A(Ui.Ivory,.95f-.09f*i),23);Ui.Text(cx,y+71,g.Order[n-1-i].ToString(),19,Ui.Night,true,TextAnchor.MiddleCenter,46,false);}Ui.Text(x+176,y+122,"Usciti "+n+" su 90",14,Ui.Soft,true);
  var card=g.Card(sim.Who);float ty=y+172;const float cell=64;Ui.Panel(x-6,ty-6,cell*9+12,cell*3+12,Ui.Blood,12);Ui.Panel(x-2,ty-2,cell*9+4,cell*3+4,Ui.Ivory,8);
  for(int r=0;r<3;r++)for(int k=0;k<9;k++){int v=card[r,k];float cx=x+k*cell,cy=ty+r*cell;Ui.Panel(cx+2,cy+2,cell-4,cell-4,v==0?new Color32(214,190,146,255):new Color32(255,248,230,255),6);if(v==0)continue;bool cover=beans.Contains(v),over=Ui.Hover(cx,cy,cell,cell);
   Ui.Text(cx,cy+13,v.ToString(),28,wrong<.6f&&wrongAt==v?Ui.Loss:(Color)new Color32(58,34,30,255),true,TextAnchor.MiddleCenter,cell,false);if(cover){Ui.Panel(cx+14,cy+12,36,40,Ui.A(new Color32(120,34,36,255),.82f),18);Ui.Panel(cx+21,cy+18,10,8,new Color(1,1,1,.35f),4);}else if(over)Ui.Frame(cx+3,cy+3,cell-6,cell-6,Ui.Gold,6,2.5f);
   if(!cover&&Ui.Tap(cx,cy,cell,cell)){if(System.Array.IndexOf(g.Order,v,0,n)>=0){beans.Add(v);Sound.Play("tocco",.7f);}else{wrong=0;wrongAt=v;Sound.Play("delusione",.35f);}}}
  int p=g.Next;bool done=p>4;string shout=done?"Finita!":Tombola.Prizes[p]+"!";if((Ui.Primary(x,ty+cell*3+22,cell*9,58,shout,begun&&!done,24)||!done&&begun&&Event.current.type==EventType.Repaint&&player.Read().jump)&&wrong>1.6f){
   if(g.Reached(card,n,p)){if(Send("tombola say")){Sound.Play(p==4?"vittoria":"cassa",.9f);life.Burst(Bench1+Vector3.up*1.7f,p==4?26:8,p==4?14:3);if(p==4)Applaud();crowd.Say(caller.transform,p==4?"Tombola! E chi lo tiene più, adesso.":Tombola.Prizes[p]+" per il nipote!");}}
   else{wrong=0;wrongAt=-1;crowd.Say(caller.transform,"Falso allarme! Conta meglio.");Sound.Play("delusione",.7f);}}
  Prizes1(px+pw-330,y,g,g.Stake);Ui.Key(px+pw-330,ty+cell*3+34,"Spazio","Grida");
 }
 void Prizes1(float x,float y,Tombola g,int stake){
  Ui.Over(x,y,"Premi",Ui.Gold);for(int i=0;i<5;i++){float q=y+28+i*62;string who=g?.Won[i]??"";bool now=g!=null&&g.Next==i;Ui.Panel(x,q,296,54,new Color(1,.93f,.8f,now?.17f:.06f),12);if(now)Ui.Panel(x,q+10,4,34,Ui.Gold,2);Ui.Text(x+18,q+5,Tombola.Prizes[i],19,who!=""?Ui.Soft:Ui.Ivory,true);Ui.Text(x,q+5,Ui.Money(stake*Tombola.Worth[i]),19,Ui.Mint,true,TextAnchor.MiddleRight,280);
   Ui.Text(x+18,q+29,who==""?now?"In palio adesso":"":who.StartsWith("@")?Tombola.Neighbours[who[1]-'0']:who==sim.Who||who=="io"?"Tu!":sim.Purses.TryGetValue(who,out var z)?z.Name:"Un socio",13,who!=""&&!who.StartsWith("@")?Ui.Gold:Ui.Soft,true);}
 }
 // ---------------------------------------------------------------- fuochi alle undici
 static readonly string[] tones2={"NeonGold","NeonRed","NeonCyan","NeonGreen","NeonPink"};
 void Sky(float dt){
  if(blaze)blaze.intensity=Mathf.MoveTowards(blaze.intensity,0,dt*26);bool show=sim.Minute>=Sim.Fireworks&&sim.Minute<Sim.Fireworks+40;if(!show)return;
  if(sparks.Count==0){
   var ball=GameObject.CreatePrimitive(PrimitiveType.Sphere);var mesh=ball.GetComponent<MeshFilter>().sharedMesh;Destroy(ball);
   foreach(var t in tones2){var o=new GameObject("Fuochi");o.transform.SetParent(fest,false);var s=o.AddComponent<ParticleSystem>();s.Stop();var m=s.main;m.playOnAwake=false;m.loop=false;m.maxParticles=600;m.gravityModifier=.16f;m.simulationSpace=ParticleSystemSimulationSpace.World;var e=s.emission;e.enabled=false;var sh=s.shape;sh.enabled=false;
    var z=s.sizeOverLifetime;z.enabled=true;z.size=new ParticleSystem.MinMaxCurve(1,AnimationCurve.Linear(0,1,1,0));var lim=s.limitVelocityOverLifetime;lim.enabled=true;lim.dampen=.09f;lim.limit=2.2f;
    var r=o.GetComponent<ParticleSystemRenderer>();r.renderMode=ParticleSystemRenderMode.Mesh;r.mesh=mesh;r.sharedMaterial=city.Mat(t);r.enableGPUInstancing=false;r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;s.Play();sparks.Add(s);}
   blaze=new GameObject("Lampo").AddComponent<Light>();blaze.transform.SetParent(fest,false);blaze.type=LightType.Point;blaze.range=70;blaze.intensity=0;blaze.shadows=LightShadows.None;
  }
  if((rocketIn-=dt)>0)return;rocketIn=.45f+(float)dice.NextDouble()*1.1f;int k=dice.Next(5);var at=Rotonda1+new Vector3(-30+(float)dice.NextDouble()*60,30+(float)dice.NextDouble()*15,-22-(float)dice.NextDouble()*22);int style=dice.Next(3),n=style==1?46:90;var tilt=Random.rotation;
  for(int i=0;i<n;i++){float a=i*2.39996f,h=1-2*(i+.5f)/n,q=Mathf.Sqrt(1-h*h);var v=style==1?tilt*new Vector3(Mathf.Cos(i*Mathf.PI*2/n),0,Mathf.Sin(i*Mathf.PI*2/n))*19:new Vector3(q*Mathf.Cos(a),h,q*Mathf.Sin(a))*(style==2&&i%2==0?10:19);
   sparks[style==2&&i%2==0?(k+1)%5:k].Emit(new ParticleSystem.EmitParams{position=at,velocity=v,startLifetime=1.5f+(i%5)*.14f,startSize=.42f},1);}
  blaze.transform.position=at+Vector3.down*8;blaze.color=new[]{new Color(1,.8f,.35f),new Color(1,.35f,.3f),new Color(.4f,.9f,1),new Color(.45f,1,.6f),new Color(1,.4f,.65f)}[k];blaze.intensity=13;Sound.At("urto",at,player.transform.position,.55f,130);if(dice.Next(5)==0)Sound.Play("esulta",.25f);
 }
}
}
