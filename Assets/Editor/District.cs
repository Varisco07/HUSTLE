using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Hustle;
using System.Linq;
public static partial class StreetMaker {
 [MenuItem("HUSTLE/District 0.3")]
 public static void District(){
  var level=EditorSceneManager.OpenScene(scene);
  var street=Object.FindAnyObjectByType<Street>();
  var cast=Resources.Load<GameObject>("Cast03");
  foreach(var r in cast.GetComponentsInChildren<Renderer>())Debug.Log("MODEL "+r.name+" "+r.bounds.ToString("F3")+" "+string.Join(",",r.sharedMaterials.Select(m=>m.name)));
  if(!cast.transform.Find("Face")||Mathf.Abs(cast.transform.Find("Face").GetComponent<Renderer>().bounds.center.y-1.62f)>.04f)throw new System.Exception("Cast scale");
  if(GameObject.Find("Rione 03"))return;
  var root=new GameObject("Rione 03").transform;
  Material iron=Paint("Iron","25262A"),glass=Paint("Glass","235263"),stone=Paint("Stone","93918A"),warm=Paint("Glow","FFB95B"),brick=Surface("Terra","996755",87,4);
  var road=GameObject.Find("Asfalto").GetComponent<Renderer>().sharedMaterial;
  road.SetFloat("_Smoothness",.22f);EditorUtility.SetDirty(road);
  foreach(var line in Object.FindObjectsByType<LineRenderer>())if(line.GetPosition(0).y<.1f)Object.DestroyImmediate(line.gameObject);
  foreach(var text in Object.FindObjectsByType<TextMesh>())Object.DestroyImmediate(text.gameObject);
  int n=0;
  foreach(var t in level.GetRootGameObjects().Select(o=>o.transform).Where(t=>t.name.StartsWith("Front"))){
   var p=t.position;
   if(p.z>11&&Mathf.Abs(p.x)<1){t.gameObject.SetActive(false);continue;}
   n++;
   foreach(Transform child in t){
    var a=child.localPosition;
    if(Mathf.Abs(a.y-3.38f)<.03f||a.y<2.5f&&a.z>.18f&&a.z<.24f)child.gameObject.SetActive(false);
   }
   t.localScale=new Vector3(1,.92f+(n*7%5)*.045f,1);
   if(n%4==1||n%4==2){
    Piece(t,new Vector3(0,8.94f,-.21f),new Vector3(5,2.8f,.42f),n%2==0?brick:stone);
    for(int i=-1;i<=1;i++){
     Piece(t,new Vector3(i*1.52f,8.94f,.03f),new Vector3(.94f,1.56f,.09f),iron);
     Piece(t,new Vector3(i*1.52f,8.94f,.088f),new Vector3(.81f,1.43f,.04f),i==1&&n%2==0?warm:glass);
     Piece(t,new Vector3(i*1.52f,8.94f,.12f),new Vector3(.045f,1.5f,.06f),iron);
    }
    Piece(t,new Vector3(0,10.36f,0),new Vector3(5,.16f,.6f),iron);
   }
   if(n%3==2){
    Piece(t,new Vector3(.93f,1.56f,.29f),new Vector3(2.42f,1.87f,.1f),Paint("Steel","75756E"));
    for(int j=0;j<12;j++)Piece(t,new Vector3(.93f,.74f+j*.148f,.346f),new Vector3(2.42f,.019f,.021f),iron);
   }
   if(n%3!=0){
    var r=t.GetComponent<Renderer>();
    r.sharedMaterials=r.sharedMaterials.Select(m=>m.name=="Bone"||m.name=="Chili"||m.name=="Iron"&&n%3==1?iron:m.name=="Glow"?glass:m).ToArray();
   }
  }
  Piece(root,new Vector3(0,-.11f,18),new Vector3(42,.2f,14),road);
  for(int j=-3;j<=3;j++){
   var far=Put("Front",j*5,0,22+Mathf.Abs(j%2)*.7f,180);far.SetParent(root,true);
   far.localScale=new Vector3(1,1.02f+.19f*((j+4)*3%5),1);
   Piece(root,new Vector3(j*5,4,26),new Vector3(5,10+(j+3)*1.3f,6),j%2==0?stone:brick);
  }
  var fence=Piece(root,new Vector3(0,.84f,12),new Vector3(5,.074f,.07f),iron);
  var barrier=root.gameObject.AddComponent<BoxCollider>();barrier.center=new Vector3(0,1.3f,12);barrier.size=new Vector3(5,2.6f,.14f);
  for(int j=-15;j<=15;j++)Piece(root,new Vector3(j*.16f,.48f,12),new Vector3(.026f,.96f,.03f),iron);
  for(int i=0;i<3;i++){
   Vector3 pos=new Vector3(i==0?-1.8f:i==1?3.7f:-3.8f,0,i==0?15:i==1?7:-7);
   Piece(root,pos+Vector3.up*1.55f,new Vector3(.17f,3.1f,.19f),Paint("Bark","54433B"));
   for(int j=0;j<5;j++){
    var o=GameObject.CreatePrimitive(PrimitiveType.Sphere);Object.DestroyImmediate(o.GetComponent<Collider>());
    o.transform.SetParent(root,false);o.transform.position=pos+new Vector3(.59f*Mathf.Sin(j*3),3+j*.26f,.58f*Mathf.Cos(j*2));o.transform.localScale=new Vector3(1.48f,1.67f,1.31f);
    o.GetComponent<Renderer>().sharedMaterial=j%2==0?Paint("Leaf","536348"):Paint("Canopy","394D40");
   }
  }
  var sky=new Material(Shader.Find("Skybox/Procedural"));sky.SetColor("_SkyTint",new Color(.49f,.52f,.59f));sky.SetFloat("_AtmosphereThickness",1.33f);sky.SetFloat("_Exposure",.89f);
  AssetDatabase.CreateAsset(sky,"Assets/Art/Materials/Dusk03.mat");RenderSettings.skybox=sky;
  street.player.eye.clearFlags=CameraClearFlags.Skybox;
  var sun=GameObject.Find("Dusk").GetComponent<Light>();RenderSettings.sun=sun;
  sun.transform.rotation=Quaternion.Euler(23,161,0);sun.color=new Color(1,.76f,.56f);sun.intensity=1.54f;
  RenderSettings.ambientMode=AmbientMode.Trilight;RenderSettings.ambientSkyColor=new Color(.64f,.69f,.8f);
  RenderSettings.ambientEquatorColor=new Color(.52f,.5f,.52f);RenderSettings.ambientGroundColor=new Color(.33f,.29f,.28f);
  foreach(var light in Object.FindObjectsByType<Light>())if(light.name=="Ambra"){light.intensity=5;light.shadows=LightShadows.None;}
  var volume=root.gameObject.AddComponent<Volume>();volume.isGlobal=true;volume.priority=5;
  var profile=ScriptableObject.CreateInstance<VolumeProfile>();AssetDatabase.CreateAsset(profile,"Assets/Settings/Dusk03.asset");
  var tone=profile.Add<Tonemapping>();tone.mode.Override(TonemappingMode.Neutral);AssetDatabase.AddObjectToAsset(tone,profile);
  var grade=profile.Add<ColorAdjustments>();grade.saturation.Override(-9);grade.contrast.Override(6);AssetDatabase.AddObjectToAsset(grade,profile);
  EditorUtility.SetDirty(profile);volume.sharedProfile=profile;
  foreach(var cup in street.cups){
   var r=cup.GetComponent<Renderer>();r.sharedMaterials=r.sharedMaterials.Select(m=>m.name=="Brass"?Paint("Cream","F4E7D5"):Paint("CupRed","BC332A")).ToArray();
   PrefabUtility.RecordPrefabInstancePropertyModifications(r);
  }
  foreach(var t in level.GetRootGameObjects().Select(o=>o.transform).Where(t=>t.name.StartsWith("Front")))PrefabUtility.RecordPrefabInstancePropertyModifications(t);
  EditorSceneManager.SaveScene(level);AssetDatabase.SaveAssets();
 }
}
