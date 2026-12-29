using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Hustle;
using System.IO;
public static class InspectCast {
 public static void Check(){
  EditorSceneManager.OpenScene("Assets/Scenes/Prototype_Street.unity");
  var s=Object.FindAnyObjectByType<Street>();var cam=s.player.eye;
  s.Dress(Street.Outfit.Milo);s.milo.SetPositionAndRotation(new Vector3(0,0,.98f),Quaternion.Euler(0,180,0));
  var rt=RenderTexture.GetTemporary(1280,720,24);cam.targetTexture=rt;
  var image=new Texture2D(1280,720,TextureFormat.RGB24,false);
  void Shot(string name,Vector3 position,Quaternion look,float angle){
   cam.transform.SetPositionAndRotation(position,look);cam.fieldOfView=angle;cam.Render();
   var old=RenderTexture.active;RenderTexture.active=rt;
   image.ReadPixels(new Rect(0,0,1280,720),0,0);image.Apply();RenderTexture.active=old;
   File.WriteAllBytes("Logs/"+name+".png",image.EncodeToPNG());
  }
  Shot("StreetInspection",new Vector3(0,1.65f,-3),Quaternion.identity,60);
  Shot("TableInspection",new Vector3(0,1.41f,-1.16f),Quaternion.Euler(10.5f,0,0),53);
  cam.targetTexture=null;RenderTexture.ReleaseTemporary(rt);Object.DestroyImmediate(image);
 }
}
