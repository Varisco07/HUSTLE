using UnityEngine;
namespace Hustle {
/// <summary>La sigla: appena finito il logo di Unity, la città dall'alto e il titolo HUSTLE, poi il menu. Una volta per avvio, un tasto la salta.</summary>
public partial class Town {
 public const float Sigla=5.4f,SiglaOut=.7f;static bool signed;float sigla=-1;float[] siglaCull;
 void Sign(){
  if(signed)return;signed=true;sigla=0;siglaCull=player.eye.layerCullDistances;var far=(float[])siglaCull.Clone();far[1]=230;player.eye.layerCullDistances=far;
 }
 bool SiglaTick(float dt){
  if(sigla<0)return false;
  // finché c'è il logo di Unity davanti, il titolo aspetta
  bool open=Application.isEditor||UnityEngine.Rendering.SplashScreen.isFinished;if(open){if(sigla==0)Sound.Play("livello",.35f);sigla+=Mathf.Clamp(Time.unscaledDeltaTime,.001f,.05f);}
  var c=player.Read();if(sigla>.5f&&sigla<Sigla-SiglaOut&&(c.use||c.jump||c.escape||c.press))sigla=Sigla-SiglaOut;
  var eye=player.eye;if(sigla>=Sigla){sigla=-1;eye.layerCullDistances=siglaCull;eye.transform.rotation=Quaternion.Euler(4,lobbyPage==0?180:188,0);eye.fieldOfView=50;return false;}
  float u=sigla/Sigla;var p=Vector3.Lerp(new Vector3(-34,54,-58),FlyC,u*.55f);var q=Vector3.Lerp(LookA,LookB,.5f+u*.5f);
  weather.Apply(sim,dt);city.Lights(p,dt,sim);Sound.Song("tema");
  RenderSettings.fogStartDistance=Mathf.Max(RenderSettings.fogStartDistance,90);RenderSettings.fogEndDistance=Mathf.Max(RenderSettings.fogEndDistance,520);
  eye.transform.SetPositionAndRotation(p,Quaternion.LookRotation(q-p));eye.fieldOfView=54;return true;
 }
 void SiglaHud(){
  float gone=Mathf.Clamp01((sigla-Sigla+SiglaOut)/(SiglaOut*.8f));Headline(Mathf.Clamp01((sigla-.5f)/.8f)*(1-gone),sigla-.5f,Sigla);
  float fade=Mathf.Max(1-sigla*1.25f,gone);if(fade>0)Ui.Panel(0,0,Ui.W,Ui.H,new Color(.02f,.015f,.02f,Mathf.Clamp01(fade)),0);
 }
 /// <summary>Il titolo del gioco a tutto schermo con le tre strisce: lo stesso all'avvio e nel volo d'entrata.</summary>
 void Headline(float a,float since,float total){
  if(a<=0)return;int size=Mathf.RoundToInt(190*(1+.05f*since/total));float w=Ui.Measure("HUSTLE",size,true),y=Ui.H*.5f-size*.72f;
  Ui.Stamp(Ui.W/2-800,y,"HUSTLE",size,Ui.A(Ui.Ivory,a),TextAnchor.MiddleCenter,1600);float wide=w*Mathf.Clamp01((since-.5f)/.9f);if(wide>1)Ui.Stripes(Ui.W/2-w/2,y+size*1.16f,wide,9,a);
 }
}
/// <summary>Collaudo dell'avvio vero, menu compreso: -hustleAvvio fotografa i primi secondi, a volume basso, e chiude.</summary>
public class Avvio:MonoBehaviour {
 public static bool Enabled=>!Application.isEditor&&System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-hustleAvvio")>=0;
 [RuntimeInitializeOnLoadMethod] static void Boot(){if(Enabled)DontDestroyOnLoad(new GameObject("Avvio").AddComponent<Avvio>().gameObject);}
 System.Collections.IEnumerator Start(){
  string folder=System.IO.Path.GetFullPath(System.IO.Path.Combine(Application.dataPath,"../../../Logs/avvio"));System.IO.Directory.CreateDirectory(folder);foreach(var f in System.IO.Directory.GetFiles(folder,"*.png"))System.IO.File.Delete(f);
  for(int i=0;i<14;i++){yield return new WaitForSecondsRealtime(.7f);ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(folder,i.ToString("00")+(UnityEngine.Rendering.SplashScreen.isFinished?"":"-logo")+".png"));}
  yield return new WaitForSecondsRealtime(.5f);Debug.Log("AVVIO errori "+Diario.Count+" "+Diario.Text);Application.Quit();
 }
}
}
