using NUnit.Framework;
using UnityEngine;
namespace Hustle.Tests {
/// <summary>I piccioni stanno fuori, il vestito del Principale resta suo.</summary>
public class TettiTest {
 [Test] public void PigeonsNeverEnterABuilding(){
  var walls=new Tetti(Layout.Read());Assert.That(walls.Covers(new Vector3(7,4,81)),Is.True,"la sala del Palace");Assert.That(walls.Covers(new Vector3(0,4,77.4f)),Is.True,"la porta del Palace");
  var r=new System.Random(4);float R(float a,float b)=>a+(float)r.NextDouble()*(b-a);
  foreach(var home in Life.Flocks){
   Assert.That(walls.Blocked(home),Is.False,"stormo "+home);
   for(int i=0;i<60;i++){var p=home;float a=R(0,6.28f),v=R(2,4.4f);var speed=new Vector3(Mathf.Cos(a)*v,R(2.6f,3.8f),Mathf.Sin(a)*v);
    for(float t=12;t>0;t-=1/30f){if(t<3.2f)speed=Vector3.Lerp(speed,(home-p)*1.6f,2.5f/30);p=walls.Glide(p,ref speed,1/30f);Assert.That(walls.Blocked(p),Is.False,"da "+home+" a "+p);}}}
 }
 [Test] public void GullsCircleClearOfRoofsAndBridge(){
  var walls=new Tetti(Layout.Read());Assert.That(walls.Under(new Vector3(100,8,22)),Is.True,"il ponte");var r=new System.Random(31);
  for(int i=0;i<60;i++){var (c,radius,high)=walls.Loop((a,b)=>a+(float)r.NextDouble()*(b-a));Assert.That(high,Is.LessThan(30),"nessun giro libero");
   for(int k=0;k<720;k++){float a=k*Mathf.PI/360;var p=c+new Vector3(Mathf.Cos(a)*radius,high-1.6f,Mathf.Sin(a)*radius*.7f);Assert.That(walls.Under(p),Is.False,"giro "+c+" a "+p);}}
 }
 [Test] public void TheKingsClothesAreNotInAnyWardrobe(){
  foreach(var n in Town.Regalia){Assert.That(Resources.Load<GameObject>("City/Models/"+n),Is.Not.Null,n);Assert.That(Puppet.Source(n),Is.Null,n+" fra i pezzi del guardaroba");Assert.That(System.Array.IndexOf(Outfit.Caps,n),Is.LessThan(0));Assert.That(System.Array.IndexOf(Outfit.Badges,n),Is.LessThan(0));Assert.That(System.Array.IndexOf(Outfit.Tools,n),Is.LessThan(0));}
  var r=new System.Random(9);for(int i=0;i<400;i++)foreach(var b in Outfit.Kit(i%2==0?Look.Any(r):Look.Mine(r)))Assert.That(System.Array.IndexOf(Town.Regalia,b.key),Is.LessThan(0));
 }
}
}
