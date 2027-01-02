using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Una lingua per tutto. Il gioco resta scritto in italiano: la traduzione avviene solo un attimo prima di disegnare, così nessuna regola dipende dalla lingua
/// e in compagnia ognuno legge e sente la sua. Le tabelle stanno in Resources/Lingue, una riga per frase.
/// </summary>
public static class Lingua {
 /// <summary>Lingue offerte: sigla, nome come lo scrive chi la parla, voce parlata disponibile.</summary>
 public static readonly (string id,string name,bool voice)[] All={("it","Italiano",true),("en","English",true),("es","Español",true),("fr","Français",true),("pt","Português",true),("de","Deutsch",false)};
 public static string Id{get;private set;}="it";public static bool Chosen=>PlayerPrefs.GetString("lingua","")!="";
 sealed class Form {public string[] bits;public int weight;public string to;}
 static readonly Dictionary<string,string> exact=new Dictionary<string,string>();static readonly List<Form> forms=new List<Form>();static readonly Dictionary<string,string> seen=new Dictionary<string,string>();
 /// <summary>Frasi che non hanno trovato traduzione: le legge il controllo, mai il giocatore.</summary>
 public static readonly HashSet<string> Missing=new HashSet<string>();public static bool Watch;
 public static Action<string> Changed;
 public static void Begin(){
  string id=PlayerPrefs.GetString("lingua","");if(id=="")switch(Application.systemLanguage){case SystemLanguage.Italian:id="it";break;case SystemLanguage.Spanish:id="es";break;case SystemLanguage.French:id="fr";break;case SystemLanguage.Portuguese:id="pt";break;case SystemLanguage.German:id="de";break;default:id="en";break;}Load(id);
 }
 public static void Set(string id){PlayerPrefs.SetString("lingua",id);PlayerPrefs.Save();Load(id);}
 static void Load(string id){
  if(Array.FindIndex(All,l=>l.id==id)<0)id="en";var t=id=="it"?null:Resources.Load<TextAsset>("Lingue/"+id);if(id!="it"&&!t)id="it";Id=id;Changed?.Invoke(id);Read(t?t.text:"");int k=Array.FindIndex(All,l=>l.id==id);
 }
 /// <summary>Una riga per frase: italiano, tabulazione, traduzione. I segnaposto {0} diventano modelli.</summary>
 public static void Read(string table){
  exact.Clear();forms.Clear();seen.Clear();Missing.Clear();var heads=new List<(string,string)>();
  foreach(var raw in table.Split('\n')){int cut=raw.IndexOf('\t');if(cut<1)continue;string a=raw.Substring(0,cut).Replace("\\n","\n"),b=raw.Substring(cut+1).TrimEnd('\r').Replace("\\n","\n");Row(a,b);
   // "Fai il bucato  ·  $4": il gesto si legge anche senza prezzo
   int pa=a.IndexOf("  ·  $",StringComparison.Ordinal),pb=b.IndexOf("  ·  $",StringComparison.Ordinal);if(pa>0&&pb>0)heads.Add((a.Substring(0,pa),b.Substring(0,pb)));}
  foreach(var h in heads)if(!exact.ContainsKey(h.Item1))Row(h.Item1,h.Item2);forms.Sort((a,b)=>b.weight.CompareTo(a.weight));
 }
 static void Row(string a,string b){
   if(a.IndexOf('{')<0){exact[a]=b;return;}
   var bits=new List<string>();int i=0,w=0;while(true){int o=a.IndexOf('{',i);if(o<0){bits.Add(a.Substring(i));break;}bits.Add(a.Substring(i,o-i));i=a.IndexOf('}',o)+1;}foreach(var q in bits)w+=q.Length;forms.Add(new Form{bits=bits.ToArray(),weight=w,to=b});
 }
 static bool Letters(string s){foreach(char c in s)if(char.IsLetter(c))return true;return false;}
 public static string T(string s){
  if(Id=="it"&&exact.Count==0||string.IsNullOrEmpty(s))return s;if(seen.TryGetValue(s,out var r))return r;if(seen.Count>3000)seen.Clear();r=Find(s,0);seen[s]=r;return r;
 }
 static string Find(string s,int deep){
  if(s.Length==0||!Letters(s))return s;if(exact.TryGetValue(s,out var r))return r;if(deep>5){if(Watch)Missing.Add(s);return s;}
  if(char.IsLower(s[0])&&exact.TryGetValue(char.ToUpperInvariant(s[0])+s.Substring(1),out r))return Id=="de"?r:char.ToLowerInvariant(r[0])+r.Substring(1);
  string trim=s.Trim();if(trim.Length<s.Length&&trim.Length>0){int at=s.IndexOf(trim,StringComparison.Ordinal);return s.Substring(0,at)+Find(trim,deep+1)+s.Substring(at+trim.Length);}
  // prima le frasi intere: con un punto in più, o cucite a una seconda. Solo dopo i modelli, che sono più generici
  char last=s[s.Length-1];if((last=='.'||last==':'||last=='!'||last=='?'||last=='…')&&exact.TryGetValue(s.Substring(0,s.Length-1),out r))return r+last;
  foreach(var sep in new[]{"  ·  ",". ",": "}){int i=s.IndexOf(sep,StringComparison.Ordinal);while(i>0){string left=s.Substring(0,i);bool whole=exact.TryGetValue(left+sep.Trim(),out r);if(whole||exact.TryGetValue(left,out r)){string rest=s.Substring(i+sep.Length),q=Find(rest,deep+1);if(q!=rest||!Letters(rest))return r+(whole?" ":sep)+q;}i=s.IndexOf(sep,i+1,StringComparison.Ordinal);}}
  foreach(var f in forms){if(f.weight>s.Length)continue;var got=Match(s,f.bits);if(got!=null)return Fill(f.to,got,deep);}
  // una frase cucita con altre: si traduce a pezzi
  foreach(var sep in new[]{"  ·  ","  ",". ",": ",", "}){int i=s.IndexOf(sep,StringComparison.Ordinal);while(i>0){string left=s.Substring(0,i);if(exact.ContainsKey(left)||sep=="  ·  "||sep=="  "||exact.ContainsKey(left+sep.Trim())){string l=exact.TryGetValue(left+sep.Trim(),out var whole)&&!exact.ContainsKey(left)?whole+" ":Find(left,deep+1)+sep;return l+Find(s.Substring(i+sep.Length),deep+1);}i=s.IndexOf(sep,i+1,StringComparison.Ordinal);}}
  char end=s[s.Length-1];if((end=='.'||end==':'||end=='!'||end=='?')&&s.Length>2){string q=Find(s.Substring(0,s.Length-1),deep+1);if(q!=s.Substring(0,s.Length-1))return q+end;}
  // numero in testa: "3 stelle su tre"
  int n=0;while(n<s.Length&&(char.IsDigit(s[n])||".,$+−-%\u00A0".IndexOf(s[n])>=0))n++;if(n>0&&n<s.Length){string rest=s.Substring(n);if(exact.TryGetValue(rest,out r))return s.Substring(0,n)+r;string q=Find(rest,deep+1);if(q!=rest)return s.Substring(0,n)+q;}
  if(Watch)Missing.Add(s);return s;
 }
 static string[] Match(string s,string[] b){
  if(!s.StartsWith(b[0],StringComparison.Ordinal))return null;string tail=b[b.Length-1];if(!s.EndsWith(tail,StringComparison.Ordinal)||s.Length<b[0].Length+tail.Length)return null;
  var got=new string[b.Length-1];int at=b[0].Length,stop=s.Length-tail.Length;
  for(int i=1;i<b.Length;i++){if(i==b.Length-1){got[i-1]=s.Substring(at,stop-at);break;}if(b[i].Length==0){got[i-1]="";continue;}int k=s.IndexOf(b[i],at,StringComparison.Ordinal);if(k<0||k+b[i].Length>stop)return null;got[i-1]=s.Substring(at,k-at);at=k+b[i].Length;}
  return got;
 }
 static string Fill(string to,string[] got,int deep){
  var o=new System.Text.StringBuilder();int i=0;while(i<to.Length){if(to[i]=='{'){int e=to.IndexOf('}',i);if(e>0&&int.TryParse(to.Substring(i+1,e-i-1),out int k)&&k<got.Length){o.Append(Find(got[k],deep+1));i=e+1;continue;}}o.Append(to[i++]);}return o.ToString();
 }
 /// <summary>Migliaia come le scrive chi legge.</summary>
 public static string Thousands(int v){string s=v.ToString("N0",CultureInfo.InvariantCulture);return Id=="en"?s:s.Replace(',',Id=="fr"?'\u00A0':'.');}
}
}
