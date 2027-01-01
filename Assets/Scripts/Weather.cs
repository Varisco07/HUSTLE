using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
namespace Hustle {
/// <summary>Sole, cielo, nuvole, pioggia, nebbia, fulmini e superfici bagnate.</summary>
public class Weather:MonoBehaviour {
 public enum Sky{Sereno,Nuvoloso,Pioggia,Temporale,Nebbia}
 public Sky sky;
 /// <summary>Cielo scelto a mano in modalità sviluppatore, -1 quello vero.</summary>
 public static int Force=-1;
 public float rain,cloud,fog,wet;
 bool painted;City city;Light sun;Material dome,drop;Transform cam;Transform[] clouds;float[] puffs;Transform shower;AudioSource sound,thunder;
 float flash,nextFlash=8,applied=-1;
 static readonly string[] soaked={"Asphalt","Paving","Cobble","Curb","Tar","Line","RoofTile","RoofSlate","Soil","Lot","Path"};
 readonly Dictionary<string,(Color color,float gloss)> dry=new Dictionary<string,(Color,float)>();
 readonly string[] glow={"Window","Bulb","NeonPink","NeonCyan","NeonGold","NeonGreen","NeonRed","HeadLamp"};
 readonly Dictionary<string,Color> emission=new Dictionary<string,Color>();
 public void Begin(City c,Light light,Transform eye){
  city=c;sun=light;cam=eye;
  var sky0=Resources.Load<Shader>("Cielo");if(sky0&&sky0.isSupported){dome=new Material(sky0){name="Cielo"};painted=true;RenderSettings.skybox=dome;}
  else if(RenderSettings.skybox){dome=new Material(RenderSettings.skybox);RenderSettings.skybox=dome;}
  RenderSettings.ambientMode=AmbientMode.Trilight;RenderSettings.fog=true;RenderSettings.fogMode=FogMode.Linear;
  foreach(var k in soaked){var m=c.Mat(k);dry[k]=(m.GetColor("_BaseColor"),m.GetFloat("_Smoothness"));}
  foreach(var k in glow)emission[k]=c.Mat(k).GetColor("_EmissionColor");
  var r=new System.Random(9);clouds=new Transform[22];puffs=new float[22];
  for(int i=0;i<clouds.Length;i++){
   clouds[i]=c.Spawn(new[]{"Cloud","CloudB","CloudC"}[i%3],transform,new Vector3(r.Next(-190,330),92+r.Next(52),r.Next(-190,240)),r.Next(-30,30),2.8f+(float)r.NextDouble()*2.6f).transform;
   puffs[i]=clouds[i].localScale.x;
   foreach(var q in clouds[i].GetComponentsInChildren<Renderer>())q.shadowCastingMode=ShadowCastingMode.Off;
  }
  // gocce: sottili prismi verticali in un volume che segue la camera
  var v=new List<Vector3>();var tri=new List<int>();var nrm=new List<Vector3>();
  for(int i=0;i<1500;i++){
   float x=(float)r.NextDouble()*26-13,y=(float)r.NextDouble()*12,z=(float)r.NextDouble()*26-13,h=.2f+(float)r.NextDouble()*.22f;if(x*x+z*z<6.2f)continue; // niente gocce addosso alla camera
   for(int k=0;k<3;k++){
    float a=k*2.094f,b=a+2.094f;const float w=.0042f;int n=v.Count;
    v.Add(new Vector3(x+w*Mathf.Cos(a),y,z+w*Mathf.Sin(a)));v.Add(new Vector3(x+w*Mathf.Cos(b),y,z+w*Mathf.Sin(b)));
    v.Add(new Vector3(x+w*Mathf.Cos(b)+.03f,y+h,z+w*Mathf.Sin(b)));v.Add(new Vector3(x+w*Mathf.Cos(a)+.03f,y+h,z+w*Mathf.Sin(a)));
    for(int q=0;q<4;q++)nrm.Add(Vector3.up);
    tri.AddRange(new[]{n,n+2,n+1,n,n+3,n+2});
   }
  }
  var mesh=new Mesh{name="Pioggia",indexFormat=IndexFormat.UInt32};mesh.SetVertices(v);mesh.SetNormals(nrm);mesh.SetTriangles(tri,0);mesh.bounds=new Bounds(Vector3.up*6,Vector3.one*40);
  shower=new GameObject("Pioggia",typeof(MeshFilter),typeof(MeshRenderer)).transform;shower.SetParent(transform,false);
  drop=new Material(c.Mat("Pane")){name="Goccia"};drop.SetColor("_BaseColor",new Color(.8f,.87f,.96f,.34f));drop.SetFloat("_Smoothness",.1f);
  for(int i=0;i<2;i++){
   var t=i==0?shower:Instantiate(shower,shower);if(i==1)t.localPosition=Vector3.up*12;
   t.GetComponent<MeshFilter>().sharedMesh=mesh;var mr=t.GetComponent<MeshRenderer>();mr.sharedMaterial=drop;mr.shadowCastingMode=ShadowCastingMode.Off;mr.receiveShadows=false;
  }
  sound=gameObject.AddComponent<AudioSource>();sound.loop=true;sound.clip=Noise("Pioggia",4,false);sound.volume=0;sound.Play();
  thunder=gameObject.AddComponent<AudioSource>();thunder.clip=Noise("Tuono",4,true);
 }
 static AudioClip Noise(string name,int seconds,bool rumble){
  var data=new float[22050*seconds];var r=new System.Random(4);float low=0,deep=0;
  for(int i=0;i<data.Length;i++){
   float n=(float)r.NextDouble()*2-1,t=i/22050f;low+=(n-low)*(rumble?.03f:.35f);deep+=(low-deep)*.05f;
   data[i]=rumble?(low*2.2f+deep*7)*Mathf.Exp(-t*1.15f)*Mathf.Clamp01(t*9)*(.7f+.3f*Mathf.Sin(t*17)):(n-low)*.16f+low*.12f;
  }
  if(!rumble)for(int i=0;i<2205;i++){float k=i/2205f;data[i]=data[i]*k+data[data.Length-2205+i]*(1-k);}
  var c=AudioClip.Create(name,rumble?data.Length:data.Length-2205,1,22050,false);
  if(!rumble)System.Array.Resize(ref data,data.Length-2205);c.SetData(data,0);return c;
 }
 /// <summary>Stesso tempo per tutti: dipende solo da giorno e ora.</summary>
 public static Sky At(int day,float minute){
  if(day==1&&minute<15*60)return Sky.Sereno;
  int slot=day*6+(int)(minute/240);double v=new System.Random(slot*7919+13).NextDouble();
  return v<.4?Sky.Sereno:v<.62?Sky.Nuvoloso:v<.8?Sky.Pioggia:v<.9?Sky.Temporale:Sky.Nebbia;
 }
 static Color Mix(Color a,Color b,Color c,float day,float dusk)=>Color.Lerp(Color.Lerp(a,b,day),c,dusk);
 public void Apply(Sim sim,float dt){
  sky=Force>=0?(Sky)Force:At(sim.Day,sim.Minute);
  bool wetting=sky==Sky.Pioggia||sky==Sky.Temporale;
  rain=Mathf.MoveTowards(rain,sky==Sky.Temporale?1:sky==Sky.Pioggia?.62f:0,dt*.12f);
  cloud=Mathf.MoveTowards(cloud,sky==Sky.Sereno?0:sky==Sky.Nuvoloso?.6f:sky==Sky.Nebbia?.7f:1,dt*.1f);
  fog=Mathf.MoveTowards(fog,sky==Sky.Nebbia?1:0,dt*.08f);
  wet=Mathf.MoveTowards(wet,wetting?1:0,dt*(wetting?.06f:.018f));
  float hour=sim.Minute/60,arc=(hour-6)/14*180; // alba alle 6, tramonto alle 20
  float height=Mathf.Sin(arc*Mathf.Deg2Rad);
  float day=Mathf.Clamp01(height*3.2f+.12f),dusk=Mathf.Clamp01(1-Mathf.Abs(height-.12f)*4.5f)*(1-cloud*.75f);
  bool dark=height<.07f;city.night=dark||cloud>.95f&&height<.3f;
  flash=Mathf.MoveTowards(flash,0,dt*4);
  if(sky==Sky.Temporale&&(nextFlash-=dt)<0){nextFlash=Random.Range(7f,19f);flash=1;thunder.volume=Sound.Effects;thunder.PlayDelayed(Random.Range(.4f,1.8f));}
  if(dark){sun.transform.rotation=Quaternion.Euler(48,140,0);sun.color=new Color(.55f,.68f,1);sun.intensity=.32f*(1-cloud*.6f)+flash*2.4f;}
  else{sun.transform.rotation=Quaternion.Euler(Mathf.Lerp(7,46,height),Mathf.Lerp(-70,110,arc/180),0);
   sun.color=Color.Lerp(new Color(1,.89f,.72f),new Color(1,.52f,.26f),dusk);sun.intensity=Mathf.Lerp(.4f,2.05f,Mathf.Clamp01(height*2.4f))*(1-cloud*.72f)+flash*2;}
  sun.shadowStrength=Mathf.Lerp(.86f,.35f,cloud);
  var grey=new Color(.44f,.48f,.53f)*(.16f+.84f*day);
  var top=Color.Lerp(Mix(new Color(.06f,.08f,.19f),new Color(.54f,.63f,.79f),new Color(.56f,.4f,.5f),day,dusk),grey,cloud*.7f);
  var mid=Color.Lerp(Mix(new Color(.075f,.075f,.15f),new Color(.6f,.59f,.58f),new Color(.6f,.38f,.32f),day,dusk),grey,cloud*.6f);
  RenderSettings.ambientSkyColor=top+Color.white*flash*.6f;RenderSettings.ambientEquatorColor=mid;RenderSettings.ambientGroundColor=mid*new Color(.5f,.44f,.4f);
  var air=Color.Lerp(Mix(new Color(.05f,.07f,.14f),new Color(.66f,.76f,.87f),new Color(.9f,.62f,.46f),day,dusk),grey*1.25f,Mathf.Max(cloud*.8f,fog));
  RenderSettings.fogColor=air;RenderSettings.fogStartDistance=Mathf.Lerp(Mathf.Lerp(55,25,rain),3,fog);RenderSettings.fogEndDistance=Mathf.Lerp(Mathf.Lerp(330,150,rain),46,fog);
  if(dome&&painted){
   float gloom=cloud*.75f,n=1-day;Color Sky3(Color night,Color noon,Color set){var c=Color.Lerp(Color.Lerp(night,noon,day),set,dusk);return Color.Lerp(c,grey*1.15f,gloom)+Color.white*flash*.5f;}
   dome.SetColor("_Top",Sky3(new Color(.012f,.018f,.062f),new Color(.13f,.33f,.6f),new Color(.2f,.13f,.3f)));dome.SetColor("_Mid",Sky3(new Color(.03f,.036f,.105f),new Color(.37f,.57f,.72f),new Color(.72f,.25f,.19f)));dome.SetColor("_Low",Color.Lerp(Sky3(new Color(.058f,.06f,.145f),new Color(.76f,.74f,.6f),new Color(.95f,.48f,.17f)),air,fog));
   dome.SetColor("_SunColor",sun.color);dome.SetVector("_SunDir",dark?Vector3.down:-sun.transform.forward);dome.SetFloat("_Dusk",dusk);dome.SetFloat("_Night",Mathf.Clamp01(1-day*1.6f));dome.SetFloat("_Cover",Mathf.Clamp01(cloud+fog));
  }else if(dome){
   dome.SetColor("_SkyTint",Color.Lerp(new Color(.47f,.5f,.56f),new Color(.6f,.6f,.6f),cloud));dome.SetFloat("_AtmosphereThickness",Mathf.Lerp(.85f,1.9f,dusk));
   dome.SetFloat("_Exposure",Mathf.Lerp(.12f,1.2f,day)*(1-cloud*.45f)+flash*.8f);
  }
  var puff=city.Mat("Cloud");puff.SetColor("_BaseColor",Color.Lerp(Color.white,new Color(.48f,.51f,.57f),cloud)*(.22f+.78f*day));puff.SetColor("_EmissionColor",air*.22f);
  // il vento le porta verso est; ai bordi del cielo nascono e svaniscono piano
  for(int i=0;i<clouds.Length;i++){var c=clouds[i];var p=c.localPosition;p.x+=dt*(4.2f+i%4*.9f+rain*5);if(p.x>390)p.x=-250;c.localPosition=p;c.localScale=Vector3.one*puffs[i]*Mathf.SmoothStep(.02f,1,Mathf.Min(p.x+250,390-p.x)/70);}
  if(Mathf.Abs(applied-wet)>.01f){applied=wet;foreach(var k in soaked){var m=city.Mat(k);var (color,gloss)=dry[k];m.SetColor("_BaseColor",color*Mathf.Lerp(1,.66f,wet)+new Color(0,0,0,1));m.SetFloat("_Smoothness",Mathf.Lerp(gloss,.5f,wet));if(m.HasProperty("_BumpScale"))m.SetFloat("_BumpScale",Mathf.Lerp(1,.35f,wet));}}
  float lit=city.night?1:Mathf.Lerp(.16f,.55f,1-day);
  foreach(var k in glow)city.Mat(k).SetColor("_EmissionColor",emission[k]*(k=="Window"?(city.night?3.4f:lit*lit*3):k=="Bulb"||k=="HeadLamp"?Mathf.Lerp(.12f,1.5f,lit):Mathf.Lerp(.7f,1.9f,lit)));
  // sotto un tetto o in caverna non piove
  bool cover=Physics.Raycast(cam.position,Vector3.up,24,1,QueryTriggerInteraction.Ignore);
  bool fall=rain>.02f&&!cover;if(shower.gameObject.activeSelf!=fall)shower.gameObject.SetActive(fall);
  if(fall)shower.position=new Vector3(cam.position.x,cam.position.y-7-Mathf.Repeat(Time.time*11,12),cam.position.z);
  sound.volume=rain*(cover?.13f:.42f);
 }
 void OnDestroy(){if(dome)Destroy(dome);if(drop)Destroy(drop);}
}
}
