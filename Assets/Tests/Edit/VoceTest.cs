using System;
using NUnit.Framework;
using Hustle;
public class VoceTest {
 [Test] public void SpeechSurvivesPacking(){
  var x=new float[480*20];for(int i=0;i<x.Length;i++)x[i]=.3f*(float)(Math.Sin(i*.11)+.5*Math.Sin(i*.27));int v=0,k=0;double wrong=0,all=0;
  for(int f=0;f<20;f++){int v0=v,k0=k;var b=Adpcm.Pack(x,f*480,480,ref v,ref k);Assert.AreEqual(240,b.Length);var y=Adpcm.Unpack(b,v0,k0);if(f>0)for(int i=0;i<480;i++){wrong+=Math.Pow(x[f*480+i]-y[i],2);all+=Math.Pow(x[f*480+i],2);}}
  Assert.Less(wrong/all,.01,"rumore sotto l'un per cento");}
 [Test] public void GarbageDoesNotCrash(){var r=new Random(3);for(int i=0;i<200;i++){var b=new byte[r.Next(1,400)];r.NextBytes(b);foreach(var s in Adpcm.Unpack(b,r.Next(-99999,99999),r.Next(-500,500)))Assert.True(s>=-1&&s<=1);}}
}
