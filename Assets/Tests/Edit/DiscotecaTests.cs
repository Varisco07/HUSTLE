using Hustle;
using NUnit.Framework;
using UnityEngine;
public class DiscotecaTests {
 [Test] public void BarreSempreDentroIlPannello(){for(int i=0;i<10;i++)for(float b=0;b<64;b+=.07f){float h=Discoteca.Height(i,b);Assert.GreaterOrEqual(h,.08f);Assert.LessOrEqual(h,1);}}
 [Test] public void IRiflessiToccanoLaParete(){
  var low=new Vector3(-5,0,-3);var high=new Vector3(14,4.5f,4.5f);var from=new Vector3(0,3,.2f);var r=new System.Random(3);
  for(int i=0;i<300;i++){var d=new Vector3((float)r.NextDouble()-.5f,(float)r.NextDouble()-.5f,(float)r.NextDouble()-.5f).normalized;var p=Discoteca.Strike(from,d,low,high,out int w);
   for(int k=0;k<3;k++){Assert.GreaterOrEqual(p[k],low[k]-.001f);Assert.LessOrEqual(p[k],high[k]+.001f);}Assert.Less(Mathf.Min(Mathf.Abs(p[w]-low[w]),Mathf.Abs(p[w]-high[w])),.001f);}
 }
 [Test] public void LaSeraLaPistaEPiuPiena(){Assert.Greater(Floor.Crowded(22*60),Floor.Crowded(18*60));Assert.Greater(Floor.Crowded(18*60),Floor.Crowded(12*60));Assert.Greater(Floor.Crowded(6*60),0);}
 [Test] public void LaBallerinaHaVitaFianchiEBusto(){
  float W(float y)=>Puppet.Star(new Vector3(.24f,y,0),false).x;Assert.Less(W(.87f),W(.99f)*.95f);Assert.Less(W(.87f),W(.66f)*.8f);
  float front=Puppet.Star(new Vector3(.085f,.99f,.17f),false).z,belly=Puppet.Star(new Vector3(.085f,.87f,.17f),false).z;Assert.Greater(front,belly);
  Assert.Greater(Puppet.Star(new Vector3(.1f,.3f,0),true).y,Puppet.Knee+.03f);
  var l=Look.Role("Cubista",new System.Random(1));Assert.IsTrue(Outfit.Star(l));Assert.IsFalse(Outfit.Star(Look.Role("Cubista2",new System.Random(1))));}
}
