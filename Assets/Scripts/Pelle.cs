using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Il corpo in un pezzo solo: maniche, braccia e gambe si piegano come pelle invece di ruotare a pezzi rigidi, e le mani hanno cinque dita che si chiudono e si aprono.
/// I modelli sono quelli di sempre: qui ricevono i pesi sulle ossa, una volta sola, e poi li muove la scheda video.
/// </summary>
public partial class Puppet {
 /// <summary>Fra un osso e l'altro ce n'è uno che ruota della metà: la piega resta piena e non si strozza.</summary>
 public sealed class Chain {public Transform root,half0,bone0,half1,bone1;public Transform[] All=>new[]{root,half0,bone0,half1,bone1};}
 static readonly Dictionary<string,Mesh> skins1=new Dictionary<string,Mesh>();static readonly Bounds roomy=new Bounds(new Vector3(0,.9f,0),new Vector3(2.4f,2.4f,2.4f));
 readonly Chain[] chainArm=new Chain[2],chainLeg=new Chain[2];readonly SkinnedMeshRenderer[] palms=new SkinnedMeshRenderer[2];
 static Chain Link(Transform root,Transform a,Transform b){
  Transform Half(Transform bone,Transform parent){var t=new GameObject("Mezzo").transform;t.SetParent(parent,false);t.localPosition=bone.localPosition;return t;}
  return new Chain{root=root,bone0=a,bone1=b,half0=Half(a,root),half1=Half(b,a)};
 }
 static float Ramp(float v)=>Mathf.SmoothStep(0,1,Mathf.Clamp01(v));
 /// <summary>Quanto un punto segue ogni osso della catena, a seconda di dove si trova nella posa a riposo.</summary>
 public static BoneWeight Weigh(Vector3 p,bool arm){
  float a=arm?Ramp((1.215f-p.y)/.17f+(Mathf.Abs(p.x)-Shoulder.x)*1.6f):Ramp((Hip+.07f-p.y)/.17f),b=Ramp(((arm?Elbow:Knee)+(arm?.055f:.075f)-p.y)/(arm?.11f:.15f));
  // prima la giuntura alta, poi quella bassa: in ogni punto contano al massimo due ossa
  float t=b>0?b:a;int first=b>0?2:0;var w=new BoneWeight();
  if(t<.5f){w.boneIndex0=first;w.boneIndex1=first+1;w.weight1=t*2;w.weight0=1-w.weight1;}else{w.boneIndex0=first+1;w.boneIndex1=first+2;w.weight1=t*2-1;w.weight0=1-w.weight1;}
  return w;
 }
 /// <summary>Trasforma un pezzo rigido in pelle. Torna falso se il modello non si può leggere, e allora resta com'era.</summary>
 static bool Soften(Rig g,Transform piece,string key,int side,Chain chain,bool arm,List<Renderer> made){
  foreach(var f in piece.GetComponentsInChildren<MeshFilter>()){
   var old=f.GetComponent<MeshRenderer>();var src=f.sharedMesh;if(!old||!src||!src.isReadable)return false;var mats=old.sharedMaterials;var names=Source(key).GetComponent<Renderer>().sharedMaterials;
   string id=key+(side>0?"+":"-")+Mathf.RoundToInt(Mathf.Abs(piece.localScale.z)*100);var use=new List<int>();for(int i=0;i<src.subMeshCount&&i<names.Length;i++)if(names[i].name.Split('.')[0]!="Palm")use.Add(i);
   if(!skins1.TryGetValue(id,out var mesh)||!mesh){
    var to=g.body.worldToLocalMatrix*f.transform.localToWorldMatrix;bool flip=to.determinant<0;var v=src.vertices;var n=src.normals;var w=new BoneWeight[v.Length];
    for(int i=0;i<v.Length;i++){v[i]=to.MultiplyPoint3x4(v[i]);if(i<n.Length)n[i]=to.MultiplyVector(n[i]).normalized;w[i]=Weigh(v[i],arm);}
    mesh=new Mesh{name=id+" pelle"};mesh.vertices=v;mesh.normals=n;mesh.uv=src.uv;mesh.subMeshCount=use.Count;
    for(int k=0;k<use.Count;k++){var t=src.GetTriangles(use[k]);if(flip)for(int i=0;i<t.Length;i+=3){int q=t[i];t[i]=t[i+1];t[i+1]=q;}mesh.SetTriangles(t,k);}
    mesh.boneWeights=w;var bones=chain.All;var bind=new Matrix4x4[bones.Length];for(int i=0;i<bones.Length;i++)bind[i]=bones[i].worldToLocalMatrix*g.body.localToWorldMatrix;mesh.bindposes=bind;mesh.bounds=roomy;skins1[id]=mesh;
   }
   var o=new GameObject(key+" pelle");o.layer=1;o.transform.SetParent(g.body,false);var r=o.AddComponent<SkinnedMeshRenderer>();r.sharedMesh=mesh;r.bones=chain.All;r.rootBone=g.body;r.localBounds=roomy;r.quality=SkinQuality.Bone2;r.updateWhenOffscreen=false;
   var mine1=new Material[use.Count];for(int k=0;k<use.Count;k++)mine1[k]=mats[use[k]];r.sharedMaterials=mine1;made.Add(r);old.enabled=false;
  }
  foreach(Transform c in piece)c.gameObject.SetActive(false);return true;
 }
 // ---------------------------------------------------------------- le mani
 /// <summary>Forme della mano, nell'ordine del file: la prima è quella di base, le altre si miscelano.</summary>
 public const int Calm=0,Cupped=1,Pointing=2,Pinching=3,Gripping=4,Fisted=5,Pressing=6,Biting=7,Opened=8;
 static readonly Mesh[] handMesh=new Mesh[2];
 static Mesh HandMesh(int side){
  if(handMesh[side])return handMesh[side];var a=Resources.Load<TextAsset>("City/ManoGente");if(!a)return null;
  using var r=new System.IO.BinaryReader(new System.IO.MemoryStream(a.bytes));int n=r.ReadInt32(),k=r.ReadInt32(),s=r.ReadInt32();r.ReadInt32();float m=side==0?-1:1;
  var all=new Vector3[k][];for(int j=0;j<k;j++){all[j]=new Vector3[n];for(int i=0;i<n;i++)all[j][i]=new Vector3(r.ReadSingle()*m,r.ReadSingle()-Elbow,r.ReadSingle());}
  var t=new int[s];for(int i=0;i<s;i++)t[i]=r.ReadInt32();if(side==0)for(int i=0;i<s;i+=3){int q=t[i];t[i]=t[i+1];t[i+1]=q;}
  // le normali di ogni forma si ricavano una volta, poi si salva solo la differenza dalla prima
  var mesh=new Mesh{name="Mano "+side};var uv=new Vector2[n];for(int i=0;i<n;i++)uv[i]=new Vector2(all[0][i].y,all[0][i].z);var nor=new Vector3[k][];for(int j=0;j<k;j++){mesh.vertices=all[j];if(j==0)mesh.triangles=t;mesh.RecalculateNormals();nor[j]=mesh.normals;}
  mesh.vertices=all[0];mesh.normals=nor[0];mesh.uv=uv;for(int j=1;j<k;j++){var dv=new Vector3[n];var dn=new Vector3[n];for(int i=0;i<n;i++){dv[i]=all[j][i]-all[0][i];dn[i]=nor[j][i]-nor[0][i];}mesh.AddBlendShapeFrame("f"+j,100,dv,dn,null);}
  mesh.bounds=new Bounds(new Vector3(0,-.33f,0),new Vector3(.5f,.5f,.5f));return handMesh[side]=mesh;
 }
 static SkinnedMeshRenderer Palm(Rig g,Look l,int i){
  var mesh=HandMesh(i);if(!mesh)return null;var o=new GameObject("Mano");o.layer=1;o.transform.SetParent(g.elbows[i],false);if(l.sex==1)o.transform.localScale=new Vector3(.88f,1,.88f);var r=o.AddComponent<SkinnedMeshRenderer>();r.sharedMesh=mesh;r.localBounds=mesh.bounds;r.updateWhenOffscreen=false;r.sharedMaterial=Paint(Outfit.Dye("Palm",l),true);return r;
 }
 /// <summary>Forma imposta da fuori a una mano; meno uno lascia decidere alla posa.</summary>
 public readonly int[] fingers={-1,-1};readonly float[,] bend=new float[2,9];
 /// <summary>Che forma prende ogni mano, e quanto, in questo momento.</summary>
 int Shape1(int i,float t,out float much){
  much=1;if(fingers[i]>=0)return fingers[i];if(move.Stance>.3f)return Fisted;if(i==1&&(held||phoning))return Gripping;if(move.hold[i]>.5f)return Cupped;
  float beat=Mathf.Repeat(t*.55f+move.seed+i*.5f,1);
  switch(pose){
   case Motion.Pose.Deal:much=beat<.45f?1:.35f;return i==1?Pinching:Cupped;
   case Motion.Pose.Use:much=beat<.3f?1:.5f;return i==1?Pointing:Cupped;
   case Motion.Pose.Wave:return i==1?Opened:Calm;
   case Motion.Pose.Cheer:return beat<.5f?Fisted:Opened;
   case Motion.Pose.Dance:case Motion.Pose.Disco:case Motion.Pose.Show:much=.9f;return (int)(t*.5f+move.seed+i)%3==0?Opened:(int)(t*.5f+move.seed+i)%3==1?Fisted:Pointing;
   case Motion.Pose.Dj:much=beat<.5f?1:.4f;return Pressing;
   case Motion.Pose.Bar:return i==1?Gripping:Cupped;
   case Motion.Pose.Wheel:case Motion.Pose.Ride:case Motion.Pose.Drive:return Fisted;
   case Motion.Pose.Cross:return Fisted;
   case Motion.Pose.Stool:much=.35f+.3f*Mathf.Sin(t*1.7f+i*2+move.seed);return Cupped;
   case Motion.Pose.Host:much=.45f+.4f*Mathf.Sin(t*1.3f+i*1.9f+move.seed);return Opened;
  }
  // in cammino si chiudono un poco, da fermi si muovono appena
  much=Mathf.Clamp01(.18f+.16f*Mathf.Sin(t*.8f+i*2.3f+move.seed)+Mathf.Min(.45f,speed*.16f));return speed>3?Fisted:Cupped;
 }
 void Fingers(float dt){
  float k=1-Mathf.Exp(-11*dt),now=Time.time;
  for(int i=0;i<2;i++){var r=palms[i];if(!r)continue;int goal=Shape1(i,now,out float much);for(int s=1;s<9;s++){float to=s==goal?much:0,was=bend[i,s];if(Mathf.Abs(to-was)<.004f)continue;float v=bend[i,s]=Mathf.Lerp(was,to,k);r.SetBlendShapeWeight(s-1,v*100);}}
 }
 /// <summary>Le ossa di mezzo seguono le altre a metà angolo.</summary>
 void Halves(){for(int i=0;i<2;i++){Bow(chainArm[i]);Bow(chainLeg[i]);}}
 static void Bow(Chain c){if(c==null||!c.half0)return;c.half0.localRotation=Quaternion.Slerp(Quaternion.identity,c.bone0.localRotation,.5f);c.half1.localRotation=Quaternion.Slerp(Quaternion.identity,c.bone1.localRotation,.5f);}
}
}
