using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.Collections.Generic;
using System.Linq;
public static partial class StreetMaker {
 static Mesh EveningMesh(bool tree){
  string path="Assets/Art/"+(tree?"Crown":"Rain")+".asset";
  var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);if(mesh)return mesh;
  mesh=new Mesh();var vertices=new List<Vector3>();var rng=new System.Random(137);
  void Face(Vector3 a,Vector3 b,Vector3 c){vertices.Add(a);vertices.Add(b);vertices.Add(c);}
  int count=tree?8:42;
  Vector3[] last=null;
  for(int j=0;j<(tree?4:1);j++){
   var ring=new Vector3[count];
   for(int i=0;i<count;i++){
    float a=(i+j*.48f)*Mathf.PI*2/count;
    float r=tree?(j==0||j==3?.31f:.49f):.5f+.052f*Mathf.Sin(5*a)+.046f*Mathf.Cos(3*a);
    r*=.87f+.22f*(float)rng.NextDouble();
    ring[i]=new Vector3(r*Mathf.Cos(a),tree?-.396f+j*.264f+.082f*((float)rng.NextDouble()-.5f):0,r*Mathf.Sin(a));
   }
   for(int i=0;i<count;i++){
    int k=(i+1)%count;
    if(!tree)Face(Vector3.zero,ring[k],ring[i]);
    else if(j==0)Face(Vector3.down*.5f,ring[i],ring[k]);
    else{
     Face(last[i],ring[i],last[k]);Face(last[k],ring[i],ring[k]);
     if(j==3)Face(Vector3.up*.51f,ring[k],ring[i]);
    }
   }
   last=ring;
  }
  mesh.SetVertices(vertices);mesh.triangles=Enumerable.Range(0,vertices.Count).ToArray();mesh.RecalculateNormals();
  AssetDatabase.CreateAsset(mesh,path);return mesh;
 }
 [MenuItem("HUSTLE/Evening")]
 public static void Evening(){
  var level=EditorSceneManager.OpenScene(scene);
  var root=GameObject.Find("Rione 03").transform;
  var walls=new[]{"895F50","918D84","A18B68","958477"};
  var frames=new[]{"343639","493C35","515455"};
  var glass=new[]{"303A42","40494D","394047"};
  Material Tone(string hex)=>Paint("Urban"+hex,hex);
  var dim=Tone("997958");dim.EnableKeyword("_EMISSION");dim.SetColor("_EmissionColor",new Color(.19f,.105f,.048f));EditorUtility.SetDirty(dim);
  var original=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Art/Prefabs/Front.prefab").GetComponent<Renderer>().sharedMaterials;
  int n=0;
  foreach(var r in Object.FindObjectsByType<MeshRenderer>().OrderBy(r=>r.transform.position.z).ThenBy(r=>r.transform.position.x)){
   var t=r.transform;
   if(r.sharedMaterial && (r.sharedMaterial.name=="Leaf"||r.sharedMaterial.name=="Canopy")){
    t.GetComponent<MeshFilter>().sharedMesh=EveningMesh(true);t.localRotation=Quaternion.Euler(7,t.position.y*149,11);continue;
   }
   if(!t.name.StartsWith("Front"))continue;
   int j=n++;var frame=Tone(frames[(j+j/4)%3]);var pane=Tone(glass[(j*2+j/3)%3]);
   var wall=Tone(walls[(j*3+j/5)%4]);
   wall.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Materials/TerraGrain.asset");wall.mainTextureScale=new Vector2(3,3);EditorUtility.SetDirty(wall);
   r.sharedMaterials=original.Select(m=>m.name switch{
    "Clay"=>wall,"Pine"=>frame,"Iron"=>Tone("343639"),"Steel"=>Tone("625E57"),
    "Glow"=>j%3==1?dim:pane,"Glass"=>pane,"Chili"=>Tone("514D48"),"Bone"=>Tone("796F60"),
    "Oak"=>Tone("675146"),"Scuff"=>Tone("817568"),_=>m}).ToArray();
   PrefabUtility.RecordPrefabInstancePropertyModifications(r);
   foreach(Transform child in t){
    var cr=child.GetComponent<Renderer>();if(!cr)continue;
    if(child.name=="Steel")cr.sharedMaterial=frame;
    if(child.name=="Glass"||child.name=="Glow")cr.sharedMaterial=child.name=="Glow"&&j%2==0?dim:pane;
    if(child.localPosition.y>8&&child.localScale.x>4.9f&&child.localScale.y>2)cr.sharedMaterial=wall;
   }
  }
  RenderSettings.ambientSkyColor=new Color(.53f,.62f,.76f);RenderSettings.ambientEquatorColor=new Color(.44f,.47f,.54f);
  RenderSettings.ambientGroundColor=new Color(.28f,.27f,.29f);
  RenderSettings.fog=true;RenderSettings.fogMode=FogMode.Linear;RenderSettings.fogStartDistance=8;RenderSettings.fogEndDistance=65;RenderSettings.fogColor=new Color(.46f,.49f,.54f);
  foreach(var l in Object.FindObjectsByType<Light>())if(l.name=="Ambra"){l.color=new Color(1,.66f,.39f);l.intensity=6.8f;l.range=l.transform.position.z>9?13f:8.5f;}
  if(!root.Find("Manifesto")){
   var paper=new GameObject("Manifesto").transform;paper.SetParent(root,false);paper.position=new Vector3(4.93f,1.63f,2.14f);paper.rotation=Quaternion.Euler(2,-90,0);
   Piece(paper,Vector3.zero,new Vector3(.49f,.72f,.009f),Tone("AC9D80"));
   var ink=Tone("675146");
   Piece(paper,new Vector3(0,.248f,.007f),new Vector3(.412f,.082f,.004f),ink);
   for(int i=0;i<6;i++)Piece(paper,new Vector3(-.03f*(i%2),-.09f-.035f*i,.007f),new Vector3(.39f-.06f*(i%2),.014f,.004f),ink);
   for(int i=-2;i<=2;i++){float h=.1f+.045f*((i+3)*3%4);Piece(paper,new Vector3(i*.077f,-.044f+h/2,.008f),new Vector3(.066f,h,.004f),Tone("625E57"));}
   var water=new GameObject("Rain",typeof(MeshFilter),typeof(MeshRenderer));water.transform.SetParent(root,false);
   water.transform.position=new Vector3(-1.14f,.008f,1.08f);water.transform.localScale=new Vector3(1.72f,1,.84f);
   water.GetComponent<MeshFilter>().sharedMesh=EveningMesh(false);
   var wet=Tone("282E36");wet.SetFloat("_Smoothness",.89f);wet.SetFloat("_Metallic",.23f);EditorUtility.SetDirty(wet);
   water.GetComponent<Renderer>().sharedMaterial=wet;water.GetComponent<Renderer>().shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
  }
  root.Find("Manifesto").position=new Vector3(4.94f,1.56f,7.29f);
  root.Find("Manifesto").localScale=new Vector3(.69f,.83f,1);
  root.Find("Rain").position=new Vector3(-1.55f,.008f,1.09f);
  EditorSceneManager.SaveScene(level);AssetDatabase.SaveAssets();
 }
 public static void EveningCheck(){Evening();InspectCast.Check();}
}

