using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>Il personale: ogni locale ha i suoi posti, e per ogni posto libero si presenta una persona. Nessuna lista da dividere fra i locali.</summary>
public sealed partial class Sim {
 public static readonly string[] Roles={"Commesso","Manager","Croupier","Barista","Bodyguard","Palo"};
 static readonly string[] names={"Rita","Gino","Sole","Berto","Lia","Oscar","Nives","Tullio","Ines","Dario","Mara","Elvio","Cleo","Rocco","Vera","Pino","Agata","Bruno","Carla","Carmelo","Delia","Diego","Dora","Duilio","Elda","Enzo","Fiamma","Fosco","Gaia","Ettore","Gilda","Furio","Ilaria","Gaspare","Irma","Gerardo","Livia","Igor","Loretta","Ivo","Luce","Lauro","Marisa","Leo","Mirella","Loris","Nora","Manlio","Norma","Mirko","Olga","Nando","Ombretta","Nevio","Palma","Olmo","Perla","Omero","Pia","Osvaldo","Rosalba","Piero","Sara","Quinto","Selma","Remo","Silvana","Renzo","Stella","Rino","Tea","Romeo","Tilde","Sandro","Tosca","Saverio","Viola","Silvio","Wanda","Tonio","Zaira","Ugo","Zelda","Vito"};
 public static readonly HashSet<string> Girls=new HashSet<string>(names.Where((n,i)=>i%2==0).Concat(new[]{"Nives"}));
 static int Pay1(string role)=>role=="Manager"?95:role=="Bodyguard"?65:role=="Palo"?50:role=="Commesso"?35:role=="Barista"?40:45;
 /// <summary>Quanti ne servono in un locale. Un tavolo resta sempre senza croupier: è quello dove date le carte voi.</summary>
 public int Posts(Venue v,string role){
  int big=Array.IndexOf(Venues.All,v);switch(role){
   case "Commesso":return v.Palace||v.Id=="laundry"?0:1;case "Manager":return 1;case "Croupier":{int t=Tables(v);return t<2?t:t-1;}
   case "Barista":return Number(v,"bar");case "Bodyguard":return v.Palace?4:big>1?2:1;case "Palo":return big>3?2:1;}return 0;
 }
 public int Manned(Venue v,string role)=>Staff.Count(w=>w.Role==role&&w.Place==v.Id);
 public int Vacant(Venue v,string role)=>Math.Max(0,Posts(v,role)-Manned(v,role));
 /// <summary>Chi si presenta per quel locale.</summary>
 public IEnumerable<Worker> Queue(Venue v)=>Candidates.Where(w=>w.Place==v.Id).OrderBy(w=>Array.IndexOf(Roles,w.Role));
 /// <summary>Ogni sei ore cambiano le facce, non il numero.</summary>
 void Applicants(){Candidates.Clear();Recruit();}
 /// <summary>Tante persone quanti sono i posti liberi, né una di più né una di meno.</summary>
 void Recruit(){
  Candidates.RemoveAll(w=>!Mine.Any(v=>v.Id==w.Place));
  foreach(var v in Mine)foreach(var role in Roles){
   int open=Vacant(v,role);var here=Candidates.Where(w=>w.Place==v.Id&&w.Role==role).ToList();for(int i=here.Count-1;i>=open;i--)Candidates.Remove(here[i]);
   for(int i=here.Count;i<open;i++){
    string trait=traits[faces.Next(traits.Length)];/* più locali avete, più si presenta gente in gamba */if((trait=="Pigro"||trait=="Mano lesta")&&faces.Next(10)<2+Math.Min(5,Mine.Count()))trait=traits[faces.Next(4)];
    var used=new HashSet<string>(Staff.Concat(Candidates).Select(w=>w.Name));var free=names.Where(n=>!used.Contains(n)).ToList();if(free.Count==0)free=names.Where(n=>!Staff.Concat(Candidates).Any(w=>w.Place==v.Id&&w.Name==n)).ToList();
    Candidates.Add(new Worker{Name=free[faces.Next(free.Count)],Role=role,Trait=trait,Place=v.Id,Wage=Pay1(role)+faces.Next(-2,4)*5+(trait=="Pigro"||trait=="Mano lesta"?-15:0)});
   }}
 }
 bool Hire(int i,string venue,string name){
  var v=Venues.Find(venue);if(i<0||i>=Candidates.Count||v==null||!Back(v))return false;var w=Candidates[i];if(name.Length>1&&name!=w.Name){Tip(name+" se n'è già andato: guarda chi c'è adesso");return false;}
  if(w.Place!=v.Id||Vacant(v,w.Role)<1||!Wages(w.Wage,"Assunzioni"))return false;Candidates.RemoveAt(i);Staff.Add(w);Mark("hired");if(w.Role=="Manager")Sweep(v,true);return true;
 }
 /// <summary>Tutta la squadra in un colpo, finché ci sono i soldi.</summary>
 bool Crew(string venue){
  var v=Venues.Find(venue);if(v==null||!Back(v))return false;int n=0;foreach(var w in Queue(v).ToList())if(CanPay(w.Wage)&&Hire(Candidates.IndexOf(w),v.Id,""))n++;if(n>0)Say(n==1?v.Name+": una persona assunta":v.Name+": "+n+" persone assunte");return n>0;
 }
 /// <summary>Il tavolo lasciato libero: l'ultimo di blackjack o roulette. Con un tavolo solo non se ne lasciano.</summary>
 int SpareDesk(List<(string unit,Good good)> all){if(all.Count<2)return -1;int k=all.FindLastIndex(d=>d.good.Id=="blackjack"||d.good.Id=="roulette");return k<0?all.Count-1:k;}
 /// <summary>Banconi con un barista: gli altri si arrangiano da soli e rendono poco.</summary>
 float BarRate(Venue v,int i){var b=Staff.Where(w=>w.Role=="Barista"&&w.Place==v.Id&&!w.Idle).OrderByDescending(Skill).ElementAtOrDefault(i);return b==null?.4f:1.6f*Skill(b);}
}
}
