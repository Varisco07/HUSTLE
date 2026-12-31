using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>I cabinati della lavanderia: tre partite vere sullo schermo della macchina, fatte di pixel. Razzo spara, Gran Corsa schiva, Pescatore pesca.</summary>
public partial class Town {
 bool arcade;int cabin;Transform glass,pilot;Vector3 cabinAt;Quaternion cabinTurn;readonly List<Pixel> sprites1=new List<Pixel>(),shots=new List<Pixel>();int points,hearts,record;float playAge,nextFoe,nextShot,hurtAge=9,heading,depth0;bool finished;
 class Pixel {public Transform t;public int kind;public Vector2 at,speed;public float size;}
 static readonly string[] cabins={"CabinatoRazzo","CabinatoCorsa","CabinatoPesca"},cabinNames={"Razzo","Gran Corsa","Pescatore"};
 /// <summary>Mezzo schermo, in metri: tutto ciò che gioca resta qui dentro.</summary>
 const float Half=.222f,Tall=.138f,Dot=.0052f;
 static readonly Dictionary<string,(string art,Color tone)> sprites=new Dictionary<string,(string,Color)>{
  {"razzo",("...#...|...#...|..###..|..###..|..###..|.#####.|##.#.##|#..#..#",new Color(1,.93f,.8f))},{"alieno",("#.....#|.#...#.|.#####.|##.#.##|#######|#.###.#|..#.#..",new Color(1,.25f,.55f))},{"colpo",("#|#|#",new Color(1,.6f,.15f))},
  {"auto",("..###..|#.###.#|#######|..###..|.#####.|#.###.#|#######|#.....#",new Color(.98f,.25f,.2f))},{"rivale",("..###..|#.###.#|#######|..###..|.#####.|#.###.#|#######|#.....#",new Color(.25f,.75f,.95f))},{"riga",("#|#|#|#",new Color(1,.93f,.8f))},
  {"amo",("..#.|..#.|..#.|..#.|#.#.|#.#.|###.",new Color(1,.93f,.8f))},{"pesce",("..####..#|.######.#|##.######|.######.#|..####..#",new Color(1,.8f,.1f))},{"medusa",("..###..|.#####.|#######|#######|.#.#.#.|#.#.#.#|.#.#.#.",new Color(.8f,.45f,1f))},{"stella",("#",new Color(1,.93f,.8f))}};
 static readonly Dictionary<string,Mesh> dots=new Dictionary<string,Mesh>();readonly Dictionary<Color,Material> glowing=new Dictionary<Color,Material>();
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void ClearDots()=>dots.Clear();
 /// <summary>Da un disegno a cancelletti a una maglia di quadretti, vista da davanti.</summary>
 static Mesh Dots(string id){
  if(dots.TryGetValue(id,out var m)&&m)return m;var rows=sprites[id].art.Split('|');var v=new List<Vector3>();var n=new List<Vector3>();var t=new List<int>();float w=0;foreach(var r in rows)w=Mathf.Max(w,r.Length);
  for(int y=0;y<rows.Length;y++)for(int x=0;x<rows[y].Length;x++){if(rows[y][x]!='#')continue;int b=v.Count;float px=(x-w/2)*Dot,py=(rows.Length/2f-y-1)*Dot;v.Add(new Vector3(px,py));v.Add(new Vector3(px,py+Dot));v.Add(new Vector3(px+Dot,py+Dot));v.Add(new Vector3(px+Dot,py));for(int i=0;i<4;i++)n.Add(Vector3.back);t.AddRange(new[]{b,b+1,b+2,b,b+2,b+3});}
  m=new Mesh{name=id};m.SetVertices(v);m.SetNormals(n);m.SetTriangles(t,0);dots[id]=m;return m;
 }
 Material Glowing(Color c){if(glowing.TryGetValue(c,out var m)&&m)return m;m=new Material(city.Mat("Bulb"));m.SetColor("_BaseColor",c);m.SetColor("_EmissionColor",c*.85f);glowing[c]=m;return m;}
 Pixel Spark(string id,int kind,Vector2 at,Vector2 speed,float size=1){
  var o=new GameObject(id){layer=1};o.transform.SetParent(glass,false);o.AddComponent<MeshFilter>().sharedMesh=Dots(id);o.AddComponent<MeshRenderer>().sharedMaterial=Glowing(sprites[id].tone);o.transform.localScale=Vector3.one*size;
  var p=new Pixel{t=o.transform,kind=kind,at=at,speed=speed,size=size};Place(p);return p;
 }
 static void Place(Pixel p)=>p.t.localPosition=new Vector3(p.at.x,p.at.y,-.001f-.0004f*p.kind);
 void Plate(Color c,Vector2 at,Vector2 size,float z){var o=GameObject.CreatePrimitive(PrimitiveType.Quad);Destroy(o.GetComponent<Collider>());o.layer=1;o.transform.SetParent(glass,false);o.transform.localPosition=new Vector3(at.x,at.y,z);o.transform.localScale=new Vector3(size.x,size.y,1);o.GetComponent<Renderer>().sharedMaterial=Glowing(c);}
 void SitArcade(Thing t){
  if(sim.Cash<1){Tell("Serve $1");return;}if(!Send("use arcade"))return;cabin=Mathf.Max(0,System.Array.IndexOf(cabins,t.model));cabinAt=t.at;cabinTurn=t.turn;arcade=true;player.busy=player.gazing=true;record=PlayerPrefs.GetInt("record"+cabin,0);
  glass=new GameObject("Partita").transform;glass.SetParent(transform,false);glass.SetPositionAndRotation(cabinAt+cabinTurn*new Vector3(0,1.1975f,-.176f),cabinTurn*Quaternion.Euler(11.6f,0,0));Sound.Play("moneta",.8f);NewGame();
 }
 void NewGame(){
  for(int i=glass.childCount-1;i>=0;i--)Destroy(glass.GetChild(i).gameObject);sprites1.Clear();shots.Clear();points=0;hearts=3;playAge=0;nextFoe=.8f;nextShot=0;hurtAge=9;heading=0;depth0=.02f;finished=false;
  var sky=cabin==0?new Color(.02f,.03f,.12f):cabin==1?new Color(.1f,.42f,.16f):new Color(.02f,.1f,.42f);Plate(sky,Vector2.zero,new Vector2(Half*2.16f,Tall*2.16f),.0002f);
  if(cabin==1){Plate(new Color(.12f,.12f,.15f),Vector2.zero,new Vector2(Half*1.24f,Tall*2.16f),.0001f);for(int s=-1;s<2;s+=2)Plate(new Color(.95f,.85f,.75f),new Vector2(s*Half*.64f,0),new Vector2(.006f,Tall*2.16f),0);}
  else if(cabin==0)for(int i=0;i<22;i++)Spark("stella",0,new Vector2(Random.Range(-Half,Half),Random.Range(-Tall,Tall)),Vector2.zero,Random.Range(.35f,.7f));
  else Plate(new Color(.35f,.75f,.95f),new Vector2(0,Tall*.96f),new Vector2(Half*2.16f,.012f),0);
  pilot=Spark(cabin==0?"razzo":cabin==1?"auto":"amo",2,Vector2.zero,Vector2.zero).t;
 }
 void LeaveArcade(){
  arcade=false;if(glass)Destroy(glass.gameObject);player.busy=player.gazing=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;player.eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);
 }
 void ArcadeTick(Controls input,float dt){
  var eye=player.eye.transform;var at=cabinAt+cabinTurn*new Vector3(0,1.4f,-.92f);var look1=Quaternion.LookRotation(cabinAt+cabinTurn*new Vector3(0,1.2f,-.17f)-at);eye.SetPositionAndRotation(Vector3.Lerp(eye.position,at,1-Mathf.Exp(-9*dt)),Quaternion.Slerp(eye.rotation,look1,1-Mathf.Exp(-9*dt)));player.eye.fieldOfView=Mathf.Lerp(player.eye.fieldOfView,40,1-Mathf.Exp(-6*dt));
  if(input.escape||!finished&&input.use&&playAge>.5f){LeaveArcade();return;}playAge+=dt;hurtAge+=dt;
  if(finished){if(input.use&&playAge>.8f){if(sim.Cash<1||!Send("use arcade")){LeaveArcade();return;}Sound.Play("moneta",.8f);NewGame();}return;}
  // comandi: A e D muovono, W e S servono solo all'amo, clic o spazio spara
  float edge=cabin==1?Half*.56f:Half*.92f,pace=cabin==1?.34f:.36f;heading=Mathf.Clamp(heading+input.move.x*pace*dt,-edge,edge);if(cabin==2)depth0=Mathf.Clamp(depth0+input.move.y*.26f*dt,-Tall*.85f,Tall*.75f);
  var me=new Vector2(heading,cabin==2?depth0:-Tall*.74f);pilot.localPosition=new Vector3(me.x,me.y,-.002f);pilot.localRotation=Quaternion.Euler(0,0,cabin==1?-input.move.x*8:0);pilot.gameObject.SetActive(hurtAge>1||Mathf.Repeat(hurtAge*12,1)<.5f);
  float level=1+playAge/38;nextShot-=dt;
  if(cabin==0&&(input.held||input.press||input.lift)&&nextShot<0){nextShot=.26f;shots.Add(Spark("colpo",1,me+Vector2.up*.026f,Vector2.up*.42f));Sound.Play("soffio",.18f);}
  if((nextFoe-=dt)<0){
   if(cabin==0){nextFoe=Random.Range(.55f,1.05f)/level;sprites1.Add(Spark("alieno",1,new Vector2(Random.Range(-Half,Half)*.86f,Tall*.95f),new Vector2(Random.Range(-.05f,.05f),-.07f*level)));}
   else if(cabin==1){nextFoe=Random.Range(.5f,.95f)/level;sprites1.Add(Spark("rivale",1,new Vector2((Random.Range(0,4)-1.5f)*Half*.29f,Tall*.98f),new Vector2(0,-.15f*level)));}
   else{bool bad=Random.value<.36f;int side=Random.value<.5f?-1:1;nextFoe=Random.Range(.6f,1.1f)/level;var f=Spark(bad?"medusa":"pesce",bad?3:1,new Vector2(-side*Half*1.02f,Random.Range(-Tall*.8f,Tall*.62f)),new Vector2(side*Random.Range(.07f,.13f)*level,0));if(!bad)f.t.localScale=new Vector3(-side,1,1);sprites1.Add(f);}
  }
  if(cabin==1&&Mathf.Repeat(playAge,.34f)<dt){points+=1;shots.Add(Spark("riga",0,new Vector2(0,Tall),new Vector2(0,-.26f*level)));}
  for(int i=shots.Count-1;i>=0;i--){var s=shots[i];s.at+=s.speed*dt;Place(s);if(Mathf.Abs(s.at.y)>Tall*1.02f){Destroy(s.t.gameObject);shots.RemoveAt(i);}}
  for(int i=sprites1.Count-1;i>=0;i--){
   var f=sprites1[i];f.at+=f.speed*dt;if(cabin==0&&Mathf.Abs(f.at.x)>Half*.92f)f.speed.x*=-1;if(cabin==2)f.at.y+=Mathf.Sin(playAge*3+i)*.012f*dt;Place(f);bool gone=false;
   if(cabin==0)for(int k=shots.Count-1;k>=0;k--)if((shots[k].at-f.at).sqrMagnitude<.0005f){Destroy(shots[k].t.gameObject);shots.RemoveAt(k);points+=10;gone=true;Sound.Play("tocco",.5f);break;}
   bool touch=!gone&&(f.at-(cabin==2?me+Vector2.down*.012f:me)).sqrMagnitude<(cabin==2?.00055f:.00085f);
   if(touch&&cabin==2&&f.kind==1){points+=10;gone=true;Sound.Play("tocco",.6f);}else if(touch&&hurtAge>1){gone=true;Hurt();}
   if(f.at.y<-Tall*1.02f||Mathf.Abs(f.at.x)>Half*1.04f){if(cabin==0)Hurt();gone=true;}
   if(gone){Destroy(f.t.gameObject);sprites1.RemoveAt(i);if(finished)return;}
  }
 }
 void Hurt(){
  if(hurtAge<1)return;hurtAge=0;Sound.Play("urto",.5f);if(--hearts>0)return;finished=true;playAge=0;bool best=points>record;if(best){record=points;PlayerPrefs.SetInt("record"+cabin,record);}Sound.Play(best?"vittoria":"delusione",.6f);
 }
 void ArcadeHud(){
  float c=Ui.W/2;Ui.Veil(c-330,18,660,86,.6f);Ui.Text(c-300,30,cabinNames[cabin],26,Ui.Gold,true,TextAnchor.MiddleLeft,260);Ui.Text(c-100,24,points.ToString(),42,Ui.Ivory,true,TextAnchor.MiddleCenter,200);Ui.Text(c+60,30,"Record "+record,18,Ui.Soft,true,TextAnchor.MiddleRight,240);
  for(int i=0;i<3;i++)Ui.SuitAt(c-30+i*22,80,16,0,i<hearts?Ui.Loss:Ui.A(Ui.Ivory,.25f));
  if(finished){Ui.Veil(c-280,Ui.H*.62f,560,120,.7f);Ui.Text(c-280,Ui.H*.62f+18,points>=record&&points>0?"Nuovo record: "+points:"Partita finita: "+points,30,Ui.Ivory,true,TextAnchor.MiddleCenter,560);Ui.Text(c-280,Ui.H*.62f+64,"E  un'altra partita, $1     Esc  basta così",17,Ui.Soft,true,TextAnchor.MiddleCenter,560);}
  else if(playAge<5)Hints(("A D",cabin==2?"Sposta l'amo":"Muoviti"),cabin==0?("Clic","Spara"):cabin==1?("Occhio","Non toccare nessuno"):("W S","Su e giù, attento alle meduse"),("E","Lascia"));
 }
}
}
