using System.Collections.Generic;
namespace Hustle {
/// <summary>Cosa si può fare con un oggetto: scritta, costo e quante volte al giorno rende qualcosa.</summary>
public sealed class Chore {public string Id,Verb,Done;public int Price,Max=99;}
/// <summary>Ogni oggetto dei locali serve a qualcosa. La regola sta in Sim, qui ci sono nomi e modelli.</summary>
public static class Uses {
 static Chore C(string id,string verb,string done,int price=0,int max=99)=>new Chore{Id=id,Verb=verb,Done=done,Price=price,Max=max};
 public static readonly Dictionary<string,Chore> All=new Dictionary<string,Chore>();
 /// <summary>Modello → azione. Quelli con ! aprono una schermata del gioco.</summary>
 public static readonly Dictionary<string,string> Model=new Dictionary<string,string>{
  {"Vending","soda"},{"Jukebox","juke"},{"DjBooth","juke"},{"PunchBag","punch"},{"Dumbbells","lift"},{"BoxingRing","spar"},{"Washer","wash"},{"GumStand","gum"},{"StallFruit","fruit"},{"StallCheese","bite"},{"StallFlower","posy"},{"StallBooks","paper"},{"LottoWheel","draw"},{"Kiosk","paper"},{"Fountain","coin"},{"Pollaio","eggs"},{"Grigliata","grill"},{"PingPong","pong"},{"Piscinetta","pool"},{"Amaca","sit"},{"Nani","gnome"},{"Mattoni","tinker"},{"TrashCan","trash"},{"OldStuff","rummage"},{"DanceFloor","dance"},{"Mailbox","post"},{"Stove","warm"},
  {"ParkBench","sit"},{"Sofa","sit"},{"LaundryBench","sit"},{"Sunbed","sit"},{"CafeSet","sit"},{"PizzaTable","sit"},
  {"SlotMachine","!slot"},{"BarberChair","!barber"},{"MirrorStand","!fashion"},{"ClothesRack","!fashion"},{"ShoeWall","!fashion"},{"DisplayTable","!fashion"},{"Mannequin","!fashion"},{"Shelf","!shop"},{"WallShelf","!shop"},{"Fridge","!shop"},{"MedShelf","!shop"},{"BreadShelf","!shop"},{"Showcase","!shop"},{"PhoneBox","!bus"}};
 /// <summary>Arredi comprati e montati nei propri locali.</summary>
 public static readonly Dictionary<string,string> Mount=new Dictionary<string,string>{{"palm","water"},{"aquarium","fish"},{"statue","luck"},{"bar","toast"},{"wheel","spin"},{"jukebox","juke"},{"sofa","sit"},{"slot","coins"},{"light1","warm"}};
 static Uses(){
  foreach(var c in new[]{
   C("soda","Bibita energetica  ·  $4","Nella borsa",4),C("juke","Metti un disco  ·  $1","La sala si anima",1,4),C("punch","Colpisci il sacco","Destro, sinistro, destro",0,8),C("lift","Solleva i pesi","Mani più ferme per 3 mani",0,3),C("spar","Fai qualche ripresa","Niente male, socio",0,2),
   C("wash","Fai il bucato  ·  $2","Vestiti puliti, faccia pulita",2,3),C("gum","Gomme alla menta  ·  $3","Nella borsa",3),C("draw","Gira l'urna  ·  $5","I numeri sono usciti",5,6),C("paper","Compra il giornale  ·  $4","Fresco di stampa",4),C("coin","Lancia una moneta  ·  $1","Esprimi un desiderio",1,5),
   C("trash","Fruga nel cestino","Le mani, dopo, lavale",0,12),C("rummage","Rovista fra le cianfrusaglie","Polvere e ricordi",0,2),C("dance","Balla","Qualcuno applaude",0,3),C("post","Spedisci una cartolina  ·  $1","Zia Rosa ne sarà felice",1,1),C("warm","Scaldati","Il gocciolio dà meno fastidio",0,2),C("sit","Siediti","Un attimo di pace",0,12),
   C("water","Annaffia la palma","Più verde, più mance",0,2),C("fish","Dai da mangiare ai pesci","Guardarli calma tutti",0,2),C("luck","Tocca i dadi d'oro","Mani ferme per 5 mani",0,1),C("toast","Offri un giro  ·  $15","I prossimi puntano di più",15,3),C("spin","Gira la ruota della fortuna","Un giro al giorno, offre la casa",0,1),C("coins","Svuota la gettoniera","Il fondo della macchina",0,12),
   C("fruit","Una mela dal banco  ·  $4","Nella borsa",4),C("bite","Panino coi sapori  ·  $5","Nella borsa",5),C("posy","Un mazzo per l'ispettrice  ·  $9","Bruni ha arrossito, dicono",9,2),
   C("eggs","Cerca le uova","Un uovo, e una gallina offesa",0,1),C("grill","Ruba una salsiccia dalla griglia","Panino nella borsa",0,1),C("pong","Una partita contro il muro","Ventuno a diciotto per il muro",0,3),C("pool","Metti i piedi a mollo","La paperella ti giudica",0,2),C("gnome","Siediti a carte coi nani","Barano. Tutti e sei",0,2),C("tinker","Dai una mano al motore","Tossisce. È un progresso",0,2),
   C("ferris","Sali sulla ruota  ·  $3","Da lassù si vede tutto",3)})All[c.Id]=c;
 }
}
}
