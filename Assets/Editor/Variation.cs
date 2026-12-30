using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.Collections.Generic;
using System.Linq;
public static partial class StreetMaker {
 static Mesh ClosedFront(Mesh source){
  const string path="Assets/Art/ClosedFront.asset";
  var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);var previous=mesh;
  mesh=Object.Instantiate(source);var v=mesh.vertices;int removed=0;
  for(int s=0;s<mesh.subMeshCount;s++){
   var old=mesh.GetTriangles(s);var keep=new List<int>();
   for(int i=0;i<old.Length;i+=3){
    var p=(v[old[i]]+v[old[i+1]]+v[old[i+2]])/3;
    if((v[old[i]]-p).sqrMagnitude<4 && (v[old[i+1]]-p).sqrMagnitude<4 && (v[old[i+2]]-p).sqrMagnitude<4 && p.x>.715f&&p.x<2.145f&&p.z>-.012f&&p.y<2.61f){removed++;continue;}
    keep.Add(old[i]);keep.Add(old[i+1]);keep.Add(old[i+2]);
   }
   mesh.SetTriangles(keep,s);
  }
  Debug.Log("Door triangles "+removed);if(removed<20)throw new System.Exception("Door bounds");
  if(previous){EditorUtility.CopySerialized(mesh,previous);EditorUtility.SetDirty(previous);return previous;}AssetDatabase.CreateAsset(mesh,path);return mesh;
 }
 static Mesh Patch(string name,int count,float rough,bool water){
  string path="Assets/Art/"+name+".asset";
  var mesh=new Mesh();var v=new List<Vector3>{Vector3.zero};var tris=new List<int>();var normals=new List<Vector3>{Vector3.up};
  for(int j=1;j<=4;j++)for(int i=0;i<count;i++){
   float a=i*2*Mathf.PI/count,x=Mathf.Cos(a),z=Mathf.Sin(a);
   float r=j*.125f*(1+rough*(.35f*Mathf.Sin(3*a)+.28f*Mathf.Cos(5*a)+.19f*Mathf.Sin(11*a)+.09f*Mathf.Sin(23*a)));
   var p=new Vector3(r*x,0,r*z);v.Add(p);
   normals.Add(water?new Vector3(.012f*Mathf.Sin(18*p.x+7*p.z),1,.018f*Mathf.Sin(49*p.z+6*p.x)).normalized:Vector3.up);
   int b=1+(j-1)*count+i,c=1+(j-1)*count+(i+1)%count;
   if(j==1)tris.AddRange(new[]{0,c,b});else tris.AddRange(new[]{b-count,c,b,b-count,c-count,c});
  }
  mesh.SetVertices(v);mesh.SetNormals(normals);mesh.SetUVs(0,v.Select(p=>new Vector2(p.x+.5f,p.z+.5f)).ToList());mesh.SetTriangles(tris,0);
  AssetDatabase.CreateAsset(mesh,path);return mesh;
 }
 static void Backing(){
  foreach(var filter in Object.FindObjectsByType<MeshFilter>()){
   if(!filter.name.StartsWith("Front")||filter.sharedMesh!=AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Art/ClosedFront.asset")||filter.transform.Find("Muratura"))continue;
   var wall=filter.GetComponent<Renderer>().sharedMaterials.First(m=>m.name=="Urban895F50"||m.name=="Urban918D84"||m.name=="UrbanA18B68"||m.name=="Urban958477");
   Piece(filter.transform,new Vector3(1.43f,1.31f,-.044f),new Vector3(1.48f,2.64f,.102f),wall).name="Muratura";
  }
 }
 [MenuItem("HUSTLE/Street variation")]
 public static void Variation(){
  var level=EditorSceneManager.OpenScene(scene);if(GameObject.Find("Tratti urbani")){ClosedFront(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Art/Prefabs/Front.prefab").GetComponent<MeshFilter>().sharedMesh);Backing();EditorSceneManager.SaveScene(level);AssetDatabase.SaveAssets();InspectCast.Check();return;}
  var root=new GameObject("Tratti urbani").transform;
  Material Tone(string h)=>Paint("Urban"+h,h);
  var dark=Tone("343639");var steel=Tone("515455");var frame=Tone("493C35");
  int index=0,trees=0;
  foreach(var r in Object.FindObjectsByType<MeshRenderer>().OrderBy(o=>o.transform.position.z).ThenBy(o=>o.transform.position.x).ToArray()){
   var t=r.transform;var p=t.position;
   if(t.name.StartsWith("Bench")&&p.x>0||t.name.StartsWith("Bin")&&p.x<0||t.name.StartsWith("Parcel")&&p.x>0){
    t.gameObject.SetActive(false);PrefabUtility.RecordPrefabInstancePropertyModifications(t.gameObject);continue;
   }
   if(t.name.StartsWith("Bin")&&p.x>0){t.position+=new Vector3(.11f,0,1.05f);t.Rotate(0,-7,0);PrefabUtility.RecordPrefabInstancePropertyModifications(t);}
   if(t.name.StartsWith("Walk")){
    var m=Tone(new[]{"827F7B","8C8780","858381","938E86"}[(int)Mathf.Abs(p.z+(p.x>0?1:0))%4]);
    m.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Materials/StoneGrain.asset");EditorUtility.SetDirty(m);
    r.sharedMaterials=r.sharedMaterials.Select(a=>a.name=="Stone"?m:Tone("80796E")).ToArray();PrefabUtility.RecordPrefabInstancePropertyModifications(r);
   }
   if(t.GetComponent<MeshFilter>().sharedMesh==AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Art/Crown.asset")){
    int k=trees++;t.localScale=Vector3.Scale(t.localScale,new Vector3(.89f+.08f*(k%4),.79f+.09f*(k%5),1.08f-.07f*(k%3)));
    t.Rotate(13*k,11*k,19*k);r.sharedMaterial=Tone(new[]{"485840","536046","414F3D","59644C"}[k%4]);
   }
   if(!t.name.StartsWith("Front"))continue;
   int style=new[]{0,2,1,0,3,4,0,1,2,0,4,3,0,1,0,2,1}[index++%17];if(style==0)continue;
   var filter=t.GetComponent<MeshFilter>();filter.sharedMesh=ClosedFront(filter.sharedMesh);PrefabUtility.RecordPrefabInstancePropertyModifications(filter);
   Transform Box(float x,float y,float z,float w,float h,float d,Material m)=>Piece(t,new Vector3(x,y,z),new Vector3(w,h,d),m);
   if(style==1){
    Box(1.43f,.45f,.019f,1.38f,.06f,.06f,steel);
    continue;
   }
   float height=style==2?1.52f:2.39f,mid=style==2?1.54f:1.26f;
   Box(1.43f,mid,.055f,1.44f,height,.12f,style==2?frame:dark);
   Box(1.43f,mid,.125f,1.31f,height-.13f,.043f,style==2?Tone("303A42"):steel);
   if(style==2){
    Box(1.43f,.77f,.14f,1.56f,.09f,.32f,frame);Box(1.43f,1.89f,.166f,1.31f,.052f,.05f,frame);
   }else if(style==3){
    for(int i=0;i<14;i++)Box(1.43f,.22f+i*.155f,.156f,1.31f,.018f,.025f,dark);
    Box(1.43f,.29f,.19f,.24f,.045f,.055f,dark);
   }else{
    Box(1.43f,mid,.16f,.028f,2.25f,.04f,dark);Box(1.54f,1.15f,.19f,.036f,.23f,.06f,dark);
    for(int i=0;i<4;i++)Box(1.09f,1.92f+i*.061f,.161f,.44f,.025f,.03f,dark);
   }
  }
  var meter=new GameObject("Contatore").transform;meter.SetParent(root,false);meter.position=new Vector3(-4.84f,1.26f,2.73f);meter.rotation=Quaternion.Euler(0,90,0);
  Piece(meter,Vector3.zero,new Vector3(.42f,.47f,.23f),steel);
  Piece(meter,new Vector3(0,.07f,.123f),new Vector3(.23f,.084f,.028f),dark);
  foreach(int i in new[]{-1,1}){Piece(meter,new Vector3(i*.131f,-.66f,0),new Vector3(.044f,.95f,.046f),steel);Piece(meter,new Vector3(i*.131f,-.35f,0),new Vector3(.074f,.09f,.074f),frame);}
  Piece(root,new Vector3(4.86f,1.39f,2.76f),new Vector3(.21f,.33f,.4f),Tone("594B42"));
  Piece(root,new Vector3(4.743f,1.46f,2.76f),new Vector3(.035f,.04f,.31f),dark);
  Piece(root,new Vector3(4.829f,1.57f,2.76f),new Vector3(.28f,.04f,.44f),steel);
  var water=GameObject.Find("Rione 03/Rain").transform;water.GetComponent<MeshFilter>().sharedMesh=Patch("Ripple",70,.62f,true);
  water.localScale=new Vector3(1.58f,1,.72f);
  var patch=Patch("Wear",38,.94f,false);
  void Mark(float x,float y,float z,float w,float d,float a,Material mat){
   var o=new GameObject("Usura",typeof(MeshFilter),typeof(MeshRenderer));o.transform.SetParent(root,false);
   o.GetComponent<MeshFilter>().sharedMesh=patch;var mr=o.GetComponent<MeshRenderer>();mr.sharedMaterial=mat;mr.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
   o.transform.position=new Vector3(x,y,z);o.transform.localScale=new Vector3(w,1,d);o.transform.rotation=Quaternion.Euler(0,a,0);
  }
  var tar=GameObject.Find("Asfalto").GetComponent<Renderer>().sharedMaterial;
  var faded=Tone("595861");faded.mainTexture=tar.mainTexture;faded.SetFloat("_Smoothness",.19f);EditorUtility.SetDirty(faded);
  Mark(-1.59f,.003f,1.09f,1.81f,.87f,0,faded);
  Mark(-2.39f,.005f,1.21f,.31f,.14f,25,water.GetComponent<Renderer>().sharedMaterial);
  Mark(1.85f,.003f,-.66f,.49f,1.26f,14,faded);Mark(-.65f,.003f,5.17f,1.24f,.46f,47,faded);
  Mark(2.42f,.003f,6.94f,.7f,1.93f,-7,faded);Mark(-2.1f,.003f,-5.7f,.32f,.92f,22,faded);
  Mark(-3.63f,.143f,1.34f,.58f,.24f,-28,Tone("80796E"));Mark(3.77f,.143f,-1.85f,.26f,.64f,12,Tone("817568"));
  Backing();EditorSceneManager.SaveScene(level);AssetDatabase.SaveAssets();Debug.Log("Street fronts "+index+" crowns "+trees);
 }
 public static void VariationBuild(){
  string dir="Builds/v0.3-Vicolo";System.IO.Directory.CreateDirectory(dir);
  var result=BuildPipeline.BuildPlayer(new[]{scene},dir+"/HUSTLE v0.3.exe",BuildTarget.StandaloneWindows64,BuildOptions.None);
  if(result.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)throw new System.Exception("Build failed");
  System.IO.File.Copy("Assets/Fonts/OFL-nunito.txt",dir+"/Nunito-LICENSE.txt",true);
 }
}



