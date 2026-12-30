using UnityEngine;
namespace Hustle {
/// <summary>
/// Ciclo del passo: il piede in appoggio scorre alla velocità del suolo, l'altro oscilla, ginocchia e caviglie seguono.
/// Solo calcolo, nessun oggetto di scena: lo usano tutti gli omini.
/// </summary>
public static class Gait {
 const float Thigh=.29f,Shank=.275f,Ankle=.095f,Hip=.66f;
 /// <summary>Metri percorsi in un ciclo completo di due passi.</summary>
 public static float Stride(float v)=>.42f+.28f*v;
 /// <summary>0 cammina, 1 corre.</summary>
 public static float Run(float v)=>Mathf.SmoothStep(0,1,Mathf.InverseLerp(2.1f,4.4f,v));
 static float Duty(float run)=>Mathf.Lerp(.6f,.36f,run);
 /// <summary>Quota del bacino rispetto a chi sta dritto: il passo ha il culmine a metà appoggio, la corsa in volo.</summary>
 public static float Bob(float phase,float v,float amount){
  float run=Run(v),wave=Mathf.Cos(4*Mathf.PI*(phase-Duty(run)*.5f));return amount*(Mathf.Lerp(-.03f,-.05f,run)+wave*Mathf.Lerp(.014f,-.034f,run));
 }
 /// <summary>Angoli in gradi di anca, ginocchio e caviglia per una gamba alla fase data (0-1).</summary>
 public static Vector3 Leg(float phase,float v,float amount,float drop,float shorten=1){
  float run=Run(v),duty=Duty(run),reach=Stride(v)*duty*.5f*shorten*amount,x,y=0,roll;phase-=Mathf.Floor(phase);
  if(phase<duty){
   float u=phase/duty;x=Mathf.Lerp(reach,-reach,u);float strike=Mathf.Clamp01(1-u/.2f)*(1-run),push=Mathf.SmoothStep(0,1,(u-.55f)/.45f);
   roll=-20*strike+Mathf.Lerp(30,42,run)*push;y=.075f*push;
  }else{
   float u=(phase-duty)/(1-duty),s=Mathf.SmoothStep(0,1,u);x=Mathf.Lerp(-reach,reach,s);
   // il tallone sale presto, poi la gamba si distende in avanti
   float kick=Mathf.Sin(Mathf.PI*Mathf.Pow(u,.72f));y=.075f*(1-s)+kick*Mathf.Lerp(.07f,.27f,run)*shorten;roll=Mathf.Lerp(Mathf.Lerp(30,42,run),-20*(1-run),Mathf.SmoothStep(0,1,u*1.15f))+kick*Mathf.Lerp(4,26,run);
  }
  return Solve(x,Ankle+y*amount-(Hip+drop),roll*amount);
 }
 /// <summary>Due ossa: porta la caviglia nel punto dato, ginocchio in avanti.</summary>
 public static Vector3 Solve(float x,float y,float roll){
  float d=Mathf.Clamp(Mathf.Sqrt(x*x+y*y),.16f,Thigh+Shank-.0015f),aim=Mathf.Atan2(x,-y);
  float open=Mathf.Acos(Mathf.Clamp((Thigh*Thigh+d*d-Shank*Shank)/(2*Thigh*d),-1,1)),bend=Mathf.PI-Mathf.Acos(Mathf.Clamp((Thigh*Thigh+Shank*Shank-d*d)/(2*Thigh*Shank),-1,1));
  float hip=-(aim+open)*Mathf.Rad2Deg,knee=bend*Mathf.Rad2Deg;return new Vector3(hip,knee,roll-hip-knee);
 }
}
}
