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
 static readonly Dictionary<string,float> gain=new Dictionary<string,float>{{"sconfitta",.28f},{"delusione",.4f},{"telefono",.5f},{"clacson",.42f},{"sirena",.32f},{"slot",.7f},{"tocco",.75f},{"esulta",.7f}};
 public static void Play(string name,float volume=1,float jitter=.05f){if(!me)return;var c=Clip(name);if(!c)return;if(gain.TryGetValue(name,out float g))volume*=g;me.voice.pitch=Random.Range(1-jitter,1+jitter);me.voice.PlayOneShot(c,volume*Effects);}
 // ---------------------------------------------------------------- mugugni
 static readonly Dictionary<string,AudioClip> spoken=new Dictionary<string,AudioClip>();
 sealed class Hum {public AudioSource from;public string key;public int last;public float left,gap,tone;}
 readonly List<Hum> hums=new List<Hum>();static readonly System.Random pick=new System.Random();
 static readonly (string name,string voice)[] known={("rosa","rosa"),("gino","gino"),("barone","barone"),("bruni","bruni"),("nives","nives"),("tano","tano"),("zio","zio"),("ottavio","zio"),("numero nascosto","zio"),("chipnos","tano"),("guardia","guardia")};
 /// <summary>Chi parla sempre con lo stesso timbro; gli altri ne hanno uno a testa, scelto dal nome.</summary>
 static string Voice1(string who,bool girl,string text){string n=(who??"").ToLowerInvariant();foreach(var (name,voice) in known)if(n.Contains(name))return voice;uint h=7;foreach(char c in n==""?text:n)h=h*31+c;return (girl?"f":"m")+h%3;}
 static bool Any1(string t,params string[] words){foreach(var w in words)if(t.Contains(w))return true;return false;}
 /// <summary>L'umore si legge dalla battuta italiana: punteggiatura e poche parole spia.</summary>
 public static string Mood(string text,string voice=null){
  string t=text.ToLowerInvariant();bool loud=t.Contains("!");
  if(Any1(t,"sparisci","sparite","fermo lì","gira al largo","poveracci","basta","vergogna","ladro","uccide","polizia","trucco!","urla","fuori di qui","via di qui","non sbattete","bussa un'altra"))return "rabbia";
  if(Any1(t,"impossibile","ma come","oh!","ma no!","che occhio","non ci credo")||t.StartsWith("ah"))return "sorpresa";
  if(t.TrimEnd().EndsWith("?"))return "domanda";
  if(Any1(t,"peccato","perso","purtroppo","ci ho lasciato","sparito","debito","capita.","mi giudicano","peggiorato")||t.StartsWith("…"))return "triste";
  return loud||Any1(t,"bravo","brindiamo","mi piaci","complimenti","vinto")?"allegro":"calmo";
 }
 static AudioClip Murmur(string key,int n){string path="City/Mugugni/"+key+n;if(!spoken.TryGetValue(path,out var c)){if(spoken.Count>70)spoken.Clear();spoken[path]=c=Resources.Load<AudioClip>(path);}return c;}
 void Next1(Hum h){int n=pick.Next(3);if(n==h.last)n=(n+1)%3;h.last=n;var c=Murmur(h.key,n);if(!c){h.left=0;return;}h.from.clip=c;h.from.pitch=h.tone*(.985f+.03f*(float)pick.NextDouble());h.from.Play();h.left-=c.length/h.from.pitch;h.gap=.06f+.14f*(float)pick.NextDouble();}
 /// <summary>Nessuna parola: un mugugno a bocca chiusa, piano, col tono della battuta. Restituisce quanto dura.</summary>
 public static float Speak(string text,string who,bool girl,float tone,float volume=.5f){
  if(!me||volume<.03f||string.IsNullOrWhiteSpace(text)||text.StartsWith("(")||text.Trim()=="…")return 0;string voice=Voice1(who,girl,text);int seat=me.seat=(me.seat+1)%me.talk.Length;var s=me.talk[seat];s.Stop();me.hums.RemoveAll(h=>h.from==s);
  float whole=Mathf.Clamp(text.Length/17f,.8f,4.2f);s.volume=Mathf.Clamp01(volume*.62f)*Effects;var hum=new Hum{from=s,key=voice+"_"+Mood(text,voice),last=-1,left=whole,tone=Mathf.Clamp(tone,.94f,1.07f)};me.Next1(hum);if(!s.clip)return 0;me.hums.Add(hum);me.speaking=Mathf.Max(me.speaking,whole);return whole;
 }
 void Humming(float dt){for(int i=hums.Count-1;i>=0;i--){var h=hums[i];if(h.from.isPlaying)continue;if(h.left<.5f){hums.RemoveAt(i);continue;}if((h.gap-=dt)<0)Next1(h);}}
 /// <summary>Chi salta la battuta la interrompe.</summary>
 public static void Quiet(){if(!me)return;me.hums.Clear();foreach(var s in me.talk)s.Stop();}
 /// <summary>Volume che cala con la distanza da chi ascolta.</summary>
 public static void At(string name,Vector3 where,Vector3 ear,float volume=1,float reach=45){float d=(where-ear).magnitude/reach;if(d<1)Play(name,volume*(1-d)*(1-d));}
 public static void Loop(string name,float volume){
  if(!me)return;if(!me.loops.TryGetValue(name,out var l)){if(volume<=.001f)return;var s=me.gameObject.AddComponent<AudioSource>();s.clip=Clip("giro_"+name);s.loop=true;s.volume=0;if(s.clip)s.Play();l=(s,0);}
  me.loops[name]=(l.source,volume);
 }
 public static void Pitch(string name,float pitch){if(me&&me.loops.TryGetValue(name,out var l))l.source.pitch=pitch;}
 /// <summary>Secondi a cui è arrivata la musica, se è quella che suona adesso; altrimenti meno uno.</summary>
 public static float At(string name){if(!me||me.song!=name)return -1;var d=me.deck[me.live];return d.clip&&d.isPlaying?d.time:-1;}
 public static void Song(string name){
  if(!me||me.song==name)return;me.song=name;me.live=1-me.live;var d=me.deck[me.live];d.clip=Clip("musica_"+name);if(d.clip)d.Play();
 }
 readonly List<string> keys=new List<string>();
 void Update(){
  Humming(Time.unscaledDeltaTime);
  speaking-=Time.unscaledDeltaTime;
  float dt=Time.unscaledDeltaTime;for(int i=0;i<2;i++){deck[i].volume=Mathf.MoveTowards(deck[i].volume,i==live?Music*.42f*Duck*(speaking>0?.55f:1):0,dt*.22f);if(i!=live&&deck[i].volume<=0&&deck[i].isPlaying)deck[i].Stop();}
  keys.Clear();keys.AddRange(loops.Keys);foreach(var k in keys){var (s,aim)=loops[k];s.volume=Mathf.MoveTowards(s.volume,aim*Effects,dt*.6f);}
 }
}
}
