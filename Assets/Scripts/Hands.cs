using UnityEngine;
namespace Hustle {
/// <summary>Coppia di mani del banco con pose miscelate. Condivisa dai due tavolini.</summary>
public class HandPair {
 public enum Grip{Rest,Cup,Point,Pinch,Hold}
 /// <summary>Inclinazione della presa: il bicchiere alla bocca si piega insieme alla mano.</summary>
 public float Tip;
 public readonly Transform[] hands=new Transform[2];
 readonly Transform[] sleeves=new Transform[2];
 readonly Mesh[] skins=new Mesh[2];readonly float[,] seen=new float[2,5];
 /// <summary>Punti della mano per ogni posa, letti una volta sola da Hand.bytes.</summary>
 static Vector3[][] shapes;static int[] skinTris,nailTris;static Vector3[] blend;
 static bool Load(){
  if(shapes!=null)return true;var a=Resources.Load<TextAsset>("City/Hand");if(!a)return false;
  using var r=new System.IO.BinaryReader(new System.IO.MemoryStream(a.bytes));int n=r.ReadInt32(),k=r.ReadInt32(),s=r.ReadInt32(),q=r.ReadInt32();var all=new Vector3[k][];for(int j=0;j<k;j++){all[j]=new Vector3[n];for(int i=0;i<n;i++)all[j][i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());}
  skinTris=new int[s];for(int i=0;i<s;i++)skinTris[i]=r.ReadInt32();nailTris=new int[q];for(int i=0;i<q;i++)nailTris[i]=r.ReadInt32();blend=new Vector3[n];shapes=all;return true;
 }
 void Shape(int i){
  bool same=true;for(int k=0;k<5;k++)if(Mathf.Abs(seen[i,k]-weights[i,k])>.004f)same=false;if(same||!skins[i])return;float sum=0;for(int k=0;k<5;k++){seen[i,k]=weights[i,k];sum+=Mathf.SmoothStep(0,1,weights[i,k]);}if(sum<=0)return;
  for(int v=0;v<blend.Length;v++)blend[v]=Vector3.zero;for(int k=0;k<5;k++){float w=Mathf.SmoothStep(0,1,weights[i,k])/sum;if(w<=0)continue;var from=shapes[k];for(int v=0;v<blend.Length;v++)blend[v]+=from[v]*w;}
  skins[i].vertices=blend;skins[i].RecalculateNormals();skins[i].RecalculateBounds();
 }
 readonly float[,] weights=new float[2,5];
 // punto fra pollice e indice, nello spazio della mano, che deve coincidere con la presa
 static readonly Vector3[] hold={Vector3.zero,new Vector3(0,-.047f,.079f),new Vector3(-.034f,-.004f,.172f),new Vector3(-.036f,-.046f,.108f),new Vector3(0,-.052f,.078f)};
 public HandPair(Transform parent,City city){
  for(int i=0;i<2;i++){
   hands[i]=new GameObject(i==0?"Mano sinistra":"Mano destra").transform;hands[i].SetParent(parent,false);
   if(Load()){
    skins[i]=new Mesh{name="Mano"};skins[i].MarkDynamic();skins[i].vertices=shapes[0];skins[i].subMeshCount=2;skins[i].SetTriangles(skinTris,0);skins[i].SetTriangles(nailTris,1);skins[i].RecalculateNormals();
    var o=new GameObject("Pelle").transform;o.SetParent(hands[i],false);o.localScale=new Vector3(i==0?-1.12f:1.12f,1.12f,1.12f);o.gameObject.AddComponent<MeshFilter>().sharedMesh=skins[i];o.gameObject.AddComponent<MeshRenderer>().sharedMaterials=new[]{city.Mat("Skin"),city.Mat("Nail")};
   }
   sleeves[i]=city.Spawn("Forearm",hands[i],Vector3.zero,0).transform;sleeves[i].localScale=Vector3.one*1.12f;
   weights[i,0]=1;hands[i].gameObject.SetActive(false);
  }
 }
 /// <summary>Pelle e manica del proprio omino.</summary>
 public void Tint(Color skin,Color cloth){for(int i=0;i<2;i++)foreach(var r in hands[i].GetComponentsInChildren<Renderer>(true)){var l=r.materials;foreach(var m in l){string n=m.name.Split(' ')[0];if(n=="Skin")m.SetColor("_BaseColor",skin);else if(n=="Nail")m.SetColor("_BaseColor",Color.Lerp(skin,new Color(1,.86f,.8f),.45f));else if(n=="Sleeve")m.SetColor("_BaseColor",cloth);}r.materials=l;}}
 public void Show(bool on){foreach(var h in hands)if(h.gameObject.activeSelf!=on)h.gameObject.SetActive(on);}
 /// <summary>Porta la presa sul punto, con l'avambraccio diretto verso la spalla fuori campo.</summary>
 public void Drive(int i,Vector3 target,Grip grip,Vector3 shoulder,float dt,float follow=18){
  int side=i*2-1;var h=hands[i];
  for(int k=0;k<5;k++)weights[i,k]=Mathf.MoveTowards(weights[i,k],k==(int)grip?1:0,dt*7);
  Shape(i);
  var forward=target-shoulder;
  float pitch=grip==Grip.Cup?21:grip==Grip.Pinch?24:grip==Grip.Point?20:8;
  float yaw=Mathf.Atan2(forward.x,forward.z)*Mathf.Rad2Deg*.55f;
  var look=Quaternion.Euler(pitch,yaw,side*(grip==Grip.Rest?-9:-4));
  // impugnatura: palmo di lato, pollice in alto, dita avvolte attorno al cilindro
  if(grip==Grip.Hold)look=Quaternion.Euler(Tip,0,0)*Quaternion.LookRotation(new Vector3(-.55f*side,.18f,.8f),new Vector3(.8f*side,.12f,.55f));
  var grab=hold[(int)grip]*1.12f;grab.x*=side;
  var wrist=target-look*grab;
  float t=1-Mathf.Exp(-follow*dt);
  h.localPosition=Vector3.Lerp(h.localPosition,wrist,t);h.localRotation=Quaternion.Slerp(h.localRotation,look,t);
  // la manica va dal polso alla spalla: il polso si piega, l'avambraccio resta basso e fuori campo
  var arm=h.localPosition-shoulder;
  if(arm.sqrMagnitude>.01f){sleeves[i].rotation=h.parent.rotation*Quaternion.LookRotation(arm,Vector3.up);sleeves[i].localScale=new Vector3(1.12f,1.12f,Mathf.Max(1.12f,arm.magnitude/.5f));}
 }
}
public partial class Street {
 readonly Transform[] notes=new Transform[10];
 HandPair pair;
 int heldCup=-1,gripSide;
 float scrape,snap=9;readonly Quaternion[] cupRest=new Quaternion[3];
 /// <summary>Fa partire lo scatto delle mani e l'onda sul tavolo.</summary>
 void Snap(bool caught){snap=0;if(town)town.life.Wave(cups[game.Die].position-Vector3.up*.02f,caught?new Color(1,.32f,.28f):new Color(.35f,1,.6f));}
 Vector3 lastCup;
 void SetTable(){
  if(town){pair=new HandPair(new GameObject("Mani").transform,town.city);pair.Tint(Look.Tone(Look.Skins[town.look.skin]),Look.Tone(Look.Tops[town.look.top]));}
  for(int c=0;c<3;c++)cupRest[c]=cups[c].localRotation;
  stake.position=Desk+new Vector3(-.535f,.782f,.116f);notes[0]=stake;
  for(int j=1;j<notes.Length;j++){
   var note=Instantiate(stake,stake.position+new Vector3(.003f*Mathf.Sin(j),.0082f*j,0),Quaternion.Euler(0,-19+j%3*3,0));
   note.SetParent(stake,true);notes[j]=note;
  }
 }
 void FollowHands(){
  for(int j=1;j<notes.Length;j++)notes[j].gameObject.SetActive(j*5<game.Stake);
  if(pair==null)return;
  bool show=player.seated&&!hideHud&&game.State>=Phase.PlaceBet&&game.State<=Phase.ReactToResult;
  pair.Show(show);if(!show)return;
  int a=drag>=0?drag:busy?heldCup:-1;
  // impulso: le dita si caricano, poi uno scatto fra i due bicchieri e un'onda sul tavolo
  snap+=Time.deltaTime;float kick=snap<.6f?snap/.6f:-1;
  for(int c=0;c<3;c++){float hop=kick>=0?Mathf.Sin(kick*Mathf.PI*5)*(1-kick)*9:armed>=0?Mathf.Sin(Time.time*46+c*2)*.7f:0;cups[c].localRotation=cupRest[c]*Quaternion.Euler(hop,0,hop*.7f);}
  bool reveal=game.State==Phase.ReactToResult||game.State==Phase.FollowCups&&age<1.1f;
  if(reveal)a=game.Die;
  for(int i=0;i<2;i++){
   int side=i*2-1,primary=reveal?(a>=0&&cups[a].position.x<-.09f?0:1):gripSide;
   var shoulder=Desk+new Vector3(.46f*side,.9f,-1.08f);
   var target=Desk+new Vector3(.27f*side,.822f+.003f*Mathf.Sin(Time.time*2+i),-.30f);var grip=HandPair.Grip.Rest;
   if(i==primary&&a>=0){target=cups[a].position+Vector3.up*.118f;grip=HandPair.Grip.Cup;}
   else if(other>=0&&a>=0&&other!=a){target=cups[other].position+Vector3.up*.118f;grip=HandPair.Grip.Cup;}
   else if(reveal&&game.State==Phase.FollowCups&&age<.8f){target=die.position+new Vector3(side*.02f,.045f,-.03f);grip=HandPair.Grip.Point;}
   else if(kick>=0){float dart=Mathf.Sin(Mathf.Clamp01(kick*1.5f)*Mathf.PI);var hot=cups[game.Die].position;target=i==1?Vector3.Lerp(Desk+new Vector3(.2f,.84f,-.2f),hot+new Vector3(.05f,.09f,-.06f),dart):Vector3.Lerp(Desk+new Vector3(-.2f,.84f,-.2f),Desk+new Vector3(-.1f,.98f,-.1f),dart);grip=i==1?(kick<.35f?HandPair.Grip.Pinch:HandPair.Grip.Point):HandPair.Grip.Rest;}
   else if(armed>=0){float load=Mathf.Clamp01((Time.time-armed)/game.window),shake=.004f+.006f*load;target=Desk+new Vector3((.17f-.05f*load)*side+Mathf.Sin(Time.time*41+i)*shake,.835f+.03f*load+Mathf.Sin(Time.time*53+i*2)*shake,-.2f+.05f*load);grip=HandPair.Grip.Pinch;}
   pair.Drive(i,target,grip,shoulder,Time.deltaTime,grip==HandPair.Grip.Cup?34:13);
  }
  if(drag>=0&&!lifted&&Time.time>scrape&&Vector3.Distance(lastCup,cups[drag].position)>.038f){
   Sound.Play("striscio",.12f);scrape=Time.time+.076f;lastCup=cups[drag].position;
  }
 }
}
}
