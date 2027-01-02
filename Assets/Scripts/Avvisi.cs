using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Un solo posto per tutto quello che il gioco ha da dire: in alto al centro, una cosa alla volta.
/// Le risposte a quello che stai facendo passano subito; le notizie aspettano il loro turno.
/// </summary>
public partial class Town {
 sealed class Alert {public string over,big,small,icon,who;public Color tone;public float life;public bool quick,call;}
 readonly LinkedList<Alert> alerts=new LinkedList<Alert>();Alert shownNow;float alertAge;
 public void Tell(string s){
  if(string.IsNullOrEmpty(s))return;var a=new Alert{small=s,tone=Ui.Ivory,life=Mathf.Clamp(1.8f+s.Length*.035f,2.4f,5),quick=true};
  if(shownNow!=null&&shownNow.quick){if(shownNow.small!=s)alertAge=0;shownNow=a;return;}for(var n=alerts.First;n!=null;n=n.Next)if(n.Value.quick){n.Value=a;return;}alerts.AddFirst(a);
 }
 /// <summary>Notizia di rilievo: missione, giorno, scoperta, traguardo, trucco nuovo.</summary>
 void News(string over,string big,string small,Color tone,string icon=null,float life=4){alerts.AddLast(new Alert{over=over,big=big,small=small,tone=tone,icon=icon,life=life});while(alerts.Count>6)alerts.Remove(alerts.First.Next);}
 /// <summary>Qualcuno scrive: la faccia e l'inizio del messaggio.</summary>
 void Call(string who,string text){text=Lingua.T(text);alerts.AddLast(new Alert{who=who,big=who,small=text.Length>92?text.Substring(0,text.LastIndexOf(' ',89))+"…":text,tone=Screens.Faces.TryGetValue(who,out var c)?c:Ui.Gold,life=6.5f,call=true});}
 bool Hush=>nap>=0||introAge>=0||arrival>=0||finaleAge>0&&finaleAge<22||Lobbying||reel.Count>0||map;
 void Heralds(float dt){
  if(Hush||player.paused)return;bool busy=player.seated||game!=null||fair!=null||phone.Open||panel!=null;
  if(shownNow==null){var n=alerts.First;while(n!=null&&busy&&!n.Value.quick)n=n.Next;if(n==null)return;shownNow=n.Value;alerts.Remove(n);alertAge=0;if(shownNow.call){Sound.Play("telefono",.7f);Meet(shownNow.who);}}
  else if((alertAge+=dt)>shownNow.life)shownNow=null;
 }
 void AlertHud(){
  var a=shownNow;if(a==null||Hush)return;float y=player.seated||game!=null?84:sim.Party!=null&&panel==null?sim.Party.Drill>=0?108:138:24;
  Screens.Strip(a.over,a.big,a.small,alertAge,a.life,a.tone,a.icon,a.who,a.call&&sim.HasPhone,y);
 }
 int wonSeen=-1;
 /// <summary>Vincendo si imparano trucchi nuovi: al posto dei livelli.</summary>
 void Lessons2(){int w=sim.Done("won");if(wonSeen<0){wonSeen=w;return;}if(w==wonSeen)return;foreach(var t in Street.Learned)if(wonSeen<t.won&&w>=t.won){News("Trucco nuovo",t.name,t.text,Ui.Gold,"cups",7);Sound.Play("livello",.8f);}wonSeen=w;}
}
}
