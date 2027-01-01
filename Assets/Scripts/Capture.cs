using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
namespace Hustle {
/// <summary>Collaudo automatico: COLLAUDO.bat apre il gioco vero, lo gira tutto da solo, fotografa, misura la fluidità e scrive un rapporto.</summary>
public class Capture:MonoBehaviour {
 public static bool Enabled=>!Application.isEditor&&Array.IndexOf(Environment.GetCommandLineArgs(),"-hustleQA")>=0;
 [RuntimeInitializeOnLoadMethod] static void Boot(){if(Enabled)new GameObject("Collaudo").AddComponent<Capture>();}
 string folder;int shots;readonly StringBuilder report=new StringBuilder();readonly List<(string where,float fps)> pace=new List<(string,float)>();
 public IEnumerator Shot(string name){
  yield return new WaitForSecondsRealtime(.25f);int from=Time.frameCount;float at=Time.realtimeSinceStartup;yield return new WaitForSecondsRealtime(.35f);pace.Add((name,(Time.frameCount-from)/Mathf.Max(.01f,Time.realtimeSinceStartup-at)));
  ScreenCapture.CaptureScreenshot(Path.Combine(folder,(++shots).ToString("00")+"-"+name+".png"));yield return new WaitForSecondsRealtime(.2f);
 }
 public void Note(string s)=>report.Append("- ").Append(s).Append('\n');
 IEnumerator Start(){
  Application.runInBackground=true;QualitySettings.vSyncCount=0;Application.targetFrameRate=-1;folder=Path.GetFullPath(Path.Combine(Application.dataPath,"../../../Logs/collaudo"));
  Directory.CreateDirectory(folder);foreach(var f in Directory.GetFiles(folder,"*.png"))File.Delete(f);yield return new WaitForSecondsRealtime(2);
  var town=UnityEngine.Object.FindAnyObjectByType<Town>();if(!town)Note("LA CITTÀ NON SI È MONTATA");
  else{var steps=town.Tour(this);while(true){object now=null;bool more;try{more=steps.MoveNext();if(more)now=steps.Current;}catch(Exception e){Debug.LogException(e);Note("Giro interrotto: "+e.Message);break;}if(!more)break;yield return now;}}
  Write();yield return new WaitForSecondsRealtime(.5f);Application.Quit();
 }
 void Write(){
  var bad=new SortedSet<string>();foreach(var r in UnityEngine.Object.FindObjectsByType<Renderer>())foreach(var m in r.sharedMaterials){if(!m)bad.Add("materiale assente su "+r.name);else if(!m.shader||!m.shader.isSupported||m.shader.name.Contains("InternalError"))bad.Add("shader non valido: "+m.name);}
  var all=pace.Select(p=>p.fps).OrderBy(f=>f).ToList();var b=new StringBuilder("COLLAUDO HUSTLE "+Application.version+"\n"+SystemInfo.graphicsDeviceName+"  "+Screen.width+"x"+Screen.height+"  qualità "+QualitySettings.names[QualitySettings.GetQualityLevel()]+"\n\n");
  b.Append("ERRORI: ").Append(Diario.Count).Append('\n');if(Diario.Count>0)b.Append(Diario.Text).Append('\n');b.Append("\nMATERIALI: ").Append(bad.Count==0?"tutto a posto":string.Join("\n  ",bad.Take(30))).Append("\n\nFLUIDITÀ: ");
  if(all.Count>0){b.Append("media ").Append(Mathf.RoundToInt(all.Average())).Append(", minimo ").Append(Mathf.RoundToInt(all[0])).Append("\nI cinque punti più lenti:\n");foreach(var p in pace.OrderBy(p=>p.fps).Take(5))b.Append("  ").Append(Mathf.RoundToInt(p.fps)).Append("  ").Append(p.where).Append('\n');}
  b.Append("\nGIRO:\n").Append(report);try{File.WriteAllText(Path.Combine(folder,"rapporto.txt"),b.ToString());}catch(Exception e) when(e is IOException||e is UnauthorizedAccessException){}Debug.Log(b.ToString());
 }
}
public partial class Town {
 /// <summary>Il giro del collaudo: strade, interni, finestre, telefono, tavoli, guida, lanci, serata piena, notte. Le partite salvate non si toccano.</summary>
 public IEnumerator Tour(Capture c){
  Controls input=default;player.Read=()=>input;player.busy=false;var rest=new WaitForSecondsRealtime(.5f);
  void Aim(Vector3 from,Vector3 at){from.y=City.Near(from)+.08f;var d=at-from;player.Teleport(from,Mathf.Atan2(d.x,d.z)*Mathf.Rad2Deg);}
  if(Array.IndexOf(Environment.GetCommandLineArgs(),"-hustleGente")>=0){for(int i=0;i<12;i++)for(int k=0;k<4;k++)sim.Execute(k<3?"win 30000":"bank in 90000");sim.Tick(11*60-sim.Minute);foreach(var v in Venues.All){Send("venue "+v.Id);foreach(var q in v.Room)for(int i=0;i<q.Value;i++)Send("fit "+v.Id+" "+q.Key);}var only=People1(c,Aim);while(only.MoveNext())yield return only.Current;yield break;}
  if(Array.IndexOf(Environment.GetCommandLineArgs(),"-hustlePunti")>=0){var only=Points1(c,Aim);while(only.MoveNext())yield return only.Current;yield break;}
  void Rich(){for(int i=0;i<4;i++)sim.Execute("win 30000");sim.Execute("bank in 60000");}
  // strade: ogni negozio visto dal marciapiede di fronte
  sim.Tick(11*60-sim.Minute);foreach(var p in city.plan.places){if(p.w<=0)continue;var door=new Vector3(p.x,p.y,p.z);Aim(door+Quaternion.Euler(0,p.r,0)*new Vector3(1.5f,0,-7),door);yield return c.Shot("strada-"+p.id);}
  c.Note("Strade viste: "+city.plan.places.Count(p=>p.w>0));
  // i luoghi che nessuna porta fa vedere
  foreach(var (name,from,at) in new[]{("grotta",new Vector3(0,0,-38),new Vector3(-1,0,-44)),("vicolo",new Vector3(0,0,-16),new Vector3(0,0,10)),("ponte",new Vector3(66,0,22),new Vector3(110,0,22)),("galleria-ovest",new Vector3(52,0,66),new Vector3(80,0,66)),("galleria-est",new Vector3(160,0,66),new Vector3(130,0,66)),("collina-strada",new Vector3(270,0,12),new Vector3(300,0,10)),("collina-cima",new Vector3(306,0,20),new Vector3(200,0,20)),("rotonda",new Vector3(195,0,30),new Vector3(203,0,46)),("baia",new Vector3(139,0,-6),new Vector3(110,0,-10)),("giardini",new Vector3(-55,0,77),new Vector3(-40,0,60))}){Aim(from,at);yield return rest;yield return c.Shot("luogo-"+name);}
  var park=city.plan.items.FirstOrDefault(q=>q.m=="Skatepark");if(park!=null){Aim(new Vector3(park.x-9,0,park.z-9),new Vector3(park.x,0,park.z));yield return rest;yield return c.Shot("luogo-skatepark");}
  // interni e finestre
  for(int i=0;i<12;i++)Rich();Send("buy phone");foreach(var p in city.plan.places){if(p.w<=0)continue;var q=new Vector3(p.x,p.y,p.z);var turn=Quaternion.Euler(0,p.r,0);Aim(q+turn*new Vector3(0,0,1.6f),q+turn*new Vector3(0,0,6));yield return c.Shot("dentro-"+p.id);}
  foreach(var v in Venues.All){Send("venue "+v.Id);foreach(var q in v.Room)for(int i=0;i<q.Value;i++)Send("fit "+v.Id+" "+q.Key);Send("hire 0 "+v.Id+" 0");}
  foreach(var s in Shelves.Shops.Keys.Select(k=>"shop:"+k).Concat(new[]{"pawn","cars","desk","atm","venue:laundry","venue:palace","dock:depot","dock:garage","bus:borgo","rob:jewel"})){Show(s);yield return c.Shot("finestra-"+s.Replace(':','-'));if(panel!=null)Close();}
  foreach(var s in new[]{"fashion","barber"}){Fit(s);yield return rest;yield return c.Shot("camerino-"+s);if(panel!=null)Close();}
  Aim(new Vector3(0,0,-14),new Vector3(0,0,20));way=new Vector3(312,0,26);yield return c.Shot("navigatore");map=player.busy=true;yield return c.Shot("mappa");map=player.busy=false;way=null;
  if(sim.HasPhone){phone.Skin=Look.Tone(Look.Skins[look.skin]);phone.Sleeve=Look.Tone(Look.Tops[look.top]);phone.Toggle();player.busy=true;for(int i=0;i<Phone.Apps;i++){phone.App=i;yield return c.Shot("telefono-"+i);}if(phone.Open)phone.Toggle();player.busy=false;}
  // retri arredati, tavoli e slot
  foreach(var v in Venues.All){var m=city.Fitted(v.Id).FirstOrDefault().at;if(!m){c.Note("Nessun arredo montato: "+v.Name);continue;}Aim(m.position-m.forward*2.6f,m.position);yield return rest;yield return c.Shot("retro-"+v.Id);}
  foreach(var k in new[]{"slot","blackjack","roulette","baccarat"}){foreach(var a in city.plan.acts)if(a.kind==k){Aim(a.Pos-Vector3.forward,a.Pos);yield return rest;Use(a);break;}yield return rest;if(game==null){c.Note("Il tavolo non si apre: "+k);continue;}yield return c.Shot("gioco-"+k);input.use=true;yield return null;input=default;yield return new WaitForSecondsRealtime(4);yield return c.Shot("gioco-"+k+"-dopo");for(int i=0;i<20&&game!=null;i++){LeaveTable();if(game!=null){input.jump=true;yield return null;input=default;yield return rest;}}}
  {var part=People1(c,Aim);while(part.MoveNext())yield return part.Current;}
  // lanci e bucce
  Send("buy pomodoro");Send("buy torta");var w=crowd.people.FirstOrDefault(q=>q.body.gameObject.activeSelf&&!q.clerk&&!q.inside);
  if(w!=null)foreach(var id in new[]{"pomodoro","torta"}){Aim(w.t.position+w.t.forward*2.4f,w.t.position);yield return null;Arm(id);yield return new WaitForSecondsRealtime(.8f);yield return c.Shot("mano-"+id);input.press=true;yield return null;input=default;yield return new WaitForSecondsRealtime(.3f);yield return c.Shot("lancio-"+id);Stow();}
  ClearFoes();Faced(new Flying{id="torta",v=Vector3.forward});yield return c.Shot("torta-in-faccia");Arm("buccia");yield return new WaitForSecondsRealtime(.8f);yield return c.Shot("mano-buccia");Stow();Lay1(1,Here+player.transform.forward*1.5f);yield return c.Shot("buccia");
  // guida
  Aim(new Vector3(0,0,-20),Vector3.zero);foreach(var id in new[]{"CarCity","Scooter","Skateboard"}){Deliver(id,Here+Vector3.right*.1f,0,1);Enter();input.move=Vector2.up;yield return new WaitForSecondsRealtime(2.5f);yield return c.Shot("guida-"+id);input=default;if(driving)Leave();}
  // serata piena
  sim.Tick(18*60-sim.Minute);hallNow=null;var club=city.Fitted("club").FirstOrDefault().at;if(club){Aim(club.position-club.forward*3,club.position);yield return new WaitForSecondsRealtime(1.5f);if(!Send("rush go club"))c.Note("La serata piena non parte: "+sim.RushBar(Venues.Find("club")));
   for(int i=0;i<14;i++){yield return new WaitForSecondsRealtime(1.5f);if(sim.Party!=null&&sim.Party.Asks.Count>1)Send("rush do "+sim.Party.Asks[0].Id);if(i==7)yield return c.Shot("serata");}if(trolley){Aim(trolley.position+trolley.forward*-2,trolley.position);yield return c.Shot("serata-carrello");}else c.Note("Il carrello non ha trovato posto");}
  // notte, pugni, letto e premi
  sim.Tick(Mathf.Max(0,22*60-sim.Minute));foreach(var p in new[]{new Vector3(0,0,-12),new Vector3(0,0,30),new Vector3(187,0,58),new Vector3(150,0,0)}){Aim(p,p+Vector3.forward*5);yield return rest;yield return c.Shot("notte-"+(int)p.x+"-"+(int)p.z);}
  Aim(new Vector3(0,0,-12),Vector3.zero);var foe=Challenge(Look.Any(new System.Random(4)),Here+Vector3.forward*1.6f,null,"");yield return new WaitForSecondsRealtime(1.2f);yield return c.Shot("pugni");if(foes.Contains(foe))Release(foe);ClearFoes();health=Vigor.Max;
  sim.Execute("gag hit");sim.Execute("gag hit");sim.Execute("gag slip");Send("sleep");yield return new WaitForSecondsRealtime(2.6f);yield return c.Shot("premi");honorAge=99;
  c.Note("Giorno "+sim.Day+", locali "+sim.Mine.Count()+", persone in giro "+crowd.people.Count);c.Note("Microfoni: "+Microphone.devices.Length);c.Note("Salvataggio: "+(new Sim(1).Load(sim.Save())?"si rilegge":"NON SI RILEGGE"));
 }
}
}
