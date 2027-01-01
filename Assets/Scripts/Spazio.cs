using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Spazio fra le persone: chi cammina gira attorno agli altri, nessuno passa attraverso nessuno. Solo conti, niente scena.</summary>
public static class Spazio {
 /// <summary>Distanza fra i centri di due persone in piedi, e quella ridotta per chi si sta sedendo accanto a un altro.</summary>
 public const float Gap=.58f,Tight=.44f;
 public sealed class Body {
  public Vector3 At,Head;
  /// <summary>Free: sta camminando e si può spostare. Close: è quasi arrivato al suo posto.</summary>
  public bool Free,Close;public float Jam,Pass;public Transform T;
 }
 /// <summary>Di quanto si sposta chi cammina per non entrare in un altro: via da lui e, se ce l'ha davanti, anche di lato.</summary>
 public static Vector3 Push(Vector3 me,Vector3 head,Vector3 other,float gap){
  var o=me-other;if(Mathf.Abs(o.y)>1.2f)return Vector3.zero;o.y=0;head.y=0;float d=o.magnitude;if(d>=gap)return Vector3.zero;
  if(head.sqrMagnitude<1e-4f)head=Vector3.forward;head.Normalize();var right=Vector3.Cross(Vector3.up,head);var away=d>.01f?o/d:right;float k=gap-d;
  var push=away*k;if(Vector3.Dot(head,away)<-.2f)push+=right*(Vector3.Dot(away,right)>=-.02f?1:-1)*k*1.2f;return push;
 }
 static readonly List<Vector3> shift=new List<Vector3>();
 /// <summary>Un passo: sposta solo chi cammina. Chi resta bloccato troppo a lungo (porta stretta, angolo) passa comunque, e il gioco non si ferma.</summary>
 public static void Step(List<Body> all,float dt){
  shift.Clear();
  for(int i=0;i<all.Count;i++){
   var a=all[i];var sum=Vector3.zero;if(!a.Free){shift.Add(sum);continue;}if(a.Pass>0){a.Pass-=dt;shift.Add(sum);continue;}
   for(int j=0;j<all.Count;j++){if(i==j)continue;var b=all[j];float dx=a.At.x-b.At.x,dz=a.At.z-b.At.z;if(dx*dx+dz*dz>Gap*Gap)continue;var other=dx*dx+dz*dz<1e-4f?b.At+new Vector3(.03f*(j>i?1:-1),0,.02f*(j>i?1:-1)):b.At;var p=Push(a.At,a.Head,other,a.Close||b.Close?Tight:Gap);sum+=b.Free&&b.Pass<=0?p*.6f:p;}
   float most=2.6f*dt;if(sum.sqrMagnitude>most*most)sum=sum.normalized*most;shift.Add(sum);
   bool held=Vector3.Dot(sum,a.Head)<-.3f*sum.magnitude&&sum.sqrMagnitude>1e-8f;a.Jam=Mathf.Max(0,a.Jam+(held?dt:-dt*.5f));if(a.Jam>3.5f){a.Jam=0;a.Pass=1.1f;}
  }
  for(int i=0;i<all.Count;i++)all[i].At+=shift[i];
 }
}
}
