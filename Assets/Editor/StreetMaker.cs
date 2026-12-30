using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Hustle;
using System.IO;
using System.Linq;
public static partial class StreetMaker {
 const string scene="Assets/Scenes/Prototype_Street.unity";
 static Material Paint(string key,string hex){
  string path="Assets/Art/Materials/"+key+".mat";
  Material m=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(m)return m;
  m=new Material(Shader.Find("Universal Render Pipeline/Lit"));
  ColorUtility.TryParseHtmlString("#"+hex,out Color color);m.color=color;
  m.SetFloat("_Smoothness",key=="Glass"?.8f:.28f);m.enableInstancing=true;
  if(key=="Glow"){m.EnableKeyword("_EMISSION");m.SetColor("_EmissionColor",color*2);}
  AssetDatabase.CreateAsset(m,path);return m;
 }
 static void Prepare(string key){
  var src=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Art/Models/"+key+".fbx");
  var root=Object.Instantiate(src);root.name=key;
  foreach(var r in root.GetComponentsInChildren<MeshRenderer>()){
   r.sharedMaterials=r.sharedMaterials.Select(m=>{
    string id=m.name.Split('.')[0];
    string hex=id switch {
     "Iron"=>"25262A","Steel"=>"75756E","Oak"=>"974D2A","Scuff"=>"CC9558","Chili"=>"D43220","Brass"=>"EFAD46","Bone"=>"FFF1CB","Glass"=>"235263","Clay"=>"BB6852","Pine"=>"197267","Honey"=>"AF6742","Denim"=>"36465B","Glow"=>"FFB95B",_=>throw new System.Exception("Unknown material "+id)};
    return Paint(id,hex);
   }).ToArray();
  }
  var bounds=root.GetComponentInChildren<Renderer>().bounds;
  if(key=="Cup"&&Mathf.Abs(bounds.size.y-.132f)>.005f)throw new System.Exception("Cup scale/orientation");
  if(new[]{"Table","Cup","Front","Walk","Lamp","Bin","Milo","Bench","Parcel"}.Contains(key)){
   var c=root.AddComponent<BoxCollider>();c.center=bounds.center;c.size=bounds.size;
   if(key=="Cup"){root.AddComponent<Rigidbody>().isKinematic=true;c.isTrigger=true;}
  }
  PrefabUtility.SaveAsPrefabAsset(root,"Assets/Art/Prefabs/"+key+".prefab");Object.DestroyImmediate(root);
 }
 static Transform Put(string key,float x,float y,float z,float yaw=0){
  var t=((GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Art/Prefabs/"+key+".prefab"))).transform;
  t.SetPositionAndRotation(new Vector3(x,y,z),Quaternion.Euler(0,yaw,0));return t;
 }
 [MenuItem("HUSTLE/Generate Street")]
 public static void Generate(){
  foreach(string dir in new[]{"Materials","Prefabs"})Directory.CreateDirectory("Assets/Art/"+dir);
  AssetDatabase.Refresh();
  GraphicsSettings.defaultRenderPipeline=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset");
  var level=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  foreach(string n in new[]{"Table","Cup","Die","Front","Walk","Bin","Lamp","Milo"})Prepare(n);
  var road=GameObject.CreatePrimitive(PrimitiveType.Cube);road.name="Asfalto";
  road.transform.position=Vector3.down*.1f;road.transform.localScale=new Vector3(12,.2f,26);
  road.GetComponent<Renderer>().sharedMaterial=Paint("Asphalt","393B43");
  foreach(int i in new[]{-1,1}){
   for(int j=-2;j<=2;j++){
    Put("Front",i*5,0,j*5,-90*i);
    Put("Walk",i*4.15f,0,j*5,-90*i);
    if(j%2==0){
     Put("Lamp",i*3.54f,.14f,j*5);
     var lamp=new GameObject("Ambra").AddComponent<Light>();lamp.type=LightType.Point;
     lamp.transform.position=new Vector3(i*3.23f,3.54f,j*5);lamp.range=7;lamp.intensity=6;lamp.color=new Color(1,.58f,.29f);
    }
   }
   for(int j=-1;j<=1;j++)Put("Front",5*j,0,12*i,i==1?180:0);
   Put("Bin",i*3.9f,.14f,4*i,-90*i);
  }
  var sign=new GameObject("Insegna").AddComponent<TextMesh>();sign.text="LUCKY   07";sign.anchor=TextAnchor.MiddleCenter;sign.fontSize=96;sign.characterSize=.044f;
  sign.transform.SetPositionAndRotation(new Vector3(0,3.44f,11.65f),Quaternion.identity);
  var sun=new GameObject("Dusk").AddComponent<Light>();sun.type=LightType.Directional;sun.shadows=LightShadows.Soft;sun.intensity=1.1f;sun.color=new Color(.73f,.81f,1);sun.transform.rotation=Quaternion.Euler(48,-23,0);
  RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=new Color(.47f,.49f,.59f);
  var player=new GameObject("Spawn");player.layer=2;player.transform.position=new Vector3(0,.04f,-3);
  var walker=player.AddComponent<Walker>();player.GetComponent<CharacterController>().radius=.29f;
  var cam=new GameObject("Main Camera").AddComponent<Camera>();walker.eye=cam;cam.tag="MainCamera";cam.transform.SetParent(player.transform,false);cam.transform.localPosition=Vector3.up*1.65f;
  cam.nearClipPlane=.025f;cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=new Color(.24f,.28f,.42f);
  cam.gameObject.AddComponent<AudioListener>();cam.GetUniversalAdditionalCameraData().renderPostProcessing=true;
  cam.GetUniversalAdditionalCameraData().antialiasing=AntialiasingMode.FastApproximateAntialiasing;
  var game=Put("Table",0,0,0).gameObject.AddComponent<Street>();
  game.player=walker;game.milo=Put("Milo",1.9f,0,2,180);game.die=Put("Die",0,.781f,0);
  game.cups=new Transform[3];
  for(int i=0;i<3;i++){game.cups[i]=Put("Cup",.28f*(i-1),.781f,0);game.cups[i].name="Cup-"+i;}
  EditorSceneManager.SaveScene(level,scene);AssetDatabase.SaveAssets();
 }
 public static void Build(){
  // la versione sta in ProjectSettings: scriverla qui sporcherebbe il file a ogni build
  Directory.CreateDirectory("Builds/v0.4");
  var report=BuildPipeline.BuildPlayer(new[]{scene},"Builds/v0.4/HUSTLE v0.4.exe",BuildTarget.StandaloneWindows64,BuildOptions.None);
  File.WriteAllText("Builds/v0.4/steam_appid.txt","480");File.Copy("Packages/com.rlabrecque.steamworks.net/LICENSE.md","Builds/v0.4/Steamworks.NET-LICENSE.txt",true);
  File.Copy("Assets/Fonts/OFL-nunito.txt","Builds/v0.4/Nunito-LICENSE.txt",true);
  if(report.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)throw new System.Exception("Build failed");
 }
}
