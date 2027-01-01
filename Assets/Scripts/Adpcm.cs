using System;
namespace Hustle {
/// <summary>Compressione della voce a quattro bit per campione (IMA ADPCM). Ogni pacchetto porta con sé il punto di partenza: se uno si perde, il successivo si sente bene.</summary>
public static class Adpcm {
 static readonly int[] step={7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767},turn={-1,-1,-1,-1,2,4,6,8};
 static int Next(int code,ref int value,ref int index){int s=step[index],d=s>>3;if((code&4)!=0)d+=s;if((code&2)!=0)d+=s>>1;if((code&1)!=0)d+=s>>2;value=Math.Max(-32768,Math.Min(32767,value+((code&8)!=0?-d:d)));index=Math.Max(0,Math.Min(88,index+turn[code&7]));return value;}
 public static byte[] Pack(float[] x,int from,int count,ref int value,ref int index){
  var b=new byte[(count+1)/2];for(int i=0;i<count;i++){int want=(int)(Math.Max(-1,Math.Min(1,x[from+i]))*32767),s=step[index],d=want-value,c=0;if(d<0){c=8;d=-d;}if(d>=s){c|=4;d-=s;}if(d>=s>>1){c|=2;d-=s>>1;}if(d>=s>>2)c|=1;Next(c,ref value,ref index);b[i/2]|=(byte)(i%2==0?c:c<<4);}return b;
 }
 public static float[] Unpack(byte[] b,int value,int index){index=Math.Max(0,Math.Min(88,index));value=Math.Max(-32768,Math.Min(32767,value));var x=new float[b.Length*2];for(int i=0;i<x.Length;i++)x[i]=Next((b[i/2]>>(i%2*4))&15,ref value,ref index)/32768f;return x;}
}
}
