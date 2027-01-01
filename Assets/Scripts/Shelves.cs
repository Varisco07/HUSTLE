using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>Un prodotto sul bancone: prezzo in dollari ed effetto spiegato in chiaro.</summary>
public sealed class Product {public string Id,Name,Text,Icon;public int Price;public bool Once;}
/// <summary>Cosa vende ogni negozio, e quanto costa cambiare aspetto.</summary>
public static class Shelves {
 static Product P(string id,string name,string text,int price,string icon,bool once=false)=>new Product{Id=id,Name=name,Text=text,Price=price,Icon=icon,Once=once};
 public static readonly Product[] All={
  P("coffee","Caffè da asporto","Il sospetto cala. +10 vita",3,"coffee"),P("cornetto","Cornetto caldo","Il sospetto cala un po'. +18 vita",4,"cornetto"),P("spritz","Spritz del Luna","I prossimi 3 clienti puntano di più. +8 vita",12,"spritz"),
  P("energy","Bibita energetica","Corri più veloce per due minuti. +15 vita",8,"energy"),P("panino","Panino imbottito","Lo stomaco pieno. +35 vita",6,"panino"),P("gomme","Gomme alla menta","Mani ferme: impulso più facile per 5 mani",5,"gomme"),
  P("gratta","Gratta e vinci","Si gratta subito. Massimo $200",5,"gratta"),
  P("fiori","Fiori per l'ispettrice","Anonimi. Il sospetto cala del 10%",18,"fiori"),P("kit","Kit di pronto soccorso","Rimette 100 di vita. Ne tieni fino a tre",14,"kit"),P("camomilla","Camomilla forte","Il sospetto cala del 6%. +12 vita",9,"camomilla"),
  P("deck","Mazzo segnato","Da croupier: area verde più larga, per sempre",140,"mazzo",true),P("magnet","Dado calamitato","Tre bicchieri: impulso più facile, per sempre",160,"magnet",true),P("horn","Corno portafortuna","La polizia chiede il 12% in meno, per sempre",220,"horn",true),
  P("orologio","Orologio d'oro","I clienti del banchetto puntano il 10% in più",900,"orologio",true),P("gemelli","Gemelli da croupier","Quando dirigi un tavolo l'area verde è più larga",700,"gemelli",true),P("dente","Dente d'oro","Se ti scoprono, il sospetto sale il 20% in meno",480,"dente",true),
  P("anello","Anello col sigillo","Tutti i tuoi incassi salgono del 5%",1900,"anello",true),P("collana","Perle per Zia Rosa","Un regalo: la città vi vuole bene e il sospetto cala molto",650,"collana",true),P("spilla","Spilla del Banco","Tutti i tuoi incassi salgono dell'8%",6500,"spilla",true),
  P("filato","Zucchero filato","Una nuvola rosa. Il sospetto cala un po'",4,"filato"),P("mela","Mela caramellata","Il sospetto cala un po' a ogni morso",5,"mela"),
  P("banana","Banana matura","+16 vita. E la buccia resta a voi",2,"banana"),P("torta","Torta di panna","Non si mangia: si lancia. In faccia",9,"torta"),P("pomodoro","Tre pomodori passati","Molli al punto giusto per volare",2,"pomodoro"),
  P("pasta","Piatto del giorno","Come la faceva lo zio. Il sospetto cala",11,"pasta")};
 public static readonly Dictionary<string,string[]> Shops=new Dictionary<string,string[]>{
  {"market",new[]{"coffee","energy","panino","gomme","kit","banana","pomodoro"}},{"fiera",new[]{"filato","mela","energy","torta"}},{"cafe",new[]{"coffee","cornetto","spritz","camomilla","torta"}},{"osteria",new[]{"pasta","panino","spritz","coffee"}},
  {"lotto",new[]{"gratta","gomme","horn"}},{"jewel",new[]{"orologio","gemelli","dente","collana","anello","spilla"}},{"robi",new[]{"deck","magnet","horn"}},{"farmacia",new[]{"camomilla","kit","gomme","energy"}}};
 public static Product Find(string id)=>All.FirstOrDefault(p=>p.Id==id);
 // --- aspetto: s stile, h testa, x accessorio, f barba, c scarpe, t colore sopra, p colore sotto, d tinta
 static readonly int[] styles={45,30,480,40,45,60,55,650,95,110,25,70,190,140,120,85,260},heads={25,25,15,20,20,18,15,180,25,18,350,60,40,90,55,45,30,15,20,22,25,22,24,20,26,55,140,65,18,70},extras={0,45,90,60,340,60,120,55,280,75,70,160,12},collars={0,5,15,40,35,25,45,900,18,60,30};
 /// <summary>Tagli che fa il barbiere; gli altri numeri sono copricapi venduti da Eleganza.</summary>
 public static readonly int[] Cuts={2,3,4,5,6,8,9,17,18,19,20,21,22,23,24},Hats={0,1,7,10,11,12,13,14,15,16,25,26,27,28,29};
 /// <summary>Capi che non si possono avere alla creazione del personaggio.</summary>
 public static bool Premium(char kind,int i)=>kind=='s'&&(i==2||i==7||i==12)||kind=='h'&&(i==7||i==10)||kind=='x'&&(i==4||i==2||i==8)||kind=='n'&&i==7;
 public static int Cost(char kind,int i)=>kind switch{'s'=>styles[Math.Min(i,styles.Length-1)],'h'=>heads[Math.Min(i,heads.Length-1)],'x'=>extras[i],'f'=>10,'c'=>35,'n'=>collars[Math.Min(i,collars.Length-1)],'w'=>i==0?0:28,'a'=>i==0?0:12,_=>12};
}
}
