using System;
using System.Collections;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Collaudo di auto, macchine, stanza del Principale, magazzino, squadra e distanza fra le persone. Da solo: -hustleQA -hustleGente.</summary>
public partial class Town {
 float least1;int clash1,frames1;string worst1="";
 /// <summary>Per qualche secondo guarda ogni coppia vicina in cui almeno uno cammina: quante volte i corpi entrano uno nell'altro.</summary>
 IEnumerator Gauge(float seconds){
  least1=99;clash1=frames1=0;worst1="";for(float t=0;t<seconds;t+=Time.deltaTime){yield return null;frames1++;bool hit=false;
   for(int i=0;i<bodies.Count;i++)for(int j=i+1;j<bodies.Count;j++){var a=bodies[i];var b=bodies[j];if(!a.Free&&!b.Free||a==me1||b==me1||!a.T||!b.T)continue;var d=a.T.position-b.T.position;if(Mathf.Abs(d.y)>1.2f||(a.T.position-Here).sqrMagnitude>900)continue;d.y=0;float m=d.magnitude;if(m<least1){least1=m;worst1=a.T.name+" / "+b.T.name+(a.Pass>0||b.Pass>0?" (passaggio forzato)":"");}hit|=m<.34f;}
   if(hit)clash1++;}
 }
 string Gauged=>"distanza minima "+least1.ToString("F2")+" m, fotogrammi con corpi uno nell'altro "+clash1+" su "+frames1+(worst1==""?"":"  ·  "+worst1);
 /// <summary>Solo le ultime novità: volo d'entrata, mongolfiera, area VIP, lavanderia, palestra, letti, fiori, osservatorio. Da solo: -hustleQA -hustlePunti.</summary>
 IEnumerator Points1(Capture c,Action<Vector3,Vector3> aim){
  var rest=new WaitForSecondsRealtime(.45f);sim.Tick(11*60-sim.Minute);
  IEnumerator High(string n,Vector3 eye,Vector3 look){aim(new Vector3(eye.x,0,eye.z),look);yield return null;player.enabled=false;float until=Time.realtimeSinceStartup+.6f;while(Time.realtimeSinceStartup<until){player.eye.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(look-eye));yield return null;}yield return c.Shot(n);player.enabled=true;}
  // fiori, cespugli, osservatorio: davanti a ogni modello, alla sua quota
  Vector3 On(string m,int k,Vector3 off){var i=city.plan.items.Where(q=>q.m==m).ElementAtOrDefault(k);return i==null?Vector3.zero:new Vector3(i.x,i.y,i.z)+Quaternion.Euler(0,i.r,0)*off;}
  foreach(var (n,m,k,from,to) in new[]{("aiuola","FlowerBed",0,new Vector3(.9f,1.6f,-3.2f),Vector3.up*.35f),("aiuola-fila","FlowerBed",4,new Vector3(-4,1.7f,-4),new Vector3(3,.4f,0)),("aiuola-tonda","FlowerRound",0,new Vector3(1,1.7f,-3.4f),Vector3.up*.4f),("aiuola-palace","FlowerRound",1,new Vector3(3,1.7f,-5),Vector3.up*.8f),("cespuglio","Bush",0,new Vector3(.4f,1.6f,-3),Vector3.up*.4f),("cespuglio-rose","BushRose",0,new Vector3(.4f,1.6f,-3),Vector3.up*.4f),("cespuglio-azalea","BushAzalea",5,new Vector3(.4f,1.6f,-3),Vector3.up*.4f),("osservatorio","Osservatorio",0,new Vector3(3,1.8f,-11),Vector3.up*3.2f),("osservatorio-alto","Osservatorio",0,new Vector3(-6,8,-9),Vector3.up*3.6f),("vaso-socio","Planter",0,new Vector3(.3f,1.6f,-2.2f),Vector3.up*.5f),("fermata-socio","BusStop",0,new Vector3(2,1.7f,-5),Vector3.up*1.2f),("mongolfiera-prato","Mongolfiera",0,new Vector3(3,2,-13),Vector3.up*6)}){var at=On(m,k,to);if(at==Vector3.zero)continue;var h=High(n,On(m,k,from),at);while(h.MoveNext())yield return h.Current;}
  foreach(var (n,eye,look) in new[]{("finestre-1",new Vector3(-20,1.7f,21),new Vector3(-18.5f,6,30)),("finestre-2",new Vector3(-20,5.6f,6),new Vector3(-21,6,14)),("finestre-3",new Vector3(32,5.7f,64),new Vector3(31,10,74)),("finestre-4",new Vector3(206,6.8f,29),new Vector3(206,10,20)),("bocce-strada",new Vector3(-28,1.7f,-8),new Vector3(-20,1,-4)),("corso",new Vector3(40,1.7f,22),new Vector3(-20,2,22)),("collina-strada",new Vector3(270,6.8f,12),new Vector3(300,8,10)),("giardini",new Vector3(-55,5.8f,77),new Vector3(-40,5,60))}){var h=High(n,eye,look);while(h.MoveNext())yield return h.Current;}
  // le sale del socio: dalla porta e dal fondo
  for(int i=0;i<48;i++)sim.Execute("win 30000");sim.Execute("bank in 900000");foreach(var v in Venues.All)Send("venue "+v.Id);{var v=Venues.All.First(q=>q.Id=="club");foreach(var q in v.Room)for(int i=0;i<q.Value;i++)Send("fit club "+q.Key);}yield return rest;
  foreach(var (n,id,from,yaw) in new[]{("lavanderia","laundry",new Vector3(0,.1f,1.2f),0f),("lavanderia-lato","laundry",new Vector3(1.8f,.1f,5.8f),-95f),("palestra","gym",new Vector3(1,.1f,1),25f),("palestra-lato","gym",new Vector3(1.6f,.1f,2.4f),-50f),("alimentari","market",new Vector3(0,.1f,1.2f),0f)}){var p=city.plan.places.First(q=>q.id==id);var t=Quaternion.Euler(0,p.r,0);player.Teleport(new Vector3(p.x,p.y,p.z)+t*from,p.r+yaw);yield return rest;yield return rest;yield return c.Shot(n);}
  aim(new Vector3(0,0,-42),new Vector3(2.7f,0,-48));yield return rest;yield return c.Shot("grotta-letti");
  sim.Tick(21*60-sim.Minute);{var q=city.Placed("club","vip").FirstOrDefault();if(!q)c.Note("AREA VIP ASSENTE");else foreach(float s in new[]{-1.6f,1.8f}){player.Teleport(q.TransformPoint(new Vector3(s,.1f,4.2f)),q.eulerAngles.y+180+s*-9);yield return new WaitForSecondsRealtime(2);yield return c.Shot("area-vip"+(s<0?"":"-2"));}}
  sim.Tick(1440+11*60-sim.Minute);yield return rest;
  // mongolfiera: si sale davvero e si guarda giù
  {int k=things.FindIndex(q=>q.use=="balloon");var t=k<0?default:things[k];if(k<0)c.Note("MONGOLFIERA SENZA COMANDO");else{aim(t.at+new Vector3(0,0,-2.5f),t.at);yield return rest;Launch1();yield return new WaitForSecondsRealtime(1);var at=Here;if(!Sailing)c.Note("LA MONGOLFIERA NON PARTE");
   foreach(float w in new[]{26f,40f}){while(sail>=0&&sail<w)yield return null;yield return c.Shot("mongolfiera-volo-"+w);}sail=Sail-.9f;yield return new WaitForSecondsRealtime(1.6f);c.Note("Mongolfiera: in volo "+Sailing+", a terra a "+Here.ToString("F1")+" partita da "+at.ToString("F1"));if(Here.y<City.Near(Here)-.3f||Here.y>12)c.Note("SCESI NEL POSTO SBAGLIATO");}}
  // volo d'entrata
  FlyIn(true);foreach(float w in new[]{1.4f,5f,Flight+Dive+Wake+.1f}){while(arrival>=0&&arrival<w)yield return null;if(arrival>=0)yield return c.Shot("entrata-"+(int)w);}yield return rest;c.Note("Entrata: finita "+!Arriving+", comandi liberi "+!player.busy);
 }
 IEnumerator People1(Capture c,Action<Vector3,Vector3> aim){
  var rest=new WaitForSecondsRealtime(.6f);
  // auto in mostra e sul ponte: si vedono e non ci si entra
  foreach(var i in city.plan.items.Where(q=>q.m.StartsWith("Car")&&Traffic.Known(q.m))){var at=new Vector3(i.x,i.y,i.z);if(!Physics.CheckBox(at+Vector3.up*.7f,new Vector3(.4f,.3f,1.2f),Quaternion.Euler(0,i.r,0),1,QueryTriggerInteraction.Ignore))c.Note("AUTO SENZA OSTACOLO: "+i.m);}
  foreach(var id in new[]{"cars","garage"}){var p=city.plan.places.First(q=>q.id==id);var turn=Quaternion.Euler(0,p.r,0);var o=new Vector3(p.x,p.y,p.z);foreach(float s in new[]{-2.5f,2.5f}){aim(o+turn*new Vector3(-s*.3f,0,1.2f),o+turn*new Vector3(s*1.6f,0,5));yield return rest;yield return c.Shot("auto-"+id+(s<0?"-sinistra":"-destra"));}}
  foreach(var id in new[]{"laundry","gym"}){var p=city.plan.places.First(q=>q.id==id);var turn=Quaternion.Euler(0,p.r,0);var o=new Vector3(p.x,p.y,p.z);aim(o+turn*new Vector3(-15,0,-5),o+turn*new Vector3(-9,0,6));yield return rest;yield return c.Shot("fianco-"+id);}
  // il Principale, le sue macchine, le guardie
  Act("principale");Act("magazzino");BuildBoss();player.Teleport(L1(new Vector3(0,.05f,1.3f)),0);yield return rest;yield return rest;yield return c.Shot("principale-entrata");player.Teleport(L1(new Vector3(1.4f,.05f,5.6f)),205);yield return rest;yield return c.Shot("principale-porta");player.Teleport(L1(new Vector3(-1,.05f,4)),90);yield return rest;yield return c.Shot("principale-colore");player.Teleport(L1(new Vector3(0,.05f,3.6f)),-80);yield return rest;yield return c.Shot("principale-stampanti");
  Show("lab");yield return c.Shot("principale-listino");Close();c.Note("Principale: stanza "+(lab1?"montata":"ASSENTE")+", guardie "+gorillas.Count+", macchine sue "+his.Count);
  Send("lab printer");Send("lab colour");Send("lab rackbuy");Send("lab rackbuy");Send("lab reel 8");if(Send("lab place printer"))c.Note("MACCHINA MONTATA SENZA MAGAZZINO");
  aim(D1(new Vector3(3,0,-9)),D1(new Vector3(0,0,0)));yield return rest;yield return c.Shot("magazzino-fuori");Show("deposito");yield return c.Shot("magazzino-vendita");Close();if(!Send("lab depot"))c.Note("IL MAGAZZINO NON SI COMPRA");
  aim(D1(new Vector3(.3f,0,-3.4f)),D1(new Vector3(0,0,5)));yield return new WaitForSecondsRealtime(1.6f);yield return c.Shot("magazzino-portone");if(Physics.CheckCapsule(D1(new Vector3(0,.5f,.1f)),D1(new Vector3(0,1.5f,.1f)),.35f,1,QueryTriggerInteraction.Ignore))c.Note("IL PORTONE NON FA PASSARE");
  player.Teleport(D1(new Vector3(0,.1f,2.5f)),238);yield return rest;if(!InDepot)c.Note("NON RISULTA DENTRO IL MAGAZZINO");
  // si posa davvero: una per una dalla barra, dove guarda chi la posa
  foreach(var (id,x,z,yaw) in new[]{("stampante",-3.4f,3f,-90f),("coloratrice",3.2f,2.6f,90f),("scaffale",3.4f,5.4f,90f),("scaffale",0f,6.6f,0f)}){player.Teleport(D1(new Vector3(x,.1f,z)),238+yaw);yield return null;Unwrap(id);for(int i=0;i<30&&placing!=null;i++){PlaceTick(default,.05f);if(i==20&&(id=="stampante"||z>6)){yield return c.Shot("posa-"+id);}}if(placing==null){c.Note("ANTEPRIMA ASSENTE: "+id);continue;}if(!placeOk)c.Note("QUI NON CI STAVA: "+id);PlaceTick(new Controls{use=true},.05f);if(placing!=null){c.Note("NON SI POSA: "+id);PutAway();}yield return null;}
  player.Teleport(D1(new Vector3(0,.1f,2.9f)),238+20);yield return null;Unwrap("stampante");if(placing!=null){c.Note("ANTEPRIMA SENZA MACCHINA");PutAway();}
  for(int i=0;i<3;i++){Send("lab printer");Send("lab place printer");}Send("lab load 0");yield return rest;player.Teleport(D1(new Vector3(.8f,.1f,3)),238-75);yield return rest;yield return c.Shot("magazzino-stampanti");
  sim.Tick(Lab.Print+1);Send("lab take 0");Send("lab mix");player.Teleport(D1(new Vector3(1.6f,.1f,2.6f)),238+95);yield return rest;yield return c.Shot("magazzino-colore");sim.Tick(Lab.Paint+1);Send("lab rack");player.Teleport(D1(new Vector3(-4,.1f,1.2f)),238+40);yield return rest;yield return c.Shot("magazzino-scaffali");c.Note("Magazzino: macchine "+machines.Count+", scaffali "+racks.Count+", fiches "+sim.Works.Stock);
  for(int i=0;i<2;i++)if(sim.Hand(Sim.Yard[i].role)==null&&!Send("lab hire "+i))c.Note("OPERAIO NON ASSUNTO "+i);player.Teleport(D1(new Vector3(-1.2f,.1f,1.2f)),238+15);yield return new WaitForSecondsRealtime(8);yield return c.Shot("operai-1");yield return new WaitForSecondsRealtime(7);yield return c.Shot("operai-2");c.Note("Operai: "+hands1.Count(h=>h.body)+" nel magazzino");
  player.Teleport(D1(new Vector3(0,.1f,9.2f)),238+180);yield return rest;yield return c.Shot("magazzino-dal-fondo");Send("lab pack");
  // le guardie del Palace, fuori e dentro
  for(int k=0;k<30&&sim.Hired(Venues.Find("palace"),"Bodyguard")<4;k++){Send("crew palace");sim.Tick(360);}sim.Sealed.Clear();
  {var p=city.plan.places.First(q=>q.id=="palace");var o=new Vector3(p.x,p.y,p.z);aim(o+new Vector3(0,0,-7),o+new Vector3(0,0,1));yield return new WaitForSecondsRealtime(1.5f);yield return c.Shot("palace-guardie-fuori");player.Teleport(o+new Vector3(0,.3f,6.5f),180);yield return new WaitForSecondsRealtime(1.5f);yield return c.Shot("palace-guardie-dentro");c.Note("Bodyguard del Palace: "+sim.Staff.Count(w=>w.Place=="palace"&&w.Role=="Bodyguard"));}
  // montagna e tunnel, dai punti segnalati
  foreach(var (n,f,t2) in new[]{("ringhiera-roccia",new Vector3(72,0,42),new Vector3(74.6f,0,47)),("ringhiera-ponte-nord",new Vector3(70.5f,0,32),new Vector3(72.5f,0,28)),("ringhiera-ponte-sud",new Vector3(67.5f,0,12),new Vector3(70.5f,0,16)),("ringhiera-pontile",new Vector3(70,0,-5.2f),new Vector3(75,0,-5)),("monte-vicolo",new Vector3(74,0,40),new Vector3(72,0,56)),("monte-tunnel",new Vector3(72,0,20),new Vector3(82,0,45)),("monte-riva",new Vector3(60,0,60),new Vector3(100,0,70))}){aim(f,t2);yield return rest;yield return c.Shot(n);}
  // squadra al completo in ogni locale, poi la sala guardata mentre si riempie
  for(int k=0;k<40&&sim.Mine.Any(v=>sim.Desks(v).Count(d=>d.dealer==null)>1);k++){for(int i=sim.Candidates.Count-1;i>=0;i--){var w=sim.Candidates[i];Send("hire "+i+" "+w.Place);}sim.Tick(360);}
  sim.Execute("dev fiches");sim.Sealed.Clear();while((int)(sim.Minute/60)!=18)sim.Tick(30);
  foreach(var v in Venues.All.Where(q=>!q.Palace&&city.plan.rears!=null&&city.plan.rears.Any(r=>r.place==q.Id))){
   sim.Sealed.Clear();var r=city.plan.rears.First(q=>q.place==v.Id);var t=Quaternion.Euler(0,r.r,0);var door=new Vector3(r.x,r.y,r.z);{var q=door+t*new Vector3(.9f,0,v.Id=="garage"?-2.1f:-4.2f);q.y=City.Near(new Vector3(q.x,r.y+.3f,q.z))+.1f;player.Teleport(q,r.r);}yield return new WaitForSecondsRealtime(1.5f);yield return c.Shot("guardie-"+v.Id);
   if(v.Id=="laundry"){Send("open laundry 0");player.Teleport(door+t*new Vector3(0,.1f,-2),r.r);yield return new WaitForSecondsRealtime(1.5f);c.Note("Porta chiusa da noi: scritta «"+hotText+"», clienti "+sim.Guests(v));yield return c.Shot("riapri-porta");hot?.Invoke();yield return new WaitForSecondsRealtime(1.5f);c.Note("Dopo E: aperta "+sim.BackOpen(v)+", clienti "+sim.Guests(v));}
   player.Teleport(door+t*new Vector3(0,.1f,1.6f),r.r);yield return new WaitForSecondsRealtime(1.4f);var g=Gauge(10);while(g.MoveNext())yield return g.Current;yield return c.Shot("sala-"+v.Id);c.Note("Sala "+v.Name+": "+Gauged);
   int staffed=0,placed=0,offered=0;foreach(var (kind,at,on) in floor.tables.ToList()){if(!on)continue;staffed++;if(!floor.Hands.TryGetValue(at,out var h)||!h)continue;var spot=at.TransformPoint(Floor.Dealer(kind))-h.position;spot.y=0;if(spot.magnitude<.35f)placed++;
    // da dove sta un giocatore in piedi, guardando il croupier
    bool ok=false;foreach(var side in new[]{new Vector3(0,0,-1.9f),new Vector3(2.1f,0,0),new Vector3(-2.1f,0,0)}){var q=at.TransformPoint(side);player.Teleport(q+Vector3.up*.05f,0);var d=at.position-player.transform.position;player.Teleport(player.transform.position,Mathf.Atan2(d.x,d.z)*Mathf.Rad2Deg);if(sim.Carried<1)sim.Execute("lab used 500");yield return null;yield return null;yield return null;ok|=TablesBy(player.transform.position,player.eye.transform).Any(z=>z.at==at);}if(ok)offered++;}
   c.Note("Croupier "+v.Name+": "+staffed+" in servizio, "+placed+" al loro posto, "+offered+" a portata di valigetta");}
  // i tre bicchieri con la gente attorno
  sim.Tick(11*60+1440-sim.Minute);aim(new Vector3(0,0,-20),new Vector3(0,0,0));yield return rest;var cw=crowd.people.Find(w=>!w.clerk&&!w.inside&&w.body.uniform==""&&w.t.gameObject.activeInHierarchy);
  if(cw!=null){cw.t.position=new Vector3(.4f,City.Near(new Vector3(.4f,0,-18.4f)),-18.4f);yield return null;if(street.Pitch(cw)){crowd.Gather(street.Desk,10);var g=Gauge(24);while(g.MoveNext())yield return g.Current;yield return c.Shot("bicchieri-folla");c.Note("Tre bicchieri: curiosi "+crowd.Watching+", "+Gauged);street.Exit();}else c.Note("IL CARTONE NON SI APRE");}
  aim(new Vector3(0,0,-12),new Vector3(0,0,20));{var g=Gauge(15);while(g.MoveNext())yield return g.Current;}c.Note("Strada: "+Gauged);
 }
}
}
