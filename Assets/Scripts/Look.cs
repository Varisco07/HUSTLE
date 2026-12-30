using System;
using UnityEngine;
namespace Hustle {
/// <summary>Aspetto personale: indici compatti, trasmissibili come testo.</summary>
[Serializable] public struct Look {
 public int skin,hair,shade,top,pants,style,extra,face,shoe,sex;
 public static readonly string[] Skins={"F0A875","B9734A","F6BE93","D08A5C","FBCDA6","7A4A32","FFD9BC","98603F"},Lips={"C97E52","8F5334","D79A70","A5683F","DDA680","55301F","E0B498","74452B"};
 public static readonly string[] Shades={"231F22","4A2E20","8A5230","B9AFA4","1B1A1E","8E3B2A","D9A95C","7C4F9A","3E7F8C"};
 public static readonly string[] Tops={"29282C","E6DDD2","C2282E","2A56C0","8B3FC8","5B3826","A9A7A8","4FA39B","7A2230","2B2D38","E0A63C","3F6B4A","C2436A","EFE6D8"};
 public static readonly string[] Bottoms={"26252B","6A7690","4A3A30","8D8A88","E6DDD2","4A5A44","2B2D38","6A3D4A"};
 public static readonly string[] Shoes={"EFE8DE","6A3E26","1E1C20","C2282E","2A56C0","E0A63C"};
 public static readonly string[] HairNames={"Berretto","Cappellino","Corti","Lunghi","Chignon","Ricci","Rasato","Panama","Cresta","Coda","Tuba","Coppola","Da cantiere","Cuffie","Pescatore","Cappuccio","Da cuoco","Stempiato","Caschetto","Mossi","Afro","Treccia"};
 public static readonly string[] Styles={"Felpa","Maglia","Completo","Grembiule","Gonna","Gonna e felpa","Camicia","Giaccone","Tuta","Smanicato","Canotta","Cantiere","Croupier","Fantasia","Vestito"};
 public static readonly string[] Extras={"Niente","Occhiali","Da sole","Marsupio","Catena","Sigaro"};
 public static readonly string[] Faces={"Rasato","Baffi","Barba"},Sexes={"Uomo","Donna"};
 public const int Dress=14,Police=15,Traffic=16,Tactical=17,Badge=22;
 public string Pack()=>skin+"."+hair+"."+shade+"."+top+"."+pants+"."+style+"."+extra+"."+face+"."+shoe+"."+sex;
 public static Color Tone(string hex){ColorUtility.TryParseHtmlString("#"+hex,out var c);return c;}
 public static Look Unpack(string s){
  var l=new Look();var a=(s??"").Split('.');int At(int i,int n)=>a.Length>i&&int.TryParse(a[i],out int v)?Math.Max(0,Math.Min(n-1,v)):0;
  l.skin=At(0,Skins.Length);l.hair=At(1,Badge+1);l.shade=At(2,Shades.Length);l.top=At(3,Tops.Length);l.pants=At(4,Bottoms.Length);
  l.style=At(5,Tactical+1);l.extra=At(6,Extras.Length);l.face=At(7,Faces.Length);l.shoe=At(8,Shoes.Length);l.sex=At(9,2);return l;
 }
 static T Of<T>(System.Random r,params T[] a)=>a[r.Next(a.Length)];
 /// <summary>Un passante: metà donne, metà uomini, con abbinamenti sensati.</summary>
 public static Look Any(System.Random r)=>Any(r,r.Next(2));
 public static Look Any(System.Random r,int sex){
  bool girl=sex==1;
  var l=new Look{sex=sex,skin=r.Next(Skins.Length),shade=r.Next(5)==0?r.Next(Shades.Length):Of(r,0,1,1,2,4,5,6),top=r.Next(Tops.Length),pants=r.Next(Bottoms.Length),shoe=Of(r,0,0,0,1,2,2,3,4),
   hair=girl?Of(r,3,4,5,9,13,18,18,19,19,20,21,0):Of(r,0,1,2,2,2,5,5,6,8,11,13,14,17,1),style=girl?Of(r,0,1,1,4,5,6,8,9,14,14,7,10):Of(r,0,0,1,6,7,8,8,9,10,13,2,11,3),extra=r.Next(8) switch{0=>1,1=>2,2=>3,3=>4,4=>girl?0:5,_=>0},face=girl?0:Of(r,0,0,0,1,2)};
  if(l.style==11)l.hair=12;if(l.style==3)l.hair=girl?l.hair:16;if(l.style==2){l.shoe=2;l.top=Of(r,0,9,5,6);l.pants=l.top==0?0:6;if(l.hair<2||l.hair>12)l.hair=2;}if(l.style==8){int[] same={0,4,-1,-1,-1,2,3};l.pants=l.top<7&&same[l.top]>=0?same[l.top]:l.pants;}return l;
 }
 /// <summary>Divise e facce note. I ruoli usano gli stessi pezzi dei passanti.</summary>
 public static Look Role(string who,System.Random r){
  int sex=r.Next(2);bool girl=sex==1;var l=Any(r,sex);l.extra=0;
  switch(who){
   case "Croupier":l.style=12;l.top=Of(r,0,0,8);l.pants=0;l.shoe=2;l.hair=girl?Of(r,3,4,9,18):Of(r,2,5,2);l.face=girl?0:Of(r,0,0,1);break;
   case "Bodyguard":l.style=2;l.top=0;l.pants=0;l.shoe=2;l.extra=2;l.hair=girl?Of(r,4,9):Of(r,6,2);l.face=girl?0:Of(r,0,2);break;
   case "Manager":l.style=2;l.top=Of(r,9,5,8);l.pants=0;l.shoe=1;l.extra=1;l.hair=girl?Of(r,18,4):Of(r,2,17);break;
   case "Palo":l.style=0;l.top=0;l.pants=0;l.hair=15;l.face=0;break;
   case "Polizia":l.style=r.Next(3)==0?Traffic:Police;l.top=9;l.pants=6;l.shoe=2;l.hair=Badge;l.face=girl?0:r.Next(3)==0?1:0;break;
   case "Rosa":l=new Look{sex=1,skin=2,hair=4,shade=3,top=12,pants=2,style=5,extra=1,shoe=1};break;
   case "Gino":l=new Look{skin=0,hair=11,shade=1,top=5,pants=2,style=7,extra=5,face=1,shoe=1};break;
   case "Bruni":l=new Look{sex=1,skin=3,hair=Badge,shade=1,top=9,pants=6,style=Police,shoe=2};break;
   case "Nives":l=new Look{sex=1,skin=4,hair=3,shade=0,top=0,pants=0,style=12,shoe=2};break;
   case "Barone":l=new Look{skin=0,hair=7,shade=1,top=13,pants=4,style=2,extra=5,face=1,shoe=1};break;
  }
  return l;
 }
}
}
