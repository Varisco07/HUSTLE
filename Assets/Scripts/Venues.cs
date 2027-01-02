using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>Un'attività: la facciata pulita e quanto spazio offre il retro per il gioco.</summary>
public sealed class Venue {
 public string Id,Name,Cover,Pitch;public int Price,Front,From=8,To=20,Themes,Days;
 public Dictionary<string,int> Room;
 public bool Palace=>Id=="palace";
 public int Seats=>Room.Sum(r=>Venues.Goods.TryGetValue(r.Key,out var g)?g.Seats*r.Value:0);
}
public sealed class Good {public string Some(int n){if(n==1)return Name;foreach(var (one,many) in new[]{("Tavolo","Tavoli"),("Roulette francese","Roulette francesi"),("Ruota","Ruote"),("Bancone","Banconi"),("Palma","Palme"),("Divano","Divani"),("Lampadario","Lampadari"),("Acquario","Acquari")})if(Name.StartsWith(one))return many+Name.Substring(one.Length);return Name;}public string Id,Name,Icon,Text;public int Price,Hour,Seats;public float Charm;public bool Table;}
/// <summary>La scalata: cinque coperture con un retro sempre più grande, poi il casinò su tre piani.</summary>
public static class Venues {
 public static readonly Dictionary<string,Good> Goods=new[]{
  new Good{Id="slot",Name="Slot machine",Icon="SlotMachine",Text="$20 l'ora, si gioca da sola",Price=350,Hour=20,Seats=1},
  new Good{Id="blackjack",Name="Tavolo blackjack",Icon="BlackjackTable",Text="$54 l'ora con croupier",Price=900,Hour=54,Seats=4,Table=true},
  new Good{Id="baccarat",Name="Tavolo baccarat",Icon="BaccaratTable",Text="$70 l'ora con croupier",Price=1300,Hour=70,Seats=4,Table=true},
  new Good{Id="dice",Name="Tavolo dei dadi",Icon="DiceTable",Text="$90 l'ora con croupier",Price=1900,Hour=90,Seats=5,Table=true},
  new Good{Id="roulette",Name="Roulette francese",Icon="RouletteTable",Text="$115 l'ora con croupier",Price=2600,Hour=115,Seats=5,Table=true},
  new Good{Id="wheel",Name="Ruota della fortuna",Icon="FortuneWheel",Text="$80 l'ora, gira da sola",Price=3200,Hour=80,Seats=3},
  new Good{Id="poker",Name="Tavolo da poker",Icon="PokerTable",Text="$210 l'ora con croupier",Price=6500,Hour=210,Seats=6,Table=true},
  new Good{Id="bar",Name="Bancone bar",Icon="Bar",Text="Col barista $42 l'ora, +3% agli incassi",Price=800,Hour=26,Seats=3,Charm=.03f},
  new Good{Id="palm",Name="Palma in vaso d'oro",Icon="Palm",Text="+2% agli incassi",Price=120,Charm=.02f},
  new Good{Id="sofa",Name="Divano in velluto",Icon="Sofa",Text="+4% agli incassi",Price=240,Charm=.04f},
  new Good{Id="chandelier",Name="Lampadario",Icon="Chandelier",Text="+6% agli incassi",Price=600,Charm=.06f},
  new Good{Id="jukebox",Name="Jukebox",Icon="Jukebox",Text="+7% agli incassi",Price=450,Charm=.07f},
  new Good{Id="aquarium",Name="Acquario",Icon="Aquarium",Text="+8% agli incassi",Price=700,Charm=.08f},
  new Good{Id="vip",Name="Area VIP",Icon="AreaVip",Text="Cubisti, luci e divani: +15% agli incassi",Price=6500,Charm=.15f},
  new Good{Id="statue",Name="Dadi d'oro",Icon="Statue",Text="+12%, e nessuno si dimentica di voi",Price=2200,Charm=.12f}}.ToDictionary(g=>g.Id);
 static Dictionary<string,int> R(params object[] a){var d=new Dictionary<string,int>();for(int i=0;i<a.Length;i+=2)d[(string)a[i]]=(int)a[i+1];return d;}
 public static readonly Venue[] All={
  new Venue{Id="laundry",Name="Lavanderia",Cover="Bucato a gettoni",Pitch="Il retro è uno sgabuzzino: ci stanno solo le slot",Price=1400,Front=30,From=7,To=21,Themes=2,Days=1,Room=R("slot",6,"palm",2)},
  new Venue{Id="garage",Name="Officina",Cover="Gomme, freni e nessuna domanda",Pitch="Dietro il banco c'è posto per due tavoli",Price=6000,Front=90,Themes=3,Days=1,Room=R("slot",6,"blackjack",2,"bar",1,"sofa",1,"jukebox",1,"palm",2)},
  new Venue{Id="pizzeria",Name="Pizzeria",Cover="Forno a legna, conto salato",Pitch="Sala privata con bar: baccarat per palati fini",Price=18000,Front=180,From=11,To=24,Themes=4,Days=2,Room=R("slot",5,"blackjack",2,"baccarat",2,"bar",1,"sofa",1,"palm",3)},
  new Venue{Id="gym",Name="Palestra",Cover="Pugilato e buone maniere",Pitch="Sotto il ring si tirano dadi, non pugni",Price=32000,Front=320,From=7,To=23,Themes=5,Days=2,Room=R("slot",6,"blackjack",2,"dice",2,"roulette",1,"bar",1,"sofa",2,"chandelier",2,"jukebox",1,"palm",2,"aquarium",1)},
  new Venue{Id="club",Name="Club Luna Rossa",Cover="Musica alta, vicini pazienti",Pitch="Il privé più chiacchierato della città",Price=62000,Front=580,From=18,To=24,Themes=6,Days=3,Room=R("vip",1,"slot",8,"blackjack",1,"baccarat",2,"dice",1,"roulette",2,"wheel",1,"bar",1,"sofa",2,"chandelier",3,"jukebox",1,"palm",3,"aquarium",1)},
  new Venue{Id="palace",Name="Fortuna Palace",Cover="Tre piani, tutto alla luce del sole",Pitch="Terra: slot e ruota. Primo: tavoli. Secondo: poker e sala VIP con spettacolo",Price=120000,Front=0,From=0,To=24,Themes=6,Days=3,Room=R("slot",24,"wheel",2,"blackjack",5,"baccarat",3,"roulette",4,"dice",2,"poker",3,"bar",3,"sofa",6,"chandelier",4,"palm",8,"jukebox",2,"aquarium",3,"statue",1)}};
 public static Venue Find(string id)=>All.FirstOrDefault(v=>v.Id==id);
 public static readonly string[] ThemeNames={"Grezzo","Smeraldo","Notte blu","Viola reale","Rosso velluto","Oro e avorio"};
 public static readonly string[] Walls={"8E7A66","2F6B52","33507E","5E3D86","8C2F38","E6D3A4"},Floors={"7A6A58","8A6A48","5E6A7E","7A4E6E","5A2A2C","A8703F"};
}
/// <summary>Una mano diretta da voi: quanto mettono sul tavolo i clienti.</summary>
public static class Deal {public static int Stake(int hour,Random r)=>Math.Max(10,(int)(hour*(.55+r.NextDouble()*.75)/5)*5);}
/// <summary>Una retata in corso: chi paga, chi chiude, chi prova a far sparire tutto.</summary>
public sealed class Raid {public string Venue;public int Bribe,Days,Left;}
}
