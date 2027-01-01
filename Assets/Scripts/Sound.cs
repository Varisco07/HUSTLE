using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Effetti, ambienti e colonna sonora con dissolvenza. I brani escono da Tools/Audio/score.py.</summary>
public class Sound:MonoBehaviour {
 static Sound me;static readonly Dictionary<string,AudioClip> clips=new Dictionary<string,AudioClip>();
 readonly AudioSource[] deck=new AudioSource[2];readonly Dictionary<string,(AudioSource source,float aim)> loops=new Dictionary<string,(AudioSource,float)>();
 AudioSource voice;int live;readonly AudioSource[] talk=new AudioSource[4];int seat;float speaking;string song="";public static float Effects=.88f,Music=.5f,/// <summary>La colonna sonora si abbassa quando qualcuno suona dal vivo.</summary>
  Duck=1;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear(){me=null;clips.Clear();spoken.Clear();}
 public static AudioClip Clip(string name){if(!clips.TryGetValue(name,out var c)){c=Resources.Load<AudioClip>("City/Audio/"+name);if(!c)Debug.LogWarning("Suono mancante: "+name);clips[name]=c;}return c;}
 public void Begin(){
  me=this;voice=gameObject.AddComponent<AudioSource>();voice.spatialBlend=0;for(int i=0;i<talk.Length;i++)talk[i]=gameObject.AddComponent<AudioSource>();
  for(int i=0;i<2;i++){deck[i]=gameObject.AddComponent<AudioSource>();deck[i].loop=true;deck[i].volume=0;deck[i].ignoreListenerPause=true;}
  Effects=PlayerPrefs.GetFloat("fx",.88f);Music=PlayerPrefs.GetFloat("music",.5f);
 }
 /// <summary>Correzione dei suoni nati troppo forti: così nessun effetto spacca le orecchie.</summary>
 static readonly Dictionary<string,float> gain=new Dictionary<string,float>{{"sconfitta",.36f},{"delusione",.4f},{"telefono",.5f},{"clacson",.3f},{"sirena",.3f},{"slot",.7f},{"tocco",.75f},{"esulta",.7f}};
 public static void Play(string name,float volume=1,float jitter=.05f){if(!me)return;var c=Clip(name);if(!c)return;if(gain.TryGetValue(name,out float g))volume*=g;me.voice.pitch=Random.Range(1-jitter,1+jitter);me.voice.PlayOneShot(c,volume*Effects);}
 /// <summary>Lingua delle voci: una cartella per lingua, gli stessi nomi dappertutto.</summary>
 public static string Tongue="it";
 static readonly Dictionary<string,AudioClip> spoken=new Dictionary<string,AudioClip>();
 /// <summary>Il nome del file nasce dalla battuta: lo stesso conto lo fa Tools/Voci/voci.py.</summary>
 public static string Key(string text){uint h=2166136261;unchecked{foreach(char c in text){h=(h^(uint)(c&255))*16777619;h=(h^(uint)(c>>8))*16777619;}}return h.ToString("x8");}
 static AudioClip Line(string text,bool girl){
  string id=Key(text.Trim());foreach(var end in new[]{"_x",girl?"_f":"_m"}){string path="City/Voci/"+Tongue+"/"+id+end;if(!spoken.TryGetValue(path,out var c)){if(spoken.Count>90)spoken.Clear();spoken[path]=c=Resources.Load<AudioClip>(path);}if(c)return c;}return null;
 }
 /// <summary>Dice la battuta con una voce vera. Restituisce quanto dura, zero se quella frase non ha voce.</summary>
 public static float Speak(string text,bool girl,float tone,float volume=.5f){
  if(!me||volume<.03f||string.IsNullOrEmpty(text))return 0;var c=Line(text,girl);if(!c)return 0;int seat=me.seat=(me.seat+1)%me.talk.Length;var s=me.talk[seat];s.Stop();s.clip=c;s.pitch=Mathf.Clamp(tone,.94f,1.07f);s.volume=Mathf.Clamp01(volume*1.5f)*Effects;s.Play();me.speaking=Mathf.Max(me.speaking,c.length);return c.length/s.pitch;
 }
 /// <summary>Chi salta la battuta la interrompe.</summary>
 public static void Quiet(){if(me)foreach(var s in me.talk)s.Stop();}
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
  speaking-=Time.unscaledDeltaTime;
  float dt=Time.unscaledDeltaTime;for(int i=0;i<2;i++){deck[i].volume=Mathf.MoveTowards(deck[i].volume,i==live?Music*.42f*Duck*(speaking>0?.55f:1):0,dt*.22f);if(i!=live&&deck[i].volume<=0&&deck[i].isPlaying)deck[i].Stop();}
  keys.Clear();keys.AddRange(loops.Keys);foreach(var k in keys){var (s,aim)=loops[k];s.volume=Mathf.MoveTowards(s.volume,aim*Effects,dt*.6f);}
 }
}
}
