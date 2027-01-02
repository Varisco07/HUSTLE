using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using NUnit.Framework;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using Hustle;
public class StreetTest {
 [Test] public void EveryLookHasItsPieces(){
  var r=new System.Random(4);var all=new System.Collections.Generic.List<Look>();for(int i=0;i<400;i++)all.Add(Look.Any(r));
  foreach(var w in new[]{"Croupier","Bodyguard","Manager","Palo","Polizia","Rosa","Ottavio","Gino","Bruni","Nives","Tano","Barone","Cameriera"})all.Add(Look.Role(w,r));
  foreach(var w in new[]{"market","barber","farmacia","fashion","jewel","pawn","robi","lotto","pizzeria","osteria","laundry","gym","cars","depot","garage","cafe","fiera","club"})all.Add(Look.Clerk(w,r));
  for(int s=0;s<Look.Styles.Length;s++)for(int h=0;h<Look.HairNames.Length;h++)all.Add(new Look{style=s,hair=h,neck=(s+h)%Look.Necks.Length,extra=h%Look.Extras.Length,face=h%Look.Faces.Length});
  foreach(var l in all){Assert.AreEqual(l.Pack(),Look.Unpack(l.Pack()).Pack());foreach(var b in Outfit.Kit(l))Assert.IsTrue(Puppet.Source(b.key),b.key);}
 }
 [Test] public void ThePlayerAlwaysKeepsTheSameFace(){var r=new System.Random(9);for(int i=0;i<200;i++){var l=Look.Mine(r);Assert.AreEqual(0,l.nose+l.skull+l.lid+l.walk+l.size+l.girth);}}
 [Test] public void FeetStayOnTheGround(){
  foreach(var v in new[]{1.3f,2.2f,6f}){var m=new Hustle.Motion();m.Reset(0,0);m.speed=v;float t=0,z=0,slip=0;int n=0;var old=new Vector3[4];
   for(int f=0;f<360;f++){t+=1/60f;m.Step(1/60f,0,t);z+=v/60;for(int i=0;i<2;i++)for(int e=0;e<2;e++){var w=m.Sole(i)+m.body*m.hip[i]*m.knee[i]*m.foot[i]*new Vector3(0,-.095f,e==0?.115f:-.05f)+Vector3.forward*z;if(f>150){Assert.Greater(w.y,-.01f,"sottoterra a "+v);if(w.y<.006f&&old[i*2+e].y<.006f){slip+=Mathf.Abs(w.z-old[i*2+e].z)*60;n++;}}old[i*2+e]=w;}}
   Assert.Less(slip/n,.12f,"scivola a "+v);}
 }
 [Test] public void PunchesReachAndComeBack(){
  foreach(var k in new[]{"","Cuff","Suit","Under","Bare"})foreach(var q in new[]{"Fore","Semi","Fist"})Assert.IsTrue(Puppet.Source(q+k),q+k);
  Assert.AreEqual(0,Hustle.Motion.Punch(0,.05f),.01f);Assert.Greater(Hustle.Motion.Punch(.05f+Hustle.Motion.Snap,.05f),.98f);Assert.AreEqual(0,Hustle.Motion.Punch(1,.05f));
  var m=new Hustle.Motion();m.Reset(0,0);m.pose=Hustle.Motion.Pose.Box;float t=0,far=0,start=0;for(int f=0;f<120;f++){t+=1/60f;if(f==60){start=m.Palm(1).z;m.Throw(1,1);}m.Step(1/60f,0,t);if(f>60)far=Mathf.Max(far,m.Palm(1).z);}Assert.Greater(far,start+.2f);Assert.AreEqual(start,m.Palm(1).z,.05f);
 }
 [Test] public void PalettesKeepEveryColour(){foreach(var set in new[]{Look.Skins,Look.Shades,Look.Tops,Look.Bottoms,Look.Shoes}){var o=(int[])Look.Ordered(set).Clone();System.Array.Sort(o);for(int i=0;i<set.Length;i++)Assert.AreEqual(i,o[i]);}}
 [Test] public void LockGetsHarderAndDialIsFelt(){
  for(int i=1;i<5;i++){Assert.Less(Cards.Arc(i),Cards.Arc(i-1));Assert.Greater(Cards.Pace(i),Cards.Pace(i-1));}Assert.Greater(Cards.Arc(4),12);
  Assert.True(Town.LockHit(5,355,0));Assert.False(Town.LockHit(90,355,0));Assert.AreEqual(1,Town.Feel(12,12),.001f);Assert.Greater(Town.Feel(39,1),.7f);Assert.AreEqual(0,Town.Feel(0,20),.001f);
 }
 [Test] public void CarsPushYouOut(){
  var v=Traffic.Slip(new Vector3(.5f,0,.2f),1.2f,2.3f);Assert.AreEqual(.7f,v.x,.001f);Assert.AreEqual(0,v.z);v=Traffic.Slip(new Vector3(0,0,-2.2f),1.2f,2.3f);Assert.AreEqual(-.1f,v.z,.001f);Assert.AreEqual(0,Traffic.Slip(new Vector3(1.3f,0,0),1.2f,2.3f).sqrMagnitude);
 }
 [UnityTest] public IEnumerator StreetLoop(){
  Controls c=default;Town.SkipLobby=true; {
   yield return SceneManager.LoadSceneAsync("Prototype_Street");
   yield return new WaitForSeconds(.4f);
   var s=Object.FindAnyObjectByType<Street>();Assert.NotNull(s);
   Assert.AreEqual(3,s.cups.Length);Assert.NotNull(s.town);Assert.AreEqual(100,s.town.sim.Cash);var body=s.player.GetComponent<CharacterController>();
   for(int i=0;i<120&&!body.isGrounded;i++)yield return null;
   Assert.True(body.isGrounded,body.transform.position.ToString());
   // prima il cartone: un passante accetta, si gioca dove si è, poi torna per la sua strada
   {var cw=s.town.crowd.people.Find(w=>!w.clerk&&!w.inside&&w.body.uniform=="");Assert.NotNull(cw);s.player.Teleport(new Vector3(0,.3f,-20),0);cw.t.position=new Vector3(.4f,0,-18.4f);yield return null;Assert.True(s.Pitch(cw),"cartone");Assert.True(s.Pitched);Assert.False(cw.body.gameObject.activeSelf);
    c=default;s.player.Read=()=>c;yield return new WaitForSeconds(2);Assert.AreEqual(Phase.PlaceBet,s.game.State);c=new Controls{escape=true};yield return null;c=default;yield return null;Assert.False(s.Pitched);Assert.True(cw.body.gameObject.activeSelf);yield return new WaitForSeconds(1.5f);
    s.town.Send("win 500");Street.Fixed=true;s.player.Teleport(new Vector3(0,.3f,-4),0);yield return new WaitForSeconds(1);Assert.AreEqual(0,s.Desk.z,.01f);}
   int reads=0;s.player.Read=()=>{reads++;return c;};s.player.transform.rotation=Quaternion.identity;c.move=Vector2.up;yield return null;yield return null;
   yield return new WaitForSeconds(1.2f);
   c=default;yield return null;
   Assert.That(s.player.transform.position.z,Is.InRange(-1.9f,-.5f),body.transform.position+" reads "+reads+" dt "+Time.deltaTime);
   c=new Controls{use=true};yield return null;c=default;yield return new WaitForSeconds(2);
   Assert.AreEqual(Phase.PlaceBet,s.game.State);
   c=default;yield return null;
   c=new Controls{use=true};yield return null;c=default;yield return new WaitForSeconds(1.4f);
   Assert.AreEqual(Phase.FollowCups,s.game.State);
   Vector2 Point(int i)=>s.player.eye.WorldToScreenPoint(s.cups[i].position+Vector3.up*.07f);
   c=new Controls{press=true,held=true,pointer=Point(0)};yield return new WaitForSeconds(.1f);
   c=new Controls{pointer=Point(2)};yield return new WaitForSeconds(1);
   Assert.AreEqual(1,s.game.Moves);Assert.Greater(s.cups[0].position.x,0);
   c=new Controls{pulse=true};yield return null;c=default;yield return null;
   c=new Controls{pulse=true};yield return null;c=default;yield return null;
   Assert.False(s.game.Used);Assert.AreEqual(Phase.FollowCups,s.game.State);
   c=new Controls{jump=true};yield return null;c=default;yield return new WaitForSeconds(1.6f);
   Assert.AreEqual(s.game.funds.Bank+s.SideDelta,s.town.sim.Cash);
   Assert.AreEqual(Phase.ReactToResult,s.game.State);Assert.AreEqual(0,s.game.funds.Pot);
   c=new Controls{escape=true};yield return null;c=default;yield return new WaitForSeconds(1.5f);
   Assert.AreEqual(Phase.Idle,s.game.State);
   foreach(Street.Outfit outfit in System.Enum.GetValues(typeof(Street.Outfit))){
    s.Dress(outfit);yield return null;Assert.AreEqual(outfit.ToString(),s.GuestName);
   }
   c=new Controls{escape=true};yield return null;c=default;yield return null;
   Assert.True(s.player.paused);Assert.AreEqual(0,Time.timeScale);
   s.menuPage=1;c=new Controls{escape=true};yield return null;c=default;yield return null;
   Assert.AreEqual(0,s.menuPage);Assert.True(s.player.paused);
   c=new Controls{escape=true};yield return null;c=default;yield return null;
   Assert.False(s.player.paused);Assert.AreEqual(1,Time.timeScale);
  }
 }
 [UnityTest] public IEnumerator CityWorks(){
  Town.SkipLobby=true;yield return SceneManager.LoadSceneAsync("Prototype_Street");yield return new WaitForSeconds(.5f);
  var s=Object.FindAnyObjectByType<Street>();var t=s.town;Controls c=default;t.traffic.struck=null;s.player.Read=()=>c;
  foreach(var r in t.GetComponentsInChildren<Renderer>(true))foreach(var m in r.sharedMaterials)Assert.NotNull(m,r.name);
  foreach(var i in t.city.plan.items)Assert.NotNull(Resources.Load<GameObject>("City/Models/"+i.m),i.m);
  // lo skate sulle rampe parte dalla superficie, non dal suolo sotto: curva ripida, pedana, terra
  Assert.Greater(City.Surface(new Vector3(281.6f,1.3f,-46)),.9f);Assert.AreEqual(1.68f,City.Surface(new Vector3(283.6f,1.7f,-46)),.05f);Assert.AreEqual(City.Ground(-20,8),City.Surface(new Vector3(-20,.14f,8)),.05f);
  // dal vicolo al Royal a piedi, senza ostacoli invisibili
  Time.timeScale=6;
  foreach(var p in new[]{new Vector3(2.55f,0,11),new Vector3(2.6f,0,15.9f),new Vector3(6.1f,0,28.1f),new Vector3(6.1f,0,59.4f),new Vector3(6.1f,0,72.1f),new Vector3(0,0,74.4f)}){
   if(p.z<12)s.player.Teleport(new Vector3(2.55f,.2f,4),0);
   float limit=Time.time+40;Vector3 d;
   while(Time.time<limit){d=p-s.player.transform.position;d.y=0;if(d.sqrMagnitude<.5f)break;s.player.transform.rotation=Quaternion.LookRotation(d);c.move=Vector2.up;yield return null;}
   d=p-s.player.transform.position;d.y=0;Assert.Less(d.magnitude,1.2f,"bloccato verso "+p+" da "+s.player.transform.position);
  }
  // il Palace resta chiuso finché non è vostro: si arriva alla porta e lì ci si ferma
  Assert.False(t.sim.ShopOpen("palace"));s.player.transform.rotation=Quaternion.identity;c.move=Vector2.up;yield return new WaitForSeconds(8);Assert.That(s.player.transform.position.z,Is.InRange(75.5f,77.2f),"porta del Palace");
  c=default;Time.timeScale=1;
  // auto e passanti si muovono davvero
  var cars=t.traffic.cars.ConvertAll(k=>k.root.position);var walk=t.crowd.people.ConvertAll(k=>k.t.position);yield return new WaitForSeconds(3);
  int moved=0,went=0;for(int i=0;i<cars.Count;i++)if((cars[i]-t.traffic.cars[i].root.position).magnitude>1)moved++;for(int i=0;i<walk.Count;i++)if((walk[i]-t.crowd.people[i].t.position).magnitude>.5f)went++;
  Assert.Greater(moved,cars.Count/2);Assert.Greater(went,8);
  // senza telefono T non fa nulla; dopo averlo riscattato si apre
  c=new Controls{phone=true};yield return null;c=default;yield return null;Assert.False(t.phone.Open);t.Send("win 900000");t.Send("buy phone");
  // il telefono si apre e si chiude, la mappa anche
  c=new Controls{phone=true};yield return null;c=default;yield return null;Assert.True(t.phone.Open);Assert.True(s.player.busy);
  for(int a=0;a<12;a++){t.phone.App=a;yield return null;}c=new Controls{phone=true};yield return null;c=default;yield return null;Assert.False(t.phone.Open);Assert.False(s.player.busy);
  // una consegna completa: ritiro, arrivo, paga
  // un urto fa cadere e rialzare
  s.player.Knock(Vector3.forward*4);yield return new WaitForSeconds(.5f);Assert.True(s.player.Down);yield return new WaitForSeconds(2);Assert.False(s.player.Down);
  // i curiosi arrivano al banco
  t.crowd.Gather(Vector3.zero,6);yield return new WaitForSeconds(22);Assert.Greater(t.crowd.Watching,2);t.crowd.Disperse();
  t.Send("win 900000");t.Send("bank in 9000000");foreach(var v in Venues.All){Assert.True(t.Send("venue "+v.Id),v.Id);foreach(var g in v.Room.Keys)Assert.True(t.Send("fit "+v.Id+" "+g),v.Id+" "+g);int shown=0;foreach(var g in v.Room.Keys)foreach(var m in t.city.Placed(v.Id,g))shown++;Assert.AreEqual(v.Room.Count,shown,v.Id);}
  // skateboard e auto: si sale, si avanza, si scende
  t.Send("buy skate");s.player.Teleport(new Vector3(0,.2f,-20),180);yield return null;c=new Controls{slot=t.sim.Belt.IndexOf("skate")+1};yield return null;c=new Controls{move=Vector2.up};yield return new WaitForSeconds(1.5f);Assert.Greater((s.player.transform.position-new Vector3(0,0,-20)).magnitude,2);c=new Controls{slot=t.sim.Belt.IndexOf("skate")+1};yield return null;c=default;yield return null;Assert.False(s.player.driving);
  // ogni cittadina ha terreno, porta aperta e clientela propria
  foreach(var id in new[]{"garage","pizzeria","club","palace"}){
   var p=System.Array.Find(t.city.plan.places,q=>q.id==id);var way=Quaternion.Euler(0,p.r,0);s.player.Teleport(new Vector3(p.x,City.Ground(p.x,p.z)+.4f,p.z)+way*Vector3.back*3,p.r);yield return new WaitForSeconds(2.5f);Assert.Greater(s.player.transform.position.y,City.Ground(p.x,p.z)-.4f,id);
   int near=0;foreach(var w in t.crowd.people)if((w.t.position-s.player.transform.position).magnitude<140)near++;Assert.Greater(near,8,id);
   t.Show("venue:"+id);yield return null;t.Show("dock:"+id);yield return null;c=new Controls{escape=true};yield return null;c=default;yield return null;Assert.False(s.player.busy,id);
  }
  // quote: viale, città alta, porto, scalinate e collina reggono il giocatore
  foreach(var q in new[]{new Vector3(6.1f,0,60),new Vector3(190,0,16),new Vector3(190,0,-9),new Vector3(180,0,-29),new Vector3(134,0,0),new Vector3(281,0,31),new Vector3(-11,0,44),new Vector3(100,0,66)}){float g=City.Ground(q.x,q.z);s.player.Teleport(new Vector3(q.x,g+.6f,q.z),0);yield return new WaitForSeconds(.8f);Assert.AreEqual(g,s.player.transform.position.y,.35f,"quota "+q);}
  // le porte si aprono dal lato opposto a chi arriva
  var shop=System.Array.Find(t.city.plan.places,q=>q.id=="cafe");foreach(int side in new[]{-1,1})for(int go=0;;go++){ // un passante puo' averla gia' aperta dal suo lato: allora si riprova
   s.player.Teleport(new Vector3(0,.3f,-20),0);yield return new WaitForSeconds(1);var from=new Vector3(shop.x,shop.y+.3f,shop.z)+Quaternion.Euler(0,shop.r,0)*Vector3.forward*1.6f*side;s.player.Teleport(from,0);yield return new WaitForSeconds(1);var leaf=GameObject.Find("Porta "+shop.title).transform.GetChild(0);var tip=Quaternion.Euler(0,-shop.r,0)*leaf.right;if(tip.z*side<0)break;Assert.Less(go,5,"verso della porta");}
  // casino dal vivo: slot, blackjack, roulette e baccarat senza finestre
  t.Send("win 3000");foreach(var (kind,model) in new[]{("slot","SlotMachine"),("blackjack","BlackjackTable"),("roulette","RouletteTable"),("baccarat","BaccaratTable")}){
   var at=t.city.tables.Find(q=>q.model==model&&q.at.position.z>80).at;Assert.NotNull(at,model);s.player.Teleport(at.TransformPoint(new Vector3(0,.1f,-1.8f)),0);yield return null;t.Sit(kind,at);yield return new WaitForSeconds(.3f);Assert.True(t.Gaming,kind);
   if(kind=="slot"||kind=="blackjack"){int cash=t.sim.Cash;c=new Controls{use=true};yield return null;c=default;yield return null;Assert.Less(t.sim.Cash,cash,kind);float stop=Time.time+20;while(!t.StandUp()&&Time.time<stop){c=new Controls{jump=true};yield return null;c=default;yield return null;}}else Assert.True(t.StandUp(),kind);
   Assert.False(t.Gaming,kind);Assert.False(s.player.busy,kind);
  }
  // luna park: martello e barattoli si lasciano sempre; mano con le dita vere
  t.Send("win 60");foreach(var kind in new[]{"forza","tiro"}){t.TryFair(kind);yield return new WaitForSeconds(.5f);Assert.True(t.AtFair,kind);c=new Controls{use=true};yield return null;c=default;yield return new WaitForSeconds(.6f);c=new Controls{escape=true};yield return null;c=default;yield return null;Assert.False(t.AtFair,kind);Assert.False(s.player.busy,kind);}
  Assert.NotNull(Resources.Load<TextAsset>("City/Hand"));foreach(var n in new[]{"Acqua","Cascata","Nuvola"}){var sh=Resources.Load<Shader>(n);Assert.NotNull(sh,n);Assert.True(sh.isSupported,n+" non compila");}
  // ogni oggetto in vendita ha la sua presa e il suo modello
  foreach(var q in Shelves.All)if(q.Id!="pasta"){Assert.True(HandPair.Ways.ContainsKey(q.Id),q.Id);Assert.NotNull(Resources.Load<GameObject>("City/Models/Food_"+q.Id),q.Id);}
  // terza persona visibile, cibo in mano, seduta, tavolini della banda
  s.player.Teleport(new Vector3(0,.3f,-20),0);yield return new WaitForSeconds(.4f);c=new Controls{view=true};yield return null;c=default;yield return new WaitForSeconds(.3f);var me=GameObject.Find("Il mio omino");Assert.NotNull(me);Assert.True(me.transform.GetChild(0).gameObject.activeSelf,"omino nascosto");c=new Controls{view=true};yield return null;c=default;yield return null;
  t.Send("win 100");t.Send("buy panino");int slot=t.sim.Belt.IndexOf("panino")+1;Assert.Greater(slot,0);c=new Controls{slot=slot};yield return null;c=default;yield return new WaitForSeconds(3.4f);Assert.AreEqual(0,t.sim.Held("panino"),"panino");
  Street.Fixed=true;s.Lay(3,1);Assert.NotNull(GameObject.Find("Tavolino 2"));Assert.NotNull(GameObject.Find("Tavolino 3"));Assert.AreEqual(7.3f,s.Desk.z,.01f);s.Lay(1,0);yield return null;Assert.AreEqual(0,s.Desk.z,.01f);Street.Fixed=false;
  // il ponte si attraversa a piedi, senza cadere in acqua
  // senza passanti sul marciapiede, che e' stretto e farebbero da tappo
  foreach(var w in t.crowd.people)foreach(var k in w.t.GetComponentsInChildren<Collider>(true))k.enabled=false;
  s.player.Teleport(new Vector3(66,.4f,27.3f),90);Time.timeScale=4;c.move=Vector2.up;c.sprint=true;float top=0,end=Time.time+20;while(Time.time<end&&s.player.transform.position.x<136){s.player.transform.rotation=Quaternion.Euler(0,90,0);top=Mathf.Max(top,s.player.transform.position.y);yield return null;}c=default;Time.timeScale=1;Assert.Greater(s.player.transform.position.x,134,"ponte");Assert.Greater(top,4.5f,"il ponte sale alla città alta");foreach(var w in t.crowd.people)foreach(var k in w.t.GetComponentsInChildren<Collider>(true))k.enabled=true;
  // ogni bottega apre la sua pagina e gli abiti si provano addosso
  foreach(var id in new[]{"market","cafe","osteria","lotto","robi","farmacia"}){t.Show("shop:"+id);yield return null;yield return null;c=new Controls{escape=true};yield return null;c=default;yield return null;Assert.False(s.player.busy,id);}
  foreach(var id in new[]{"fashion","barber"}){t.TryOn(id);yield return null;yield return null;Assert.NotNull(GameObject.Find("Il mio omino"),id);c=new Controls{escape=true};yield return null;c=default;yield return null;yield return null;Assert.Null(GameObject.Find("Il mio omino"),id);}
  c=new Controls{view=true};yield return null;c=default;yield return null;yield return null;Assert.True(t.Third);Assert.NotNull(GameObject.Find("Il mio omino"));c=new Controls{view=true};yield return null;c=default;yield return null;Assert.False(t.Third);
  // le scale del Palace si salgono a piedi fino al secondo piano
  var hall=System.Array.Find(t.city.plan.places,q=>q.id=="palace");s.player.Teleport(new Vector3(hall.x+13.1f,hall.y+.4f,hall.z+4),0);c.move=Vector2.up;yield return new WaitForSeconds(3.4f);c=default;Assert.Greater(s.player.transform.position.y,hall.y+4.3f,"primo piano");
 }
}
