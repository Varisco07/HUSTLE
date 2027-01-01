using System;
using System.Linq;
namespace Hustle {
/// <summary>Modalità sviluppatore: si accende solo con SVILUPPATORE_HUSTLE.bat. Stesso gioco, partite in una cartella a parte.</summary>
public static class Dev {
 public static bool On=Array.IndexOf(Environment.GetCommandLineArgs(),"-hustleSviluppatore")>=0;
}
public partial class Sim {
 public const int DevMoney=2000000;
 /// <summary>Scorciatoie di prova. Le esegue solo chi ospita, e solo in modalità sviluppatore.</summary>
 bool Dev1(string what,int n){
  if(!Dev.On)return false;
  switch(what){
   case "soldi":Cash=Math.Max(Cash,DevMoney);if(Shared)Bank=Math.Max(Bank,DevMoney);return true;
   case "zero":Cash=0;if(Shared)Bank=0;return true;
   case "ora":if(n<0||n>23)return false;if(n*60<Minute)NewDay();Minute=n*60;return true;
   case "giorno":NewDay();Minute=8*60;return true;
   case "livello":if(n<1||n>99)return false;Stat["xp"]=Math.Max(Xp,Toll(n));return true;
   case "locale":{var v=Venues.All.FirstOrDefault(q=>!Has(q.Id));if(v==null)return false;Owned.Add(v.Id);Say(v.Name+": è vostro");return true;}
   case "locali":foreach(var v in Venues.All)Owned.Add(v.Id);return true;
   case "riapri":if(Sealed.Count+Closed.Count==0)return false;Sealed.Clear();Closed.Clear();return true;
   case "missione":{var m=Current;if(m==null)return false;Story++;Reward(m.Reward);Say("Saltata: "+m.Title);return true;}
   case "calma":Heat=0;Raid=null;return true;
   case "fiches":foreach(var v in Mine)foreach(var d in Desks(v))if(d.unit!=null)chips[v.Id+"."+d.unit]=Tray;return true;
  }
  return false;
 }
}
}
