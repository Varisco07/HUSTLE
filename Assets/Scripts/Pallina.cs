using System.Globalization;
using UnityEngine;
namespace Hustle {
/// <summary>Il tavolo da ping pong: si gioca contro chi passa di lì, o contro un amico che si mette dall'altra parte.</summary>
public partial class Town {
 bool ponging;Layout.Item desk1;int deskId,end1;readonly Pong pong=new Pong();float padX,rivalX,rivalSeen=-9,pongAge,serveIn,swing1,swing2,padTo,rivalSkill,rivalDelay;Transform padMine,padHis,ball;Puppet rival;string pongSays="";float pongSaysAge=9;bool overs;int foeId=-1;
 static readonly string[] taunt={"Bella!","Era fuori. No, dai, era dentro","Mi scaldavo","Questa la insegnano a scuola","Il vento. C'era vento"};
 bool Human=>Time.unscaledTime-rivalSeen<2.5f;Quaternion DeskTurn=>Quaternion.Euler(0,desk1.r,0);
 /// <summary>Dal campo al mondo: il piano sta a 78,5 centimetri.</summary>
 Vector3 Pt(Vector3 p)=>new Vector3(desk1.x,desk1.y+.785f,desk1.z)+DeskTurn*p;
 Vector3 EndAt(int side)=>new Vector3(desk1.x,desk1.y,desk1.z)+DeskTurn*new Vector3(0,.05f,(side==0?-1:1)*2.05f);
 void SitPong(Vector3 at){
  int n=0,best=-1;float d0=9;foreach(var i in city.plan.items){if(i.m!="PingPong")continue;float d=(new Vector3(i.x,i.y,i.z)-at).sqrMagnitude;if(d<d0){d0=d;best=n;desk1=i;}n++;}if(best<0)return;deskId=best;
  var o=Quaternion.Inverse(DeskTurn)*(player.transform.position-new Vector3(desk1.x,desk1.y,desk1.z));end1=o.z<0?0:1;if(heardDesk==deskId&&Time.unscaledTime-heardAt<2.5f)end1=1-heardEnd;
  ponging=true;pongAge=0;padX=padTo=rivalX=0;rivalSeen=-9;foeId=-1;overs=false;pong.Reset();pong.Server=end1;player.busy=player.gazing=true;player.Teleport(EndAt(end1),desk1.r+(end1==0?0:180));serveIn=.8f;rivalSkill=Mathf.Clamp01(sim.Done("pongwin")*.09f);
  padMine=city.Spawn("Racchetta",transform,Vector3.zero,0,1,"Red").transform;padHis=city.Spawn("Racchetta",transform,Vector3.zero,0,1,"Black").transform;ball=city.Spawn("Pallina",transform,Vector3.zero,0).transform;Call("Mouse per muovere la racchetta, clic per colpire");
 }
 void LeavePong(){ponging=false;if(padMine)Destroy(padMine.gameObject);if(padHis)Destroy(padHis.gameObject);if(ball)Destroy(ball.gameObject);if(rival)Destroy(rival.gameObject);rival=null;player.busy=player.gazing=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;player.eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);}
 void Call(string s){pongSays=s;pongSaysAge=0;}
 static string N3(float v)=>v.ToString("F3",CultureInfo.InvariantCulture);
 float beatPad;int heardDesk=-1,heardEnd;float heardAt=-9;
 void Shout(string kind,string rest)=>coop.Rally(kind+";"+deskId+";"+end1+";"+rest);
 string BallText=>N3(pong.At.x)+";"+N3(pong.At.y)+";"+N3(pong.At.z)+";"+N3(pong.V.x)+";"+N3(pong.V.y)+";"+N3(pong.V.z);
 /// <summary>Messaggi del tavolo da un altro giocatore: racchetta, colpo, punto.</summary>
 public void Rally(string[] a){
  // B;da;tipo;tavolo;lato;...
  if(a.Length<6||!int.TryParse(a[1],out int from)||!int.TryParse(a[3],out int id)||!int.TryParse(a[4],out int side)||side<0||side>1)return;heardDesk=id;heardEnd=side;heardAt=Time.unscaledTime;if(a[2]=="via"){heardAt=-9;if(ponging&&id==deskId&&from==foeId)rivalSeen=-9;return;}
  if(!ponging||id!=deskId||side==end1)return;float N(int i)=>a.Length>i&&float.TryParse(a[i],NumberStyles.Float,CultureInfo.InvariantCulture,out float v)&&!float.IsNaN(v)?Mathf.Clamp(v,-9,9):0;
  if(!Human){pong.Reset();overs=false;foeId=from;serveIn=1.2f;if(rival){Destroy(rival.gameObject);rival=null;}Call("Si gioca contro "+coop.NameOf(from));}rivalSeen=Time.unscaledTime;if(from!=foeId)return;
  if(a[2]=="r")rivalX=N(5);
  else if(a[2]=="c"){pong.At=new Vector3(N(5),N(6),N(7));pong.V=new Vector3(N(8),N(9),N(10));pong.Last=side;pong.Touches=0;pong.Live=true;pong.Point=-1;swing2=.001f;Sound.At("bicchiere",Pt(pong.At),player.transform.position,.7f,14);}
  else if(a[2]=="p"){pong.Score[0]=Mathf.Clamp((int)N(5),0,Pong.Goal);pong.Score[1]=Mathf.Clamp((int)N(6),0,Pong.Goal);pong.Server=(pong.Score[0]+pong.Score[1])/2%2;pong.Live=false;serveIn=1.3f;Scored(N(7)>.5f?1:0);}
 }
 void Scored(int side){
  bool mine=side==end1;Sound.Play(mine?"tocco":"delusione",.6f);int w=pong.Winner;
  if(w<0){Call(mine?"Punto tuo":Human?"Punto di "+coop.NameOf(foeId):"Punto suo");if(!Human&&rival&&dice.Next(3)==0)crowd.Say(rival.transform,taunt[dice.Next(taunt.Length)]);return;}
  overs=true;if(w!=end1){Call("Hai perso "+pong.Score[end1]+" a "+pong.Score[1-end1]);return;}
  Call("Hai vinto "+pong.Score[end1]+" a "+pong.Score[1-end1]);Sound.Play("vittoria",.7f);if(!Human)Send("use pong");
 }
 void PongTick(Controls input,float dt){
  pongAge+=dt;pongSaysAge+=dt;if(input.escape){Shout("via","0");LeavePong();return;}
  if(overs){if(input.use||input.press&&pongSaysAge>1.2f){pong.Reset();pong.Server=end1;overs=false;serveIn=.6f;Shout("p","0;0;0");}Pads(dt);return;}
  padTo=Mathf.Clamp(padTo+input.look.x*.0042f*(player.sensitivity/.11f),-1.05f,1.05f)*(1);if(Mathf.Abs(input.move.x)>.1f)padTo=Mathf.Clamp(padTo+input.move.x*dt*2.6f,-1.05f,1.05f);float before=padX;padX=Mathf.Lerp(padX,padTo,1-Mathf.Exp(-26*dt));
  if(coop.Online&&Time.unscaledTime>beatPad){beatPad=Time.unscaledTime+.07f;Shout("r",N3(padX*(end1==0?1:-1)));}
  float my=end1==0?1:-1;float x=padX*my; // la destra di chi gioca dal lato opposto è la sinistra del tavolo
  if(!Human)Bot(dt);
  if(!pong.Live){
   serveIn-=dt;if(pong.Server==end1){pong.Hold(end1,x);if(serveIn<0&&(input.press||input.use)){Strike1((padX-before)/Mathf.Max(dt,.001f)*my,.35f);}}
   else{pong.Hold(1-end1,rivalX);if(!Human&&serveIn<0){swing2=.001f;pong.Hit(1-end1,(float)dice.NextDouble()*1.4f-.7f,.2f+.3f*rivalSkill);Sound.At("bicchiere",Pt(pong.At),player.transform.position,.7f,14);}}
  }
  else{
   if((input.press||input.use)&&swing1<=0){if(pong.Playable(end1,x))Strike1((padX-before)/Mathf.Max(dt,.001f)*my,pong.Timing(end1));else{swing1=.001f;Sound.Play("soffio",.2f);}}
   pong.Step(dt);if(pong.Bounced)Sound.At("tocco",Pt(pong.At),player.transform.position,.5f,14);
   // il punto lo decide chi riceve, così due computer non litigano mai
   if(pong.Point>=0){int p=pong.Point;bool judge=!Human||pong.Last!=end1;pong.Point=-1;if(judge){pong.Count(p);serveIn=1.2f;if(Human)Shout("p",pong.Score[0]+";"+pong.Score[1]+";"+p);Scored(p);}else serveIn=2;}
  }
  Pads(dt);
 }
 void Strike1(float push,float timing){
  float aim=Mathf.Clamp(push*.28f,-1,1);if(Mathf.Abs(aim)<.12f)aim=(float)dice.NextDouble()*.5f-.25f;pong.Hit(end1,aim,Mathf.Lerp(.1f,.95f,timing),timing<.25f?((float)dice.NextDouble()-.5f)*.5f:0);
  swing1=.001f;Sound.Play("bicchiere",.8f);if(Human||coop.Online)Shout("c",BallText);
 }
 /// <summary>L'avversario di passaggio: si sposta verso la pallina, ogni tanto arriva tardi. Migliora con le tue vittorie.</summary>
 void Bot(float dt){
  if(!rival){rival=new GameObject("Sfidante").AddComponent<Puppet>();rival.transform.SetParent(transform,false);var l=Look.Any(new System.Random(deskId*13+sim.Day*7));l.tool=0;rival.Build(l);}
  int his=1-end1;bool coming=pong.Live&&pong.Last==end1;float goal=0;if(coming){float t=Mathf.Clamp(((his==0?-1.5f:1.5f)-pong.At.z)/(Mathf.Abs(pong.V.z)<.1f?.1f:pong.V.z),0,1.2f);goal=pong.At.x+pong.V.x*t;}
  rivalX=Mathf.MoveTowards(rivalX,Mathf.Clamp(goal,-1,1),dt*(coming?1.15f+1.3f*rivalSkill:.8f));
  if(coming&&pong.Playable(his,rivalX,.3f)&&pong.Timing(his)>.55f){if(rivalDelay==0)rivalDelay=dice.NextDouble()<.17-.11*rivalSkill?9:.001f;if(rivalDelay<1){pong.Hit(his,(float)dice.NextDouble()*1.7f-.85f,.25f+.3f*rivalSkill+.35f*(float)dice.NextDouble());swing2=.001f;Sound.At("bicchiere",Pt(pong.At),player.transform.position,.7f,14);}}else if(!coming)rivalDelay=0;
 }
 void Pads(float dt){
  if(swing1>0&&(swing1+=dt)>.24f)swing1=0;if(swing2>0&&(swing2+=dt)>.24f)swing2=0;
  void Set(Transform t,int side,float x,float sw,bool mine){
   float s=side==0?-1:1,near=pong.At.z*s>.6f&&pong.Live?1:0,k=sw>0?Mathf.Sin(sw/.24f*Mathf.PI):0;var p=new Vector3(x,Mathf.Lerp(.16f,Mathf.Clamp(pong.At.y,.06f,.5f),near*.8f),s*(1.55f-.28f*k));t.position=Vector3.Lerp(t.position,Pt(p),pongAge<.2f?1:1-Mathf.Exp(-34*dt));t.rotation=DeskTurn*Quaternion.Euler(0,side==0?0:180,0)*Quaternion.Euler(-14-34*k,mine?-10:8,0);}
  float my=end1==0?1:-1;Set(padMine,end1,padX*my,swing1,true);Set(padHis,1-end1,rivalX,swing2,false);ball.position=Pt(pong.At);ball.Rotate(400*dt,0,0);
  if(rival){var g=EndAt(1-end1)+DeskTurn*new Vector3(rivalX*.8f+.16f*my,0,0);g.y=City.Near(g);var d=g-rival.transform.position;d.y=0;rival.speed=(rival.transform.position-g).sqrMagnitude>9?0:Mathf.Min(2,d.magnitude*6);rival.transform.position=g;rival.transform.rotation=DeskTurn*Quaternion.Euler(0,end1==0?180:0,0);rival.pose=Motion.Pose.Stand;var m=rival.move;m.hold[1]=1;m.grab[1]=rival.transform.InverseTransformPoint(padHis.position-Vector3.up*.1f);}
 }
 bool PongView(){
  if(!ponging)return false;var eye=player.eye.transform;float my=end1==0?1:-1;var at=Pt(new Vector3(padX*.35f*my,.98f,(end1==0?-1:1)*2.55f));var turn=Quaternion.LookRotation(Pt(new Vector3(padX*.12f*my,-.12f,(end1==0?1:-1)*.35f))-at);float k=1-Mathf.Exp(-9*Time.deltaTime);
  eye.SetPositionAndRotation(Vector3.Lerp(eye.position,at,k),Quaternion.Slerp(eye.rotation,turn,k));player.eye.fieldOfView=Mathf.Lerp(player.eye.fieldOfView,54,k);if(self){Destroy(self.gameObject);self=null;}return true;
 }
 void PongHud(){
  string his=Human?coop.NameOf(foeId):"Sfidante";float c=Ui.W/2;Ui.Panel(c-150,24,300,64,new Color(.115f,.075f,.088f,.9f),14);Ui.Text(c-140,28,"Tu",13,Ui.Soft,true,TextAnchor.MiddleCenter,130);Ui.Text(c+10,28,his,13,Ui.Soft,true,TextAnchor.MiddleCenter,130);
  Ui.Text(c-140,42,pong.Score[end1].ToString(),32,Ui.Ivory,true,TextAnchor.MiddleCenter,130);Ui.Text(c+10,42,pong.Score[1-end1].ToString(),32,Ui.Ivory,true,TextAnchor.MiddleCenter,130);Ui.Text(c-20,48,"a",18,Ui.Soft,false,TextAnchor.MiddleCenter,40);Ui.Panel(pong.Server==end1?c-130:c+122,54,8,8,Ui.Gold,4);
  if(pongSaysAge<2.6f||overs)Ui.Text(c-400,104,pongSays,overs?30:20,overs&&pong.Winner==end1?Ui.Mint:Ui.Ivory,true,TextAnchor.MiddleCenter,800);
  if(overs)Hints(("E","Rivincita"),("Esc","Basta così"));else if(!pong.Live&&pong.Server==end1)Hints(("SX","Servi"),("Esc","Basta così"));else Hints(("Mouse","Muovi"),("SX","Colpisci sul bordo"),("Esc","Basta così"));
 }
}
}
