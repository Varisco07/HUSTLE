using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Dal codice dell'aspetto ai pezzi da montare e ai loro colori. Solo dati: lo usano il gioco e le anteprime.</summary>
public static class Outfit {
 /// <summary>Un pezzo: nome del modello, giuntura, lato specchiato, quando si vede (0 sempre, 1 in piedi, 2 seduto).</summary>
 public readonly struct Bit {public readonly string key,joint;public readonly float mirror,wide;public readonly int when;public Bit(string k,string j,float m=1,int w=0,float r=1){key=k;joint=j;mirror=m;when=w;wide=r;}}
 public static readonly string[] Caps={"Beanie","Cap","Crop","LongHair","Bun","Curly","","Fedora","Mohawk","Ponytail","TopHat","FlatCap","HardHat","Headset","Bucket","HoodUp","CookCap","Thinning","Bob","Waves","Afro","Braid","Quiff","Mullet","Spikes","Beret","Bowler","Fez","Headband","Straw","PoliceCap","MaidCap","Kerchief"};
 public static readonly string[] Badges={"","NameTag","Cross","Tape","Towel","Belt","Braces","Camera","Stetho","Medal"},Tools={"","Case","Tote","Cane","Paper","Flowers","Toolbox","Bucket1"};
 static readonly string[] collars={"","","NeckShirt","NeckLapel","NeckRoll","NeckBand","Scarf","Fur","Bandana","Ruff","HoodDown"};
 static readonly string[][] wear={new[]{"Torso","Zip"},new[]{"Torso"},new[]{"Torso","Suit","Tie"},new[]{"Torso","Apron"},new[]{"Torso","Skirt"},new[]{"Torso","Zip","Skirt"},new[]{"Torso","Buttons","ChestPockets"},new[]{"TorsoCoat","CoatFront","TailD"},new[]{"Torso","Zip"},new[]{"Torso","Puffer"},new[]{"Torso"},new[]{"Torso","HiVis"},new[]{"Torso","Waistcoat","BowTie"},new[]{"Torso","Buttons"},new[]{"Torso","DressSkirt"},new[]{"TorsoCoat","LongFront","TailS","Pockets"},new[]{"Torso","Livery"},new[]{"Torso","Uniform"},new[]{"Torso","HiVis","Belt"},new[]{"Torso","Tactical"}};
 static readonly int[] collar={10,1,2,2,4,10,2,3,5,5,1,8,5,2,4,4,5,5,5,5};
 /// <summary>Disegno riservato allo spettacolo: paillettes che luccicano.</summary>
 public const int Sequins=5;
 /// <summary>La ballerina dello spettacolo: corpetto senza spalline e gonna corta.</summary>
 public static bool Star(Look l)=>l.sex==1&&l.style==Look.Dress&&l.cloth==Sequins;
 public static bool Bare(int style)=>style is 1 or 10 or 11 or 13;
 static bool Legs(int style)=>style is 4 or 5 or Look.Dress;
 public static int Neck(Look l)=>l.hair==15?0:l.neck>0?l.neck:collar[l.style];
 /// <summary>Un cappello copre la fronte: niente sopracciglia, come chi è rasato.</summary>
 public static bool Brows(Look l)=>!(l.hair is 0 or 1 or 6 or 7 or 10 or 11 or 12 or 14 or 15 or 16 or 25 or 26 or 27 or 28 or 29 or 30);
 /// <summary>A lei niente mascelloni: il viso resta a uovo.</summary>
 public static int Skull(Look l)=>l.sex==1&&(l.skull==2||l.skull==3)?0:l.skull;
 public static Vector3 Head(int skull)=>skull==1?new Vector3(.88f,1.13f,.92f):skull==3?new Vector3(1.16f,.95f,1.08f):Vector3.one;
 public static int Jaw(int skull)=>skull==2||skull==3?1:skull==4?2:0;
 /// <summary>A lei solo i nasi piccoli: per ogni naso, il suo.</summary>
 static readonly int[] small={3,0,6,3,6,0,3};
 public static List<Bit> Kit(Look l){
  var k=new List<Bit>(34);void S(string n)=>k.Add(new Bit(n,"spine"));void H(string n)=>k.Add(new Bit(n,"head"));
  foreach(var n in wear[l.style]){bool tail=n.StartsWith("Tail")||n=="Skirt"||n=="DressSkirt";k.Add(new Bit(n,tail?"body":"spine",1,tail?1:0));}
  int neck=Neck(l);if(l.hair!=15)S("Throat");if(collars[neck]!="")k.Add(new Bit(collars[neck],"spine",1,0,neck==2||neck==10||l.sex==1?1:l.skull==3?1.24f:l.skull==2?1.2f:1));
  if(l.girth>=6&&!(l.style is 7 or Look.Long or 11 or 9))S("Belly");
  if(l.style==8)for(int i=0;i<2;i++){k.Add(new Bit("Stripe","arm"+i,i*2-1));k.Add(new Bit("ForeStripe","elbow"+i,i*2-1));}
  switch(l.extra){case 1:H("Glasses");break;case 2:H("Shades");break;case 3:S("Bag");break;case 4:S("Chain");break;case 5:H("Cigar");break;case 6:H("Aviator");break;case 7:H("Square");break;case 8:S("Pearls");break;case 9:H("Earrings");break;case 10:S("Backpack");break;case 11:H("Monocle");break;case 12:S("Flower");break;}
  if(l.badge>0)S(Badges[l.badge]=="Medal"?"Chain":Badges[l.badge]);
  H("Head"+Jaw(Skull(l))+(l.sex==1?small[l.nose]:l.nose));if(Caps[l.hair]!="")H(Caps[l.hair]);if(l.hair==13)H("Crop");
  if(l.sex==0&&l.face>0&&l.hair!=15&&!(l.face==2&&(neck is 4 or 5 or 6 or 7 or 8 or 9)))H(l.face==1?"Moustache":l.face==2?"Beard":l.face==3?"Walrus":"Pencil");
  if(l.sex==1){if(Star(l))S("Pearls");H("Lashes");if((l.skin+l.top)%2==0||l.cloth==Sequins)H("Cheeks");}
  int other=l.nose>0&&(l.top+l.shade+l.skin)%4==0?(l.lid+2)%5:l.lid;k.Add(new Bit("Lid"+l.lid,"head"));k.Add(new Bit("Lid"+other,"head",-1));
  bool legs=Legs(l.style),show=Star(l),bare=Bare(l.style)||show;string upper=l.style==10||show?"UpperSkin":bare?"UpperShort":l.style==12?"UpperUnder":"Upper",fore=bare?"ForeBare":l.style==12?"ForeUnder":l.style==2?"ForeSuit":l.style is 7 or Look.Long or Look.Livery?"ForeCuff":"Fore";
  float slim=l.sex==1?.86f:1;
  for(int i=0;i<2;i++){float s=i*2-1;
   k.Add(new Bit(upper,"arm"+i,s,0,slim));k.Add(new Bit(fore,"elbow"+i,s,0,slim));k.Add(new Bit(legs?"ThighSkin":l.style is 7 or Look.Long?"ThighSlim":"Thigh","hip"+i,s,0,slim));k.Add(new Bit(legs?"ShinSkin":"Shin","knee"+i,s,0,slim));k.Add(new Bit("Foot","foot"+i,s,0,slim));
   if(l.style is 7 or Look.Long or Look.Dress)k.Add(new Bit("Lap","hip"+i,s,2));if(l.style is 4 or 5)k.Add(new Bit("LapSkirt","hip"+i,s,2));
   if(l.style>=Look.Police)k.Add(new Bit("Patch","arm"+i,s));
  }
  if(l.tool>0)k.Add(new Bit(Tools[l.tool],"elbow0",-1));
  return k;
 }
 static string Mix(string hex,float k){int P(int i)=>System.Convert.ToInt32(hex.Substring(i,2),16);string Q(int v)=>((int)Mathf.Clamp(v*k,0,255)).ToString("X2");return Q(P(0))+Q(P(2))+Q(P(4));}
 static bool Light(string hex)=>System.Convert.ToInt32(hex.Substring(0,2),16)+System.Convert.ToInt32(hex.Substring(2,2),16)+System.Convert.ToInt32(hex.Substring(4,2),16)>400;
 public const string Blue="26324A";
 static string Accent(Look l,string own)=>l.tone>0?Look.Tops[l.tone-1]:own;
 static string Base(Look l)=>l.style>=Look.Police?Blue:Look.Tops[l.top];
 /// <summary>Colore di un materiale del guardaroba per un dato aspetto.</summary>
 public static string Dye(string id,Look l){
  string top=Base(l),skin=Look.Skins[l.skin];int neck=Neck(l);
  switch(id){
   case "Skin":return skin;case "Lid":return l.cloth==Sequins&&l.sex==1?"8C4A86":Mix(skin,.8f);case "Palm":return l.glove>0?Look.Tops[l.glove-1]:l.style==Look.Livery?"E9DFC8":skin;case "Hair":return Look.Shades[l.shade];case "Cloth":return top;
   case "Collar":return l.style==2&&neck==2||l.style==12&&neck==5?"E9DFC8":neck is 6 or 7 or 8 or 9||l.hair==Look.Kerchief?Accent(l,neck==7?"74502F":neck==9?"E9DFC8":"9E2B25"):l.neck>0&&neck is 4 or 5&&l.tone>0?Accent(l,top):neck==10?Mix(top,.86f):top;
   case "Trim":return l.style is 1 or 0?Mix(top,.7f):Accent(l,Light(top)?"5A3A26":l.style is 7?Mix(top,.45f):"1B181D");
   case "Pants":return l.style>=Look.Police?Blue:Look.Bottoms[l.pants];case "Skirt":return Look.Bottoms[l.pants];case "Shoe":return Look.Shoes[l.shoe];case "Under":return Light(top)&&l.style==2?"26324A":"E9DFC8";
   case "Hat":return l.hair==Look.Badge?Blue:l.hair==16?"F2EDE2":l.hair==12?"D2A02E":l.hair==29?"D8C28C":l.hair==27?Accent(l,"9E2B25"):l.hair==10?"1E1B20":Accent(l,l.hair==7?"5A3A26":Mix(Light(top)?"7A5A3C":top,.8f));
   case "Band":return l.hair==Look.Badge?"9E2B25":l.hair is 10 or 26?"C8902E":Light(top)?"5E1F2C":l.style==2?"9E2B25":l.extra==10?"C8642C":"5E1F2C";case "Apron":return Accent(l,"3F6B45");
   case "Hi":return l.style==Look.Traffic?"B9C81E":"D2701E";case "Eye":return "F3EDE0";case "Ink":return "17120F";case "GoldTrim":return "D8A840";case "Steel1":return "8C9094";case "Lens":return "101216";case "Amber":return "7A4A1C";case "Leather":return "74502F";
   case "Black":return "1B181D";case "Ember":return "D8362A";case "Pale":return "E9DFC8";case "Reflex":return "E8ECE4";case "Navy":return Blue;case "Leaf1":return "3F6B45";case "Rouge":return "C97B86";case "Petal":return "9E2B25";
  }
  return "292729";
 }
 /// <summary>Disegno della stoffa: 0 tinta unita, 1 gessato, 2 quadri, 3 pois, 4 marinara. La fantasia ha sempre un disegno.</summary>
 public static int Print(string id,Look l)=>id=="Cloth"||id=="Collar"&&!(Neck(l) is 4 or 6 or 7 or 9)&&Dye("Collar",l)==Dye("Cloth",l)?l.style>=Look.Police?0:l.cloth==0&&l.style==13?3:l.cloth==4&&!(l.style is 0 or 1 or 5 or 10 or 13)?0:l.cloth:id=="Pants"&&l.style==2&&l.cloth==1?1:0;
 /// <summary>Il secondo colore del disegno: l'accento, o panna sui capi scuri e bruno su quelli chiari.</summary>
 public static string Second(Look l)=>l.tone>0&&l.tone-1!=l.top?Look.Tops[l.tone-1]:Light(Base(l))?"34548C":"E9DFC8";
}
}
