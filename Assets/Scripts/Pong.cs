using UnityEngine;
namespace Hustle {
/// <summary>
/// Ping pong vero: pallina, rimbalzi, rete e punti. Coordinate del tavolo: x larghezza, y sopra il piano, z lunghezza; lato 0 a -z, lato 1 a +z.
/// Non tocca la scena, così si può provare fuori da Unity.
/// </summary>
public sealed class Pong {
 public const float Half=.76f,Long=1.37f,Pull=6.2f,Net=.15f,Ball=.02f,Reach=.36f;public const int Goal=7;
 public Vector3 At,V;public int Last,Server;public bool Live;public readonly int[] Score=new int[2];
 /// <summary>Quante volte ha toccato il campo di chi riceve.</summary>
 public int Touches;
 /// <summary>Chi ha appena vinto il punto, o -1.</summary>
 public int Point=-1;public bool Bounced;
 public int Winner=>Score[0]>=Goal?0:Score[1]>=Goal?1:-1;
 static float Sign(int side)=>side==0?-1:1;
 public void Reset(){Score[0]=Score[1]=0;Server=0;Live=false;Point=-1;}
 /// <summary>La pallina sta davanti a chi serve, pronta.</summary>
 public void Hold(int side,float x){Live=false;At=new Vector3(Mathf.Clamp(x,-.6f,.6f),.24f,Sign(side)*(Long+.12f));V=Vector3.zero;}
 /// <summary>Colpo da un lato: aim -1..1 dove tirarla, power 0..1 quanto forte. La traiettoria passa sempre la rete se il colpo è pulito.</summary>
 public void Hit(int side,float aim,float power,float slip=0){
  Last=side;Touches=0;Live=true;Point=-1;float far=-Sign(side),tx=Mathf.Clamp(aim,-1,1)*.6f+slip,tz=far*Mathf.Lerp(.72f,1.12f,power),t=Mathf.Lerp(.74f,.46f,power);
  for(int k=0;k<12;k++){V=new Vector3((tx-At.x)/t,(-At.y+Ball+.5f*Pull*t*t)/t,(tz-At.z)/t);float n=-At.z/V.z,y=At.y+V.y*n-.5f*Pull*n*n;if(y>Net+.05f)break;t+=.04f;}
 }
 /// <summary>Si può rispondere adesso? Dopo un rimbalzo dalla propria parte, con la racchetta vicina.</summary>
 public bool Playable(int side,float x,float reach=Reach)=>Live&&Last!=side&&Touches==1&&At.z*Sign(side)>.95f&&At.z*Sign(side)<2.15f&&Mathf.Abs(At.x-x)<reach;
 /// <summary>Quanto è buono il momento: uno pieno quando la pallina è all'altezza del bordo.</summary>
 public float Timing(int side)=>Mathf.Clamp01(1-Mathf.Abs(At.z*Sign(side)-1.5f)/.5f);
 void Give(int side){Live=false;Point=side;}
 public void Step(float dt){
  Bounced=false;if(!Live)return;for(float left=dt;left>1e-5f&&Live;left-=.008f)Move(Mathf.Min(.008f,left));
 }
 void Move(float dt){
  var was=At;V.y-=Pull*dt;At+=V*dt;int rival=1-Last;
  if(was.z*At.z<=0&&At.y<Net&&Mathf.Abs(At.x)<Half+.1f&&Mathf.Abs(V.z)>.3f){At.z=was.z;V=new Vector3(V.x*.2f,Mathf.Min(V.y,0),-V.z*.08f);}
  if(At.y<Ball&&was.y>=Ball&&Mathf.Abs(At.x)<Half&&Mathf.Abs(At.z)<Long){
   At.y=Ball;V.y=-V.y*.88f;Bounced=true;int here=At.z<0?0:1;if(here==Last){Give(rival);return;}if(++Touches>1){Give(Last);return;}
  }
  if(At.y<-.7f||Mathf.Abs(At.z)>4.2f)Give(Touches>0?Last:rival);
 }
 /// <summary>Assegna il punto e passa il servizio ogni due.</summary>
 public void Count(int side){Score[side]++;Server=((Score[0]+Score[1])/2)%2;}
}
}
