using System;
using UnityEngine;
namespace Hustle {
/// <summary>Aspetto personale: indici compatti, trasmissibili come testo.</summary>
[Serializable] public struct Look {
 public int skin,hair,shade,top,pants,style,extra,face,iris;
 public static readonly string[] Skins={"BD805F","89563E","D69D74","AA6E51","E8B892","5F3B2B","F0CDB0","7A4B35"};
 public static readonly string[] Shades={"322323","5A3826","A5703A","C9B8A4","1D1B1E","8E3B2A","D9A441","7C4F9A","3E7F8C"};
 public static readonly string[] Tops={"394249","784339","435E54","A68B60","5B4A7A","B0572F","2E5E86","C9BBA0","7A2F3B","2A2A30","E0A63C","4FA39B","D86F8A","EDE4D3"};
 public static readonly string[] Bottoms={"394352","393439","5C4B3C","26282E","6B6A5E","4A5A44","8A7355","6A3D4A"};
 public static readonly string[] Irises={"5E7F8C","4A3524","5B7A45","2F2A28","8A6A3A","7A8FB8"};
 public static readonly string[] HairNames={"Berretto","Cappellino","Corti","Lunghi","Chignon","Ricci","Stempiato","Fedora","Cresta","Coda","Tuba"};
 public static readonly string[] Styles={"Felpa","Maglia","Completo","Grembiule","Gonna","Gonna e felpa","Camicia","Giacca","A righe"};
 public static readonly string[] Extras={"Niente","Occhiali","Da sole","Borsa","Catena","Sigaro"};
 public static readonly string[] Faces={"Rasato","Baffi","Barba"};
 public string Pack()=>skin+"."+hair+"."+shade+"."+top+"."+pants+"."+style+"."+extra+"."+face+"."+iris;
 public static Color Tone(string hex){ColorUtility.TryParseHtmlString("#"+hex,out var c);return c;}
 public static Look Unpack(string s){
  var l=new Look();var a=(s??"").Split('.');int At(int i,int n)=>a.Length>i&&int.TryParse(a[i],out int v)?Math.Max(0,Math.Min(n-1,v)):0;
  l.skin=At(0,Skins.Length);l.hair=At(1,HairNames.Length);l.shade=At(2,Shades.Length);l.top=At(3,Tops.Length);l.pants=At(4,Bottoms.Length);
  l.style=At(5,Styles.Length);l.extra=At(6,Extras.Length);l.face=At(7,Faces.Length);l.iris=At(8,Irises.Length);return l;
 }
 public static Look Any(System.Random r){
  bool skirt=r.Next(4)==0;int[] cut={0,1,1,2,6,6,7,8,8,0};
  return new Look{skin=r.Next(Skins.Length),hair=skirt?new[]{3,4,5,9}[r.Next(4)]:r.Next(HairNames.Length-(r.Next(6)==0?0:1)),shade=r.Next(r.Next(7)==0?Shades.Length:7),top=r.Next(Tops.Length),pants=r.Next(Bottoms.Length),
   style=skirt?4+r.Next(2):cut[r.Next(cut.Length)],extra=r.Next(8) switch{0=>1,1=>2,2=>3,3=>4,4=>skirt?0:5,_=>0},face=skirt?0:r.Next(5) switch{0=>1,1=>2,_=>0},iris=r.Next(Irises.Length)};
 }
}
}
