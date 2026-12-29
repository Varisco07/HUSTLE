using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using System.IO;
using System.Linq;
using Hustle;
public static partial class StreetMaker {
 static Material Surface(string name,string hex,float strength,float tile=1,float grain=1){
  var mat=Paint(name,hex);
  string path="Assets/Art/Materials/"+name+"Grain.asset";
  if(File.Exists(path))return mat;
  const int N=512;
  var tex=new Texture2D(N,N,TextureFormat.RGBA32,true);
  var pixels=new Color32[N*N];var rng=new System.Random(170);
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){
   float x=i/60f,y=j*grain/60f;
   float n=.46f*Mathf.PerlinNoise(x,y)+.24f*Mathf.PerlinNoise(x*6,y*6)+.30f*(float)rng.NextDouble();
   byte v=(byte)Mathf.Clamp(253-(1-n)*strength,0,255);
   pixels[j*N+i]=new Color32(v,v,v,(byte)(45+180*n));
  }
  tex.SetPixels32(pixels);tex.Apply();AssetDatabase.CreateAsset(tex,path);
  mat.mainTexture=tex;mat.mainTextureScale=new Vector2(tile,tile);
  mat.SetFloat("_SmoothnessTextureChannel",1);mat.EnableKeyword("_SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A");
  mat.SetFloat("_Smoothness",name=="Tar"?.74f:.35f);EditorUtility.SetDirty(mat);return mat;
 }
 static Transform Piece(Transform parent,Vector3 position,Vector3 size,Material m){
  var obj=GameObject.CreatePrimitive(PrimitiveType.Cube);
  Object.DestroyImmediate(obj.GetComponent<Collider>());
  obj.name=m.name;obj.transform.SetParent(parent,false);obj.transform.localPosition=position;obj.transform.localScale=size;
  obj.GetComponent<Renderer>().sharedMaterial=m;return obj.transform;
 }
 static void Wire(Transform parent,Vector3 a,Vector3 b,float sag,float thickness,Material mat){
  var l=new GameObject("Cable").AddComponent<LineRenderer>();l.transform.SetParent(parent,false);
  l.useWorldSpace=false;l.positionCount=17;l.widthMultiplier=thickness;l.sharedMaterial=mat;
  for(int j=0;j<=16;j++){float t=j/16f;l.SetPosition(j,Vector3.Lerp(a,b,t)-Vector3.up*(sag*4*t*(1-t)));}
 }
 [MenuItem("HUSTLE/Apply 0.2 details")]
 public static void Detail(){
  var level=EditorSceneManager.OpenScene(scene);
  foreach(string key in new[]{"Head","Sleeve","Jeans","Jacket","Store","Cover","Bench","Parcel","Note"}){
   string path="Assets/Art/Prefabs/"+key+".prefab";
   if(!File.Exists(path))Prepare(key);
  }
  if(GameObject.Find("Market 02")){Refine();EditorSceneManager.SaveScene(level);return;}
  var root=new GameObject("Market 02").transform;
  var black=Paint("Iron","25262A");var cream=Paint("Bone","FFF1CB");
  var gold=Paint("Brass","EFAD46");var glow=Paint("Glow","FFB95B");
  var tar=Surface("Tar","63616A",157,5);
  tar.mainTextureScale=new Vector2(3,6.5f);
  GameObject.Find("Asfalto").GetComponent<Renderer>().sharedMaterial=tar;
  var wood=Surface("Walnut","B07448",118,2,12);
  Material[] paint={Surface("Sage","72928A",87),Surface("Ochre","D59C63",87),Surface("Rosso","AB6356",87),Surface("Slate","657689",87)};
  var stone=Surface("Stone","93918A",103,3);
  int i=0;
  string[] titles={"NÂ° 17","ROSA","PANINO","STUDIO 8","RAME","NOTTE","MERCATO","TERRA","VIA 6","ORO","FARO","LINO","CAFFE"};
  foreach(var t in level.GetRootGameObjects().Select(o=>o.transform).ToArray()){
   if(t.name.StartsWith("Walk")){var rr=t.GetComponent<Renderer>();rr.sharedMaterials=rr.sharedMaterials.Select(m=>m.name=="Steel"?stone:m).ToArray();}
   if(t.name.StartsWith("Table")){var rr=t.GetComponent<Renderer>();rr.sharedMaterials=rr.sharedMaterials.Select(m=>m.name=="Oak"?wood:m).ToArray();}
   if(!t.name.StartsWith("Front"))continue;
   var r=t.GetComponent<Renderer>();int n=i++;
   r.sharedMaterials=r.sharedMaterials.Select(m=>m.name switch {
    "Clay"=>paint[n%4],"Chili"=>n%3==0?black:n%3==1?paint[0]:m,"Glow"=>n%3==0?Paint("Glass","235263"):m,"Glass"=>n%5==1?glow:m,_=>m}).ToArray();
   if(n%3==0){var store=Put("Store",0,0,0);store.SetParent(t,false);}
   else{
    for(int j=0;j<3;j++){
     Piece(t,new Vector3(.94f,1.02f+j*.421f,.208f),new Vector3(2.06f,.034f,.064f),black);
     for(int k=0;k<8;k++)Piece(t,new Vector3(.08f+k*.245f,1.142f+j*.421f,.21f),new Vector3(.13f,.19f+.03f*(k%3),.071f),paint[(j+k+n)%4]);
    }
   }
   if(n%2==1){
    for(int j=-2;j<=2;j++)Piece(t,new Vector3(-1.2f+j*.31f,5.25f,.235f),new Vector3(.027f,2.38f,.04f),black);
   }
   Piece(t,new Vector3(0,7.15f,.14f),new Vector3(5,.1f,.14f),black);
   if(Mathf.Abs(t.position.x)<1&&t.position.z>11)continue;
   Piece(t,new Vector3(-1.33f,2.94f,.18f),new Vector3(1.95f,.48f,.12f),black);
   var sign=new GameObject("Lettering").AddComponent<TextMesh>();sign.transform.SetParent(t,false);
   sign.transform.localPosition=new Vector3(-1.33f,2.94f,.25f);sign.transform.localRotation=Quaternion.Euler(0,180,0);
   sign.text=titles[n%titles.Length];sign.color=n%2==0?new Color(1,.75f,.39f):new Color(.7f,.99f,.89f);
   sign.fontSize=72;sign.characterSize=.038f;sign.anchor=TextAnchor.MiddleCenter;
  }
  foreach(int side in new[]{-1,1}){
   var bench=Put("Bench",side*3.86f,.14f,-side*3,-90*side);bench.SetParent(root,true);
   Put("Parcel",side*3.83f,.14f,side*2.52f,-90*side).SetParent(root,true);
   Put("Cover",side*1.72f,0,side*2.9f).SetParent(root,true);
   for(int j=-5;j<=5;j++){
    Piece(root,new Vector3(side*3.065f,.003f,j*2),new Vector3(.071f,.004f,1.36f),gold);
    var paper=Piece(root,new Vector3(side*(2.45f+.45f*Mathf.Cos(j*32)),.007f,j*2.17f),new Vector3(.069f,.003f,.12f),stone);
    paper.Rotate(0,j*64,0);
   }
   for(int j=0;j<3;j++)Wire(root,new Vector3(-5,6.6f+j*.2f,side*6),new Vector3(5,6.3f,side*8+j*.41f),1.1f+j*.12f,.023f,black);
   var rng=new System.Random(38+side);
   for(int j=0;j<6;j++){
    Vector3 a=new Vector3(side*3,.004f,j*3-8);
    for(int k=0;k<9;k++){Vector3 b=a+new Vector3(-side*.177f,0,(float)rng.NextDouble()*.35f-.16f);
     Wire(root,a,b,0,.013f,black);a=b;}
   }
  }
  var s=Object.FindAnyObjectByType<Street>();
  var pivot=s.milo;pivot.GetComponent<Renderer>().enabled=false;
  Transform Part(string key,float x,float y){var part=Put(key,x,y,0);part.SetParent(pivot,false);return part;}
  Part("Head",0,1.455f);Part("Jacket",0,0);
  foreach(int side in new[]{-1,1}){
   Part("Jeans",side*.105f,.9f).name="Leg"+side;
   Part("Sleeve",side*.246f,1.32f).name="Arm"+side;
  }
  Put("Note",.559f,.782f,.173f,-19).name="Stake";
  foreach(var l in Object.FindObjectsByType<Light>()){
   if(l.type==LightType.Directional){l.transform.rotation=Quaternion.Euler(46,-32,0);l.color=new Color(.64f,.74f,1);l.intensity=1.38f;}
   else {l.intensity=9;l.range=8;}
  }
  var keyLight=new GameObject("Counter light").AddComponent<Light>();keyLight.transform.position=new Vector3(-.84f,2.45f,-.55f);
  keyLight.type=LightType.Point;keyLight.color=new Color(1,.79f,.58f);keyLight.range=4;keyLight.intensity=3.1f;keyLight.shadows=LightShadows.Soft;
  RenderSettings.ambientLight=new Color(.41f,.44f,.56f);
  s.player.eye.backgroundColor=new Color(.21f,.295f,.425f);
  Refine();EditorSceneManager.SaveScene(level);AssetDatabase.SaveAssets();
 }
 static void Refine(){
  var root=GameObject.Find("Market 02").transform;
  if(root.Find("Lanterns"))return;
  var lights=new GameObject("Lanterns").transform;lights.SetParent(root,false);
  var black=Paint("Iron","25262A");var brass=Paint("Brass","EFAD46");var glow=Paint("Glow","FFB95B");
  foreach(var sign in Object.FindObjectsByType<TextMesh>()){
   if(sign.name!="Lettering")continue;
   var t=sign.transform.parent;
   foreach(Transform child in t){
    var v=child.localPosition;
    if(Mathf.Abs(v.y-2.94f)<.01f&&child!=sign.transform)child.localPosition=new Vector3(0,3.38f,.288f);
    if(v.y>.94f&&v.y<2.43f&&v.z>.19f&&v.z<.23f)child.localPosition=new Vector3(-v.x,v.y,v.z);
   }
   sign.transform.localPosition=new Vector3(0,3.38f,.358f);
   sign.characterSize=.032f;
  }
  var head=Object.FindAnyObjectByType<Street>().milo.Find("Head").GetComponent<Renderer>();
  head.sharedMaterials=head.sharedMaterials.Select(m=>m.name=="Oak"?Paint("Knit","962416"):m).ToArray();
  for(int row=0;row<2;row++){
   float z=3.63f+row*5.2f;
   Vector3 a=new Vector3(-5,5.16f,z),b=new Vector3(5,5.52f,z+1);
   Wire(lights,a,b,1.05f,.023f,black);
   for(int j=1;j<12;j++){
    float t=j/12f;var pos=Vector3.Lerp(a,b,t)-Vector3.up*(1.05f*4*t*(1-t));
    Piece(lights,pos-Vector3.up*.053f,new Vector3(.048f,.117f,.048f),brass);
    var bulb=GameObject.CreatePrimitive(PrimitiveType.Sphere);
    Object.DestroyImmediate(bulb.GetComponent<Collider>());
    bulb.transform.SetParent(lights,false);bulb.transform.position=pos-Vector3.up*.136f;
    bulb.transform.localScale=new Vector3(.084f,.115f,.084f);
    bulb.GetComponent<Renderer>().sharedMaterial=glow;
   }
  }
 }
}