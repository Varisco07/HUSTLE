using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Il colpo: serratura a cerchio, razzia in silenzio, registratore di cassa a combinazione, pattuglie e fuga.</summary>
public partial class Town {
 // ---------------------------------------------------------------- la serratura
 string lockShop;int lockRound,lockHits,lockWay=1;float lockAngle,lockMid,lockFlash,lockDone=-1;bool lockGood;
 /// <summary>La lancetta è nel verde? Angoli in gradi, il giro si chiude a 360.</summary>
 public static bool LockHit(float angle,float middle,int round)=>Mathf.Abs(Mathf.DeltaAngle(angle,middle))<=Cards.Arc(round)*.5f;
 void StartLock(string shop){
  if(sim.Breach!=""){Tell("C'è già un colpo in corso");return;}
  lockShop=shop;lockRound=lockHits=0;lockWay=1;lockDone=-1;lockFlash=0;lockAngle=0;lockMid=200;player.busy=true;Sound.Play("grimaldello",.5f);if(snack==null){shown0=null;if(Grasp("crowbar"))shown0="crowbar";}
 }
 void LockTick(Controls input,float dt){
  lockFlash-=dt;
  if(input.escape){lockShop=null;player.busy=false;Release();return;}
  if(lockDone>=0){lockDone+=dt;if(lockDone>1.1f){string s=lockShop;int h=lockHits;lockShop=null;player.busy=false;Release();if(Send("breach "+s+" "+h)){BeginHeist(s,h>=2);}}return;}
  lockAngle=Mathf.Repeat(lockAngle+lockWay*Cards.Pace(lockRound)*dt,360);
  if(!input.use&&!input.press&&!input.jump)return;
  lockGood=LockHit(lockAngle,lockMid,lockRound);if(lockGood)lockHits++;lockFlash=.35f;Sound.Play(lockGood?"tocco":"urto",lockGood?.9f:.45f);if(lockGood)Sound.Play("grimaldello",.25f);
  lockRound++;lockWay=-lockWay;lockMid=Mathf.Repeat(lockAngle+lockWay*(120+(float)dice.NextDouble()*150),360);if(lockRound>=5){lockDone=0;Sound.Play(lockHits>=2?"porta":"sirena",.7f);}
 }
 // ---------------------------------------------------------------- dentro
 sealed class Prize {public Vector3 at;public int id,value;public string name;public bool till;}
 readonly List<Prize> prizes=new List<Prize>();Prize take,aimed;float taking,noise,patrol,passing=-1,seen,chase1,wail1;bool crook,announced;float crookAge;Light torch;readonly List<Puppet> cops=new List<Puppet>();Layout.Place mark;
 public bool Raiding=>crook&&sim.Breach!="";
 static readonly Dictionary<string,(string name,float share)> stock=new Dictionary<string,(string,float)>{{"WallShelf",("Scatolame e bottiglie",.09f)},{"BreadShelf",("Pane e dolci",.06f)},{"Vending",("Gettoni del distributore",.12f)},{"GumStand",("Gomme e caramelle",.05f)},{"BoxStack",("Scatole ancora chiuse",.13f)},{"DisplayTable",("Capi piegati",.15f)},{"ShoeWall",("Scarpe firmate",.2f)},{"MirrorStand",("Accessori",.1f)},{"Showcase",("Vetrina dei gioielli",.2f)},{"PlantPot",("Mancia nascosta nel vaso",.03f)}};
 /// <summary>Errori alla serratura: zero vuol dire che nessuno ha sentito niente, e così resta.</summary>
 int Slips=>5-Mathf.Clamp(sim.Finesse,0,5);
 float Watch0(bool first){int s=Slips;return s==0?1e9f:(first?26-6*s:34-8*s)+(float)dice.NextDouble()*(12-2*s);}
 void BeginHeist(string shop,bool quiet){
  crook=true;crookAge=0;announced=false;mark=Spot(shop);prizes.Clear();take=aimed=null;noise=seen=0;passing=-1;patrol=Watch0(true);chase1=0;wail1=0;int most=Sim.HaulMax(shop),n=0;
  foreach(var i in city.plan.items){if(!stock.TryGetValue(i.m,out var k))continue;var o=Quaternion.Inverse(Quaternion.Euler(0,mark.r,0))*(new Vector3(i.x,0,i.z)-new Vector3(mark.x,0,mark.z));if(Mathf.Abs(o.x)>5.6f||o.z<.2f||o.z>10.4f||Mathf.Abs(i.y-mark.y)>2.6f)continue;
   prizes.Add(new Prize{at=new Vector3(i.x,mark.y+1.15f,i.z),id=n++,value=Mathf.Max(2,Mathf.RoundToInt(most*k.share)),name=k.name});if(n>14)break;}
  foreach(var a in city.plan.acts)if(a.place==shop){prizes.Add(new Prize{at=a.Pos,id=n++,value=Mathf.RoundToInt(most*.36f),name=shop=="jewel"?"Cassaforte":"Registratore di cassa",till=true});break;}
  if(quiet)Tell(Slips==0?"Lavoro perfetto: nessuno sospetta niente. Prendi tutto con calma":Slips==1?"Quasi pulito. Forse passerà una ronda: Ctrl per accovacciarti":"Qualcosa si è sentito: poco rumore, e giù la testa quando passa la ronda");else Alarm("L'allarme è partito: hai pochi secondi");
 }
 void Alarm(string why){if(sim.Alarm&&announced)return;announced=true;if(!sim.Alarm)Send("alarm");Tell(why);chase1=0;Sound.Play("sirena",1);}
 /// <summary>Punti da svuotare a portata di mano: il più vicino davanti agli occhi.</summary>
 void Loot(Vector3 p,Transform eye){
  aimed=null;hot=null;hotText=null;if(take!=null)return;float best=2.3f;foreach(var q in prizes){if(sim.Taken.Contains(q.id))continue;var d=q.at-p;d.y=0;float m=d.magnitude;if(m<best&&Vector3.Dot(eye.forward,(q.at-eye.position).normalized)>.55f){best=m;aimed=q;}}
  if(aimed!=null){var q=aimed;hotText=q.till?"Apri: "+q.name.ToLowerInvariant():"Prendi: "+q.name.ToLowerInvariant()+"  ·  $"+q.value;hot=()=>{if(q.till)StartDial(q);else{take=q;taking=0;}};}
  else if(Vector3.Distance(p,new Vector3(mark.x,p.y,mark.z))<2.4f)hotText=null;
 }
 bool Within(Vector3 p){var o=Quaternion.Inverse(Quaternion.Euler(0,mark.r,0))*(p-new Vector3(mark.x,0,mark.z));return Mathf.Abs(o.x)<6&&o.z>-.2f&&o.z<11;}
 /// <summary>Restituisce vero quando il colpo prende tutti i comandi (serratura o combinazione).</summary>
 bool HeistTick(Controls input,float dt){
  if(lockShop!=null){LockTick(input,dt);return true;}
  // chi è ospite riceve lo stato dall'host con mezzo secondo di ritardo
  if(!crook)return false;crookAge+=dt;if(sim.Breach==""){if(crookAge>3)Clear();return false;}
  var p=player.transform.position;bool inside=Within(p);
  if(take!=null){taking+=dt;if((take.at-p).magnitude>3){take=null;Tell("Troppo lontano");}else if(taking>.95f){Send("grab "+take.id+" "+take.value);noise+=(player.Low?.035f:.09f)*Loud;life.Burst(take.at,7,1);Sound.Play("striscio",.5f);Sound.Play("moneta",.3f);take=null;}}
  // rumore: la corsa si sente, il passo un po', accovacciati quasi niente
  if(inside&&!sim.Alarm){float v=player.Speed;noise+=dt*Loud*(!player.Grounded?.3f:v>4.5f?.42f:v>.5f?player.Low?.012f:.13f:0);noise=Mathf.Clamp(noise-dt*.055f,0,1.01f);if(noise>=1)Alarm("Troppo casino: qualcuno ha chiamato la polizia");Patrol(p,dt);}
  if(sim.Alarm)Escape(p,inside,dt);
  else if(!inside&&(p-new Vector3(mark.x,p.y,mark.z)).sqrMagnitude>9){if(sim.Haul>0)Finish(true);else if((p-new Vector3(mark.x,p.y,mark.z)).sqrMagnitude>400)Finish(true);}
  if(dial!=null){DialTick(input,dt);return true;}return false;
 }
 float Loud=>Slips==0?0:.35f+.3f*Slips;
 /// <summary>La pattuglia passa davanti alla vetrina con la torcia: chi è in piedi si fa vedere.</summary>
 void Patrol(Vector3 p,float dt){
  if(Slips==0)return;if(passing<0){if((patrol-=dt)<0){passing=0;seen=0;Tell("Passi fuori: giù la testa!");}return;}
  if(passing<2.2f&&Mathf.FloorToInt(passing/.45f)!=Mathf.FloorToInt((passing+dt)/.45f))Sound.Play("passo"+dice.Next(3),.22f+.1f*passing);
  passing+=dt;if(!torch){torch=new GameObject("Torcia").AddComponent<Light>();torch.type=LightType.Spot;torch.color=new Color(1,.94f,.8f);torch.range=17;torch.spotAngle=34;torch.intensity=0;}
  float u=(passing-1.8f)/3.6f;var turn=Quaternion.Euler(0,mark.r,0);torch.enabled=u>0&&u<1;torch.intensity=260*Mathf.Sin(Mathf.Clamp01(u)*Mathf.PI);
  torch.transform.position=new Vector3(mark.x,mark.y+1.6f,mark.z)+turn*new Vector3(Mathf.Lerp(-5.5f,5.5f,u),0,-1.6f);torch.transform.rotation=turn*Quaternion.Euler(6,Mathf.Lerp(28,-28,u)+8*Mathf.Sin(passing*3),0);
  if(u>.05f&&u<.95f){var beam=p+Vector3.up*1.2f-torch.transform.position;bool lit=!player.Low&&beam.magnitude<15&&Vector3.Angle(torch.transform.forward,beam)<19;seen=lit?seen+dt:Mathf.Max(0,seen-dt);if(seen>1.25f-.2f*Slips){passing=-1;patrol=99;torch.enabled=false;Alarm("Ti ha visto! Via, via!");return;}}
  if(u>=1){passing=-1;patrol=Watch0(false);torch.enabled=false;Tell("Se n'è andato");}
 }
 const float Arrive=11,Far=52;
 void Escape(Vector3 p,bool inside,float dt){
  chase1+=dt;if((wail1-=dt)<0){wail1=2.6f;Sound.At("sirena",new Vector3(mark.x,p.y,mark.z),p,1,95);}
  if(torch)torch.enabled=false;float away=(p-new Vector3(mark.x,p.y,mark.z)).magnitude;
  if(chase1>Arrive&&cops.Count==0)for(int i=0;i<2;i++){var c=new GameObject("Volante").AddComponent<Puppet>();var at=new Vector3(mark.x,0,mark.z)+Quaternion.Euler(0,mark.r,0)*new Vector3(i==0?-9:9,0,-4.5f);at.y=City.Ground(at.x,at.z);c.transform.position=at;c.Build(Look.Role("Polizia",new System.Random(i+4)),"Polizia");cops.Add(c);}
  foreach(var c in cops){
   if(dazed.ContainsKey(c)){c.speed=0;c.move.flinch=1;continue;}c.move.flinch=0;
   var d=(driving?ride.root.position:p)-c.transform.position;d.y=0;float m=d.magnitude;c.speed=5.1f;var q=City.Slide(c.transform.position,c.transform.position+d.normalized*Mathf.Min(m,5.1f*dt));q.y=City.Near(q);c.transform.position=q;if(m>.1f)c.transform.rotation=Quaternion.Slerp(c.transform.rotation,Quaternion.LookRotation(d),dt*8);
   if(m<1.25f&&!driving){Finish(false);return;}
  }
  if((away>Far||Mathf.Abs(p.x)<5&&p.z<-40&&p.z>-57)&&!inside)Finish(true);
 }
 void Finish(bool free){
  int haul=sim.Haul;bool loud=sim.Alarm;string name=mark!=null?mark.title:"";if(!free)Seized();Send("flee "+(free?1:0));
  if(!free)return;if(haul>0){int stars=loud?1:noise<.5f?3:2;Card(new Frame{kind=2,big=loud?"Fuga rocambolesca":stars==3?"Colpo pulito":"Colpo riuscito",small=name+"  ·  refurtiva per "+Ui.Money(haul)+"  ·  portala ai pegni",stars=stars});Sound.Play("missione",.8f);target="pawn";}
  Clear();
 }
 void Clear(){crook=false;prizes.Clear();take=aimed=null;dial=null;if(torch)torch.enabled=false;foreach(var c in cops)if(c)Destroy(c.gameObject);cops.Clear();if(player.busy&&dial==null&&panel==null&&!driving)player.busy=false;}
 // ---------------------------------------------------------------- la combinazione
 Prize dial;readonly int[] code=new int[3];int dialStep;float dialAt,dialTick,dialFlash;bool dialGood;
 public const int Notches=Cards.Notches;
 /// <summary>Quanto è vicino il numero giusto: 1 esatto, 0 lontano. È ciò che si "sente" con le dita.</summary>
 public static float Feel(float at,int goal){float d=Mathf.Abs(Mathf.Repeat(at-goal+Notches/2f,Notches)-Notches/2f);return Mathf.Clamp01(1-d/9);}
 void StartDial(Prize q){dial=q;dialStep=0;dialAt=0;dialFlash=0;for(int i=0;i<3;i++)code[i]=(6+dice.Next(28)+i*7)%Notches;player.busy=true;}
 void DialTick(Controls input,float dt){
  if(sim.Alarm&&cops.Count>0||input.escape){dial=null;player.busy=false;return;}dialFlash-=dt;
  float before=dialAt;dialAt=Mathf.Repeat(dialAt+input.move.x*(input.sprint?17:8)*dt,Notches);float feel=Feel(dialAt,code[dialStep]);
  if(Mathf.FloorToInt(before)!=Mathf.FloorToInt(dialAt))Sound.Play("tocco",.12f+.75f*feel*feel,.02f);
  if(!input.use&&!input.jump)return;dialGood=feel>.86f;dialFlash=.4f;
  if(dialGood){dialStep++;Sound.Play("grimaldello",.5f);if(dialStep>=3){Send("grab "+dial.id+" "+dial.value);Sound.Play("cassa",.8f);life.Burst(dial.at,20,6);dial=null;player.busy=false;}}
  else{noise+=.17f*Loud;Sound.Play("urto",.3f);if(noise>=1&&!sim.Alarm)Alarm("Troppo casino: qualcuno ha chiamato la polizia");}
 }
 // ---------------------------------------------------------------- a schermo
 void HeistHud(){
  if(lockShop!=null){Cards.Lock(lockRound,lockHits,lockAngle,lockMid,lockFlash,lockGood,lockDone);return;}if(!crook||sim.Breach=="")return;if(dial!=null)Cards.Dial(dial.name,dialAt,Feel(dialAt,code[Mathf.Min(2,dialStep)]),dialStep,dialFlash,dialGood);
  float cx=Ui.W/2;if(sim.Alarm){float beat=.5f+.5f*Mathf.Sin(Time.unscaledTime*9);Ui.Veil(cx-380,-90,760,260,.7f);Ui.Text(cx-400,20,"Allarme",44,Color.Lerp(Ui.Loss,Ui.Ivory,beat*.5f),true,TextAnchor.MiddleCenter,800);
   float left=Arrive-chase1;Ui.Text(cx-400,74,left>0?"La volante arriva fra "+Mathf.CeilToInt(left)+" s":"Seminali: allontanati dal negozio",19,Ui.Ivory,true,TextAnchor.MiddleCenter,800);}
  else if(Slips==0){Ui.Veil(cx-300,-90,600,230,.6f);Ui.Text(cx-250,40,"Nessuno ha sentito niente",19,Ui.Mint,true,TextAnchor.MiddleCenter,500);}
  else{Ui.Veil(cx-300,-90,600,230,.6f);Ui.Text(cx-250,18,"Rumore",16,Ui.Soft,true,TextAnchor.MiddleCenter,500);Ui.Bar(cx-140,46,280,9,noise,noise>.7f?Ui.Loss:noise>.4f?Ui.Amber:Ui.Mint);
   if(passing>=0)Ui.Text(cx-400,64,player.Low?"Fermo così":"Giù! Ctrl per accovacciarti",24,player.Low?Ui.Mint:Ui.Loss,true,TextAnchor.MiddleCenter,800);}
  Ui.Text(cx-250,108,"Nella borsa "+Ui.Money(sim.Haul),22,Ui.Gold,true,TextAnchor.MiddleCenter,500);if(take!=null)Ui.Ring(cx,Ui.H*.5f,26,Mathf.Clamp01(taking/.95f),Ui.Gold);
  if(dial!=null)return;foreach(var q in prizes){if(sim.Taken.Contains(q.id))continue;var s=player.eye.WorldToScreenPoint(q.at);if(s.z<.4f||s.z>9)continue;Ui.Diamond(s.x/Ui.Scale,Ui.H-s.y/Ui.Scale,q==aimed?8:5,Ui.A(q.till?Ui.Mint:Ui.Gold,q==aimed?1:.65f));}
 }
}
}
