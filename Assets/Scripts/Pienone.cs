using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>La serata piena vista dalla sala: il carrello, chi alza la mano, il vassoio, la serie che cresce. E i premi del mattino.</summary>
public partial class Town {
 Transform trolley;string trolleyFor="";float trolleyIn;int tray=-1,kicks,kicksFor=-1;float popAge=9,missAge=9,rushAge;int madeSeen,lostSeen,tipSeen,tipNow;string rushSeen;bool rushHere;float trayAge;
 Need Drunk1()=>sim.Party!=null&&hallNow!=null&&hallNow.Id==sim.Party.Venue?sim.Party.Asks.Find(a=>a.Kind==Need.Drunk):null;
 /// <summary>Dove sta la macchina o il tavolo di una richiesta.</summary>
 Vector3? AskAt(Venue v,Need a){
  if(a.Kind==Need.Drunk)return floor.Drunk+Vector3.up*.3f;int k=a.At.Length;while(k>0&&char.IsDigit(a.At[k-1]))k--;string kind=a.At.Substring(0,k);if(!int.TryParse(a.At.Substring(k),out int n))return null;
  foreach(var m in city.Placed(v.Id,kind))if(n--==0)return m.position;return null;
 }
 /// <summary>Un punto libero del retro, il più vicino possibile al centro del lavoro.</summary>
 bool TrolleySpot(Venue v,out Vector3 at,out float yaw){
  at=default;yaw=0;var p=Spot(v.Id);if(p==null)return false;var h=city.Hall(v.Id);var turn=Quaternion.Euler(0,p.r,0);var origin=new Vector3(p.x,City.Ground(p.x,p.z),p.z);var busy=new List<Vector3>();var mid=Vector3.zero;
  foreach(var (_,t) in city.Fitted(v.Id)){var l=Quaternion.Inverse(turn)*(t.position-origin);if(Mathf.Abs(l.y)>1.5f)continue;busy.Add(l);mid+=l;}if(busy.Count==0)return false;mid/=busy.Count;float best=1e9f;bool found=false;
  for(float x=-h.w/2+1.1f;x<=h.w/2-1.1f;x+=.4f)for(float z=h.z+1.1f;z<=h.d-1;z+=.4f){if(Mathf.Abs(x-h.door)<1.3f&&z<h.z+2)continue;float near1=1e9f;foreach(var b in busy){float dx=b.x-x,dz=b.z-z;near1=Mathf.Min(near1,dx*dx+dz*dz);}if(near1<1.55f*1.55f)continue;float s=(x-mid.x)*(x-mid.x)+(z-mid.z)*(z-mid.z);if(s<best){best=s;at=origin+turn*new Vector3(x,0,z);found=true;}}
  yaw=p.r;return found;
 }
 void Pienone(float dt){
  popAge+=dt;missAge+=dt;trayAge+=dt;var r=sim.Party;rushSeen??=sim.LastRush;
  if((trolleyIn-=dt)<0){trolleyIn=.5f;var v=r!=null?Venues.Find(r.Venue):hallNow!=null&&sim.RushBar(hallNow)==""?hallNow:null;string want=v!=null&&(SpotPos(v)-Here).sqrMagnitude<60*60?v.Id:"";
   if(want!=trolleyFor){trolleyFor=want;if(trolley)Destroy(trolley.gameObject);trolley=null;if(want!=""&&TrolleySpot(v,out var at,out float yaw))trolley=city.Spawn("Food_carrello",transform,at,yaw).transform;}}
  if(r==null){tray=-1;
   if(sim.LastRush!=rushSeen){rushSeen=sim.LastRush;if(rushSeen!=""&&rushHere)Applause(rushSeen.Split(','));rushHere=false;}madeSeen=lostSeen=tipSeen=0;rushAge=0;return;}
  rushAge+=dt;bool here=hallNow!=null&&hallNow.Id==r.Venue;rushHere|=here;
  if(r.Made>madeSeen){tipNow=r.Tips-tipSeen;tipSeen=r.Tips;if(here){popAge=0;Sound.Play("moneta",.75f,.02f+Mathf.Min(r.Combo,10)*.01f);if(r.Combo>0&&r.Combo%5==0){Sound.Play("esulta",.5f);life.Burst(player.transform.position+player.transform.forward*1.4f+Vector3.up*1.3f,26,r.Combo/2);}}}
  if(r.Lost>lostSeen&&here){missAge=0;Sound.Play("delusione",.35f);}madeSeen=r.Made;lostSeen=r.Lost;
  if(here&&r.Drill<0&&r.Left<10&&Mathf.Ceil(r.Left)!=Mathf.Ceil(r.Left+dt))Sound.Play("tasto",.5f);
 }
 Vector3 SpotPos(Venue v){var p=Spot(v.Id);return new Vector3(p.x,0,p.z);}
 void Applause(string[] a){
  int made=int.Parse(a[1]),sum=int.Parse(a[3]),stars=int.Parse(a[4]),best=int.Parse(a[5]);Card(new Frame{kind=2,stars=stars,big=stars==3?"Sala in delirio":stars>0?"Serata chiusa":"Serata storta",small=made+" serviti  ·  serie migliore "+best+"  ·  "+Ui.Money(sum)+" di mance sul conto"});
  Sound.Play(stars>0?"missione":"sconfitta",.8f);if(stars>=2)for(int i=0;i<3;i++)life.Burst(player.transform.position+Quaternion.Euler(0,i*120,0)*Vector3.forward*1.6f+Vector3.up*1.5f,30,8);
 }
 /// <summary>Tasto E durante la serata: carrello, cliente, macchina inceppata, ubriaco.</summary>
 void Waiting(Vector3 p,Transform eye){
  var r=sim.Party;if(hallNow==null)return;var view=eye.forward;view.y=0;view.Normalize();
  bool Facing1(Vector3 q,float reach,float tight=.45f){var d=q-p;if(Mathf.Abs(d.y)>2)return false;d.y=0;return d.magnitude<reach&&(d.magnitude<.7f||Vector3.Dot(view,d.normalized)>tight);}
  if(r==null){if(trolley&&hot==null&&Facing1(trolley.position,2)&&sim.RushBar(hallNow)==""){string id=hallNow.Id;near=null;hotText=sim.Done("rush")==0?"Serata piena  ·  cos'è e come si fa":"Apri la serata piena  ·  una al giorno";hot=()=>{if(sim.Done("rush")==0){Show("pienone");return;}if(Send("rush go "+id)){Sound.Play("missione",.8f);rushHere=true;}};}return;}
  if(hallNow.Id!=r.Venue)return;Need best=null;float score=1e9f;Vector3 spot=default;
  foreach(var a in r.Asks){var q=AskAt(hallNow,a);if(q==null||!Facing1(q.Value,a.At.StartsWith("slot")||a.Kind==Need.Drunk?2.4f:3.1f))continue;var d=q.Value-p;d.y=0;float s=d.magnitude+(a.Kind==tray||a.Kind>1?-3:0);if(s<score){score=s;best=a;spot=q.Value;}}
  if(best!=null&&(best.Kind>1||best.Kind==tray)){near=null;int id=best.Id;
   if(best.Kind<2){hotText=best.Kind==Need.Drink?"Servi da bere":"Consegna le fiches";hot=()=>{tray=-1;trayAge=0;Send("rush do "+id);Sound.Play(best.Kind==Need.Drink?"bicchiere":"moneta",.6f);};return;}
   if(kicksFor!=id){kicksFor=id;kicks=0;}bool jam=best.Kind==Need.Jam;int left=3-kicks;hotText=(jam?"Dalle un colpo":"Spingilo verso la porta")+"  ·  ancora "+left;
   hot=()=>{kicks++;player.Sway(kicks%2==0?1.2f:-1.2f);Sound.Play("urto",.6f);if(jam)life.Burst(spot+Vector3.up*1.3f-view*.3f,4,1);else if(floor.Sot)crowd.Say(floor.Sot,new[]{"Piano, piano!","Conosco il proprietario!","Va bene, vado!"}[Mathf.Min(2,kicks-1)]);if(kicks>=3){kicksFor=-1;Send("rush do "+id);Sound.Play(jam?"slot":"esulta",.6f);floor.Refresh();}};return;}
  if(trolley&&Facing1(trolley.position,1.9f,.3f)){var q=trolley.InverseTransformPoint(p+view*1.2f);int pick=q.x<0?Need.Drink:Need.Chips;near=null;hotText=tray==pick?"Posa "+(pick==Need.Drink?"il bicchiere":"le fiches"):pick==Need.Drink?"Prendi da bere":"Prendi le fiches";hot=()=>{tray=tray==pick?-1:pick;trayAge=0;Sound.Play(pick==Need.Drink?"bicchiere":"moneta",.5f);};return;}
  if(best!=null){near=null;hotText=best.Kind==Need.Drink?"Ha sete: prendi da bere dal carrello":"Ha finito le fiches: sono sul carrello";hot=()=>{};}
 }
 static readonly string[] askIcons={"spritz","cash","m_chiave",""};
 static Color AskTone(float part)=>part>.5f?Ui.Mint:part>.25f?Ui.Amber:Ui.Loss;
 void RushHud(){
  var r=sim.Party;if(r==null)return;bool here=hallNow!=null&&hallNow.Id==r.Venue;var v=Venues.Find(r.Venue);
  if(!here){Ui.Text(Ui.W/2-300,24,"Serata piena in corso  ·  "+v.Name+"  ·  "+(r.Drill>=0?"prova":Clock1(r.Left)),18,Ui.Gold,true,TextAnchor.MiddleCenter,600);return;}
  // chi aspetta: un tondo sopra la macchina che si svuota col tempo; fuori dallo schermo si appoggia al bordo
  var cam=player.eye;foreach(var a in r.Asks){var at=AskAt(v,a);if(at==null)continue;float part=r.Drill>=0?1:a.Left/Need.Patience[a.Kind];var q=cam.WorldToScreenPoint(at.Value+Vector3.up*(a.Kind==Need.Drunk?2:a.At.StartsWith("slot")?2.35f:1.95f));float x=q.x/Ui.Scale,y=Ui.H-q.y/Ui.Scale;if(q.z<.2f){x=Ui.W-x;y=Ui.H*.8f;if(Mathf.Abs(x-Ui.W/2)<Ui.W*.3f)x=x<Ui.W/2?0:Ui.W;}
   x=Mathf.Clamp(x,60,Ui.W-60);y=Mathf.Clamp(y,120,Ui.H-(x<240?250:170));bool mine=a.Kind==tray,hurry1=part<.25f;float s=(mine?30:26)+(hurry1?2.5f*Mathf.Sin(Time.time*14):0);Ui.Panel(x-s,y-s,s*2,s*2,Ui.A(Ui.Night,.92f),s);Ui.Ring(x,y,s-3,part,AskTone(part),40,4.5f);
   if(a.Kind==Need.Drunk)Ui.Text(x-s,y-17,"!",26,Ui.Loss,true,TextAnchor.MiddleCenter,s*2,false);else Ui.Picture(x-s*.64f,y-s*.64f,s*1.28f,s*1.28f,askIcons[a.Kind]);}
  // in alto: tempo, mance, serie
  const float w=520;float left=Ui.W/2-w/2,top=22,k=1-Mathf.Pow(1-Mathf.Clamp01(rushAge*2.2f),3);top-=110*(1-k);Ui.Label(left,top,w,76,Ui.A(Ui.Night,.93f),3,16,2);bool end=r.Left<20;
  Ui.Text(left+22,top+12,Clock1(r.Left),38,end?Color.Lerp(Ui.Loss,Ui.Ivory,.5f+.5f*Mathf.Sin(Time.time*9)):Ui.Ivory,true,TextAnchor.MiddleLeft,130);Ui.Bar(left+22,top+62,w-44,4,r.Left/Rush.Length,end?Ui.Loss:Ui.Gold);
  if(r.Drill>=0){GUI.color=Color.white;Ui.Label(left,top,w,76,Ui.A(Ui.Night,.97f),3,16,2);Ui.Text(left,top+8,"Prova  ·  "+(r.Drill+1)+" di 4",24,Ui.Gold,true,TextAnchor.MiddleCenter,w);Ui.Text(left,top+44,"Il tempo è fermo. Quando hai finito si comincia davvero",14,Ui.Soft,true,TextAnchor.MiddleCenter,w);if(!Tutorial)Ui.Text(Ui.W/2-400,top+92,DrillText(),18,Ui.Ivory,true,TextAnchor.MiddleCenter,800);Hands1();return;}
  float pop=popAge<.3f?Mathf.Sin(popAge/.3f*Mathf.PI):0;Ui.Text(left+150,top+15-3*pop,Ui.Money(r.Tips),30,Ui.Gold,true,TextAnchor.MiddleCenter,w-300);if(popAge<1.1f)Ui.Text(left+150,top+74+18*popAge,"+"+Ui.Money(tipNow),24,Ui.A(Ui.Mint,1.1f-popAge),true,TextAnchor.MiddleCenter,w-300);
  Ui.Text(left+w-182,top+10,r.Combo>1?"×"+(1+Mathf.Min(10,r.Combo-1)*.1f).ToString("0.0").Replace('.',','):"×1",30+(int)(6*pop),missAge<.6f?Ui.Loss:r.Combo>=5?Ui.Orange:Ui.Ivory,true,TextAnchor.MiddleRight,160);Ui.Text(left+w-182,top+44,r.Combo>1?r.Combo+" di fila":missAge<2?"serie persa":"serie",13,Ui.Soft,true,TextAnchor.MiddleRight,160);
  if(rushAge<9&&r.Made==0)Ui.Text(Ui.W/2-400,top+92,"Prendi dal carrello, porta a chi alza la mano. Veloci e senza sbagliare: la serie moltiplica le mance",16,Ui.A(Ui.Ivory,Mathf.Clamp01(9-rushAge)),true,TextAnchor.MiddleCenter,800);
  Hands1();
 }
 void Hands1(){
  if(tray>=0){float g=1-Mathf.Pow(1-Mathf.Clamp01(trayAge*5),3),x=Ui.W-300,y=Ui.H-190+60*(1-g);Ui.Label(x,y,84,84,Ui.Gold,3,20,2);Ui.Picture(x+8,y+8,68,68,askIcons[tray]);Ui.Text(x-60,y+88,tray==Need.Drink?"Da bere":"Fiches",15,Ui.Ivory,true,TextAnchor.MiddleCenter,204);}
 }
 static string Clock1(float s){int n=Mathf.CeilToInt(s);return n/60+":"+(n%60).ToString("00");}
 // ---------------------------------------------------------------- i premi del mattino
 float honorAge=99;string honorSeen;
 /// <summary>Appena svegli: chi si è distinto ieri, e quanto manca alla prossima porta da aprire.</summary>
 string HonourKey=>sim.Day+"|"+string.Join("|",sim.Honors.Select(h=>h.who+h.title));
 /// <summary>Ci sono premi da mostrare, o sono già sullo schermo: chi vuole parlare aspetta.</summary>
 bool HonoursDue=>honorAge<20||honorSeen!=null&&sim.Honors.Count>0&&honorSeen!=HonourKey;
 void Honours(Controls input,float dt){
  if(chat1!=null)return;string now=HonourKey;if(honorSeen==null)honorSeen=now;if(now!=honorSeen&&nap<0){honorSeen=now;if(sim.Honors.Count>0){honorAge=0;Sound.Play("timbro",.7f);}}
  if(honorAge>20)return;float was=honorAge;honorAge+=dt;for(int i=0;i<sim.Honors.Count;i++){float at=.55f+i*.5f;if(was<at&&honorAge>=at)Sound.Play("timbro",.55f);}if(honorAge>2&&(input.use||input.escape||input.jump)||honorAge>13)honorAge=99;
 }
 void HonourHud(){
  if(honorAge>20||sim.Honors.Count==0)return;bool loud=Ui.Loud;Ui.Loud=true;int n=sim.Honors.Count;const float w=720;float h=196+n*66,k=1-Mathf.Pow(1-Mathf.Clamp01(honorAge*3),3),x=Ui.W/2-w/2,y=(Ui.H-h)/2+50*(1-k);Ui.Panel(0,0,Ui.W,Ui.H,new Color(.04f,.025f,.03f,.45f*k),0);Ui.Sheet(x,y,w,h,24);
  Ui.Text(x+34,y+22,"I premi di ieri",30,Ui.Ivory,true,TextAnchor.MiddleLeft,500);Ui.Text(x+w-254,y+30,"Giorno "+(sim.Day-1),15,Ui.Soft,true,TextAnchor.MiddleRight,220);
  for(int i=0;i<n;i++){float g=Mathf.Clamp01((honorAge-.55f-i*.5f)*6);if(g<=0)continue;var (who,title,why)=sim.Honors[i];float q=y+80+i*66,s=1+.35f*(1-g);Ui.Panel(x+30,q,w-60,58,Ui.A(new Color(1,.95f,.86f,.08f),g),14);Initial(x+42,q+11,36,string.IsNullOrEmpty(who)?nick:who,i==0?Ui.Blood:i==1?(Color)Ui.Teal:Lilac);
   Ui.Text(x+94,q+4,title,(int)(21*s),Ui.A(i==0?Ui.Gold:Ui.Ivory,g),true,TextAnchor.MiddleLeft,420);Ui.Text(x+94,q+32,why,15,Ui.A(Ui.Soft,g),false,TextAnchor.MiddleLeft,420);Ui.Text(x+w-240,q+17,string.IsNullOrEmpty(who)?nick:who,17,Ui.A(Ui.Ivory,g),true,TextAnchor.MiddleRight,196);}
  float low=y+h-94;var next=sim.Ahead;if(next!=null){var (name,have,need)=next.Value;bool ok=have>=need;Ui.Text(x+34,low,ok?"Oggi si può comprare: "+name:"Prossima porta: "+name,16,ok?Ui.Mint:Ui.Gold,true);Ui.Text(x+w-334,low,ok?Ui.Money(need):"mancano "+Ui.Money(need-have),16,Ui.Ivory,true,TextAnchor.MiddleRight,300);Ui.Bar(x+34,low+30,w-68,7,have/(float)need,ok?Ui.Mint:Ui.Gold);}
  if(honorAge>2)Ui.Key(x+w/2-50,low+48,"E","Avanti");Ui.Loud=loud;
 }
}
}
