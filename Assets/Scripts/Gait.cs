using UnityEngine;
namespace Hustle {
/// <summary>
/// Ciclo del passo. In appoggio il piede è fermo a terra: tocca di tallone, si stende, rulla sulla punta e si stacca.
/// In volo riparte con la stessa velocità che aveva a terra, così niente scatta. Solo calcolo: lo usano tutti gli omini.
/// </summary>
public static class Gait {
 const float Thigh=.29f,Shank=.275f,Ankle=.095f,Hip=.66f,Toe=.115f,Heel=.05f;
 /// <summary>0 cammina, 1 corre.</summary>
 public static float Run(float v)=>Mathf.SmoothStep(0,1,Mathf.InverseLerp(1.9f,4.2f,v));
 static float Duty(float run)=>Mathf.Lerp(.6f,.31f,run);
 /// <summary>Quanto il piede tocca davanti e lascia dietro il bacino.</summary>
 static float Front(float v)=>Mathf.Lerp(Mathf.Lerp(.08f,.215f,Mathf.InverseLerp(0,1.8f,v)),.265f,Run(v));
 static float Back(float v)=>Mathf.Lerp(Mathf.Lerp(.1f,.3f,Mathf.InverseLerp(0,1.8f,v)),.36f,Run(v));
 /// <summary>Metri percorsi in un ciclo completo di due passi.</summary>
 public static float Stride(float v)=>(Front(v)+Back(v))/Duty(Run(v));
 /// <summary>Quota del bacino rispetto a chi sta dritto: il passo ha il culmine a metà appoggio, la corsa in volo.</summary>
 public static float Bob(float phase,float v,float amount){
  float run=Run(v),wave=Mathf.Cos(4*Mathf.PI*(phase-Duty(run)*.5f));return amount*(Mathf.Lerp(-.03f,-.078f,run)+wave*Mathf.Lerp(.012f*Mathf.InverseLerp(0,1.3f,v),-.023f,run));
 }
 static float Ease(float x)=>Mathf.SmoothStep(0,1,x);
 /// <summary>Piede a terra al punto u dell'appoggio: posizione della caviglia e inclinazione, con perno su tallone o punta.</summary>
 static Vector3 Ground(float u,float front,float back,float run,float roll){
  float flat=Mathf.Lerp(front,-back,u),strike=20*(1-run)*roll*(1-Ease(u/.22f)),push=Mathf.Lerp(36,40,run)*roll*Ease((u-.5f)/.5f);
  if(strike>push){float a=strike*Mathf.Deg2Rad;return new Vector3(flat-Heel+Heel*Mathf.Cos(a)-Ankle*Mathf.Sin(a),Ankle*Mathf.Cos(a)+Heel*Mathf.Sin(a),-strike);}
  float b=push*Mathf.Deg2Rad;return new Vector3(flat+Toe*(1-Mathf.Cos(b))+Ankle*Mathf.Sin(b),Ankle*Mathf.Cos(b)+Toe*Mathf.Sin(b),push);
 }
 /// <summary>Angoli in gradi di anca, ginocchio e caviglia per una gamba alla fase data (0-1).</summary>
 public static Vector3 Leg(float phase,float v,float amount,float drop,float shorten=1,float lift=0){
  float run=Run(v),duty=Duty(run),k=shorten*amount,front=Front(v)*k,back=Back(v)*k,roll=Mathf.Clamp01(v/1.1f)*Mathf.Lerp(.55f,1,Mathf.InverseLerp(.6f,1,shorten))*amount;phase-=Mathf.Floor(phase);Vector3 p;
  if(phase<duty)p=Ground(phase/duty,front,back,run,roll);
  else{
   float air=1-duty,u=(phase-duty)/air,u2=u*u,u3=u2*u;var a=Ground(1,front,back,run,roll);var b=Ground(0,front,back,run,roll);
   // stessa velocità del suolo allo stacco e all'appoggio: la gamba frena da sola prima di toccare
   float m=-(front+back)/duty*air*Mathf.Lerp(1,.55f,run);p.x=(2*u3-3*u2+1)*a.x+(u3-2*u2+u)*m+(3*u2-2*u3)*b.x+(u3-u2)*m;
   float s=Ease(u),hump=Mathf.Sin(Mathf.PI*Mathf.Pow(u,.86f));hump*=hump;p.y=Mathf.Lerp(a.y,b.y,s)+hump*Mathf.Lerp(.055f,.2f,run)*Mathf.Lerp(.35f,1,Mathf.Clamp01(v/1.2f))*k;
   p.z=Mathf.Lerp(a.z,b.z,Ease(u*1.1f))+hump*Mathf.Lerp(2,12,run)*amount;
  }
  return Solve(p.x,p.y+lift-(Hip+drop),p.z);
 }
 /// <summary>La gamba non si tende mai del tutto: verso il limite rallenta invece di scattare.</summary>
 public static float Reach(float d){const float full=Thigh+Shank-.002f,soft=.028f;return d<full-soft?d:full-soft*Mathf.Exp(-(d-full+soft)/soft);}
 /// <summary>Due ossa: porta la caviglia nel punto dato, ginocchio in avanti.</summary>
 public static Vector3 Solve(float x,float y,float roll){
  float d=Mathf.Max(.16f,Reach(Mathf.Sqrt(x*x+y*y))),aim=Mathf.Atan2(x,-y);
  float open=Mathf.Acos(Mathf.Clamp((Thigh*Thigh+d*d-Shank*Shank)/(2*Thigh*d),-1,1)),bend=Mathf.PI-Mathf.Acos(Mathf.Clamp((Thigh*Thigh+Shank*Shank-d*d)/(2*Thigh*Shank),-1,1));
  float hip=-(aim+open)*Mathf.Rad2Deg,knee=bend*Mathf.Rad2Deg;return new Vector3(hip,knee,roll-hip-knee);
 }
}
}
