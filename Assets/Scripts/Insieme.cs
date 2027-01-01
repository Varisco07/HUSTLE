using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Le scene che riguardano tutta la banda. Regola: ciò che cambia la città (Barone, debito, finale) lo vivono tutti e si decide insieme;
/// ciò che insegna (Zia Rosa, Gino, i capitoli) ognuno lo vede quando ci arriva lui.
/// </summary>
public partial class Town {
 // ---------------------------------------------------------------- il Barone è di tutti
 int baronStage=-1;Vector3 baronAt;string baronWith="";float baronSeen=-99;
 /// <summary>Il Barone sceso dall'auto, qui o nella partita di chi ospita.</summary>
 Puppet Boss=>limo!=null&&limo.boss?limo.boss:baronStage>=0?coop.Actor("barone"):null;
 /// <summary>È sceso: chi ospita lo dice a tutti.</summary>
 void BaronHere(int stage1,Vector3 at,string with){
  baronStage=stage1;baronAt=at;baronWith=with;baronSeen=Time.time;if(coop.Hosting)coop.Cast("n,1,"+stage1+","+N3(at.x)+","+N3(at.y)+","+N3(at.z)+","+with.Replace(","," "));
  Meet(Tale.Baron);bool near1=(at-Here).sqrMagnitude<32*32;if(!near1&&coop.Online)Tell("Il Barone ha fermato "+(with==""?"uno di voi":with)+". È segnato sulla mappa: se fai in tempo, senti anche tu");
 }
 void BaronGone(){if(baronStage<0)return;if(coop.Hosting)coop.Cast("n,0");baronStage=-1;if(panel=="barone")Close();}
 /// <summary>Uno comincia a parlarci: chi è lì intorno e ha le mani libere vede la stessa scena.</summary>
 void BaronTalk(bool mine){
  void Open(){Show("barone");if(baronStage>=0)Sound.Speak(scenes[baronStage].says,Tale.Baron,false,1,.7f);}
  if(mine){Open();if(coop.Online)coop.Cast("n,2");return;}
  if(panel==null&&!player.busy&&!player.seated&&!driving&&game==null&&chat1==null&&(baronAt-Here).sqrMagnitude<15*15)Open();
 }
 static readonly string[] baronEcho={"Educato. Mi piace. Per ora.","Ah. Allora c'è speranza di divertirsi."};
 void BaronAnswer(int i,bool mine,string who){
  if(Boss)crowd.Say(Boss.transform,baronEcho[i]);if(panel=="barone")Close();
  if(mine){Send("baron "+baronStage+" "+i);if(coop.Online)coop.Cast("n,3,"+i+","+nick.Replace(","," "));}else if(baronStage>=0)Tell(who+" gli ha risposto: «"+(i==0?scenes[baronStage].soft:scenes[baronStage].hard)+"»");
 }
 void HeardBaron(string[] a){
  float F(int i)=>i<a.Length&&float.TryParse(a[i],System.Globalization.NumberStyles.Float,System.Globalization.CultureInfo.InvariantCulture,out float v)&&!float.IsNaN(v)?Mathf.Clamp(v,-400,400):0;
  switch((int)F(1)){case 0:baronStage=-1;if(panel=="barone")Close();break;case 1:if(a.Length>6)BaronHere(Mathf.Clamp((int)F(2),0,scenes.Length-1),new Vector3(F(3),F(4),F(5)),a[6]);break;case 2:BaronTalk(false);break;case 3:if(a.Length>3)BaronAnswer(Mathf.Clamp((int)F(2),0,1),false,a[3]);break;}
 }
 // ---------------------------------------------------------------- ciò che succede una volta sola lo vedono tutti
 int freeSeen1=-1,endSeen1=-1;
 void Milestones(){
  if(Lobbying||SkipLobby||Capture.Enabled)return;int f=sim.Done("free"),e=sim.Done("end");
  if(freeSeen1>=0&&f>freeSeen1)Card(new Frame{kind=2,big="Debito saldato",small="Il Barone non ha più niente da chiedervi",stars=3});
  if(endSeen1>=0&&e>endSeen1){if(panel=="bivio")Close();finaleAge=-.6f;Sound.Play("timbro",1);Sound.Play("missione",.9f);Save();}
  freeSeen1=f;endSeen1=e;if(baronStage>=0&&coop.Guest&&Time.time-baronSeen>70)baronStage=-1;
 }
 // ---------------------------------------------------------------- chi si alza dal computer
 float absent;
 /// <summary>Da soli, dopo due minuti e mezzo senza toccare niente, la città si ferma: nessuno guadagna guardando altrove.</summary>
 void Absent(Controls c){
  bool here=c.move.sqrMagnitude>.01f||c.look.sqrMagnitude>.01f||c.use||c.jump||c.press||c.held||c.slot>0||c.escape||c.phone||c.map;if(here||coop.Online||player.paused||nap>=0||Capture.Enabled||SkipLobby){absent=0;return;}
  if((absent+=Time.unscaledDeltaTime)<150)return;absent=0;street.Pause(true);Screens.Away=true;
 }
 // ---------------------------------------------------------------- chi arriva a storia cominciata
 /// <summary>Un riassunto di Zia Rosa al telefono: mezzo minuto e si sa tutto.</summary>
 bool CatchUp(bool free){
  if(!coop.Guest||Seen1("rosa")||sim.Story<2&&sim.Done("won")<3)return false;if(!free)return true;Act("rosa");Act("gino");Act("trucco");if(sim.Done("slept")>0)Act("mattino");if(sim.Has("laundry"))Act("nastro");if(sim.Has("garage"))Act("cap3");if(sim.Has("palace"))Act("cap4");
  var mine=sim.Mine.Select(v=>v.Name).ToList();
  Speak(null,null,L(Tale.Rosa,"Pronto? Tu sei quello nuovo. Mettiti comodo, che la storia è lunga e io no."),
   L(Tale.Rosa,"Zio Ottavio si è giocato mezza città al Royal, poi è sparito. Il debito col Barone è rimasto a noi."),
   L(Tale.Rosa,mine.Count==0?"Per ora si campa coi tre bicchieri, in strada. Si mette da parte per la lavanderia del Corso.":"Davanti si lavora pulito, dietro si gioca. Le macchine nei retri vanno svuotate, e ci vuole gente in gamba."),
   L(Tale.Rosa,"I soldi in tasca sono tuoi. Il conto comune è di tutti: si versa agli sportelli, e da lì si comprano locali e slot."),
   L(Tale.Rosa,"Il resto te lo insegnano gli altri. Male, ma te lo insegnano."));return true;
 }
}
}
