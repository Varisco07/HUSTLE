using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Effetti, ambienti e colonna sonora con dissolvenza. I brani escono da Tools/Audio/score.py.</summary>
public class Sound:MonoBehaviour {
 static Sound me;static readonly Dictionary<string,AudioClip> clips=new Dictionary<string,AudioClip>();
 readonly AudioSource[] deck=new AudioSource[2];readonly Dictionary<string,(AudioSource source,float aim)> loops=new Dictionary<string,(AudioSource,float)>();
 AudioSource voice;int live;readonly AudioSource[] talk=new AudioSource[4];readonly List<(float at,int k,float pitch,float volume,int seat)> words=new List<(float,int,float,float,int)>();int seat;string song="";public static float Effects=.88f,Music=.5f,/// <summary>La colonna sonora si abbassa quando qualcuno suona dal vivo.</summary>
  Duck=1;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear(){me=null;clips.Clear();}
 public static AudioClip Clip(string name){if(!clips.TryGetValue(name,out var c)){c=Resources.Load<AudioClip>("City/Audio/"+name);if(!c)Debug.LogWarning("Suono mancante: "+name);clips[name]=c;}return c;}
 public void Begin(){
  me=this;voice=gameObject.AddComponent<AudioSource>();voice.spatialBlend=0;for(int i=0;i<talk.Length;i++)talk[i]=gameObject.AddComponent<AudioSource>();
  for(int i=0;i<2;i++){deck[i]=gameObject.AddComponent<AudioSource>();deck[i].loop=true;deck[i].volume=0;deck[i].ignoreListenerPause=true;}
  Effects=PlayerPrefs.GetFloat("fx",.88f);Music=PlayerPrefs.GetFloat("music",.5f);
 }
 /// <summary>Correzione dei suoni nati troppo forti: così nessun effetto spacca le orecchie.</summary>
 static readonly Dictionary<string,float> gain=new Dictionary<string,float>{{"sconfitta",.36f},{"delusione",.4f},{"telefono",.5f},{"clacson",.3f},{"sirena",.3f},{"slot",.7f},{"tocco",.75f},{"esulta",.7f}};
 public static void Play(string name,float volume=1,float jitter=.05f){if(!me)return;var c=Clip(name);if(!c)return;if(gain.TryGetValue(name,out float g))volume*=g;me.voice.pitch=Random.Range(1-jitter,1+jitter);me.voice.PlayOneShot(c,volume*Effects);}
 /// <summary>Il borbottio della città: sillabe soffocate dal bavero, col tono di chi parla. Il testo decide quante e con che ritmo.</summary>
 public static void Mumble(string text,float pitch,float volume=.5f){
  if(!me||volume<.03f||string.IsNullOrEmpty(text))return;int seat=me.seat=(me.seat+1)%me.talk.Length;me.words.RemoveAll(w=>w.seat==seat);float at=Time.unscaledTime+.04f;int count=0,seed=17;
  foreach(var word in text.Split(' ')){int n=Mathf.Clamp((word.Length+1)/3,1,3);for(int i=0;i<n&&count<15;i++,count++){seed=seed*31+(word.Length>i?word[i]:7);int k=(seed&0x7fffffff)%10;float up=text.EndsWith("?")&&count>text.Length/6?1.1f:1;me.words.Add((at,k,pitch*up*(1+((seed>>4)&15)*.008f-.06f),volume,seat));at+=.115f+.035f*((seed>>3)&3)/pitch*.6f;}at+=word.EndsWith(",")||word.EndsWith(".")?.17f:.045f;}
 }
 /// <summary>Volume che cala con la distanza da chi ascolta.</summary>
 public static void At(string name,Vector3 where,Vector3 ear,float volume=1,float reach=45){float d=(where-ear).magnitude/reach;if(d<1)Play(name,volume*(1-d)*(1-d));}
 public static void Loop(string name,float volume){
  if(!me)return;if(!me.loops.TryGetValue(name,out var l)){if(volume<=.001f)return;var s=me.gameObject.AddComponent<AudioSource>();s.clip=Clip("giro_"+name);s.loop=true;s.volume=0;if(s.clip)s.Play();l=(s,0);}
  me.loops[name]=(l.source,volume);
 }
 public static void Pitch(string name,float pitch){if(me&&me.loops.TryGetValue(name,out var l))l.source.pitch=pitch;}
 public static void Song(string name){
  if(!me||me.song==name)return;me.song=name;me.live=1-me.live;var d=me.deck[me.live];d.clip=Clip("musica_"+name);if(d.clip)d.Play();
 }
 readonly List<string> keys=new List<string>();
 void Update(){
  for(int i=words.Count-1;i>=0;i--){var w=words[i];if(Time.unscaledTime<w.at)continue;words.RemoveAt(i);if(AudioListener.pause)continue;var c=Clip("voce"+w.k);if(!c)continue;var s=talk[w.seat];s.pitch=w.pitch;s.PlayOneShot(c,w.volume*Effects);}
  float dt=Time.unscaledDeltaTime;for(int i=0;i<2;i++){deck[i].volume=Mathf.MoveTowards(deck[i].volume,i==live?Music*.42f*Duck:0,dt*.22f);if(i!=live&&deck[i].volume<=0&&deck[i].isPlaying)deck[i].Stop();}
  keys.Clear();keys.AddRange(loops.Keys);foreach(var k in keys){var (s,aim)=loops[k];s.volume=Mathf.MoveTowards(s.volume,aim*Effects,dt*.6f);}
 }
}
}
