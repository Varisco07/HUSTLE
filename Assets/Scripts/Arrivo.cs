using UnityEngine;
namespace Hustle {
/// <summary>L'entrata in partita: la città dall'alto che si allontana, il titolo nel mezzo, poi giù verso la grotta e dentro gli occhi del personaggio.</summary>
public partial class Town {
 /// <summary>Durata del volo, quando entra e quando esce il titolo, durata del tuffo finale.</summary>
 public const float Flight=8.6f,TitleIn=2.6f,TitleOut=7.9f,Dive=1.7f,Wake=.9f;
 float arrival=-1;bool arrivalNew;float[] keptCull;
 public bool Arriving=>arrival>=0;
 static readonly Vector3 FlyA=new Vector3(6,15,13),FlyB=new Vector3(-26,46,-44),FlyC=new Vector3(-62,88,-112),LookA=new Vector3(18,5,44),LookB=new Vector3(66,4,34),Mouth=new Vector3(0,2.1f,-38.6f);
 void FlyIn(bool test=false){
  if(!test&&(SkipLobby||Capture.Enabled))return;arrival=0;arrivalNew=introAge>=0;introAge=-1;player.busy=player.gazing=true;
  keptCull=player.eye.layerCullDistances;var far=(float[])keptCull.Clone();far[1]=230;player.eye.layerCullDistances=far;Sound.Play("livello",.35f);
 }
 static float Ease(float t){t=Mathf.Clamp01(t);return t*t*t*(t*(t*6-15)+10);}
 /// <summary>Il mondo intanto vive; da soli però l'orologio aspetta che si arrivi.</summary>
 bool ArrivalTick(Controls input){
  if(arrival<0)return false;arrival+=Mathf.Min(Time.unscaledDeltaTime,.05f);
  // un tasto qualunque salta il volo, mai il rientro negli occhi
  if(arrival>.6f&&arrival<Flight&&(input.use||input.jump||input.escape||input.press))arrival=Flight+Dive*.45f;
  if(arrival<Flight+Dive+Wake)return true;
  arrival=-1;player.gazing=false;player.busy=false;player.eye.layerCullDistances=keptCull;player.eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;
  if(arrivalNew){introAge=0;player.busy=true;}return true;
 }
 bool ArrivalView(){
  if(arrival<0)return false;var eye=player.eye;RenderSettings.fogStartDistance=Mathf.Max(RenderSettings.fogStartDistance,90);RenderSettings.fogEndDistance=Mathf.Max(RenderSettings.fogEndDistance,520);
  if(arrival>=Flight+Dive){eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);eye.transform.localPosition=Vector3.up*1.65f;eye.transform.localRotation=Quaternion.identity;return true;}
  // si allontana senza mai fermarsi: parte piano sopra la piazza e sale all'indietro
  float u=Mathf.Clamp01(arrival/Flight);u=Mathf.Lerp(u,Ease(u),.55f);Vector3 p=Vector3.Lerp(Vector3.Lerp(FlyA,FlyB,u),Vector3.Lerp(FlyB,FlyC,u),u),q=Vector3.Lerp(LookA,LookB,u);
  if(arrival>Flight){float d=(arrival-Flight)/Dive;d*=d;p=Vector3.Lerp(p,Mouth,d);q=Vector3.Lerp(q,new Vector3(0,1.5f,-50),Mathf.Clamp01(d*2.2f));}
  eye.transform.SetPositionAndRotation(p,Quaternion.LookRotation(q-p));eye.fieldOfView=Mathf.Lerp(46,58,u);return true;
 }
 void ArrivalHud(){
  float fade=Mathf.Max(1-arrival*1.1f,arrival<Flight+Dive?Mathf.Clamp01((arrival-Flight-Dive*.5f)/(Dive*.45f)):1-(arrival-Flight-Dive)/Wake);
  float a=Mathf.Clamp01((arrival-TitleIn)/1.1f)*Mathf.Clamp01((TitleOut+.7f-arrival)/.7f);
  if(a>0){
   int size=Mathf.RoundToInt(190*(1+.05f*(arrival-TitleIn)/Flight));float w=Ui.Measure("HUSTLE",size,true),y=Ui.H*.5f-size*.72f;
   Ui.Stamp(Ui.W/2-800,y,"HUSTLE",size,Ui.A(Ui.Ivory,a),TextAnchor.MiddleCenter,1600);float wide=w*Mathf.Clamp01((arrival-TitleIn-.5f)/.9f);Ui.Stripes(Ui.W/2-w/2,y+size*1.16f,wide,9,a);
  }
  if(arrival>1.6f&&arrival<Flight-.4f)Ui.Key(Ui.W-150,Ui.H-60,"E","Salta");
  if(fade>0)Ui.Panel(0,0,Ui.W,Ui.H,new Color(.02f,.015f,.02f,Mathf.Clamp01(fade)),0);
 }
}
}
