using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Una partita salvata: nome scelto da chi gioca, da soli o in compagnia, e quando ci si è entrati l'ultima volta.</summary>
public sealed class World {public string Id,Name;public bool Online;public long Stamp;public int Day,Cash;}
/// <summary>L'archivio delle partite. Un file a testa: prima riga l'etichetta, seconda la partita. Chi gioca online ne tiene una copia sul proprio computer.</summary>
public static class Worlds {
 public static string Folder=>Path.Combine(Application.persistentDataPath,Dev.On?"partite_sviluppatore":"partite");
 static string At(string id)=>Path.Combine(Folder,id+".sav");
 /// <summary>Quante partite si tengono insieme.</summary>
 public const int Most=5;
 public static string NewId()=>Guid.NewGuid().ToString("N").Substring(0,10);
 static bool Good(string id)=>!string.IsNullOrEmpty(id)&&id.Length<=16&&id.All(char.IsLetterOrDigit);
 public static string Tidy(string s){s=new string((s??"").Where(c=>c!='|'&&c!=';'&&c!='~'&&!char.IsControl(c)).ToArray()).Trim();return s.Length>24?s.Substring(0,24):s;}
 static World Label(string line){var a=line.Split('|');return a.Length>=7&&a[0]=="HUSTLE"&&Good(a[1])&&long.TryParse(a[4],out long t)&&int.TryParse(a[5],out int d)&&int.TryParse(a[6],out int c)?new World{Id=a[1],Name=a[2],Online=a[3]=="1",Stamp=t,Day=d,Cash=c}:null;}
 /// <summary>Tutte le partite, dalla più recente.</summary>
 public static List<World> All(){
  var l=new List<World>();try{Import();if(!Directory.Exists(Folder))return l;foreach(var f in Directory.GetFiles(Folder,"*.sav"))try{using var r=new StreamReader(f);var w=Label(r.ReadLine()??"");if(w!=null)l.Add(w);}catch(IOException){}}catch(Exception e) when(e is IOException||e is UnauthorizedAccessException){Debug.LogWarning("Partite: "+e.Message);}
  return l.OrderByDescending(w=>w.Stamp).ToList();
 }
 static string Body(string path){try{if(!File.Exists(path))return null;var a=File.ReadAllText(path);int i=a.IndexOf('\n');return i<0||Label(a.Substring(0,i).TrimEnd('\r'))==null?null:a.Substring(i+1);}catch(Exception e) when(e is IOException||e is UnauthorizedAccessException){return null;}}
 /// <summary>Contenuto della partita; se il file è rovinato si prova la copia precedente.</summary>
 public static bool Open(World w,Func<string,bool> load){var a=Body(At(w.Id));if(a!=null&&load(a))return true;a=Body(At(w.Id)+".bak");return a!=null&&load(a);}
 public static void Write(World w,string text){
  if(w==null||!Good(w.Id))return;w.Stamp=DateTimeOffset.UtcNow.ToUnixTimeSeconds();
  try{Directory.CreateDirectory(Folder);string p=At(w.Id),t=p+".tmp";File.WriteAllText(t,string.Join("|","HUSTLE",w.Id,Tidy(w.Name),w.Online?1:0,w.Stamp,w.Day,w.Cash)+"\n"+text);if(File.Exists(p))File.Copy(p,p+".bak",true);File.Copy(t,p,true);File.Delete(t);}
  catch(Exception e) when(e is IOException||e is UnauthorizedAccessException){Debug.LogWarning("Salvataggio non riuscito: "+e.Message);}
 }
 public static void Rename(World w,string name){var a=Body(At(w.Id));if(a==null)return;w.Name=Tidy(name)==""?w.Name:Tidy(name);long was=w.Stamp;Write(w,a);w.Stamp=was;}
 public static void Delete(World w){try{foreach(var p in new[]{At(w.Id),At(w.Id)+".bak"})if(File.Exists(p))File.Delete(p);}catch(Exception e) when(e is IOException||e is UnauthorizedAccessException){Debug.LogWarning("Partita non eliminata: "+e.Message);}}
 /// <summary>La partita unica delle versioni vecchie entra nell'archivio, una volta sola. Il file di prima resta dov'è.</summary>
 static void Import(){
  if(Dev.On)return;
  string old=Path.Combine(Application.persistentDataPath,"hustle.sav");if(PlayerPrefs.GetInt("archivio",0)==1)return;PlayerPrefs.SetInt("archivio",1);PlayerPrefs.Save();if(!File.Exists(old))return;
  var s=new Sim(0){Who=Town.Pid};string text=File.ReadAllText(old);if(!s.Load(text)){old+=".bak";if(!File.Exists(old)||!s.Load(text=File.ReadAllText(old)))return;}s.Adopt();Write(new World{Id=NewId(),Name="La prima partita",Online=s.Shared,Day=s.Day,Cash=s.Bank},s.Save());
 }
}
}
