using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>
/// L'aria della città: fumo dai comignoli mattina e sera, foglie d'autunno che girano col vento, schizzi dove cade la pioggia.
/// Solo decorazione, tutta attorno a chi guarda: nessuna collisione e niente da sincronizzare.
/// </summary>
public class Aria:MonoBehaviour {
 City city;Weather weather;Transform eye;ParticleSystem smoke;readonly ParticleSystem[] leaves=new ParticleSystem[4];ParticleSystem splash;Material soot;
 readonly List<Vector3> pots=new List<Vector3>();readonly List<Vector3> close=new List<Vector3>();float pickIn,leafIn,smokeIn,splashOwed;readonly System.Random r=new System.Random(3);
 /// <summary>Bocca del comignolo nel modello, misurata dai generatori (buildings.pitched).</summary>
 static readonly Dictionary<string,Vector3> Stacks=new Dictionary<string,Vector3>{{"House0",new Vector3(2.7f,18.9f,6.6f)},{"House2",new Vector3(2.43f,15.6f,6.6f)},{"House7",new Vector3(2.7f,16,7.26f)},{"House9",new Vector3(2.7f,18.9f,6.6f)},{"House10",new Vector3(2.16f,11.4f,5.28f)},{"House11",new Vector3(2.43f,11.4f,5.28f)},{"House12",new Vector3(2.16f,14.7f,5.28f)},
  {"Pizzeria",new Vector3(4.05f,15.85f,11.88f)},{"Osteria",new Vector3(2.16f,14.7f,5.28f)},{"Cafe",new Vector3(2.83f,15.6f,6.6f)}};
 float R(float a,float b)=>a+(float)r.NextDouble()*(b-a);
 public void Begin(City c,Weather w,Transform camera){
  city=c;weather=w;eye=camera;
  // non tutti hanno il camino acceso, ma pizzeria, osteria e caffè sempre
  int n=0;foreach(var i in c.plan.items)if(Stacks.TryGetValue(i.m,out var p)&&(!i.m.StartsWith("House")||n++%3!=1))pots.Add(new Vector3(i.x,i.y,i.z)+Quaternion.Euler(0,i.r,0)*p*i.s);
  var ball=GameObject.CreatePrimitive(PrimitiveType.Sphere);var round=ball.GetComponent<MeshFilter>().sharedMesh;Destroy(ball);
  soot=new Material(c.Mat("Cloud")){name="Fumo"};smoke=Make("Fumo",round,soot,160,-.012f);
  var grow=smoke.sizeOverLifetime;grow.enabled=true;grow.size=new ParticleSystem.MinMaxCurve(1,new AnimationCurve(new Keyframe(0,.25f),new Keyframe(.25f,.7f),new Keyframe(.7f,1),new Keyframe(1,0)));
  string[] tints={"Leaf5","Ocra","Corallo","Leaf3"};var leaf=Leaf();for(int i=0;i<4;i++){var m=new Material(c.Mat(i==0||i==3?"Ocra":tints[i])){name="Foglia"};if(i==0)m.SetColor("_BaseColor",new Color(.62f,.27f,.09f));if(i==3)m.SetColor("_BaseColor",new Color(.43f,.3f,.1f));if(m.HasProperty("_Cull"))m.SetFloat("_Cull",0);
   var s=leaves[i]=Make("Foglie",leaf,m,40,.035f);var spin=s.rotationOverLifetime;spin.enabled=true;spin.separateAxes=true;spin.x=new ParticleSystem.MinMaxCurve(-2.4f,2.4f);spin.y=new ParticleSystem.MinMaxCurve(-3,3);spin.z=new ParticleSystem.MinMaxCurve(-2.4f,2.4f);
   var noise=s.noise;noise.enabled=true;noise.strength=.55f;noise.frequency=.35f;noise.scrollSpeed=.3f;var z=s.sizeOverLifetime;z.enabled=true;z.size=new ParticleSystem.MinMaxCurve(1,new AnimationCurve(new Keyframe(0,0),new Keyframe(.08f,1),new Keyframe(.9f,1),new Keyframe(1,0)));}
  var water=new Material(c.Mat("Pane")){name="Schizzo"};water.SetColor("_BaseColor",new Color(.82f,.88f,.96f,.4f));splash=Make("Schizzi",round,water,260,0);var open=splash.sizeOverLifetime;open.enabled=true;open.size=new ParticleSystem.MinMaxCurve(1,new AnimationCurve(new Keyframe(0,.15f),new Keyframe(.6f,1),new Keyframe(1,0)));
 }
 ParticleSystem Make(string name,Mesh shape,Material look,int most,float fall){
  var o=new GameObject(name);o.transform.SetParent(transform,false);var s=o.AddComponent<ParticleSystem>();s.Stop();var m=s.main;m.playOnAwake=false;m.loop=true;m.maxParticles=most;m.gravityModifier=fall;m.simulationSpace=ParticleSystemSimulationSpace.World;m.startRotation3D=true;m.startSize3D=true;
  var e=s.emission;e.enabled=false;var sh=s.shape;sh.enabled=false;var q=o.GetComponent<ParticleSystemRenderer>();q.renderMode=ParticleSystemRenderMode.Mesh;q.mesh=shape;q.alignment=ParticleSystemRenderSpace.World;q.sharedMaterial=look;q.enableGPUInstancing=false;q.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;q.receiveShadows=false;s.Play();return s;
 }
 /// <summary>Una foglia a punta, appena piegata lungo il nervo, visibile dai due lati.</summary>
 static Mesh Leaf(){
  var v=new[]{new Vector3(0,0,-.5f),new Vector3(-.26f,.07f,-.1f),new Vector3(.26f,.07f,-.1f),new Vector3(0,0,-.05f),new Vector3(-.17f,.05f,.25f),new Vector3(.17f,.05f,.25f),new Vector3(0,.02f,.55f)};int[] t={0,1,3,0,3,2,1,4,3,3,5,2,4,6,3,3,6,5};
  var all=new List<Vector3>(v);all.AddRange(v);var n=new List<Vector3>();var tri=new List<int>(t);for(int i=0;i<t.Length;i+=3){tri.Add(t[i]+7);tri.Add(t[i+2]+7);tri.Add(t[i+1]+7);}for(int i=0;i<14;i++)n.Add(i<7?Vector3.up:Vector3.down);
  var m=new Mesh{name="Foglia"};m.SetVertices(all);m.SetNormals(n);m.SetUVs(0,all.ConvertAll(q=>new Vector2(q.x+.5f,q.z+.5f)));m.SetTriangles(tri,0);m.RecalculateBounds();return m;
 }
 public void Blow(Sim sim,bool inside,float dt){
  if(!city)return;var me=eye.position;float gust=.5f+.5f*Mathf.Sin(Time.time*.23f)*Mathf.Sin(Time.time*.071f+1);var wind=new Vector3(1.1f+1.5f*gust+weather.rain*1.6f,0,.35f*Mathf.Sin(Time.time*.11f));
  // ---------------------------------------------------------------- comignoli
  float hour=sim.Minute/60,warm=hour<10?1:hour<16?.35f:1;if((pickIn-=dt)<0){pickIn=1.5f;close.Clear();foreach(var p in pots)if((p-me).sqrMagnitude<90*90)close.Add(p);}
  if(close.Count>0&&(smokeIn-=dt)<0){smokeIn=.55f/Mathf.Min(8,close.Count)/warm;var p=close[r.Next(close.Count)];float s=R(1.1f,1.9f);smoke.Emit(new ParticleSystem.EmitParams{position=p+new Vector3(R(-.1f,.1f),0,R(-.1f,.1f)),velocity=new Vector3(wind.x*.55f+R(-.1f,.1f),R(.75f,1.15f),wind.z+R(-.12f,.12f)),startLifetime=R(4.2f,6.2f),startSize3D=new Vector3(s,s*.86f,s),rotation3D=new Vector3(0,R(0,360),0)},1);}
  var tint=city.Mat("Cloud");soot.SetColor("_BaseColor",tint.GetColor("_BaseColor")*.82f);soot.SetColor("_EmissionColor",tint.GetColor("_EmissionColor"));if(inside)return;
  // ---------------------------------------------------------------- foglie: nascono sopravvento, sempre nel campo di chi guarda
  float dry=1-Mathf.Clamp01(weather.rain*1.5f);if(dry>.1f&&(leafIn-=dt)<0){leafIn=R(.16f,.42f)/(.5f+gust)/dry;var ahead=eye.forward;ahead.y=0;ahead.Normalize();var at=me+ahead*R(3,17)+Vector3.Cross(Vector3.up,ahead)*R(-11,11)-wind.normalized*R(0,5)+Vector3.up*R(1.5f,6.5f);float s=R(.085f,.15f);
   leaves[r.Next(4)].Emit(new ParticleSystem.EmitParams{position=at,velocity=wind*R(.5f,.95f)+Vector3.down*R(.35f,.7f),startLifetime=R(4.5f,7.5f),startSize3D=Vector3.one*s,rotation3D=new Vector3(R(0,360),R(0,360),R(0,360))},1);}
  // ---------------------------------------------------------------- pioggia che batte a terra
  if(weather.rain>.1f){splashOwed+=weather.rain*95*dt;int n=Mathf.Min(6,(int)splashOwed);splashOwed-=(int)splashOwed;for(int i=0;i<n;i++){float a=R(0,6.283f),d=1+R(0,1)*R(0,1)*11;var p=me+new Vector3(Mathf.Cos(a)*d,0,Mathf.Sin(a)*d);if(!Physics.Raycast(p+Vector3.up*9,Vector3.down,out var hit,14,1,QueryTriggerInteraction.Ignore)){p.y=City.Ground(p.x,p.z);if(Mathf.Abs(p.y-me.y)>6)continue;}else p=hit.point;float s=R(.07f,.15f);
   splash.Emit(new ParticleSystem.EmitParams{position=p+Vector3.up*.012f,velocity=Vector3.zero,startLifetime=R(.16f,.28f),startSize3D=new Vector3(s,s*.16f,s)},1);}}
 }
}
}
