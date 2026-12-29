using UnityEngine;
using System.Collections;
using System.IO;
namespace Hustle {
public class Capture:MonoBehaviour {
 [RuntimeInitializeOnLoadMethod]
 static void Boot(){
  if(!Application.isEditor&&System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-hustleQA")>=0)
   new GameObject("Capture").AddComponent<Capture>();
 }
 IEnumerator Start(){
  Application.runInBackground=true;QualitySettings.vSyncCount=0;Application.targetFrameRate=-1;
  string folder=Path.GetFullPath(Path.Combine(Application.dataPath,"../../Logs"));
  Directory.CreateDirectory(folder);
  yield return new WaitForSecondsRealtime(3);
  ScreenCapture.CaptureScreenshot(Path.Combine(folder,"Street.png"));
  yield return new WaitForSecondsRealtime(1);
  var street=Object.FindAnyObjectByType<Street>();street.player.seated=true;street.game.Enter();
  yield return new WaitForSecondsRealtime(2);
  street.game.Accept();yield return new WaitForSecondsRealtime(.25f);
  ScreenCapture.CaptureScreenshot(Path.Combine(folder,"Table.png"));
  yield return new WaitForSecondsRealtime(2);
  int frame=Time.frameCount;float start=Time.realtimeSinceStartup;
  yield return new WaitForSecondsRealtime(10);
  Debug.Log("HUSTLE QA "+SystemInfo.graphicsDeviceName+" "+Screen.width+"x"+Screen.height+" table FPS "+(Time.frameCount-frame)/(Time.realtimeSinceStartup-start));
  Application.Quit();
 }
}
}
