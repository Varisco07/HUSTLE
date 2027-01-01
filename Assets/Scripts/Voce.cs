using System;
using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Voce di prossimità: si parla tenendo premuto B, ti sente solo chi è vicino e da dove sei. Il microfono si accende soltanto con qualcuno in squadra.</summary>
public class Voce:MonoBehaviour {
 public const int Rate=12000,Frame=480;const int Ring=Rate*2;public const float Reach=26;
 /// <summary>0 spenta, 1 col tasto B, 2 sempre aperta.</summary>
 public static int Mode{get=>PlayerPrefs.GetInt("voce",1);set=>PlayerPrefs.SetInt("voce",Mathf.Clamp(value,0,2));}
 public static readonly string[] Labels={"Voce: spenta","Voce: tasto B","Voce: sempre aperta"};
 sealed class Speaker {public AudioSource source;public AudioClip clip;public int write;public float last,level;public Puppet body;public string name;}
 readonly Dictionary<int,Speaker> speakers=new Dictionary<int,Speaker>();Town town;AudioClip mic;int micRate,read;string device;readonly List<float> waiting=new List<float>();int value,index;float hang,loud,told;bool failed;
 /// <summary>Quanto forte sto parlando adesso, zero se non trasmetto.</summary>
 public float Level{get;private set;}public bool Live{get;private set;}
 public void Begin(Town t)=>town=t;
 bool Wanted=>town&&!town.Lobbying&&town.coop.Company>0&&Mode>0;
 void Open1(){
  if(mic||failed)return;try{if(Microphone.devices.Length==0){failed=true;return;}device=null;Microphone.GetDeviceCaps(device,out int low,out int high);micRate=high<=0?16000:Mathf.Clamp(16000,low,high);mic=Microphone.Start(device,true,1,micRate);read=0;if(!mic)failed=true;}
  catch(Exception e){failed=true;Debug.LogWarning("Microfono non disponibile: "+e.Message);}
  if(!failed&&told==0){told=1;town.Tell(Mode==1?"Tieni premuto B per parlare: ti sente chi è vicino":"Il microfono è aperto: ti sente chi è vicino");}
 }
 void Shut(){if(mic)Microphone.End(device);mic=null;waiting.Clear();Live=false;Level=0;}
 void OnDestroy()=>Shut();
 void Update(){
  if(!town)return;if(Wanted)Open1();else{if(mic)Shut();if(!town.coop.Online)failed=false;}
  if(mic)Listen(Time.unscaledDeltaTime);List<int> gone=null;
  foreach(var q in speakers){var s=q.Value;if(!s.source){(gone??=new List<int>()).Add(q.Key);continue;}float quiet=Time.unscaledTime-s.last;s.level=Mathf.MoveTowards(s.level,0,Time.unscaledDeltaTime*3);if(s.body)s.body.talk=Mathf.Clamp01(s.level*5);if(quiet>.35f&&s.source.isPlaying){s.source.Stop();s.write=0;}}
  if(gone!=null)foreach(int k in gone)speakers.Remove(k);
 }
 void Listen(float dt){
  int pos=Microphone.GetPosition(device),n=pos-read;if(n<0)n+=mic.samples;if(n<micRate/50)return;var chunk=new float[n];mic.GetData(chunk,read);read=pos;
  float sum=0;for(int i=0;i<n;i++)sum+=chunk[i]*chunk[i];float rms=Mathf.Sqrt(sum/n);hang-=dt;if(Mode==2?rms>.012f:town.player.Read().talk)hang=Mode==2?.45f:.12f;Live=hang>0;
  if(!Live){waiting.Clear();Level=0;loud=0;value=index=0;return;}Level=Mathf.Lerp(Level,rms,.5f);
  float ratio=micRate/(float)Rate;for(float i=0;i<n;i+=ratio){int k=(int)i;float f=i-k;waiting.Add(k+1<n?chunk[k]*(1-f)+chunk[k+1]*f:chunk[k]);}
  while(waiting.Count>=Frame){var x=waiting.GetRange(0,Frame).ToArray();waiting.RemoveRange(0,Frame);int v0=value,i0=index;var b=Adpcm.Pack(x,0,Frame,ref value,ref index);town.coop.Talk(Mathf.Clamp(Mathf.RoundToInt(rms*200),0,99)+";"+v0+";"+i0+";"+Convert.ToBase64String(b));}
  loud=rms>.2f?loud+n/(float)micRate:Mathf.Max(0,loud-n/(float)micRate*2);if(loud>.3f){loud=0;town.Shouted();}
 }
 /// <summary>Un pezzetto di voce da un amico: va in coda nel punto in cui si trova la sua testa.</summary>
 public void Hear(int from,string[] a,Puppet body,string name){
  if(Mode==0||!body||a.Length<6||!int.TryParse(a[2],out int level)||!int.TryParse(a[3],out int v)||!int.TryParse(a[4],out int i)||a[5].Length>1400)return;byte[] b;try{b=Convert.FromBase64String(a[5]);}catch(FormatException){return;}if(b.Length==0)return;
  if(!speakers.TryGetValue(from,out var s)||!s.source){var o=new GameObject("Voce");o.transform.SetParent(body.transform,false);o.transform.localPosition=Vector3.up*1.6f;s=new Speaker{source=o.AddComponent<AudioSource>(),clip=AudioClip.Create("Voce"+from,Ring,1,Rate,false)};var q=s.source;q.clip=s.clip;q.loop=true;q.playOnAwake=false;q.spatialBlend=1;q.rolloffMode=AudioRolloffMode.Linear;q.minDistance=2.5f;q.maxDistance=Reach;q.dopplerLevel=0;speakers[from]=s;}
  s.body=body;s.name=name;s.level=level/200f;s.last=Time.unscaledTime;var x=Adpcm.Unpack(b,v,i);if(s.source.isPlaying){int ahead=(s.write-s.source.timeSamples+Ring)%Ring;if(ahead>Ring*3/4||ahead<x.Length/3){s.source.Stop();s.write=0;}else if(ahead>Rate/2)return;}
  Put(s,x,s.write);s.write=(s.write+x.Length)%Ring;Put(s,new float[Rate/4],s.write);if(!s.source.isPlaying&&s.write>=x.Length*3){s.source.timeSamples=0;s.source.Play();}
 }
 static void Put(Speaker s,float[] x,int at){int tail=Ring-at;if(x.Length<=tail){s.clip.SetData(x,at);return;}var a=new float[tail];var b=new float[x.Length-tail];Array.Copy(x,a,tail);Array.Copy(x,tail,b,0,b.Length);s.clip.SetData(a,at);s.clip.SetData(b,0);}
 /// <summary>Tre onde sulla testa di chi parla, e il mio livello in basso mentre trasmetto.</summary>
 public void Draw(Camera cam){
  foreach(var s in speakers.Values){if(!s.source||!s.body||Time.unscaledTime-s.last>.3f)continue;var q=cam.WorldToScreenPoint(s.body.transform.position+Vector3.up*2.05f);if(q.z<.5f||q.z>Reach)continue;float x=q.x/Ui.Scale,y=Ui.H-q.y/Ui.Scale;Waves(x-16,y-12,s.level);}
  if(Live){float x=Ui.W/2-46,y=Ui.H-122;Ui.Panel(x-10,y-6,112,34,Ui.A(Ui.Night,.8f),17);Waves(x+2,y,Level);Ui.Text(x+42,y-2,"In voce",14,Ui.Ivory,true,TextAnchor.MiddleLeft,70);}
 }
 static void Waves(float x,float y,float level){for(int i=0;i<4;i++){float h=5+17*Mathf.Clamp01(level*4)*(.45f+.55f*Mathf.Abs(Mathf.Sin(Time.unscaledTime*(9+i*2.3f)+i)));Ui.Panel(x+i*8,y+11-h/2,5,h,Ui.Mint,2.5f);}}
}
}
