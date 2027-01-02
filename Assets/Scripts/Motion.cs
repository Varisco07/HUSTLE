using UnityEngine;
namespace Hustle {
/// <summary>
/// Movimento di un omino: passo, corsa, accovacciata, sedute, guida, skate, sonno e gesti delle mani.
/// Solo calcolo: riceve lo stato e restituisce le rotazioni delle giunture. Mani e piedi seguono punti reali.
/// </summary>
public sealed class Motion {
 public enum Pose{Stand,Sit,Use,Bar,Cheer,Wave,Cross,Deal,Drive,Stool,Lie,Lounge,Skate,Ride,Wheel,Host,Box,Dance,Disco,Dj,Show}
 /// <summary>
 /// Le andature: 0 Tutto Cappotto (chi gioca), 1 spavaldo, 2 anziano, 3 molleggiato, 4 impettito, 5 pesante, 6 di fretta, 7 da passerella, 8 furtivo.
 /// passo, rimbalzo, ondeggio, busto avanti, torsione, braccia, gomiti, larghezza braccia, punte in fuori, testa avanti, piega ginocchia, rollio
 /// </summary>
 public const int Walks=9;
 static readonly float[,] manner={
  {1f,1f,1.25f,0f,1.15f,.85f,0f,0f,6f,0f,0f,1.6f},
  {1.12f,1.25f,2.1f,-4f,2f,1.25f,-10f,4f,12f,-2f,0f,3.6f},
  {.56f,.5f,1.5f,15f,.5f,.35f,-26f,0f,9f,-9f,.035f,2.2f},
  {1.02f,2.6f,1f,-1f,1.3f,1.35f,-22f,3f,4f,0f,.012f,1.4f},
  {1.05f,.45f,.35f,-3f,.45f,.6f,2f,-2f,2f,-3f,0f,0f},
  {.82f,1.15f,3.1f,-3f,.8f,.55f,-8f,5f,16f,0f,0f,6.2f},
  {.74f,.8f,.7f,9f,1.2f,1.5f,-46f,1f,1f,-3f,.01f,.8f},
  {.96f,.7f,2.7f,-4f,2.2f,.7f,-14f,5f,-3f,-4f,0f,-5.4f},
  {.88f,.4f,.9f,12f,.6f,.4f,-38f,-1f,3f,4f,.045f,1f}};
 /// <summary>Velocità naturale di ogni andatura rispetto al passo medio.</summary>
 public static readonly float[] Tempo={1,1,.58f,1.06f,1,.82f,1.38f,.94f,.86f};
 /// <summary>Profondità del corpo rispetto a quello medio: allunga o accorcia il passo.</summary>
 public int walkStyle;public float tall=1;float W(int k)=>manner[walkStyle,k];
 // ingressi
 public Pose pose;public float speed,eating,steer,push,seat=.46f,recline=46,slide,hang;public bool air,phoning,low;
 /// <summary>Skate: fase del salto da 0 a 1 (-1 a terra), carica sulle ginocchia, inclinazione della tavola in gradi.</summary>
 public float leap=-1,brace,tilt;float shock,squash,rise;
 /// <summary>Le ruote toccano terra: il corpo assorbe il colpo.</summary>
 public void Touch(float force){shock=Mathf.Max(.35f,force);}
 /// <summary>Punti da raggiungere con le mani, nello spazio dell'omino; il peso va da 0 a 1.</summary>
 /// <summary>Il bordo su cui poggiano le mani di chi sta seduto: quanto è lontano e quanto è alto. Zero: la misura comune.</summary>
 public Vector2 ledge;public float rise1=1,deep1=1;
 public readonly Vector3[] grab=new Vector3[2];public readonly float[] hold=new float[2];
 // ---------------------------------------------------------------- boxe
 /// <summary>Accusa il colpo; guardia stretta davanti al viso.</summary>
 public float flinch;public bool cover;
 /// <summary>Quanto si è già in posizione da pugile: 0 mani sciolte, 1 pugni chiusi e piedi piantati.</summary>
 public float Stance{get;private set;}
 readonly float[] age={9,9},charge={.06f,.06f};readonly int[] kind=new int[2];
 /// <summary>Tira un pugno: 0 diretto corto, 1 diretto lungo, 2 gancio. load è la carica: chi la fa lunga si fa leggere.</summary>
 public void Throw(int hand,int how,float load=.06f){age[hand]=0;kind[hand]=how;charge[hand]=load;}
 public const float Snap=.085f;
 /// <summary>Il pugno nel tempo: si carica (sotto zero), scatta accelerando, resta un attimo teso, torna in guardia con morbidezza.</summary>
 public static float Punch(float t,float load){
  if(t<0)return 0;if(t<load)return -Mathf.SmoothStep(0,1,t/load);t-=load;if(t<Snap){float u=t/Snap;return -1+2*(1-Mathf.Pow(1-u,2.4f));}t-=Snap;if(t<.045f)return 1;t-=.045f;const float back=.3f;if(t>=back)return 0;float v=t/back;return (1-v)*(1-v)*(1+2*v)-.07f*Mathf.Sin(v*Mathf.PI)*v;
 }
 /// <summary>Dove sta il pugno i, nello spazio dell'omino, a un dato slancio.</summary>
 Vector3 FistAt(int i,float j,float t){
  int s=i*2-1;var rest=cover?new Vector3(.075f*s,1.31f,.25f):i==0?new Vector3(-.12f,1.22f,.34f):new Vector3(.12f,1.19f,.25f);rest+=new Vector3(0,.012f*Mathf.Sin(t*5.4f+i*1.4f),.008f*Mathf.Sin(t*4.1f+i));rest+=new Vector3(.07f*s,-.17f,-.05f)*flinch;
  if(j<0)return rest+new Vector3(.055f*s,-.035f,-.13f)*-j;
  Vector3 end=kind[i]==2?new Vector3(-.1f*s,1.27f,.46f):new Vector3(-.015f*s,1.27f,.66f),mid=kind[i]==2?new Vector3(.44f*s,1.2f,.36f):Vector3.Lerp(rest,end,.55f)+new Vector3(.035f*s,.015f,0);
  return Vector3.Lerp(Vector3.Lerp(rest,mid,j),Vector3.Lerp(mid,end,j),j);
 }
 public float shorten=1,seed;public Vector3 cabin=new Vector3(-.38f,.33f,-.02f);public float rim=.4f,column=.68f,grip=.17f;
 // uscite
 public Vector3 at;public Quaternion body=Quaternion.identity,spine=Quaternion.identity,head=Quaternion.identity;
 public readonly Quaternion[] arm={Quaternion.identity,Quaternion.identity},elbow={Quaternion.identity,Quaternion.identity},hip={Quaternion.identity,Quaternion.identity},knee={Quaternion.identity,Quaternion.identity},foot={Quaternion.identity,Quaternion.identity};
 // stato interno
 float surge,gone,turning,shuffle;readonly float[] lag=new float[2];
 float phase,walk,pace,heading,bank,fall,crouch,settle,stroke,weight,tired,landed;bool wasAir,first=true;Pose last;
 readonly float[] reach=new float[2];readonly Vector3[] target=new Vector3[2];
 const float Hip=Puppet.Hip,Arm=.235f,Fore=.3f,Thigh=.29f,Shank=.275f,Ankle=.095f;
 static readonly Vector3 up=Vector3.up;
 public void Reset(float yaw,float start){heading=yaw;phase=start;walk=gone=surge=turning=shuffle=0;first=true;}
 static float Soft(float rate,float dt)=>1-Mathf.Exp(-rate*dt);
 /// <summary>Due ossa: porta l'estremità su v (relativa alla giuntura), piegandosi verso pole.</summary>
 static void Bend(Vector3 v,Vector3 pole,float a,float b,bool leg,out Quaternion upper,out Quaternion lower){
  float d=Mathf.Max(leg?Gait.Reach(v.magnitude):Mathf.Min(v.magnitude,a+b-.0015f),Mathf.Abs(a-b)+.02f);var dir=v.sqrMagnitude>1e-6f?v.normalized:Vector3.down;
  float open=Mathf.Acos(Mathf.Clamp((a*a+d*d-b*b)/(2*a*d),-1,1)),fold=(Mathf.PI-Mathf.Acos(Mathf.Clamp((a*a+b*b-d*d)/(2*a*b),-1,1)))*Mathf.Rad2Deg;
  var n=pole-dir*Vector3.Dot(pole,dir);n=n.sqrMagnitude>1e-6f?n.normalized:Vector3.forward;
  var bone=dir*Mathf.Cos(open)+n*Mathf.Sin(open);var side=n*Mathf.Cos(open)-dir*Mathf.Sin(open);
  // ginocchio: la tibia torna indietro; gomito: l'avambraccio viene avanti
  upper=Quaternion.LookRotation(leg?side:-side,-bone);lower=Quaternion.Euler(leg?fold:-fold,0,0);
 }
 /// <summary>Piede piantato in un punto dello spazio dell'omino, con la punta girata di yaw.</summary>
 void Plant(int i,Vector3 p,float yaw,float roll,float k){
  int side=i*2-1;var inv=Quaternion.Inverse(body);var v=inv*(p-at)-new Vector3(side*Puppet.Leg,Hip,0);var toe=Quaternion.Euler(0,yaw,0);
  Bend(v,inv*(toe*Vector3.forward)+new Vector3(side*.12f,0,0),Thigh,Shank,true,out var u,out var l);
  hip[i]=Quaternion.Slerp(hip[i],u,k);knee[i]=Quaternion.Slerp(knee[i],l,k);foot[i]=Quaternion.Slerp(foot[i],Quaternion.Inverse(body*u*l)*(toe*Quaternion.Euler(roll,0,0)),k);
 }
 void Reach(int i,Vector3 p,float k)=>Reach(i,p,k,new Vector3((i*2-1)*.55f,-.7f,-.55f));
 void Reach(int i,Vector3 p,float k,Vector3 pole){
  int side=i*2-1;var shoulder=new Vector3(Puppet.Shoulder.x*side,Puppet.Shoulder.y-Hip,0);
  var v=Quaternion.Inverse(body*spine)*(p-at-body*(up*Hip))-shoulder;
  Bend(v,pole,Arm,Fore,false,out var u,out var l);arm[i]=Quaternion.Slerp(arm[i],u,k);elbow[i]=Quaternion.Slerp(elbow[i],l,k);
 }
 /// <summary>Dove si trova il palmo, nello spazio dell'omino: lì si appoggia l'oggetto tenuto.</summary>
 public Vector3 Palm(int i){int side=i*2-1;var s=body*spine;return at+body*(up*Hip)+s*(new Vector3(Puppet.Shoulder.x*side,Puppet.Shoulder.y-Hip,0)+arm[i]*(Vector3.down*Arm+elbow[i]*(Vector3.down*Fore)));}
 public Vector3 Sole(int i){int side=i*2-1;return at+body*(new Vector3(side*Puppet.Leg,Hip,0)+hip[i]*(Vector3.down*Thigh+knee[i]*(Vector3.down*Shank)));}
 public Vector3 Eyes=>at+body*(up*Hip+spine*(up*(Puppet.Neck-Hip)+head*new Vector3(0,.26f,.1f)));
 public void Step(float dt,float yaw,float time){
  if(dt<=0)return;float t=time+seed;if(pose!=last){last=pose;settle=0;}settle+=dt;float snap=first?1:0;first=false;
  bool planted=pose==Pose.Sit||pose==Pose.Stool||pose==Pose.Lie||pose==Pose.Lounge||pose==Pose.Skate||pose==Pose.Ride||pose==Pose.Wheel||pose==Pose.Drive;
  bool going=speed>.08f&&!planted;float before=pace;pace=Mathf.Lerp(pace,going?speed:0,Mathf.Max(snap,Soft(13,dt)));
  // partendo il busto anticipa, fermandosi resta indietro
  surge=Mathf.Lerp(surge,Mathf.Clamp((pace-before)/dt,-9,9),Soft(9,dt));gone=Mathf.MoveTowards(gone,going?1:0,dt*(going?4.5f:3.4f));walk=Mathf.SmoothStep(0,1,gone);fall=Mathf.MoveTowards(fall,air?1:0,dt*(air?5:9));
  if(wasAir&&!air)landed=1;wasAir=air;landed=Mathf.MoveTowards(landed,0,dt*3.4f);
  crouch=Mathf.MoveTowards(crouch,low&&!planted?1:0,dt*5);tired=Mathf.MoveTowards(tired,pace>4.6f?1:0,dt*(pace>4.6f?.22f:.16f));
  float v=Mathf.Max(.3f,pace),run=Gait.Run(v)*walk*(1-crouch);
  float turn1=Mathf.DeltaAngle(heading,yaw)/dt;heading=yaw;turning=Mathf.Lerp(turning,Mathf.Clamp(turn1,-420,420),Soft(10,dt));
  // girarsi da fermi: passetti sul posto, non un perno
  shuffle=Mathf.Lerp(shuffle,Mathf.Clamp01((Mathf.Abs(turning)-25)/110)*(1-walk),Soft(10,dt));
  phase+=(v/(tall*Gait.Stride(v)*shorten*Mathf.Lerp(W(0),1,run))*(walk>.02f?1:0)+shuffle*1.7f)*dt;phase-=Mathf.Floor(phase);bank=Mathf.Lerp(bank,Mathf.Clamp(-turn1*.035f*Mathf.Clamp01(pace/3),-9,9),Soft(6,dt));
  float swing=Mathf.Cos(2*Mathf.PI*(phase-.02f)),still=1-walk,load=Mathf.Clamp(Mathf.Sin(t*.41f)*2.6f+Mathf.Sin(t*.17f+2)*1.1f,-1,1)*still*(1-shuffle),ease=Mathf.Sin(t*.62f),breath=Mathf.Sin(t*Mathf.Lerp(1.9f,4.6f,tired))*(1+2.4f*tired),k=Mathf.Max(snap,Soft(11,dt));
  if(planted){Planted(dt,t,breath,Mathf.Max(snap,Soft(settle<.5f?9:16,dt)));Hands(dt);return;}
  // ammortizza l'atterraggio e si raccoglie da accovacciato
  float dip=.13f*Mathf.Sin(landed*Mathf.PI)*landed,squat=.215f*crouch;
  for(int i=0;i<2;i++)age[i]+=dt;Stance=Mathf.MoveTowards(Stance,pose==Pose.Box?1:0,dt*(pose==Pose.Box?6.5f:4));float hit0=Punch(age[0],charge[0]),hit1=Punch(age[1],charge[1]),turn0=kind[0]==2?30:13,turn1b=kind[1]==2?34:24,feet=Stance*(1-walk),
   hips=feet*(20+(kind[0]==2?22:7)*hit0-30*hit1);   // di tre quarti: sinistro avanti, il destro parte dall'anca
  float own=Mathf.Max(snap,Mathf.Lerp(Soft(12,dt),1,Mathf.SmoothStep(0,1,settle/.5f)));
  float calm=1-run,hop=Mathf.Lerp(W(1),1,run),knees=W(10)*calm*(.45f+.55f*walk);float drop=Gait.Bob(phase,v,walk)*hop*(1-.5f*crouch)-.02f*fall-dip-squat-knees,beat=Mathf.Sin(2*Mathf.PI*(phase-.05f)),sway=-beat*.016f*Mathf.Lerp(W(2),1,run)*walk*(1-run*.6f)+load*.03f*(.7f+.3f*W(2))*(1-crouch);
  at=Vector3.Lerp(at,new Vector3(sway,drop-(.018f+.004f*Mathf.Abs(load))*still*(1+breath*.4f),-.03f*crouch)+feet*new Vector3(.022f*Mathf.Sin(t*2.3f),-.052f-.014f*Mathf.Abs(Mathf.Sin(t*4.6f))-.02f*Mathf.Max(0,hit1),.02f+.075f*Mathf.Max(0,hit0)+.1f*Mathf.Max(0,hit1)-.04f*Mathf.Max(0,-hit1)-.07f*flinch),own);
  body=Quaternion.Slerp(body,Quaternion.Euler(0,hips,bank),Mathf.Max(snap,Soft(Stance>0?34:16,dt)));
  float use=pose==Pose.Use&&!going?1:0,lean=Mathf.Lerp(2.5f*walk,13,run)+9*use+4*fall+26*crouch+60*dip+5*tired*still+surge*1.15f-26*flinch+Stance*(7+7*Mathf.Max(0,hit0)+9*Mathf.Max(0,hit1));
  lean+=W(3)*calm*(.55f+.45f*walk);spine=Quaternion.Slerp(spine,Quaternion.Euler(lean+breath*.7f*still,-swing*Mathf.Lerp(5*W(4),9,run)*walk+ease*1.6f*still+Mathf.Clamp(turning*.05f,-9,9)+Stance*(turn0*hit0-turn1b*hit1),-sway*Mathf.Lerp(150/Mathf.Max(1,W(2)),150,run)+beat*W(11)*walk*calm+Mathf.Sin(4*Mathf.PI*phase)*.8f*walk+load*2.6f),Mathf.Max(snap,Stance>0?Soft(30,dt):k*1.2f));
  head=Quaternion.Slerp(head,Quaternion.Euler((phoning?20:0)-lean*.78f+W(9)*calm+18*use+Mathf.Sin(t*.7f)*2.4f*(.35f+.65f*still),swing*Mathf.Lerp(3.5f,6,run)*walk+Mathf.Sin(t*.43f)*Mathf.Lerp(20,5,walk)*(1-shuffle)+Mathf.Clamp(turning*.13f,-24,24)-Stance*.85f*(turn0*hit0-turn1b*hit1+hips),sway*90/Mathf.Max(1,W(2))-load*3-beat*W(11)*.7f*walk*calm),Mathf.Max(snap,k*.7f));
  for(int i=0;i<2;i++){
   float side=i*2-1,p=phase+i*.5f,cross=i==0?swing:-swing;
   // chi scarica il peso da una gamba la tiene morbida; girandosi i piedi si alzano a turno
   float rest=Mathf.Max(0,-side*load),step=Mathf.Max(0,Mathf.Sin(2*Mathf.PI*p));lag[i]=Mathf.Lerp(Mathf.Clamp(lag[i]-turn1*dt*shuffle,-34,34),0,Soft(shuffle>.05f&&walk<.3f?2+22*step:12,dt));
   var leg=Gait.Leg(p,v,walk,at.y,shorten*Mathf.Lerp(W(0),1,run),.05f*shuffle*step+.004f*rest);
   if(fall>0){var tuck=i==0?new Vector3(-52,74,-6):new Vector3(-14,48,20);leg=Vector3.Lerp(leg,tuck,fall*.85f);}
   var hq=Quaternion.Euler(leg.x,0,side*(1.2f*still+5*crouch+(walkStyle==5?2.4f:walkStyle==7?-1.6f*walk:0)*calm)-bank*.6f-at.x*98*(1-fall));var kq=Quaternion.Euler(leg.y,0,0);var fq=Quaternion.Euler(leg.z,side*(6*still+W(8)*calm*(1-.4f*still))+lag[i]+side*7*rest,at.x*98*(1-fall)+bank*.6f);float w=own;
   hip[i]=Quaternion.Slerp(hip[i],hq,w);knee[i]=Quaternion.Slerp(knee[i],kq,w);foot[i]=Quaternion.Slerp(foot[i],fq,w);
   // l'avambraccio insegue il braccio con un attimo di ritardo
   float late=Mathf.Cos(2*Mathf.PI*(phase-.1f))*(i==0?1:-1),forward=.5f-.5f*late,raise=cross*Mathf.Lerp(19*W(5)*Mathf.Clamp(v/1.3f,.3f,1.25f),38,run)*walk*(1-.5f*crouch)+6*run+breath*1.2f*still,bend=-surge*1.2f+Mathf.Lerp(-12-12*forward*walk+W(6)*(.6f+.4f*walk),-84-16*forward,run)-3*still,outward=side*(Mathf.Lerp(9+W(7),14,run)+1.2f*still*ease),turn=0,twist=-side*Mathf.Lerp(4,20,run)*walk;
   if(crouch>0){raise=Mathf.Lerp(raise,-34+raise*.5f,crouch);bend=Mathf.Lerp(bend,-52,crouch);twist=Mathf.Lerp(twist,-side*24,crouch);}
   if(fall>0){raise=Mathf.Lerp(raise,-34,fall);outward=Mathf.Lerp(outward,side*46,fall);bend=Mathf.Lerp(bend,-36,fall);}
   if(!going)switch(pose){
    case Pose.Use:raise=-48-10*Mathf.Sin(t*2.6f+i*1.7f);bend=-46-12*Mathf.Sin(t*3.1f+i);break;
    case Pose.Bar:raise=i==1?-35-24*Mathf.Max(0,Mathf.Sin(t*.8f)):-26;bend=i==1?-64-42*Mathf.Max(0,Mathf.Sin(t*.8f)):-52;break;
    case Pose.Host:raise=-10+breath;bend=-62;twist=-side*46;outward=side*17;break;
    case Pose.Cross:raise=i==0?-34:-26;bend=i==0?-88:-80;twist=-side*(66+2*Mathf.Sin(t));outward=side*9;break;
    case Pose.Deal:raise=-40-4*Mathf.Sin(t*1.3f+i*2);bend=-52-6*Mathf.Max(0,Mathf.Sin(t*1.1f+i*2.4f));turn=-side*10;break;
    case Pose.Cheer:raise=-150-14*Mathf.Sin(t*9);bend=-22;break;
    case Pose.Wave:if(i==1){raise=-150;bend=-30-25*Mathf.Sin(t*8);}break;
   }
   float q=Mathf.Max(snap,Soft(Mathf.Lerp(11,20,run),dt));arm[i]=Quaternion.Slerp(arm[i],Quaternion.Euler(raise,turn,outward),q);elbow[i]=Quaternion.Slerp(elbow[i],Quaternion.Euler(bend,twist,0),q);
  }
  if(pose==Pose.Dance&&!going){
   // tarantella: saltello su ogni tempo, un piede alla volta, spalle e fianchi in controtempo
   float q2=time*Mathf.PI*2.2f,hopA=Mathf.Abs(Mathf.Sin(q2)),side2=Mathf.Sin(q2);float kd=Mathf.Max(snap,Soft(18,dt));at=Vector3.Lerp(at,new Vector3(.035f*side2,-.05f+.075f*hopA,0),kd);
   body=Quaternion.Slerp(body,Quaternion.Euler(0,9*Mathf.Sin(q2*.5f+seed),-4*side2),kd);spine=Quaternion.Slerp(spine,Quaternion.Euler(4+3*hopA,-12*Mathf.Sin(q2*.5f+seed),6*side2),kd);head=Quaternion.Slerp(head,Quaternion.Euler(-4+5*hopA,0,-7*side2),kd);
   for(int i=0;i<2;i++){int s=i*2-1;float up2=Mathf.Max(0,s*side2);Plant(i,new Vector3(.12f*s,Ankle+.13f*up2,.02f+.1f*up2),12*s,-18*up2,kd);
    arm[i]=Quaternion.Slerp(arm[i],Quaternion.Euler(-58-22*up2,0,s*34),kd);elbow[i]=Quaternion.Slerp(elbow[i],Quaternion.Euler(-88+18*side2*s,0,0),kd);}
  }
  if(pose==Pose.Show&&!going)Routine(Mathf.Max(snap,Soft(13,dt)));
  if((pose==Pose.Disco||pose==Pose.Dj)&&!going){
   // a tempo con la musica: ginocchia sul battere, fianchi ogni due; le braccia cambiano da persona a persona
   bool dj=pose==Pose.Dj;float q3=Discoteca.Beat,bounce=Mathf.Abs(Mathf.Cos(q3*Mathf.PI)),hips3=Mathf.Sin(q3*Mathf.PI),turn3=Mathf.Sin(q3*Mathf.PI*.25f+seed);int way=(int)(Mathf.Abs(seed)*7+Mathf.Floor(q3/16))%4;float ks=Mathf.Max(snap,Soft(17,dt)),big=dj?.45f:1;
   at=Vector3.Lerp(at,new Vector3(.055f*hips3*big,-.065f+.055f*bounce,0),ks);body=Quaternion.Slerp(body,Quaternion.Euler(0,dj?6*turn3:22*turn3,-5*hips3*big),ks);spine=Quaternion.Slerp(spine,Quaternion.Euler(dj?13+4*bounce:3+4*bounce,(dj?4:-14)*turn3,8*hips3*big),ks);head=Quaternion.Slerp(head,Quaternion.Euler(-5+11*bounce,dj?14*turn3:0,-8*hips3*big),ks);
   for(int i=0;i<2;i++){int s=i*2-1;float up3=Mathf.Max(0,s*hips3)*big;Plant(i,new Vector3((.13f+.03f*up3)*s,Ankle+.07f*up3,.02f),14*s,-20*up3,ks);
    var a3=dj?new Vector3(-46-5*Mathf.Sin(q3*Mathf.PI*.5f+i*2),-s*8,s*10):way switch{0=>i==1?new Vector3(-158+14*bounce,0,14):new Vector3(-22,0,-24),1=>new Vector3(-62-16*up3,0,s*38),2=>new Vector3(-152,0,s*(18+16*hips3*s)),_=>new Vector3(-34-40*Mathf.Max(0,s*hips3),s*12,s*20)};float e3=dj?-48-7*bounce:way switch{0=>i==1?-16-34*bounce:-82,1=>-96+22*hips3*s,2=>-26-14*bounce,_=>-98};
    arm[i]=Quaternion.Slerp(arm[i],Quaternion.Euler(a3.x,a3.y,a3.z),ks);elbow[i]=Quaternion.Slerp(elbow[i],Quaternion.Euler(e3,0,0),ks);}
  }
  if(Stance>0){
   // piedi piantati, tallone destro che spinge; i gomiti restano sotto ai pugni
   Plant(0,new Vector3(-.13f,Ankle,.17f),6,0,feet);float drive=Mathf.Max(0,hit1);Plant(1,new Vector3(.15f,Ankle+.045f*drive,-.17f+.03f*drive),36-22*drive,24*drive,feet);
   for(int i=0;i<2;i++){ // il gomito sta sotto al pugno e davanti al petto, nel gancio si apre di lato: mai dietro, dove bucherebbe la schiena
    float s=i*2-1,go1=Mathf.Max(0,i==0?hit0:hit1);var elbowTo=Vector3.Lerp(new Vector3(.62f*s,-1,.35f),kind[i]==2?new Vector3(1.1f*s,-.15f,.25f):new Vector3(.55f*s,-.8f,.2f),go1);var p=FistAt(i,i==0?hit0:hit1,t);Reach(i,p,Mathf.SmoothStep(0,1,Stance),elbowTo);}
  }
  Hands(dt);
 }
 /// <summary>Lato dei passi di chi si esibisce in coppia: uno o meno uno, così i due si specchiano.</summary>
 public float mirror;
 /// <summary>Tempi di anticipo nella coreografia: chi parte da un'altra frase non fa mai lo stesso gesto degli altri.</summary>
 public int phrase;
 /// <summary>Numero da palco in quattro frasi di otto tempi: passo e braccia che salgono, giro completo, posa con la mano sul fianco, onda finale.</summary>
 void Routine(float k){
  float b=Discoteca.Beat+phrase,m=mirror<0?-1:1,bar=Mathf.Repeat(b,32),u=Mathf.Repeat(b,8);int part=(int)(bar/8);float sway=Mathf.Sin(b*Mathf.PI*.5f)*m,dip=.5f-.5f*Mathf.Cos(b*Mathf.PI*2),slow=Mathf.Sin(b*Mathf.PI*.25f);
  float turnAll=part==1?360*Mathf.SmoothStep(0,1,Mathf.Clamp01((u-2)/4))*m:0;
  at=Vector3.Lerp(at,new Vector3(.06f*sway,-.035f-.03f*dip,0),k);body=Quaternion.Slerp(body,Quaternion.Euler(0,turnAll+(part==1?0:16*slow*m),-5*sway),part==1?1:k);
  spine=Quaternion.Slerp(spine,Quaternion.Euler(-3+2*dip,-9*slow*m,9*sway),k);head=Quaternion.Slerp(head,Quaternion.Euler(-3+3*dip,7*slow*m,-9*sway),k);
  for(int i=0;i<2;i++){int s=i*2-1;float free=Mathf.Max(0,s*Mathf.Sin(b*Mathf.PI*.5f)*m);Plant(i,new Vector3((.1f+.05f*free)*s,Ankle+.05f*free,.02f+.05f*free),12*s,-22*free,k);
   bool lead=s*m>0;Vector3 a;float e;float rise=Mathf.SmoothStep(0,1,Mathf.PingPong(b/4+(lead?0:.5f),1));
   switch(part){
    case 0:a=new Vector3(Mathf.Lerp(-28,-158,rise),0,s*Mathf.Lerp(34,16,rise));e=Mathf.Lerp(-34,-18,rise);break;
    case 1:a=new Vector3(-20,0,s*(74+6*dip));e=-20-8*dip;break;
    case 2:a=lead?new Vector3(-150-8*dip,0,s*26):new Vector3(18,0,s*44);e=lead?-22-10*dip:-94;break;
    default:a=new Vector3(-150,0,s*(20+20*sway*s*m));e=-24-18*Mathf.Sin(b*Mathf.PI*.5f+i);break;}
   arm[i]=Quaternion.Slerp(arm[i],Quaternion.Euler(a),k);elbow[i]=Quaternion.Slerp(elbow[i],Quaternion.Euler(e,0,0),k);}
 }
 /// <summary>Mangiare, telefonare, tenere qualcosa: vince sul resto delle braccia.</summary>
 void Hands(float dt){
  for(int i=0;i<2;i++){
   float w=hold[i];var p=grab[i];var chest=at+body*(up*Hip);var mouth=chest+body*spine*(up*(Puppet.Neck-Hip)+head*new Vector3(.02f,.13f,.27f));
   if(i==1&&eating>0){w=1;p=Vector3.Lerp(chest+body*new Vector3(.2f,.2f,.34f),mouth,eating);}
   if(i==1&&phoning){w=1;p=chest+body*spine*new Vector3(.12f,.33f,.36f);}
   reach[i]=Mathf.MoveTowards(reach[i],w,dt*5);if(w>0)target[i]=target[i]==Vector3.zero||reach[i]<.05f?p:Vector3.Lerp(target[i],p,Soft(16,dt));if(reach[i]>0)Reach(i,target[i],Mathf.SmoothStep(0,1,reach[i]));
  }
 }
 void Settle(Vector3 p,Quaternion r,float k){at=Vector3.Lerp(at,p,k);body=Quaternion.Slerp(body,r,k);}
 void Trunk(float lean,float twist,float roll,float gazeY,float gazeX,float k){spine=Quaternion.Slerp(spine,Quaternion.Euler(lean,twist,roll),k);head=Quaternion.Slerp(head,Quaternion.Euler(gazeX,gazeY,0),k*.8f);}
 void Planted(float dt,float t,float breath,float k){
  walk=gone=pace=surge=shuffle=0;float gaze=Mathf.Sin(t*.43f)*16;
  switch(pose){
   case Pose.Sit:case Pose.Stool:{
    bool stool=pose==Pose.Stool;float h=stool?.765f:seat;Settle(new Vector3(0,h+.045f-Hip,stool?.02f:.04f),Quaternion.identity,k);Trunk((stool?9:-5)+breath*.6f,0,0,gaze*(stool?.5f:1),stool?4:3,k);
    for(int i=0;i<2;i++){int s=i*2-1;Plant(i,stool?new Vector3(.12f*s,.27f+Ankle,.19f):new Vector3(.13f*s,Mathf.Max(0,h-.46f-hang)+Ankle,.36f),10*s,0,k);if(hold[i]<=0)Reach(i,stool?new Vector3(.2f*s,ledge.y>0?(ledge.y+.004f*breath)/Mathf.Max(.5f,rise1):h+.24f+.004f*breath,ledge.y>0?ledge.x/Mathf.Max(.5f,deep1):.4f):new Vector3(.15f*s,h+.13f,.27f),k);}break;}
   case Pose.Lie:{
    // supino, la testa verso -z; una mano sulla pancia che sale e scende
    Settle(new Vector3(0,seat+.125f+.006f*breath,Hip+.18f),Quaternion.Euler(-90,0,0),k);Trunk(0,0,0,14,-6,k);
    for(int i=0;i<2;i++){int s=i*2-1;hip[i]=Quaternion.Slerp(hip[i],Quaternion.Euler(i==0?-15:3,0,7*s),k);knee[i]=Quaternion.Slerp(knee[i],Quaternion.Euler(i==0?30:7,0,0),k);foot[i]=Quaternion.Slerp(foot[i],Quaternion.Euler(24,14*s,0),k);}
    arm[0]=Quaternion.Slerp(arm[0],Quaternion.Euler(4,0,-24),k);elbow[0]=Quaternion.Slerp(elbow[0],Quaternion.Euler(-16,0,0),k);arm[1]=Quaternion.Slerp(arm[1],Quaternion.Euler(-10,0,16),k);elbow[1]=Quaternion.Slerp(elbow[1],Quaternion.Euler(-78,-62,0),k);break;}
   case Pose.Lounge:{
    // sul lettino: gambe stese verso +z, busto appoggiato allo schienale, una mano dietro la nuca
    Settle(new Vector3(0,seat+.13f,Hip-.22f+slide),Quaternion.Euler(-90,0,0),k);Trunk(recline+breath*.6f,0,0,10+gaze*.6f,-8,k);
    for(int i=0;i<2;i++){int s=i*2-1;hip[i]=Quaternion.Slerp(hip[i],Quaternion.Euler(i==0?-20:-2,0,6*s),k);knee[i]=Quaternion.Slerp(knee[i],Quaternion.Euler(i==0?38:5,0,0),k);foot[i]=Quaternion.Slerp(foot[i],Quaternion.Euler(20,12*s,0),k);if(hang>0)Plant(i,new Vector3(.13f*s,Ankle+.02f,slide-.22f+.42f),10*s,0,k);}
    arm[0]=Quaternion.Slerp(arm[0],Quaternion.Euler(6,0,-22),k);elbow[0]=Quaternion.Slerp(elbow[0],Quaternion.Euler(-20,0,0),k);arm[1]=Quaternion.Slerp(arm[1],Quaternion.Euler(-150,-20,34),k);elbow[1]=Quaternion.Slerp(elbow[1],Quaternion.Euler(-108,-30,0),k);break;}
   case Pose.Wheel:{
    Settle(new Vector3(cabin.x,cabin.y-Hip,cabin.z-.04f),Quaternion.identity,k);Trunk(3+breath*.4f,steer*5,-steer*4,steer*24+gaze*.4f,1,k);
    for(int i=0;i<2;i++){int s=i*2-1;Plant(i,new Vector3(cabin.x+.1f*s,cabin.y+.08f,cabin.z+.4f),0,-24,k);float a=(-steer*62+(s>0?12:168))*Mathf.Deg2Rad;Reach(i,new Vector3(cabin.x+grip*Mathf.Cos(a),cabin.y+column+Mathf.Min(.13f,grip*.76f)*Mathf.Sin(a)*(grip>.2f?.2f:1),cabin.z+rim),k);}break;}
   case Pose.Drive:case Pose.Ride:{
    // motorino: sedere sulla sella, piedi in pedana, mani sulle manopole che girano col manubrio
    float r=steer*20;var bar=new Vector3(0,1.03f,.4f);Settle(new Vector3(0,.86f-Hip,-.24f),Quaternion.Euler(0,0,0),k);Trunk(17+breath*.4f,steer*4,-steer*3,steer*20+gaze*.3f,-12,k);
    for(int i=0;i<2;i++){int s=i*2-1;Plant(i,new Vector3(.12f*s,.31f+Ankle,.14f),6*s,0,k);Reach(i,bar+Quaternion.Euler(0,r,0)*new Vector3(.27f*s,0,-.03f),k);}break;}
   case Pose.Skate:Board(dt,t,breath,k);break;
  }
 }
 /// <summary>Skateboard: due o tre spinte col piede destro, poi di traverso in equilibrio sulle ginocchia.</summary>
 void Board(float dt,float t,float breath,float k){
  const float deck=.135f,cycle=.92f;
  weight=Mathf.MoveTowards(weight,push,dt*3.2f);if(push>0||stroke>.02f)stroke+=dt/cycle;if(stroke>=1)stroke=push>0?stroke-1:0;float w=Mathf.SmoothStep(0,1,weight),u=stroke;
  // salto: si schiaccia, stende le gambe allo stacco, raccoglie le ginocchia in alto e ammortizza
  shock=Mathf.MoveTowards(shock,0,dt*2.6f);squash=Mathf.Lerp(squash,Mathf.Max(brace,Mathf.Sin(shock*Mathf.PI)*shock),Soft(24,dt));rise=Mathf.Lerp(rise,leap>=0?1:0,Soft(leap>=0?20:12,dt));
  float tuck=leap>=0?Mathf.Sin(Mathf.Clamp01(leap)*Mathf.PI)*rise:0,nose=-Mathf.Sin(tilt*Mathf.Deg2Rad)*.21f;if(leap>=0||brace>0)weight=Mathf.MoveTowards(weight,0,dt*12);
  // spinta: 0-.45 il piede scorre a terra all'indietro, poi torna in alto accanto alla tavola
  bool ground=u<.45f;float sweep=ground?Mathf.Lerp(.3f,-.42f,u/.45f):Mathf.Lerp(-.42f,.3f,Mathf.SmoothStep(0,1,(u-.45f)/.55f)),lift=ground?0:.17f*Mathf.Sin((u-.45f)/.55f*Mathf.PI),drive=ground?Mathf.Sin(u/.45f*Mathf.PI):0;
  float yaw=Mathf.Lerp(66,14,w),bob=Mathf.Sin(t*2.1f)*.008f,hipY=Mathf.Lerp(.505f,.6f-.075f*drive,w)+deck+bob-Hip-.17f*squash-.13f*tuck+.05f*rise*(1-tuck),lean=-steer*15;
  Settle(new Vector3(Mathf.Lerp(-.015f+steer*.05f,.02f,w),hipY,Mathf.Lerp(0,.09f,w)),Quaternion.Euler(0,yaw,0)*Quaternion.identity,k);body=Quaternion.Slerp(body,Quaternion.AngleAxis(lean,Vector3.forward)*Quaternion.Euler(0,yaw,0),k);
  Trunk(Mathf.Lerp(13,20+10*drive,w)+20*squash+12*tuck+breath*.5f,Mathf.Lerp(-14,0,w),0,Mathf.Lerp(-46,-10,w),Mathf.Lerp(-5,-16,w),k);
  Plant(0,new Vector3(-.01f,deck+Ankle+nose,.2f),Mathf.Lerp(58,8,w),0,k);
  Plant(1,Vector3.Lerp(new Vector3(.0f,deck+Ankle-nose,-.21f),new Vector3(.21f,Ankle+lift+.02f*(1-drive),sweep),w),Mathf.Lerp(82,0,w),Mathf.Lerp(0,ground?26*Mathf.Clamp01(u/.45f*1.6f-.5f):22,w),Mathf.Max(k,w>.5f?Soft(30,dt):0));
  for(int i=0;i<2;i++){int s=i*2-1;float opp=i==0?drive:-drive;
   var balance=Quaternion.Euler(-10+breath+(i==0?-8:6)+26*squash-30*rise*(1-tuck),0,s*(44-20*squash+38*rise+7*Mathf.Sin(t*2.3f+i*2)+steer*s*16));var pump=Quaternion.Euler(-24*opp-8,0,s*12);
   arm[i]=Quaternion.Slerp(arm[i],Quaternion.Slerp(balance,pump,w),k);elbow[i]=Quaternion.Slerp(elbow[i],Quaternion.Euler(Mathf.Lerp(-34,-48,w),0,0),k);}
 }
}
}
