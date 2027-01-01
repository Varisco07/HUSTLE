using UnityEngine;
namespace Hustle {
/// <summary>Coppia di mani del banco con pose miscelate. Condivisa dai due tavolini.</summary>
public class HandPair {
 public enum Grip{Rest,Cup,Point,Pinch,Hold,Fist,Show,Stem,Case,Bite,Snack,Key,Sheet,Punch}
 /// <summary>Inclinazione della presa: il bicchiere alla bocca si piega insieme alla mano.</summary>
 public float Tip;/// <summary>Rotazione del polso attorno all'avambraccio, in gradi.</summary>
 public readonly float[] Roll=new float[2];
 /// <summary>Un modo di tenere: forma delle dita, dove punta la mano, dove guarda il dorso, punto della presa e spalla.</summary>
 public readonly struct Style {public readonly int shape;public readonly Vector3 fore,back,at,arm;public Style(int s,float a,float b,float c,float d,float e,float f,float g,float h,float i,float j,float k,float l){shape=s;fore=new Vector3(a,b,c);back=new Vector3(d,e,f);at=new Vector3(g,h,i);arm=new Vector3(j,k,l);}}
 /// <summary>Forme: 0 riposo, 1 da sopra, 2 indice, 3 punta delle dita, 4 lattina, 5 pugno, 6 pollice sul pulsante, 7 panino.</summary>
 public static readonly System.Collections.Generic.Dictionary<Grip,Style> Styles=new System.Collections.Generic.Dictionary<Grip,Style>{
  {Grip.Hold,new Style(4,-.55f,.18f,.8f,.8f,.12f,.55f,0,-.052f,.078f,.4f,-.6f,-.02f)},
  {Grip.Fist,new Style(5,-.55f,.18f,.8f,.8f,.12f,.55f,0,-.036f,.070f,.4f,-.6f,-.02f)},
  {Grip.Show,new Style(3,-.42f,.86f,.28f,.35f,-.12f,.9f,-.036f,-.046f,.108f,.34f,-.7f,.1f)},
  {Grip.Stem,new Style(3,-.62f,.10f,.75f,.75f,.10f,.62f,-.036f,-.046f,.108f,.4f,-.6f,-.02f)},
  {Grip.Case,new Style(5,-.10f,-.10f,1f,.05f,1f,.10f,0,-.036f,.070f,.36f,.02f,-.25f)},
  {Grip.Bite,new Style(7,-.62f,.34f,.70f,.62f,-.42f,.66f,-.01f,-.060f,.080f,.36f,-.62f,.02f)},
  {Grip.Snack,new Style(1,-.50f,.72f,.42f,.50f,-.15f,.85f,-.01f,-.050f,.090f,.36f,-.68f,.08f)},
  {Grip.Key,new Style(6,-.50f,.25f,.80f,.80f,.05f,.55f,-.050f,-.032f,.078f,.4f,-.6f,-.02f)},
  {Grip.Punch,new Style(5,-.16f,.2f,1f,.42f,1f,-.1f,0,0,.06f,.34f,-.5f,-.1f)},
  {Grip.Sheet,new Style(3,-.30f,.80f,.45f,.40f,-.25f,.86f,-.036f,-.046f,.108f,.34f,-.66f,.08f)}};
 /// <summary>Come si tiene un oggetto: scala, punto del modello nella presa, rotazione, stile. two: la sinistra tiene il punto speculare.</summary>
 public readonly struct Way {public readonly float size;public readonly Vector3 at,turn;public readonly Grip grip;public readonly bool two;public Way(float s,float x,float y,float z,float a,float b,float c,Grip g,bool both=false){size=s;at=new Vector3(x,y,z);turn=new Vector3(a,b,c);grip=g;two=both;}}
 public static readonly System.Collections.Generic.Dictionary<string,Way> Ways=new System.Collections.Generic.Dictionary<string,Way>{
  {"coffee",new Way(.075f,0,.74f,0,0,0,0,Grip.Hold)},{"energy",new Way(.074f,0,.8f,0,0,20,0,Grip.Hold)},
  {"spritz",new Way(.1f,0,.55f,0,0,0,0,Grip.Stem)},{"camomilla",new Way(.09f,.85f,.4f,0,0,0,0,Grip.Fist)},
  {"panino",new Way(.085f,.72f,.5f,0,0,0,0,Grip.Bite,true)},{"cornetto",new Way(.085f,.52f,.56f,.2f,0,0,58,Grip.Snack)},{"gomme",new Way(.06f,.3f,.35f,.45f,0,0,0,Grip.Show)},
  {"filato",new Way(.13f,0,.36f,0,0,0,0,Grip.Stem)},{"mela",new Way(.105f,0,.42f,0,0,0,0,Grip.Stem)},{"pomodoro",new Way(.068f,0,.2f,.12f,0,0,0,Grip.Hold)},{"torta",new Way(.115f,.84f,.2f,0,0,0,0,Grip.Bite,true)},{"banana",new Way(.085f,0,.1f,0,0,0,78,Grip.Snack)},{"buccia",new Way(.13f,0,.62f,0,0,0,0,Grip.Stem)},{"fiori",new Way(.17f,0,.3f,0,0,0,0,Grip.Fist)},
  {"giornale",new Way(.2f,.6f,-.13f,-.86f,-78,0,0,Grip.Sheet,true)},{"gratta",new Way(.085f,.5f,.3f,.3f,0,0,0,Grip.Show)},{"deck",new Way(.085f,.1f,.3f,.3f,0,0,0,Grip.Show)},
  {"kit",new Way(.16f,0,1.38f,0,0,0,0,Grip.Case)},{"loot",new Way(.16f,0,1.42f,0,0,0,0,Grip.Fist)},{"cups",new Way(.1f,0,1.2f,0,0,0,0,Grip.Cup)},
  {"magnet",new Way(.085f,.3f,.35f,0,0,0,0,Grip.Show)},{"horn",new Way(.085f,0,1.9f,0,0,0,0,Grip.Show)},{"orologio",new Way(.08f,0,.25f,0,0,0,0,Grip.Show)},{"anello",new Way(.055f,0,.12f,0,0,0,0,Grip.Show)},{"gemelli",new Way(.07f,-.35f,.35f,0,0,0,0,Grip.Show)},
  {"collana",new Way(.13f,.72f,1.35f,0,0,0,0,Grip.Sheet,true)},{"dente",new Way(.06f,0,.3f,0,0,0,0,Grip.Show)},{"spilla",new Way(.07f,0,.3f,0,0,0,0,Grip.Show)},
  {"crowbar",new Way(.24f,-.1f,.83f,0,0,0,42,Grip.Fist)},{"cutter",new Way(.12f,-.1f,.6f,0,0,0,0,Grip.Stem)},{"key",new Way(.08f,0,1.45f,-.1f,62,115,0,Grip.Key)}};
 /// <summary>Distanza fra il centro dell'oggetto e la mano destra, quando lo si tiene in due.</summary>
 public static float Span(Way w)=>w.two?Mathf.Abs(w.at.x)*w.size:0;
 public readonly Transform[] hands=new Transform[2];
 readonly Transform[] sleeves=new Transform[2],skinArms=new Transform[2];
 readonly Mesh[] skins=new Mesh[2];readonly float[,] seen=new float[2,8];
 /// <summary>Punti della mano per ogni posa, letti una volta sola da Hand.bytes.</summary>
 static Vector3[][] shapes;static int[] skinTris,nailTris;static Vector3[] blend;
 static bool Load(){
  if(shapes!=null)return true;var a=Resources.Load<TextAsset>("City/Hand");if(!a)return false;
  using var r=new System.IO.BinaryReader(new System.IO.MemoryStream(a.bytes));int n=r.ReadInt32(),k=r.ReadInt32(),s=r.ReadInt32(),q=r.ReadInt32();var all=new Vector3[k][];for(int j=0;j<k;j++){all[j]=new Vector3[n];for(int i=0;i<n;i++)all[j][i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());}
  skinTris=new int[s];for(int i=0;i<s;i++)skinTris[i]=r.ReadInt32();nailTris=new int[q];for(int i=0;i<q;i++)nailTris[i]=r.ReadInt32();blend=new Vector3[n];shapes=all;return true;
 }
 void Shape(int i){
  bool same=true;for(int k=0;k<8;k++)if(Mathf.Abs(seen[i,k]-weights[i,k])>.004f)same=false;if(same||!skins[i])return;float sum=0;for(int k=0;k<8;k++){seen[i,k]=weights[i,k];sum+=Mathf.SmoothStep(0,1,weights[i,k]);}if(sum<=0)return;
  for(int v=0;v<blend.Length;v++)blend[v]=Vector3.zero;for(int k=0;k<8;k++){float w=Mathf.SmoothStep(0,1,weights[i,k])/sum;if(w<=0)continue;var from=shapes[k];for(int v=0;v<blend.Length;v++)blend[v]+=from[v]*w;}
  skins[i].vertices=blend;skins[i].RecalculateNormals();skins[i].RecalculateBounds();
 }
 readonly float[,] weights=new float[2,8];
 // punto fra pollice e indice, nello spazio della mano, che deve coincidere con la presa
 static readonly Vector3[] hold={Vector3.zero,new Vector3(0,-.047f,.079f),new Vector3(-.034f,-.004f,.172f),new Vector3(-.036f,-.046f,.108f),new Vector3(0,-.052f,.078f),new Vector3(0,-.036f,.070f),new Vector3(-.036f,-.046f,.108f)};
 public HandPair(Transform parent,City city){
  for(int i=0;i<2;i++){
   hands[i]=new GameObject(i==0?"Mano sinistra":"Mano destra").transform;hands[i].SetParent(parent,false);
   if(Load()){
    skins[i]=new Mesh{name="Mano"};skins[i].MarkDynamic();skins[i].vertices=shapes[0];skins[i].subMeshCount=2;skins[i].SetTriangles(skinTris,0);skins[i].SetTriangles(nailTris,1);skins[i].RecalculateNormals();
    var o=new GameObject("Pelle").transform;o.SetParent(hands[i],false);o.localScale=new Vector3(i==0?-1.12f:1.12f,1.12f,1.12f);o.gameObject.AddComponent<MeshFilter>().sharedMesh=skins[i];o.gameObject.AddComponent<MeshRenderer>().sharedMaterials=new[]{city.Mat("Skin"),city.Mat("Nail")};
   }
   sleeves[i]=city.Spawn("Forearm",hands[i],Vector3.zero,0).transform;sleeves[i].localScale=Vector3.one*1.12f;skinArms[i]=city.Spawn("ForearmBare",sleeves[i],Vector3.zero,0).transform;skinArms[i].gameObject.SetActive(false);
   weights[i,0]=1;hands[i].gameObject.SetActive(false);
  }
 }
 /// <summary>Pelle e manica del proprio omino.</summary>
 /// <summary>Le mani del giocatore: pelle, manica del capo che indossa, braccio nudo con le maniche corte.</summary>
 public void Tint(Look l){bool bare=Outfit.Bare(l.style);for(int i=0;i<2;i++){skinArms[i].gameObject.SetActive(bare);foreach(var r in sleeves[i].GetComponentsInChildren<Renderer>(true))if(!r.transform.IsChildOf(skinArms[i]))r.enabled=!bare;}Tint(Look.Tone(Outfit.Dye("Palm",l)),Look.Tone(Outfit.Dye(l.style==12?"Under":"Cloth",l)));}
 public void Tint(Color skin,Color cloth){for(int i=0;i<2;i++)foreach(var r in hands[i].GetComponentsInChildren<Renderer>(true)){var l=r.materials;foreach(var m in l){string n=m.name.Split(' ')[0];if(n=="Skin")m.SetColor("_BaseColor",skin);else if(n=="Nail")m.SetColor("_BaseColor",Color.Lerp(skin,new Color(1,.86f,.8f),.45f));else if(n=="Sleeve")m.SetColor("_BaseColor",cloth);}r.materials=l;}}
 public void Show(bool on){foreach(var h in hands)if(h.gameObject.activeSelf!=on)h.gameObject.SetActive(on);}
 /// <summary>Porta la presa sul punto, con l'avambraccio diretto verso la spalla fuori campo.</summary>
 public void Drive(int i,Vector3 target,Grip grip,Vector3 shoulder,float dt,float follow=18){
  int side=i*2-1;var h=hands[i];
  for(int k=0;k<8;k++)weights[i,k]=Mathf.MoveTowards(weights[i,k],k==(Styles.TryGetValue(grip,out var kind)?kind.shape:(int)grip)?1:0,dt*7);
  Shape(i);
  var forward=target-shoulder;
  float pitch=grip==Grip.Cup?21:grip==Grip.Pinch?24:grip==Grip.Point?20:8;
  float yaw=Mathf.Atan2(forward.x,forward.z)*Mathf.Rad2Deg*.55f;
  var look=Quaternion.Euler(pitch,yaw,side*(grip==Grip.Rest?-9:-4));
  Vector3 grab;if(Styles.TryGetValue(grip,out var way)){look=Quaternion.Euler(Tip,0,0)*Quaternion.LookRotation(new Vector3(way.fore.x*side,way.fore.y,way.fore.z),new Vector3(way.back.x*side,way.back.y,way.back.z));if(grip==Grip.Punch)look*=Quaternion.Euler(0,0,Roll[i]*side);grab=way.at*1.12f;}
  else grab=hold[(int)grip]*1.12f;grab.x*=side;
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
 readonly Vector3[] cupWas=new Vector3[3];readonly Vector2[] tip1=new Vector2[3];
 void SetTable(){
  if(town){pair=new HandPair(new GameObject("Mani").transform,town.city);pair.Tint(town.look);}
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
  for(int c=0;c<3;c++){float hop=kick>=0?Mathf.Sin(kick*Mathf.PI*5)*(1-kick)*9:armed>=0?Mathf.Sin(Time.time*46+c*2)*.7f:0;var run=(cups[c].position-cupWas[c])/Mathf.Max(.001f,Time.deltaTime);cupWas[c]=cups[c].position;tip1[c]=Vector2.Lerp(tip1[c],new Vector2(Mathf.Clamp(run.z*7,-9,9),Mathf.Clamp(-run.x*7,-9,9)),1-Mathf.Exp(-14*Time.deltaTime));cups[c].rotation=Quaternion.Euler(tip1[c].x,0,tip1[c].y)*(cups[c].parent?cups[c].parent.rotation:Quaternion.identity)*cupRest[c]*Quaternion.Euler(hop,0,hop*.7f);}
  bool reveal=game.State==Phase.ReactToResult||game.State==Phase.FollowCups&&age<1.1f;
  if(reveal)a=game.Die;
  for(int i=0;i<2;i++){
   int side=i*2-1,primary=reveal?(a>=0&&cups[a].position.x<Desk.x-.09f?0:1):gripSide;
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
