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
 [Test] public void AlPalaceSonoTuttiDiversi(){
  int n=Varieta.Troupe.Length,him=0;var seen=new System.Collections.Generic.HashSet<string>();for(int i=0;i<n;i++){var l=Varieta.Costume(i);Assert.IsTrue(seen.Add(l.Pack()));if(l.sex==0)him++;
   for(int k=0;k<i;k++){var q=Varieta.Costume(k);Assert.AreNotEqual(q.hair,l.hair);Assert.AreNotEqual(q.skin,l.skin);}}
  Assert.AreEqual(1,him);}
 [Test] public void DalleFinestreDelPalaceSiVedeLaCitta(){Assert.IsFalse(City.Walled(new Vector3(0,15,79),Vector3.back,out _));Assert.IsTrue(City.Walled(new Vector3(0,15,92),Vector3.back,out bool b));Assert.IsFalse(b);Assert.IsTrue(City.Walled(new Vector3(0,15,92),Vector3.forward,out b)&&b);Assert.IsFalse(City.Walled(new Vector3(0,5,60),Vector3.forward,out _));}
 [Test] public void GliArtistiStannoSulPalco(){
  for(int i=0;i<Varieta.Troupe.Length;i++){if(Varieta.Troupe[i].Podium>=0)continue;for(float b=0;b<160;b+=5){var p=Floor.Mark(i,b);Assert.IsTrue(Mathf.Abs(p.x)<4.2f&&p.y>-1&&p.y<1.9f||Mathf.Abs(p.x)<.9f&&p.y>-7.3f&&p.y<=-1,"fuori dal palco "+i);
   for(int k=0;k<i;k++)if(Varieta.Troupe[k].Podium<0)Assert.Greater(Vector2.Distance(p,Floor.Mark(k,b)),1.2f);}}}
 [Test] public void LaMongolfieraTornaDoveEraPartita(){var home=new Vector3(280,5.1f,24);Assert.Less(Vector3.Distance(Town.Aloft(home,0),home),.01f);Assert.Less(Vector3.Distance(Town.Aloft(home,78),home),.01f);Assert.Greater(Town.Aloft(home,39).y,40);}
 [Test] public void AlPalaceSiAccendeSoloIlPianoDoveSiE(){
  var up=new Vector3(3,15,90);Assert.IsTrue(City.Storey(up,13.34f));Assert.IsFalse(City.Storey(up,8.74f));Assert.IsFalse(City.Storey(up,4.14f));
  foreach(float lamp in new[]{16.14f})Assert.IsTrue(City.Storey(up,lamp-City.LampUp),"lampade spente in sala");
  var plan=Layout.Read();foreach(var l in plan.lights)if(Mathf.Abs(l.x)<15&&l.z>77&&l.z<101&&l.y>5&&l.y<18){float y=l.y-.8f-City.LampUp,floor=4.14f+4.6f*Mathf.Floor((y-4f)/4.6f);Assert.IsTrue(City.Storey(new Vector3(0,floor+1.65f,90),y));Assert.Less(y-floor,1.2f);}
  var stairs=new Vector3(-13,11,86);Assert.IsTrue(City.Storey(stairs,13.34f));Assert.IsTrue(City.Storey(stairs,8.74f));
  Assert.IsTrue(City.Storey(new Vector3(0,6,60),13.34f));for(float y=4.2f;y<17;y+=.3f)Assert.IsTrue(City.Storey(new Vector3(0,y+1.6f>17.9f?17.9f:y+1.6f,90),4.14f+4.6f*Mathf.Floor((y+1.6f-4.1f)/4.6f)));
 }
}
