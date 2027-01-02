using System;
using UnityEngine;
namespace Hustle {
/// <summary>Aspetto personale: indici compatti, trasmissibili come testo. A zero c'è sempre la faccia di Tutto Cappotto.</summary>
[Serializable] public struct Look {
 public int skin,hair,shade,top,pants,style,extra,face,shoe,sex;
 /// <summary>Collo, tinta degli accenti (0 = come il capo) e disegno della stoffa.</summary>
 public int neck,tone,cloth;
 /// <summary>Solo per la gente di città: lineamenti, corporatura, andatura, guanti e ciò che si porta dietro.</summary>
 public int nose,skull,lid,size,girth,walk,glove,badge,tool;
 public static readonly string[] Skins={"D9A27C","9A6240","EDBE98","C08058","F0C6A4","6E432B","F6D3B4","4A2C1D"};
 public static readonly string[] Shades={"241813","4A2E20","8A5230","D8D4CA","1C1A20","8E3F1E","C79A4A","7C5F9A","3E7F8C"};
 public static readonly string[] Tops={"29262B","E9DFC8","9E2B25","34548C","6E5590","5A3A26","8E8A84","2E5F5E","5E1F2C","26324A","C8902E","3F6B45","C97B86","B58A56","C8642C","6E9DB8","5D6136","F2EDE2"};
 public static readonly string[] Bottoms={"29262B","34466A","4A3A30","8E8A84","E9DFC8","4A5A44","26324A","6A2F3A","9A8452","2E5F5E"};
 public static readonly string[] Shoes={"E9DFC8","74502F","1E1815","9E2B25","34548C","C8902E","3F6B45"};
 public static readonly string[] HairNames={"Berretto","Cappellino","Corti","Lunghi","Chignon","Ricci","Rasato","Fedora","Cresta","Coda","Tuba","Coppola","Da cantiere","Cuffie","Pescatore","Cappuccio","Da cuoco","Stempiato","Caschetto","Mossi","Afro","Treccia","Ciuffo","Mullet","Punte","Basco","Bombetta","Tamburello","Fascia","Paglietta"};
 public static readonly string[] Styles={"Felpa","Maglietta","Completo","Grembiule","Gonna","Gonna e felpa","Camicia","Il cappotto","Tuta","Smanicato","Canotta","Cantiere","Croupier","Fantasia","Vestito","Camice","Livrea"};
 public static readonly string[] Extras={"Niente","Occhiali","Da sole","Borsello","Catena","Sigaro","Da aviatore","Montatura","Perle","Orecchini","Zaino","Monocolo","Fiore"};
 public static readonly string[] Faces={"Rasato","Baffi","Barba","Baffoni","Baffetti"},Sexes={"Lui","Lei"};
 public static readonly string[] Necks={"Di serie","Nudo","Camicia","Bavero","Dolcevita","Dritto","Sciarpa","Pelliccia","Bandana","Gorgiera","Cappuccio giù"},Cloths={"Tinta unita","Gessato","Quadri","Pois","Marinara"};
 public const int Dress=14,Long=15,Livery=16,Police=17,Traffic=18,Tactical=19,Badge=30,Maid=31,Kerchief=32;
 public static readonly float[] Heights={1,.82f,.88f,.93f,.97f,1.04f,1.08f,1.12f},Widths={1,.86f,.91f,.96f,1.06f,1.12f,1.2f,1.28f};
 public string Pack()=>string.Join(".",new[]{skin,hair,shade,top,pants,style,extra,face,shoe,sex,neck,tone,cloth,nose,skull,lid,size,girth,walk,glove,badge,tool});
 /// <summary>Ordine in cui mostrare una tavolozza: la pelle dalla più chiara alla più scura, il resto prima i neutri e poi seguendo l'arcobaleno. Gli indici salvati non cambiano.</summary>
 public static int[] Ordered(string[] set){
  if(orders.TryGetValue(set,out var o))return o;o=new int[set.Length];var key=new float[set.Length];
  for(int i=0;i<set.Length;i++){o[i]=i;var c=Tone(set[i]);float max=Mathf.Max(c.r,Mathf.Max(c.g,c.b)),min=Mathf.Min(c.r,Mathf.Min(c.g,c.b)),d=max-min,light=c.r*.3f+c.g*.59f+c.b*.11f;
   if(set==Skins){key[i]=-light;continue;}
   if(set==Shades){key[i]=i>=7?20+i:-light;continue;} // capelli: dal bianco al nero, poi le tinte
   float hue=d<.001f?0:max==c.r?((c.g-c.b)/d+6)%6:max==c.g?(c.b-c.r)/d+2:(c.r-c.g)/d+4;if(hue>5.6f)hue-=6;key[i]=d<.075f||max>.88f&&d<.2f?-10-light:hue+(1-light)*.05f;}
  Array.Sort(key,o);orders[set]=o;return o;
 }
 static readonly System.Collections.Generic.Dictionary<string[],int[]> orders=new System.Collections.Generic.Dictionary<string[],int[]>();
 public static Color Tone(string hex){ColorUtility.TryParseHtmlString("#"+hex,out var c);return c;}
 public static Look Unpack(string s){
  var l=new Look();var a=(s??"").Split('.');int At(int i,int n)=>a.Length>i&&int.TryParse(a[i],out int v)?Math.Max(0,Math.Min(n-1,v)):0;
  l.skin=At(0,Skins.Length);l.hair=At(1,Kerchief+1);l.shade=At(2,Shades.Length);l.top=At(3,Tops.Length);l.pants=At(4,Bottoms.Length);
  l.style=At(5,Tactical+1);l.extra=At(6,Extras.Length);l.face=At(7,Faces.Length);l.shoe=At(8,Shoes.Length);l.sex=At(9,2);
  l.neck=At(10,Necks.Length);l.tone=At(11,Tops.Length+1);l.cloth=At(12,Cloths.Length);l.nose=At(13,7);l.skull=At(14,5);l.lid=At(15,5);l.size=At(16,Heights.Length);l.girth=At(17,Widths.Length);l.walk=At(18,Motion.Walks);l.glove=At(19,Tops.Length+1);l.badge=At(20,Outfit.Badges.Length);l.tool=At(21,Outfit.Tools.Length);return l;
 }
 /// <summary>Come si arriva in città: maglietta bianca, jeans, testa rasata.</summary>
 public static Look Fresh=>new Look{hair=6,top=1,pants=1,style=1};
 /// <summary>Tono di voce: piccoli e sottili parlano acuto, i pesi massimi rimbombano.</summary>
 public float Voice=>(sex==1?1.34f:1)*Mathf.Pow(1/Heights[size],1.7f)*Mathf.Pow(1/Widths[girth],.7f)*(walk==2?.9f:1)*(1+(nose-3)*.018f);
 static T Of<T>(System.Random r,params T[] a)=>a[r.Next(a.Length)];
 /// <summary>Il giocatore a caso: cambiano vestiti e capelli, mai la faccia.</summary>
 public static Look Mine(System.Random r){var l=Any(r);l.nose=l.skull=l.lid=l.size=l.girth=l.walk=l.glove=l.badge=l.tool=0;if(l.style==2||l.style==Long||l.style==Livery)l.style=Of(r,0,1,6,8,13);return l;}
 /// <summary>Un passante: metà donne, metà uomini, ognuno con lineamenti, stazza e passo suoi.</summary>
 public static Look Any(System.Random r)=>Any(r,r.Next(2));
 public static Look Any(System.Random r,int sex){
  bool girl=sex==1;int age=r.Next(10); // 0-1 anziani, 2-3 ragazzi, il resto adulti
  var l=new Look{sex=sex,skin=r.Next(Skins.Length),shade=r.Next(9)==0?Of(r,7,8):Of(r,0,0,1,1,2,4,5,6),top=r.Next(Tops.Length),pants=r.Next(Bottoms.Length),shoe=Of(r,0,0,1,2,2,2,3,4,6),
   hair=girl?Of(r,3,3,4,5,9,9,18,18,19,19,20,21,21,3,19):Of(r,0,1,2,2,5,5,6,7,8,11,14,17,20,22,23,26,29),style=girl?Of(r,0,1,4,4,5,6,7,7,8,14,14,14,13):Of(r,0,1,2,6,6,7,7,7,8,9,13,10),
   extra=r.Next(9) switch{0=>1,1=>2,2=>3,3=>7,4=>girl?9:5,5=>girl?8:4,6=>6,_=>0},face=girl?0:Of(r,0,0,0,1,2,3,4),
   nose=r.Next(7),skull=r.Next(5),lid=Of(r,0,0,1,2,3,3,4),size=girl?Of(r,0,1,2,3,3,4,5):Of(r,0,2,3,4,5,6,7),girth=girl?Of(r,0,1,2,3,3,4,5):Of(r,0,1,3,4,5,6,7),
   neck=Of(r,0,0,0,0,3,4,6,6,8,girl?7:5),tone=r.Next(3)==0?0:1+r.Next(Tops.Length),cloth=Of(r,0,0,0,0,1,2,2,3,4),walk=Of(r,1,3,5,6,7,0,8,3),tool=Of(r,0,0,0,0,0,1,2,5)};
  if(age<2){l.shade=3;l.walk=2;l.lid=Of(r,0,4);l.size=Of(r,1,2,3);l.style=girl?Of(r,7,14):7;l.neck=Of(r,6,0,7);l.hair=girl?Of(r,4,5,18):Of(r,11,17,7,6);l.tool=Of(r,3,3,4,2);l.cloth=Of(r,0,0,2);l.extra=Of(r,0,1,girl?8:7);if(!girl)l.face=Of(r,0,3,1,2);}
  else if(age<4){l.size=Of(r,1,2);l.girth=Of(r,1,2,3);l.walk=Of(r,3,1,8);l.style=girl?Of(r,0,5,1,8):Of(r,0,0,1,8,9);l.hair=girl?Of(r,9,18,21,5,3):Of(r,1,15,24,5,8,13);l.lid=Of(r,1,1,2);l.extra=Of(r,0,10,10,4,0);l.face=0;l.shoe=Of(r,0,3,4);l.tool=0;l.neck=0;}
  if(l.style==2){l.shoe=2;l.neck=0;l.cloth=Of(r,0,0,1,2);l.pants=l.top==0?0:l.top==9?6:l.top==6?3:0;l.tool=Of(r,0,1,1,4);l.walk=Of(r,4,6,1);if(l.hair is 1 or 0 or 14 or 8 or 29)l.hair=Of(r,2,7,17,22,26);}
  if(l.style==8){int k=l.top switch{0=>0,1=>4,7=>9,9=>6,8=>7,11=>5,6=>3,_=>-1};if(k<0){l.top=7;k=9;}l.pants=k;l.cloth=0;l.neck=0;l.tone=0;}
  if(l.girth>=6)l.walk=5;if(l.hair==15||l.style is 1 or 10 or 13&&l.neck is 3 or 7)l.neck=0;if(l.extra==5&&l.neck is 6 or 7)l.extra=0;if(l.girth is 1 or 2&&l.size>=6)l.skull=1;
  return l;
 }
 /// <summary>Chi sta dietro al banco: ogni negozio ha la sua divisa.</summary>
 public static Look Clerk(string place,System.Random r){
  int sex=r.Next(2);bool g=sex==1;var l=Any(r,sex);l.extra=l.tool=l.badge=l.cloth=l.glove=0;l.walk=4;l.neck=0;l.tone=0;l.size=Of(r,0,3,4,5);if(l.hair is 15 or 13 or 0 or 14)l.hair=g?4:2;if(l.shade>6)l.shade=1;
  switch(place){
   case "market":l.style=3;l.top=17;l.tone=15;l.pants=1;l.shoe=0;l.hair=1;l.neck=8;l.badge=1;break;
   case "barber":l.style=Long;l.top=17;l.cloth=1;l.tone=8;l.neck=5;l.hair=g?22:22;l.face=g?0:1;l.badge=3;break;
   case "farmacia":l.style=Long;l.top=17;l.tone=12;l.neck=4;l.extra=7;l.badge=2;l.hair=g?4:17;break;
   case "fashion":l.style=g?14:2;l.top=0;l.cloth=g?3:0;l.tone=13;l.neck=9;l.hair=g?18:22;l.badge=3;l.lid=4;l.size=6;l.girth=1;l.skull=1;l.nose=4;break;
   case "jewel":l.style=2;l.top=4;l.tone=11;l.pants=0;l.hair=17;l.sex=0;l.face=0;l.extra=11;l.shade=3;l.girth=5;break;
   case "pawn":l.style=6;l.top=1;l.pants=2;l.neck=6;l.tone=17;l.hair=11;l.sex=0;l.face=2;l.girth=6;l.badge=6;break;
   case "robi":l.style=7;l.top=16;l.tone=15;l.neck=6;l.hair=7;l.face=l.sex==0?2:0;l.shade=3;l.shoe=1;break;
   case "lotto":l.style=Long;l.top=11;l.tone=11;l.neck=9;l.extra=8;l.badge=1;l.hair=g?4:17;break;
   case "pizzeria":l.style=3;l.top=17;l.tone=3;l.neck=8;l.hair=16;l.sex=0;l.face=3;l.girth=6;l.walk=5;l.pants=0;break;
   case "osteria":l.style=3;l.top=2;l.cloth=2;l.tone=12;l.neck=6;l.hair=17;l.sex=0;l.face=3;l.girth=7;l.shade=3;break;
   case "laundry":l.style=Long;l.top=15;l.tone=2;l.sex=1;l.face=0;l.hair=Kerchief;l.badge=1;break;
   case "gym":l.style=1;l.top=0;l.pants=7;l.neck=4;l.hair=28;l.tone=3;l.badge=4;l.girth=7;l.shoe=0;l.walk=1;break;
   case "cars":l.style=2;l.top=15;l.cloth=1;l.tone=10;l.pants=9;l.neck=3;l.extra=6;l.hair=22;l.shoe=1;break;
   case "depot":l.style=11;l.top=0;l.pants=1;l.hair=12;l.neck=8;l.glove=6;l.shoe=1;l.girth=5;l.badge=5;break;
   case "garage":l.style=6;l.top=9;l.pants=6;l.hair=0;l.neck=4;l.tone=7;l.glove=6;l.shoe=1;l.badge=1;break;
   case "cafe":l.style=3;l.top=17;l.cloth=0;l.tone=6;l.neck=2;l.hair=g?9:22;break;
   case "fiera":l.style=r.Next(2)==0?3:7;l.cloth=Of(r,1,2,4);l.hair=g?Of(r,Kerchief,29,20):Of(r,11,29,10,25);l.neck=Of(r,6,8);l.tone=Of(r,3,11,12,15);l.girth=Of(r,0,5,6);break;
   case "club":return Role("Croupier",r);
   default:l.style=3;break;
  }
  return l;
 }
 /// <summary>Divise e facce note. I ruoli usano gli stessi pezzi dei passanti.</summary>
 public static Look Role(string who,System.Random r){
  int sex=r.Next(2);bool girl=sex==1;var l=Any(r,sex);l.extra=l.tool=l.cloth=l.neck=l.tone=l.glove=l.badge=0;l.walk=4;
  switch(who){
   case "Croupier":l.style=12;l.top=Of(r,8,8,11,9);l.tone=Of(r,0,0,11);l.pants=0;l.shoe=2;l.hair=girl?Of(r,4,9,18,20):Of(r,2,22,17,5);l.face=girl?0:Of(r,0,0,4,1);l.lid=Of(r,4,4,3,0);l.neck=5;break;
   case "Barista":l.style=2;l.top=Of(r,9,8,11);l.tone=Of(r,3,11,2);l.pants=0;l.shoe=2;l.neck=5;l.hair=girl?Of(r,9,4,20):Of(r,22,2,17);l.face=girl?0:Of(r,4,1,2);l.lid=Of(r,3,0);break;
   case "Commesso":l.style=3;l.top=Of(r,14,2,11,7);l.pants=Of(r,0,5);l.shoe=0;l.hair=girl?Of(r,9,4,3):Of(r,2,22,5);l.face=girl?0:Of(r,0,1);l.neck=0;l.walk=3;break;
   case "Bodyguard":l.style=7;l.top=0;l.pants=0;l.shoe=2;l.extra=2;l.neck=4;l.hair=girl?Of(r,4,9):Of(r,6,6,17);l.face=girl?0:Of(r,0,2);l.size=7;l.girth=7;l.skull=Of(r,2,3);l.walk=5;break;
   case "Manager":l.style=2;l.top=Of(r,9,5,8);l.pants=0;l.shoe=1;l.extra=Of(r,1,7);l.hair=girl?Of(r,18,4):Of(r,2,17,22);break;
   case "Palo":l.style=0;l.top=Of(r,0,16,10);l.pants=0;l.hair=15;l.face=0;l.size=2;l.lid=1;l.walk=8;l.glove=0;break;
   case "Stampatore":l.style=3;l.top=14;l.pants=5;l.shoe=0;l.hair=girl?4:11;l.face=girl?0:2;l.extra=7;l.glove=1;l.girth=5;break;
   case "Fattorino":l.style=0;l.top=10;l.pants=5;l.shoe=4;l.hair=girl?9:15;l.face=0;l.girth=2;l.walk=3;break;
   case "Polizia":l.style=r.Next(3)==0?Traffic:Police;l.top=9;l.pants=6;l.shoe=2;l.hair=Badge;l.face=girl?0:Of(r,0,3,3,1);l.neck=5;l.girth=girl?Of(r,0,3):Of(r,0,5,6,7);break;
   case "Cameriera":l=new Look{sex=1,skin=3,hair=Maid,shade=5,top=8,style=14,neck=9,tone=2,shoe=2,lid=2,walk=4,nose=3,extra=9};break;
   case "Dj":l=new Look{sex=r.Next(2),skin=Of(r,0,3,5,7),hair=13,shade=Of(r,0,4,8),top=Of(r,2,4,7),style=0,pants=0,shoe=0,extra=2,lid=3,tone=Of(r,11,14),nose=2,size=5,girth=3,walk=7};break;
   case "Cubista":l=new Look{sex=1,skin=Of(r,0,2,3,5),hair=Of(r,19,3,18),shade=Of(r,0,5,6),top=Of(r,2,4,7),style=14,cloth=Outfit.Sequins,neck=1,tone=13,shoe=5,lid=2,walk=7,nose=3,extra=9,size=5,girth=2};break;
   case "Cubista2":l=new Look{sex=0,skin=Of(r,1,3,7),hair=10,shade=0,top=10,style=2,cloth=Outfit.Sequins,neck=5,tone=2,pants=0,shoe=2,lid=2,walk=7,nose=3,size=5,girth=2,extra=2};break;
   case "Rosa":l=new Look{sex=1,skin=4,hair=4,shade=3,top=4,cloth=2,style=7,neck=6,tone=9,extra=1,shoe=3,skull=3,lid=2,size=1,girth=5,walk=2};break;
   case "Gino":l=new Look{skin=0,hair=11,shade=1,top=11,cloth=1,tone=11,pants=5,style=2,neck=3,extra=5,face=4,shoe=0,nose=4,skull=1,lid=3,size=5,girth=1,walk=8};break;
   case "Bruni":l=new Look{sex=1,skin=3,hair=18,shade=4,top=5,style=7,neck=3,extra=1,shoe=2,nose=2,skull=1,lid=3,size=4,girth=2,walk=4};break;
   case "Nives":l=new Look{sex=1,skin=4,hair=18,shade=6,top=4,style=7,neck=7,tone=6,extra=8,shoe=3,nose=2,lid=4,size=5,glove=1,walk=7};break;
   case "Tano":l=new Look{skin=4,hair=6,top=0,style=7,neck=4,extra=2,shoe=2,nose=5,skull=2,size=7,girth=7,walk=5,glove=1};break;
   case "Ottavio":l=new Look{skin=0,hair=16,shade=3,top=17,style=3,neck=6,tone=13,pants=6,shoe=0,face=3,nose=0,lid=0,size=2,girth=5,walk=2};break;
   case "Principale":l=new Look{skin=3,hair=6,shade=3,top=6,pants=3,style=7,neck=1,tone=2,shoe=0,nose=3,lid=4,size=7,girth=7,walk=5,glove=7};break;
   case "Guardia":l=new Look{skin=1,hair=6,shade=0,top=0,style=1,neck=0,tone=0,extra=0,shoe=2,nose=2,skull=2,lid=4,size=7,girth=7,walk=5};break;
   case "Barone":l=new Look{skin=0,hair=10,shade=3,top=8,style=7,neck=7,tone=18,extra=5,shoe=2,nose=2,skull=2,lid=4,size=6,girth=7,walk=5,glove=1,tool=3,badge=9};break;
  }
  return l;
 }
}
}
