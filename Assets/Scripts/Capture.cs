using UnityEngine;
using System.Collections;
using System.IO;
namespace Hustle {
public class Capture:MonoBehaviour {
 public static bool Enabled=>!Application.isEditor&&System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-hustleQA")>=0;
 [RuntimeInitializeOnLoadMethod]
 static void Boot(){
  if(Enabled)
   new GameObject("Capture").AddComponent<Capture>();
 }
 IEnumerator Start(){
  Application.runInBackground=true;QualitySettings.vSyncCount=0;Application.targetFrameRate=-1;
  string folder=Path.GetFullPath(Path.Combine(Application.dataPath,"../../../Logs/v03/"+Screen.width));
  Directory.CreateDirectory(folder);
  IEnumerator Shot(string name){
   yield return new WaitForSecondsRealtime(.18f);
   ScreenCapture.CaptureScreenshot(Path.Combine(folder,name+".png"));
   yield return new WaitForSecondsRealtime(.25f);
  }
  yield return null;
  var s=Object.FindAnyObjectByType<Street>();var player=s.player;
  Controls input=default;player.Read=()=>input;
  player.transform.rotation=Quaternion.identity;
  yield return new WaitForSeconds(2);
  yield return Shot("01-Tutorial");
  input.tutorial=true;yield return null;input=default;
  yield return Shot("02-Street");
  input.escape=true;yield return null;input=default;yield return Shot("10-Pause");
  s.menuPage=1;yield return Shot("11-Settings");
  int quality=QualitySettings.GetQualityLevel();
  if(QualitySettings.names.Length>=2){
   QualitySettings.SetQualityLevel(1-quality);yield return null;
   Debug.Log("HUSTLE SWITCH "+quality+" -> "+QualitySettings.GetQualityLevel());
   QualitySettings.SetQualityLevel(quality);yield return null;
  }
  s.menuPage=0;
  input.escape=true;yield return null;input=default;yield return new WaitForSeconds(.4f);
  var cam=player.eye.transform;
  player.seated=true;s.hideHud=true;
  cam.SetPositionAndRotation(new Vector3(-1,1.58f,1),Quaternion.Euler(-14,62,0));
  yield return Shot("03-Shops");
  yield return new WaitForSeconds(1);cam.position=new Vector3(-.2f,1.42f,.145f);cam.LookAt(s.milo.position+Vector3.up*1.59f);
  yield return Shot("04-Milo");
  cam.position=new Vector3(2.15f,1.08f,.025f);cam.LookAt(s.milo.position+Vector3.up*.964f);
  yield return new WaitForSeconds(.65f);
  foreach(Street.Outfit variant in System.Enum.GetValues(typeof(Street.Outfit))){
   s.Dress(variant);yield return Shot("12-"+variant);
  }
  s.Dress(Street.Outfit.Milo);
  cam.position=new Vector3(-.69f,1.23f,-.89f);cam.LookAt(new Vector3(0,.82f,0));
  yield return Shot("05-Table");
  cam.localPosition=Vector3.up*1.65f;cam.localRotation=Quaternion.identity;player.seated=false;s.hideHud=false;
  input.move=Vector2.up;yield return new WaitForSeconds(.85f);input=default;yield return new WaitForSeconds(.3f);
  input.use=true;yield return null;input=default;yield return new WaitForSeconds(2);
  input.use=true;yield return null;input=default;
  yield return Shot("06-Reveal");yield return new WaitForSeconds(1);
  Vector2 Point(int i)=>player.eye.WorldToScreenPoint(s.cups[i].position+Vector3.up*.067f);
  input.pointer=Point(0);input.held=input.press=true;yield return null;input.press=false;
  input.lift=true;input.pointer=Point(2);yield return Shot("13-Grip");input.held=false;input.lift=false;
  yield return new WaitForSeconds(.7f);input=default;
  yield return Shot("07-Game");
  input.pulse=true;yield return null;input=default;yield return new WaitForSeconds(.29f);
  yield return Shot("08-Pulse");
  input.fire=true;yield return null;input=default;yield return new WaitForSeconds(.2f);
  input.jump=true;yield return null;input=default;yield return new WaitForSeconds(1.41f);
  Debug.Log("HUSTLE RESULT "+s.game.State+" moves "+s.game.Moves+" pot "+s.game.funds.Pot);
  yield return Shot("09-Result");
  input.use=true;yield return null;input=default;yield return new WaitForSeconds(2);
  int frame=Time.frameCount;float start=Time.realtimeSinceStartup;
  while(Time.realtimeSinceStartup-start<10){
   input.look.x=Mathf.Sin((Time.realtimeSinceStartup-start)*1.25f)*125*Time.deltaTime/player.sensitivity;
   input.move.y=Mathf.Sin((Time.realtimeSinceStartup-start)*2)*.34f;yield return null;
  }
  Debug.Log("HUSTLE QUALITY "+string.Join(",",QualitySettings.names)+" current "+QualitySettings.GetQualityLevel());
  Debug.Log("HUSTLE QA "+SystemInfo.graphicsDeviceName+" "+Screen.width+"x"+Screen.height+" street FPS "+(Time.frameCount-frame)/(Time.realtimeSinceStartup-start));
  Application.Quit();
 }
}
}
