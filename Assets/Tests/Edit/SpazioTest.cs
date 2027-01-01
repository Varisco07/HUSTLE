using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
namespace Hustle.Tests {
/// <summary>Le persone non si attraversano: incontri di fronte, curiosi fermi, file e porte strette.</summary>
public class SpazioTest {
 static Spazio.Body Man(float x,float z,Vector3 head)=>new Spazio.Body{At=new Vector3(x,0,z),Head=head,Free=head!=Vector3.zero};
 /// <summary>Cammina verso la meta di ognuno e restituisce la distanza minima vista fra due persone.</summary>
 static float Run(List<Spazio.Body> l,Dictionary<Spazio.Body,Vector3> goals,float seconds){
  float least=99;const float dt=1/60f;
  for(float t=0;t<seconds;t+=dt){
   foreach(var q in goals){var d=q.Value-q.Key.At;d.y=0;if(d.magnitude<.15f){q.Key.Free=false;continue;}q.Key.Free=true;q.Key.Head=d.normalized;q.Key.At+=q.Key.Head*1.5f*dt;}
   Spazio.Step(l,dt);for(int i=0;i<l.Count;i++)for(int j=i+1;j<l.Count;j++)least=Mathf.Min(least,(l[i].At-l[j].At).magnitude);}
  return least;
 }
 [Test] public void TwoPeopleFaceToFaceStepAside(){
  var a=Man(-4,0,Vector3.right);var b=Man(4,0,Vector3.left);float least=Run(new List<Spazio.Body>{a,b},new Dictionary<Spazio.Body,Vector3>{{a,new Vector3(4,0,0)},{b,new Vector3(-4,0,0)}},9);
  Assert.That(least,Is.GreaterThan(.44f));Assert.That(a.At.x,Is.GreaterThan(3.7f));Assert.That(b.At.x,Is.LessThan(-3.7f));
 }
 [Test] public void PassersWalkAroundTheOnesWatching(){
  var l=new List<Spazio.Body>();foreach(float x in new[]{-1.2f,0,1.2f})l.Add(Man(x,0,Vector3.zero));var p=Man(-5,.05f,Vector3.right);l.Add(p);
  float least=Run(l,new Dictionary<Spazio.Body,Vector3>{{p,new Vector3(5,0,.05f)}},12);Assert.That(least,Is.GreaterThan(.44f));Assert.That(p.At.x,Is.GreaterThan(4.7f));foreach(var q in l)if(q!=p)Assert.That(q.At.z,Is.EqualTo(0));
 }
 [Test] public void NobodyStaysStuckForever(){
  // un muro di gente ferma: dopo un po' si passa comunque
  var l=new List<Spazio.Body>();for(int i=-12;i<=12;i++)l.Add(Man(i*.5f,0,Vector3.zero));var p=Man(.25f,-3,Vector3.forward);l.Add(p);Run(l,new Dictionary<Spazio.Body,Vector3>{{p,new Vector3(.25f,0,3)}},20);Assert.That(p.At.z,Is.GreaterThan(2.7f));
 }
 [Test] public void DifferentFloorsDoNotTouch()=>Assert.That(Spazio.Push(Vector3.zero,Vector3.forward,new Vector3(0,4.6f,.1f),Spazio.Gap),Is.EqualTo(Vector3.zero));
}
}
