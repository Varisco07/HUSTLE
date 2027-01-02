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
  {"Vending","soda"},{"Jukebox","juke"},{"DjBooth","juke"},{"Washer","wash"},{"Asciugatrice","dry"},{"Detersivo","soap"},{"CarrelloBucato","pockets"},{"CarrelloAttrezzi","rummage"},{"Compressore","air"},{"Panca","press"},{"Tappetini","stretch"},{"Bilancia","weigh"},{"PareteAttrezzi","rummage"},{"ScaffaleGomme","rummage"},{"GumStand","gum"},{"StallFruit","fruit"},{"StallCheese","bite"},{"StallFlower","posy"},{"StallBooks","rummage"},{"LottoWheel","draw"},{"Kiosk","gum"},{"Fountain","coin"},{"Mongolfiera","balloon"},{"Pollaio","eggs"},{"Grigliata","grill"},{"Barbecue","bbq"},{"Braciere","fire"},{"Nano","gnome"},{"TavoloPicnic","sit"},{"Sdraio","sit"},{"Amaca","sit"},{"Dondolo","sit"},{"Gazebo","sit"},{"PingPong","!pong"},{"CabinatoRazzo","!arcade"},{"CabinatoCorsa","!arcade"},{"CabinatoPesca","!arcade"},{"Cannocchiale","!scope"},{"AngoloCaffe","moka"},{"PareteZio","wall"},{"Mascherone","sip"},{"TrashCan","trash"},{"OldStuff","rummage"},{"Mailbox","post"},
  {"ParkBench","sit"},{"FilaCinema","sit"},{"Sofa","sit"},{"DiscoPanca","sit"},{"LaundryBench","sit"},{"Sunbed","sit"},{"CafeSet","sit"},{"PizzaTable","sit"},
  {"SlotMachine","!slot"},{"BarberChair","!barber"},{"MirrorStand","!fashion"},{"ClothesRack","!fashion"},{"ShoeWall","!fashion"},{"DisplayTable","!fashion"},{"Mannequin","!fashion"},{"Shelf","!shop"},{"WallShelf","!shop"},{"Fridge","!shop"},{"MedShelf","!shop"},{"BreadShelf","!shop"},{"Showcase","!shop"},{"PhoneBox","!bus"}};
 /// <summary>Arredi comprati e montati nei propri locali.</summary>
 /// <summary>Panchine e sdraio dentro un modello più grande: dove stanno e come sono girate.</summary>
 public static readonly (string whole,string part,float x,float z,float yaw)[] Parts={("Piscinetta","Sdraio",2.35f,.1f,60),("Bocciofila","ParkBench",3.72f,-1.1f,90),("Bocciofila","ParkBench",3.72f,1.1f,90)};
 public static readonly Dictionary<string,string> Mount=new Dictionary<string,string>{{"bar","!till"},{"wheel","!till"},{"blackjack","!till"},{"baccarat","!till"},{"dice","!till"},{"roulette","!till"},{"poker","!till"},{"jukebox","juke"},{"sofa","sit"},{"slot","!till"}};
 static Uses(){
  foreach(var c in new[]{
   C("soda","Bibita energetica  ·  $4","Nella borsa",4),C("juke","Metti un disco  ·  $1","La sala si anima",1,4),C("punch","Sacco","Braccia calde, pensieri zero",0,6),C("spar","Sali sul ring","Borsa del vincitore: +$15",0,4),
   C("balloon","Vola in mongolfiera  ·  $10","Da lassù i debiti sembrano piccoli",10,8),C("dry","Asciuga i panni  ·  $2","Caldi, morbidi, e senza prove",2,2),C("soap","Una bustina di detersivo  ·  $1","Sa di limone. Le mani, almeno, sono pulite",1,2),C("pockets","Fruga nelle tasche dei panni","Solo un bottone",0,4),C("weigh","Pesati  ·  $1","La bilancia ti guarda e tace",1,3),C("stretch","Fai stretching","Qualcosa ha scricchiolato. Forse il pavimento",0,4),C("air","Prova il compressore","Pssst. Pressione giusta",0,4),C("press","Allenati alla panca","Dieci alzate: la testa si svuota, il sospetto cala",0,3),
   C("wash","Fai il bucato  ·  $4","Vestiti puliti, faccia pulita",4,3),C("gum","Gomme alla menta  ·  $3","Nella borsa",3),C("draw","Gira l'urna  ·  $5","I numeri sono usciti",5,6),C("coin","Lancia una moneta  ·  $1","Esprimi un desiderio",1,5),
   C("trash","Fruga nel cestino","Le mani, dopo, lavale",0,12),C("rummage","Rovista fra le cianfrusaglie","Polvere e ricordi",0,2),C("sip","Bevi dalla fontanella","Acqua fresca. Lui ti guarda male",0,6),C("post","Spedisci una cartolina  ·  $1","Zia Rosa ne sarà felice",1,1),C("sit","Siediti","Un attimo di pace",0,12),
   C("toast","Offri un giro  ·  $15","I prossimi puntano di più",15,3),C("spin","Gira la ruota della fortuna","Un giro al giorno, offre la casa",0,1),
   C("fruit","Una mela dal banco  ·  $4","Nella borsa",4),C("bite","Panino coi sapori  ·  $5","Nella borsa",5),C("posy","Un mazzo per l'ispettrice  ·  $9","Bruni ha arrossito, dicono",9,2),
   C("eggs","Cerca le uova","Un uovo, e una gallina offesa",0,1),C("grill","Ruba una salsiccia dalla griglia","Panino nella borsa",0,1),C("bbq","Gira le salsicce e prendine una","Panino nella borsa, e odore di domenica",0,2),C("fire","Scaldati le mani al fuoco","Qui il sospetto si dimentica di te",0,3),C("gnome","Lucida il nano","Giureresti che ha fatto l'occhiolino",0,5),C("arcade","Gioca al cabinato  ·  $1","Le dita fanno male, il cuore no",1,30),C("pong","Ping pong","Vittoria pulita: +$6",0,5),
   C("moka","Un caffè dalla moka di Rosa","Lungo, bollente, con dentro un consiglio",0,2),C("wall","Guarda la parete dello zio","Il filo rosso passa dal Royal e finisce a una festa. Manca una foto",0,99),C("ferris","Sali sulla ruota  ·  $3","Da lassù si vede tutto",3)})All[c.Id]=c;
 }
}
}
