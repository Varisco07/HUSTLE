using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
namespace Hustle {
/// <summary>Ogni errore del gioco finisce in un foglio breve, senza ripetizioni e senza dati personali: si copia dalla pausa e si incolla a chi deve sistemarlo.</summary>
public static class Diario {
 static readonly Dictionary<string,int> seen=new Dictionary<string,int>();static readonly List<string> order=new List<string>();public static Func<string> Where;
 public static int Count=>order.Count;public static string File1=>Path.Combine(Application.persistentDataPath,"diario.txt");
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Open1(){seen.Clear();order.Clear();Where=null;Application.logMessageReceived-=Log;Application.logMessageReceived+=Log;}
 static void Log(string text,string stack,LogType type){
  if(type==LogType.Log||type==LogType.Warning||order.Count>=60)return;string where="";try{where=Where?.Invoke()??"";}catch(Exception){}
  string key=text+"\n"+string.Join("\n",(stack??"").Split('\n').Where(l=>l.Contains("Hustle")).Take(6).Select(l=>"   "+l.Trim()));if(seen.TryGetValue(key,out int n)){seen[key]=n+1;return;}seen[key]=1;order.Add(key);
  try{File.AppendAllText(File1,(order.Count==1?"\n=== HUSTLE "+Application.version+"  "+DateTime.Now.ToString("yyyy-MM-dd HH:mm")+"\n":"")+"["+where+"] "+key+"\n");}catch(Exception e) when(e is IOException||e is UnauthorizedAccessException){}
 }
 public static string Text{get{var b=new StringBuilder("HUSTLE "+Application.version+"  ·  "+SystemInfo.graphicsDeviceName+"  ·  "+Screen.width+"x"+Screen.height+"\n");foreach(var k in order)b.Append(seen[k]).Append("x ").Append(k).Append('\n');return b.ToString();}}
}
public partial class Town {
 /// <summary>I pezzi della giornata, uno per uno: se uno inciampa lo si annota e gli altri vanno avanti.</summary>
 Action<float>[] chores;int[] tripsOf;
 void Chores(float dt){for(int i=0;i<chores.Length;i++)try{chores[i](dt);}catch(Exception e){if(tripsOf[i]++<3)Debug.LogException(e);}}
 string Place1(){var p=Here;return "giorno "+sim.Day+" ore "+(int)(sim.Minute/60)+":"+((int)sim.Minute%60).ToString("00")+", "+Mathf.RoundToInt(p.x)+" "+Mathf.RoundToInt(p.z)+(panel!=null?", "+panel:"")+(game!=null?", "+game:"")+(driving&&ride!=null?", "+ride.model:"")+(coop&&coop.Online?coop.Guest?", ospite":", host":"");}
}
}
