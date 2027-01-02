using UnityEngine;
namespace Hustle {
/// <summary>La mongolfiera: si paga, si sale nella cesta e si fa il giro della valle dall'alto, poi torna al suo prato.</summary>
public partial class Town {
 const float Sail=78,Climb=10;Transform balloon;Vector3 berth;float sail=-1,burn;
 // il giro: sopra la collina, la baia, Borgo, il porto e ritorno; quote sopra ogni tetto
 static readonly Vector3[] tour={new Vector3(280,48,24),new Vector3(236,62,40),new Vector3(184,70,52),new Vector3(122,64,34),new Vector3(66,66,44),new Vector3(14,70,42),new Vector3(-18,66,8),new Vector3(20,62,-34),new Vector3(84,60,-22),new Vector3(148,62,-26),new Vector3(214,64,-30),new Vector3(262,58,-8)};
 /// <summary>Curva morbida che passa per tutte le tappe e si richiude.</summary>
 public static Vector3 Tour(float u){
  int n=tour.Length;float s=Mathf.Repeat(u,1)*n;int i=(int)s;float t=s-i;Vector3 a=tour[(i+n-1)%n],b=tour[i%n],c=tour[(i+1)%n],d=tour[(i+2)%n];
  return .5f*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*(t*t)+(3*b-a-3*c+d)*(t*t*t));
 }
 /// <summary>Dove sta la cesta dopo tanti secondi di volo.</summary>
 public static Vector3 Aloft(Vector3 home,float t){
  float up=Mathf.SmoothStep(0,1,t/Climb)*Mathf.SmoothStep(0,1,(Sail-t)/Climb),u=Mathf.SmoothStep(0,1,(t-Climb*.55f)/(Sail-Climb*1.1f));var p=Tour(u);
  return new Vector3(Mathf.Lerp(home.x,p.x,Mathf.Clamp01(up*1.4f-.4f)),Mathf.Lerp(home.y,p.y,up),Mathf.Lerp(home.z,p.z,Mathf.Clamp01(up*1.4f-.4f)));
 }
 public bool Sailing=>sail>=0;
 void Balloon(float dt){
  if(!balloon){if(!city.balloon)return;balloon=city.balloon;berth=balloon.position;}
  if(sail<0){if((balloon.position-Here).sqrMagnitude<160*160)balloon.rotation=Quaternion.Euler(1.1f*Mathf.Sin(Time.time*.7f),balloon.eulerAngles.y,1.3f*Mathf.Sin(Time.time*.53f));return;}
  sail+=dt;if(sail>=Sail){sail=-1;balloon.SetPositionAndRotation(berth,Quaternion.identity);return;}
  balloon.SetPositionAndRotation(Aloft(berth,sail),Quaternion.Euler(1.6f*Mathf.Sin(sail*.6f),sail*2.2f,1.8f*Mathf.Sin(sail*.47f)));
  if((burn-=dt)<0){burn=sail<Climb?1.6f:7;Sound.At("soffio",balloon.position+Vector3.up*2,player.eye.transform.position,.5f,40);}
 }
 /// <summary>Si parte: la vede volare anche chi è rimasto a terra.</summary>
 void Launch1(){sail=0;burn=0;coop.Cast("m,");Hold(()=>balloon.position+balloon.up*1.95f,180,Sail-.4f);perchPitch=12;Tell("Si sale. E per scendere subito");}
 void Cast0(){if(balloon&&sail<0){sail=0;burn=0;}}
}
}
