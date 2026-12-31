using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>La grotta che lavora: banchi da usare con le mani, scaffale, casse, clienti da incontrare, operai e corrieri che si vedono.</summary>
public partial class Town {
 // ---------------------------------------------------------------- cosa si può fare, e cosa succede con E
 static readonly Vector3 CrateSpot=new Vector3(-2.6f,0,-37.4f);
 Ware WareOf(Layout.Act a)=>Shady.Find(a.place);
 string LabText(Layout.Act a){
  switch(a.kind){
   case "bench":{var w=WareOf(a);if(w==null||!sim.Tool(w.Id))return null;return sim.Raw(w.Id)+Pocket(w.Id)<1?w.Tool+"  ·  manca: "+w.Raw.ToLowerInvariant():sim.Goods>=30?"Borsa piena: posa la merce sullo scaffale":"Lavora: "+w.Name.ToLowerInvariant()+"  ·  "+(sim.Raw(w.Id)+Pocket(w.Id))+" da fare";}
   case "lab":if(!sim.LabOpen)return null;return Owes()?"Prendi la merce per gli appuntamenti":sim.Goods>0?"Posa la merce sullo scaffale":"Scaffale  ·  "+Stocked();
   case "boxes":return sim.Boxes1>0?"Porta dentro le casse":null;}
  return null;
 }
 int Pocket(string ware)=>sim.Bag.TryGetValue("r_"+ware,out int n)?n:0;
 string Stocked(){string s=string.Join(", ",Shady.All.Where(w=>sim.Ready(w.Id)>0).Select(w=>Sim.Piece(w,sim.Ready(w.Id))));return s==""?"vuoto":s;}
 /// <summary>Manca in borsa qualcosa che lo scaffale ha già, per un appuntamento preso da voi?</summary>
 bool Owes(){foreach(var w in Shady.All){int need=sim.Orders.Where(o=>o.State==1&&o.Ware==w.Id).Sum(o=>o.Qty)-sim.Carried(w.Id);if(need>0&&sim.Ready(w.Id)>0)return true;}return false;}
 void LabUse(Layout.Act a){
  if(LabText(a)==null)return;
  if(a.kind=="boxes"){if(Send("haul")){Sound.Play("striscio",.9f);Tell("Materiale sistemato sullo scaffale");}return;}
  if(a.kind=="lab"){if(Owes()){if(Send("fetch"))Sound.Play("striscio",.7f);}else if(sim.Goods>0&&Send("store"))Sound.Play("striscio",.7f);return;}
  var w=WareOf(a);if(sim.Raw(w.Id)+Pocket(w.Id)<1){Tell(w.Raw+": li vende il Robivecchi nel vicolo, oppure ordinali dal telefono");return;}if(sim.Goods<30)Craft(w,a);
 }
 /// <summary>Tornando a casa il materiale comprato finisce da solo sullo scaffale.</summary>
 float stowIn;
 void Unload(float dt){if((stowIn-=dt)>0)return;stowIn=.8f;if(Mathf.Abs(player.transform.position.x)<5&&player.transform.position.z<-40&&Shady.All.Any(w=>Pocket(w.Id)>0)&&Send("stow"))Tell("Materiale posato sullo scaffale");}
 // ---------------------------------------------------------------- lavorare al banco
 Ware craft;int craftStep;float craftAge,needle,craftSpeed,craftFlash,craftDone=-1,aim1,drift1,hold1;bool pressing,craftGood;readonly List<int> marks=new List<int>();Layout.Act craftAt;
 int Steps=>craft.Id=="gratta"?1:craft.Id=="mazzi"?4:3;
 void Craft(Ware w,Layout.Act a){craft=w;craftAt=a;craftStep=0;craftAge=0;craftDone=-1;craftFlash=0;needle=0;pressing=false;marks.Clear();aim1=.5f;drift1=.5f;hold1=0;craftSpeed=1;player.busy=true;}
 void Mark1(int score){marks.Add(Mathf.Clamp(score,0,100));craftGood=score>=70;craftFlash=.4f;Sound.Play(craftGood?"tocco":"urto",craftGood?.8f:.35f);craftStep++;needle=0;pressing=false;craftSpeed+=.18f;if(craftStep<Steps)return;craftDone=0;Send("craft "+craft.Id+" "+(int)marks.Average());Sound.Play(marks.Average()>=85?"vittoria":"cassa",.6f);}
 bool CraftTick(Controls input,float dt){
  if(craft==null)return false;craftAge+=dt;craftFlash-=dt;if(input.escape){craft=null;player.busy=false;return true;}
  if(craftDone>=0){craftDone+=dt;if(craftDone>.5f&&(input.use||input.press)){if(sim.Raw(craft.Id)+Pocket(craft.Id)>0&&sim.Goods<30)Craft(craft,craftAt);else{craft=null;player.busy=false;}}return true;}
  if(craftAge<.25f)return true;
  switch(craft.Id){
   case "dadi": // si tiene premuto: la punta scende, si lascia quando è nel verde
    if(input.held||input.press){pressing=true;needle+=dt*.62f*craftSpeed*(.55f+needle);if(needle>=1)Mark1(0);}else if(pressing)Mark1(100-(int)(Mathf.Max(0,Mathf.Abs(needle-.74f)-.025f)*420));break;
   case "mazzi": // le carte scorrono: si timbra quando il segno passa sotto il puntino
    needle+=dt*.72f*craftSpeed;if(input.press||input.use)Mark1(100-(int)(Mathf.Max(0,Mathf.Abs(needle-.62f)-.018f)*520));else if(needle>1.05f)Mark1(0);break;
   default: // il foglio scappa: col mouse lo si tiene in registro per qualche secondo
    drift1=.5f+.3f*Mathf.Sin(craftAge*1.35f)+.14f*Mathf.Sin(craftAge*3.7f);aim1=Mathf.Clamp01(aim1+input.look.x*.0016f*(player.sensitivity/.11f)+input.move.x*dt*.5f);needle+=dt/5.5f;if(Mathf.Abs(aim1-drift1)<.075f)hold1+=dt/5.5f;if(needle>=1)Mark1((int)(Mathf.Clamp01(hold1*1.12f)*100));break;}
  return true;
 }
 void CraftHud(){
  if(craft==null)return;float cx=Ui.W/2,cy=Ui.H*.5f;const float w=620,h=390;float x=cx-w/2,y=cy-h/2;Ui.Sheet(x,y,w,h);Ui.Picture(x+w-128,y+14,100,86,craft.Icon);Ui.Text(x+34,y+22,craft.Name,32,Ui.Ivory,true);
  string how=craft.Id=="dadi"?"Tieni premuto, lascia nel verde":craft.Id=="mazzi"?"Clic quando il segno è sotto il timbro":"Muovi il mouse: tieni il foglio nel verde";Ui.Text(x+35,y+66,craftDone>=0?"Pronto: è nella tua borsa":how,17,Ui.Soft);
  if(craftDone>=0){int q=(int)marks.Average();int stars=q>=85?3:q>=50?2:1;for(int i=0;i<3;i++)Ui.SuitAt(cx-90+i*66,cy-34,50,1,i<stars?Ui.Gold:Ui.A(Ui.Ivory,.14f));Ui.Text(x,cy+34,stars==3?"Perfetto. Non se ne accorge nessuno":stars==2?"Ben fatto":"Si vende, ma non a chi se ne intende",20,stars==3?Ui.Mint:stars==2?Ui.Ivory:Ui.Amber,true,TextAnchor.MiddleCenter,w);bool more=sim.Raw(craft.Id)+Pocket(craft.Id)>0&&sim.Goods<30;Ui.Key(cx-150,y+h-62,"E",more?"Un altro":"Fatto");Ui.Key(cx+30,y+h-62,"Esc","Basta così");return;}
  for(int i=0;i<Steps&&Steps>1;i++)Ui.Panel(x+36+i*24,y+100,14,14,i<marks.Count?(marks[i]>=70?Ui.Mint:marks[i]>=35?Ui.Amber:Ui.Loss):Ui.A(Ui.Ivory,.18f),7);
  if(craft.Id=="dadi"){
   float bx=cx-60,by=y+126,bh=196;Ui.Panel(bx,by,120,bh,new Color32(236,226,204,255),20);Ui.Panel(bx+48,by,24,bh,Ui.A(Ui.Night,.16f),6);Ui.Panel(bx+40,by+bh*.69f,40,bh*.1f,Ui.A(Ui.Mint,.85f),4);float d=bh*needle;Ui.Panel(bx+50,by,20,d,Ui.Night,4);Ui.Panel(bx+54+(pressing?Mathf.Sin(Time.time*90)*1.5f:0),by-46,12,46+d,new Color32(150,158,168,255),3);Ui.Panel(bx+34,by-78,52,38,new Color32(52,120,84,255),8);
  }else if(craft.Id=="mazzi"){
   float tx=x+60,tw=w-120,ty=y+150;Ui.Panel(tx,ty+64,tw,8,Ui.A(Ui.Ivory,.14f),4);float px=tx+tw*needle,gx=tx+tw*.62f;Ui.Panel(gx-3,ty-22,6,60,Ui.Gold,3);Ui.Panel(gx-22,ty-46,44,30,Ui.Blood,8);Ui.Card(px-34,ty+20,(craftStep*7+3)%52,true);Ui.Panel(px-5,ty+30,10,10,Ui.Gold,5);if(craftFlash>0)Ui.Panel(gx-26,ty+16,52,6,craftGood?Ui.Mint:Ui.Loss,3);
  }else{
   float tx=x+60,tw=w-120,ty=y+170;Ui.Panel(tx,ty,tw,70,new Color32(52,152,142,255),14);Ui.Panel(tx+tw*drift1-tw*.075f,ty+8,tw*.15f,54,Ui.A(Ui.Mint,.9f),8);bool ok=Mathf.Abs(aim1-drift1)<.075f;Ui.Panel(tx+tw*aim1-4,ty-14,8,98,ok?Ui.Ivory:Ui.Loss,4);Ui.Text(tx,ty+92,"Colore in registro",14,Ui.Soft,true);Ui.Bar(tx+160,ty+100,tw-160,9,hold1,Ui.Mint);Ui.Bar(tx,ty+130,tw,4,needle,Ui.Gold);}
  Ui.Key(x+34,y+h-48,"Esc","Lascia stare");
 }
 // ---------------------------------------------------------------- casse, clienti, squadra: quello che si vede in giro
 readonly List<GameObject> crates=new List<GameObject>();readonly Dictionary<int,Puppet> meets=new Dictionary<int,Puppet>();readonly Dictionary<string,Puppet> hands1=new Dictionary<string,Puppet>();
 /// <summary>Corriere in strada: da 0 a 1 va, da -1 a 0 torna.</summary>
 sealed class Rider {public Traffic.Car board;public List<Vector3> path;public float length,at,trip;public int job;float want;bool set;
  public void goal(float w){want=w;if(!set){set=true;at=w;}}
  public float Step(float dt){if(Mathf.Sign(at)!=Mathf.Sign(want)||Mathf.Abs(at-want)>.2f)at=want;else at=Mathf.MoveTowards(at,want,dt*(9.5f/Mathf.Max(8,length))*1.4f);return at;}}
 readonly Dictionary<string,Rider> riders=new Dictionary<string,Rider>();readonly List<(Puppet body,Vector3 to,float age)> bye=new List<(Puppet,Vector3,float)>();float labTick,policeIn=8;int boxesSeen=-1;
 public static Look Client(Buyer b){var l=Look.Any(new System.Random(b.Seed*131+9),b.Sex);l.tool=0;return l;}
 public Vector3 MeetAt(Order o){var s=Shady.Spots[Shady.Who(o.Who).Place];return crowd.Corner(s.x,s.z);}
 void Labour(float dt){
  Unload(dt);Van1(dt);Search(dt);
  if((labTick-=dt)<0){labTick=.35f;Boxes();Meetings();Staffed();}
  foreach(var r in riders.Values)Skate(r,dt);
  for(int i=bye.Count-1;i>=0;i--){var (b,to,age)=bye[i];age+=dt;if(!b){bye.RemoveAt(i);continue;}if(age>1.6f){b.pose=Motion.Pose.Stand;var p=b.transform.position;var n=City.Slide(p,Vector3.MoveTowards(p,to,dt*1.5f));n.y=City.Near(n);b.speed=(n-p).sqrMagnitude>1e-6f?1.5f:0;var d=n-p;d.y=0;if(d.sqrMagnitude>1e-6f)b.transform.rotation=Quaternion.Slerp(b.transform.rotation,Quaternion.LookRotation(d),dt*7);b.transform.position=n;}bye[i]=(b,to,age);if(age>9){Destroy(b.gameObject);bye.RemoveAt(i);}}
 }
 void Boxes(){int n=Mathf.Min(4,sim.Boxes1);while(crates.Count>n){Destroy(crates[crates.Count-1]);crates.RemoveAt(crates.Count-1);}while(crates.Count<n){int i=crates.Count;var p=CrateSpot+new Vector3(i%2*.72f-.1f,0,i==2?-.5f:0);p.y=City.Ground(p.x,p.z)+(i==3?.48f:0);if(i==3)p.x=CrateSpot.x+.2f;crates.Add(city.Spawn("CassaMerce",transform,p,i*23));}}
 /// <summary>Chi ha un appuntamento si fa trovare: solo negli orari giusti, e solo se siete nei paraggi.</summary>
 void Meetings(){
  var me=player.transform.position;foreach(var o in sim.Orders){if(o.State!=1||sim.Now<o.From-12||sim.Now>o.To||meets.ContainsKey(o.Id))continue;var at=MeetAt(o);if((at-me).sqrMagnitude>70*70)continue;var b=Shady.Who(o.Who);meets[o.Id]=Cast1(b.Name,Client(b),at);}
  foreach(var id in meets.Keys.ToList()){var o=sim.Orders.Find(q=>q.Id==id);var p=meets[id];if(o!=null&&o.State==1&&(p.transform.position-me).sqrMagnitude<90*90){var d=me-p.transform.position;d.y=0;p.speed=0;p.pose=d.sqrMagnitude<30?Motion.Pose.Stand:Motion.Pose.Cross;if(d.sqrMagnitude<200&&d.sqrMagnitude>.1f)p.transform.rotation=Quaternion.LookRotation(d);continue;}
   meets.Remove(id);if((p.transform.position-me).sqrMagnitude<30*30)bye.Add((p,p.transform.position-(me-p.transform.position).normalized*12,0));else Destroy(p.gameObject);}
 }
 /// <summary>Il cliente davanti a voi: con la merce in borsa si chiude l'affare.</summary>
 void Handover(Vector3 p,Transform eye){
  if(hot!=null)return;foreach(var q in meets){var d=q.Value.transform.position-p;if(Mathf.Abs(d.y)>1.5f)continue;d.y=0;if(d.sqrMagnitude>6.2f||Vector3.Dot(eye.forward,d.normalized)<.5f)continue;var o=sim.Orders.Find(z=>z.Id==q.Key);if(o==null)continue;var w=Shady.Find(o.Ware);var b=Shady.Who(o.Who);var body=q.Value;
   if(sim.Now<o.From){hotText=b.Name+"  ·  l'appuntamento è alle "+Sim.Hourly(o.From);hot=()=>crowd.Say(body.transform,"Un attimo, sto facendo finta di aspettare l'autobus");return;}
   int have=sim.Carried(o.Ware);if(have<o.Qty){hotText=b.Name+"  ·  ti mancano "+(o.Qty-have)+" su "+o.Qty+" "+w.Many;hot=()=>crowd.Say(body.transform,"E la roba dov'è?");return;}
   hotText="Consegna a "+b.Name+"  ·  "+Ui.Money(o.Pay);hot=()=>{bool fine=sim.Carried(o.Ware,o.Min)>=o.Qty;if(!Send("give "+o.Id))return;Sound.Play("cassa",.9f);life.Burst(body.transform.position+Vector3.up*1.1f,6,4);body.pose=fine?Motion.Pose.Cheer:Motion.Pose.Stand;crowd.Say(body.transform,fine?new[]{"Non ci siamo mai visti. Grazie!","Bello. Bellissimo. Vado.","Stasera si ride"}[dice.Next(3)]:"Mah. Avevo chiesto di meglio");};return;}
 }
 /// <summary>Artigiani ai banchi, corrieri in attesa vicino allo scaffale o in strada con lo skateboard.</summary>
 void Staffed(){
  var here=new HashSet<string>();var me=player.transform.position;bool home=(me-new Vector3(0,me.y,-45)).sqrMagnitude<40*40;int idle=0,bench=0;
  foreach(var w in sim.Staff.Where(w=>w.Place==Sim.Lab)){
   string key=w.Name+w.Role;if(w.Role=="Corriere"&&w.Job>0){Ride1(key,w);here.Add("#"+key);continue;}
   if(!home||w.Idle||sim.Minute<8*60||sim.Minute>22.5f*60)continue;here.Add(key);if(!hands1.TryGetValue(key,out var p)){p=Cast1(w.Name,Floor.Person(w),new Vector3(0,City.Ground(0,-40.5f),-41));hands1[key]=p;}
   Vector3 at;float yaw;if(w.Role=="Artigiano"){int i=w.Job>0?w.Job-1:bench;bench++;while(i<3&&!sim.Tool(Shady.All[Mathf.Min(i,2)].Id))i++;var a=System.Array.Find(city.plan.acts,q=>q.kind=="bench"&&q.place==Shady.All[Mathf.Min(i,2)].Id);at=a.Pos+new Vector3(.52f,0,0);yaw=-90;p.pose=w.Job>0?Motion.Pose.Use:Motion.Pose.Stand;}
   else{at=new Vector3(-.6f+idle*1.1f,0,-41.4f);yaw=170;idle++;p.pose=Motion.Pose.Cross;}
   at.y=City.Ground(at.x,at.z)+.07f;var d=at-p.transform.position;d.y=0;if(d.sqrMagnitude>.09f){walk1[p]=at;}else{p.transform.rotation=Quaternion.Euler(0,yaw,0);}
  }
  foreach(var k in hands1.Keys.ToList())if(!here.Contains(k)){walk1.Remove(hands1[k]);Destroy(hands1[k].gameObject);hands1.Remove(k);}foreach(var k in riders.Keys.ToList())if(!here.Contains("#"+k)){if(riders[k].board!=null)Destroy(riders[k].board.root.gameObject);riders.Remove(k);}
 }
 readonly Dictionary<Puppet,Vector3> walk1=new Dictionary<Puppet,Vector3>();
 void Paces(float dt){foreach(var p in walk1.Keys.ToList()){if(!p){walk1.Remove(p);continue;}var to=walk1[p];var d=to-p.transform.position;d.y=0;if(d.sqrMagnitude<.01f){p.speed=0;walk1.Remove(p);continue;}p.speed=1.6f;p.pose=Motion.Pose.Stand;p.transform.rotation=Quaternion.Slerp(p.transform.rotation,Quaternion.LookRotation(d),dt*8);p.transform.position=Vector3.MoveTowards(p.transform.position,to,dt*1.6f);}}
 void Ride1(string key,Worker w){
  var o=sim.Orders.Find(q=>q.Id==w.Job);if(!riders.TryGetValue(key,out var r)||r.job!=w.Job&&o!=null){if(o==null)return;if(r?.board!=null)Destroy(r.board.root.gameObject);r=new Rider{job=w.Job,path=crowd.Trail(new Vector3(0,0,-36.5f),MeetAt(o))};for(int i=1;i<r.path.Count;i++)r.length+=Vector3.Distance(r.path[i-1],r.path[i]);riders[key]=r;}
  // metà del tempo per andare, metà per tornare: la posizione viene dall'orologio della partita, uguale per tutti
  if(r.trip<=0)r.trip=Mathf.Max(1,(w.Until-sim.Now)>0&&o!=null?Sim.Trip(Shady.Who(o.Who).Place)*(w.Trait=="Veloce"?.8f:w.Trait=="Pigro"?1.25f:1):r.length/9+4);float trip=r.trip,left=w.Until-sim.Now;float want=left>trip?1-(left-trip)/trip:-(left/trip);r.goal(want);if(r.board==null){r.board=Traffic.Dress(city,"Skateboard",transform,"CarB");Traffic.Seat(r.board,Floor.Person(w));}
 }
 void Skate(Rider r,float dt){
  if(r.board==null||r.path.Count<2)return;float u=r.Step(dt),s=u>=0?Mathf.Clamp01(u)*r.length:Mathf.Clamp01(-u)*r.length;bool back=u<0;int i=1;float left=s;while(i<r.path.Count-1&&left>Vector3.Distance(r.path[i-1],r.path[i])){left-=Vector3.Distance(r.path[i-1],r.path[i]);i++;}
  var a=r.path[i-1];var b=r.path[i];float len=Mathf.Max(.01f,Vector3.Distance(a,b));var p=Vector3.Lerp(a,b,left/len);p.y=City.Near(p);var d=(b-a)*(back?-1:1);d.y=0;var t=r.board.root;bool seen=(p-player.transform.position).sqrMagnitude<110*110;if(t.gameObject.activeSelf!=seen)t.gameObject.SetActive(seen);if(!seen){t.position=p;return;}
  t.position=(t.position-p).sqrMagnitude>25?p:Vector3.Lerp(t.position,p,1-Mathf.Exp(-14*dt));if(d.sqrMagnitude>.001f)t.rotation=Quaternion.Slerp(t.rotation,Quaternion.LookRotation(d),1-Mathf.Exp(-7*dt));if(r.board.driver)r.board.driver.move.push=Time.time%2.6f<1?1:0;
 }
 // ---------------------------------------------------------------- il furgoncino del fornitore
 Traffic.Car courier;List<Vector3> lane;float laneAt,laneStop;
 void Van1(float dt){
  int n=sim.Boxes1;if(boxesSeen<0)boxesSeen=n;if(n>boxesSeen&&courier==null&&(player.transform.position-CrateSpot).sqrMagnitude<120*120){
   lane=new List<Vector3>();float best=1e9f;Vector3[] loop=null;int k=0;foreach(var l in city.plan.loops){var p=Flow.Even(System.Array.ConvertAll(l.p,q=>q.Pos));for(int i=0;i<p.Length;i++){float d=(p[i]-new Vector3(0,p[i].y,-34)).sqrMagnitude;if(d<best){best=d;loop=p;k=i;}}}
   for(int i=-42;i<=46;i++)lane.Add(loop[((k+i)%loop.Length+loop.Length)%loop.Length]);courier=Traffic.Dress(city,"Van",transform,"CarE");laneAt=0;laneStop=3.4f;Sound.At("clacson",CrateSpot,player.transform.position,.25f,60);}
  boxesSeen=n;if(courier==null)return;float slow=Mathf.Clamp01(Mathf.Abs(laneAt-42)/9);if(laneAt<42.4f&&laneAt>41.4f&&laneStop>0){laneStop-=dt;slow=0;}float v=Mathf.Lerp(laneStop>0&&laneAt<42?1.6f:2.2f,10,slow)*(laneAt<42.4f&&laneAt>41.4f&&laneStop>0?0:1);laneAt+=v*dt;if(laneAt>=lane.Count-2){Destroy(courier.root.gameObject);courier=null;return;}
  int j=(int)laneAt;var at=Vector3.Lerp(lane[j],lane[j+1],laneAt-j);at.y=City.Road(at.x,at.z);var way=lane[Mathf.Min(lane.Count-1,j+2)]-lane[Mathf.Max(0,j-1)];way.y=0;courier.root.SetPositionAndRotation(at,Quaternion.LookRotation(way));Traffic.Spin(courier,v*dt,0);
 }
 // ---------------------------------------------------------------- la polizia, con la merce in borsa
 bool copNear;
 void Search(float dt){
  copNear=false;if((policeIn-=dt)>0&&sim.Goods==0)return;if(sim.Goods==0||driving||player.busy||nap>=0||Sheltered(player.transform.position))return;Crowd.Walker cop=null;float best=9*9;foreach(var w in crowd.people){if(w.clerk||w.inside||w.lent||w.body.uniform=="")continue;var d=w.t.position-player.transform.position;if(Mathf.Abs(d.y)>2)continue;float m=d.x*d.x+d.z*d.z;if(m<best){best=m;cop=w;}}
  copNear=cop!=null;if(cop==null||best>2.9f*2.9f||policeIn>0)return;policeIn=25;if(dice.NextDouble()>.3+sim.Heat*.5){crowd.Speak(cop,"Circolare, circolare");return;}crowd.Hold(cop);crowd.Speak(cop,"E questi dadi? Li tengo io.");if(Send("search")){Tell("Perquisizione: merce sequestrata. Con la borsa piena gira al largo dagli agenti");Sound.Play("sconfitta",.6f);}
 }
 // ---------------------------------------------------------------- il fornitore di persona: il Robivecchi
 void Dealer(){
  Window("Robivecchi","Materiale sfuso, nessuno scontrino",780,600);foreach(var w in Shady.All){int i=System.Array.IndexOf(Shady.All,w);bool own=sim.Tool(w.Id),can=i==0||sim.Tool(Shady.All[i-1].Id);
   Ui.Panel(px+30,py,pw-60,104,new Color(1,.93f,.8f,.06f),14);Ui.Picture(px+40,py+8,96,88,own?w.Icon:i==0?"BancoDadi":i==1?"BancoCarte":"BancoStampa",can?1:.3f);Ui.Text(px+152,py+8,own?w.Raw:w.Tool,20,Ui.Ivory,true);Ui.Block(px+152,py+38,own?"Ne hai "+(sim.Raw(w.Id)+Pocket(w.Id))+". Da ognuno esce "+Sim.Piece(w,1)+", vale circa "+Ui.Money(w.Price):can?w.ToolText:"Prima serve: "+Shady.All[i-1].Tool,15,Ui.Soft,300);
   if(own){for(int k=0;k<2;k++){int n=k==0?5:20;if(Ui.Button(px+pw-292+k*128,py+32,118,42,n+"  ·  "+Ui.Money(w.RawCost*n),sim.Cash>=w.RawCost*n,Ui.Gold,15)&&Send("raw "+w.Id+" "+n))Sound.Play("cassa",.7f);}}
   else if(Ui.Button(px+pw-186,py+32,140,42,Ui.Money(w.ToolCost),can&&sim.Bank>=w.ToolCost,Ui.Gold,17)&&Send("tool "+w.Id))Sound.Play("missione",.6f);py+=114;}
  if(Ui.Button(px+30,py+4,260,42,"Guarda le cianfrusaglie",true,null,16))Show("shop:robi");Ui.Text(px+306,py+12,"Dal telefono costa il 15% in più, ma arriva a casa",15,Ui.Soft);
 }
}
}
