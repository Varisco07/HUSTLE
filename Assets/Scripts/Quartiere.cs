using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Il quartiere risponde a quello che comprate: via il cartello e l'uomo del Barone, fuori i vostri stendardi, luci sul vicolo, e la gente che vi saluta per nome.
/// Tutto viene dallo stato comune, quindi è uguale per ogni giocatore.
/// </summary>
public partial class Town {
 sealed class Outpost {public Venue v;public Transform sign;public Puppet guard;public Vector3 at;public Layout.Place door;}
 List<Outpost> posts;Transform town1;string dressed;float townIn,helloIn=8,guardQuip;int ownedSeen=-1;
 static readonly string[] guardSays={"Qui comanda il Barone. Per ora.","Vuoi comprare? Con quali soldi, i tuoi?","Circolare. Anzi no: restare fuori.","Il Barone sa come ti chiami. Io no, ma lui sì."},farewell1={"Il Barone lo verrà a sapere. Cioè, glielo dico io.","E adesso dove vado? Avevo appena trovato l'ombra."};
 static readonly string[][] hellos={
  new[]{"Nipote di Ottavio? Hai le sue stesse mani.","Ancora coi bicchieri, eh?","Ti ho visto raccogliere lattine. Rispetto."},
  new[]{"Ehi, la lavanderia! Mi è tornata una camicia più pulita di me.","Sei quello della porta sul retro.","Buongiorno, capo. Si dice così, no?"},
  new[]{"Da quando ci siete voi si dorme meglio.","Se passa il Barone, io non ti ho visto.","Mia sorella cerca lavoro. È brava coi numeri.","Ciao! Stasera si gioca?"},
  new[]{"Capo! Un caffè lo offro io, stavolta.","Il quartiere è vostro. Lo dicono tutti, piano.","Mio figlio da grande vuole fare te."},
  new[]{"Il Barone chi?","Fate largo, passa il banco!","Suo zio sarebbe fiero. O invidioso."}};
 int Fame=>sim.Done("duel")>0?4:Mathf.Min(3,(sim.Mine.Count()+1)/2);
 Vector3 Beside(Layout.Place p,float side,float front){var q=new Vector3(p.x,p.y+.14f,p.z)+Quaternion.Euler(0,p.r,0)*new Vector3(side,0,-front);q.y=City.Near(q);return q;}
 void Quartiere(float dt){
  if((townIn-=dt)<0){townIn=.5f;Dress1();}
  if(posts==null)return;var me=player.transform.position;guardQuip-=dt;
  foreach(var o in posts){var g=o.guard;if(!g)continue;var d=me-g.transform.position;d.y=0;bool close=d.sqrMagnitude<30;g.pose=Motion.Pose.Cross;if(close)Turn1(g,d,dt);if(close&&guardQuip<0&&Street0){guardQuip=16+(float)dice.NextDouble()*12;crowd.Say(g.transform,guardSays[dice.Next(guardSays.Length)]);}}
  Hello1(dt,me);
 }
 void Dress1(){
  if(posts==null){posts=new List<Outpost>();town1=new GameObject("Quartiere").transform;town1.SetParent(transform,false);foreach(var v in Venues.All){var p=Spot(v.Id);if(p!=null)posts.Add(new Outpost{v=v,door=p,at=new Vector3(p.x,p.y,p.z)});}}
  var me=player.transform.position;bool plot=thug||brawler!=null;
  foreach(var o in posts){
   bool mine=sim.Has(o.v.Id),near1=(o.at-me).sqrMagnitude<(o.guard?85*85:70*70);
   if(!mine&&!o.sign)o.sign=city.Spawn("CartelloBarone",town1,Beside(o.door,o.door.w/2+.95f,.62f),o.door.r).transform;if(!mine&&o.sign&&!o.sign.GetComponent<BoxCollider>()){var c=o.sign.gameObject.AddComponent<BoxCollider>();c.center=Vector3.up*.6f;c.size=new Vector3(.74f,1.2f,.3f);}if(mine&&o.sign){Destroy(o.sign.gameObject);o.sign=null;}
   // un uomo solo per porta, e non dove il Barone sta già facendo una mossa
   bool stands=!mine&&near1&&!plot;if(stands&&!o.guard){o.guard=Cast1("Uomo del Barone",Look.Role("Bodyguard",new System.Random(o.v.Price+7)),Beside(o.door,-o.door.w/2-1.05f,.85f));o.guard.transform.rotation=Quaternion.Euler(0,o.door.r+180,0);}
   else if(!stands&&o.guard){if(mine&&near1){crowd.Say(o.guard.transform,farewell1[dice.Next(2)]);o.guard.pose=Motion.Pose.Stand;bye.Add((o.guard,o.guard.transform.position+Quaternion.Euler(0,o.door.r,0)*new Vector3(-16,0,-1),-1.6f));}else Destroy(o.guard.gameObject);o.guard=null;}
  }
  int owned=sim.Mine.Count();string key=string.Join(",",sim.Mine.Select(v=>v.Id));if(key==dressed)return;dressed=key;foreach(var t in banners)if(t)Destroy(t.gameObject);banners.Clear();
  // stendardi sui lampioni più vicini a ogni vostro locale, tre per uno
  var used=new HashSet<int>();var items=city.plan.items;foreach(var v in sim.Mine){var p=Spot(v.Id);if(p==null)continue;foreach(int i in Enumerable.Range(0,items.Length).Where(i=>items[i].m=="Lamp1"&&!used.Contains(i)).OrderBy(i=>(items[i].x-p.x)*(items[i].x-p.x)+(items[i].z-p.z)*(items[i].z-p.z)).Take(3)){var q=items[i];if((q.x-p.x)*(q.x-p.x)+(q.z-p.z)*(q.z-p.z)>45*45)continue;used.Add(i);banners.Add(city.Spawn("Stendardo",town1,new Vector3(q.x,q.y,q.z),q.r).transform);}}
  // dal secondo locale il vicolo si accende: un filo di luci in più per ogni acquisto
  float[] lanes={-3.4f,3.2f,-8.6f,8.4f,-14.2f};for(int i=0;i<owned-1&&i<lanes.Length;i++)banners.Add(city.Spawn("FiloLuci",town1,new Vector3(0,4.55f,lanes[i]),i%2*180).transform);
  if(ownedSeen>=0&&owned>ownedSeen){string s=owned==1?"I primi stendardi sui lampioni, e un uomo del Barone in meno":owned==2?"Altri stendardi, e un filo di luci sul vicolo dove tutto è cominciato":owned>=6?"In città non c'è più una porta che risponda al Barone":"Un cartello del Barone in meno, tre stendardi vostri in più";News("Il quartiere cambia",new[]{"","Si comincia","Vi hanno notati","La gente parla","Metà città","Quasi tutta","È vostra"}[Mathf.Min(6,owned)],s,Ui.Gold,"m_corona",6);}
  ownedSeen=owned;
 }
 readonly List<Transform> banners=new List<Transform>();
 /// <summary>Chi incrociate vi riconosce, sempre di più.</summary>
 void Hello1(float dt,Vector3 me){
  if((helloIn-=dt)>0||!Street0||crowd.lines.Count>1||sim.Heat>.6f)return;helloIn=1;var ahead=player.eye.transform.forward;
  foreach(var w in crowd.people){if(w.clerk||w.inside||w.lent||w.here||w.body.uniform!=""||!w.t.gameObject.activeInHierarchy)continue;var d=w.t.position-me;if(Mathf.Abs(d.y)>1.5f)continue;d.y=0;if(d.sqrMagnitude<2||d.sqrMagnitude>22||Vector3.Dot(ahead,d.normalized)<.6f)continue;
   var set=hellos[Fame];crowd.Say(w.t,set[dice.Next(set.Length)]);helloIn=(Fame==0?55:34-Fame*5)+(float)dice.NextDouble()*22;return;}
 }
}
}
