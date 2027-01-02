using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
namespace Hustle {
/// <summary>I tasti della tastiera, che ognuno può cambiare dalle impostazioni, e i nomi con cui compaiono sullo schermo.</summary>
public static class Tasti {
 public sealed class Act {public string Id,Name,Mark;public Key Def,Now;}
 static Act A(string id,string name,string mark,Key def)=>new Act{Id=id,Name=name,Mark=mark,Def=def,Now=(Key)PlayerPrefs.GetInt("tasto_"+id,(int)def)};
 static Act[] list;
 public static Act[] All=>list??=new[]{A("avanti","Avanti","W",Key.W),A("indietro","Indietro","S",Key.S),A("sinistra","Sinistra","A",Key.A),A("destra","Destra","D",Key.D),A("usa","Interagisci","E",Key.E),A("salta","Salta","Spazio",Key.Space),A("corri","Corri","Shift",Key.LeftShift),A("basso","Abbassati","Ctrl",Key.LeftCtrl),A("trucco","Prepara il trucco","Q",Key.Q),A("esegui","Esegui il trucco","F",Key.F),A("parla","Parla con chi è vicino","B",Key.B),A("telefono","Telefono","T",Key.T),A("mappa","Mappa","M",Key.M),A("vista","Prima o terza persona","V",Key.V)};
 static readonly Dictionary<string,Act> by=new Dictionary<string,Act>();
 static Act Of(string id){if(!by.TryGetValue(id,out var a)){foreach(var q in All)by[q.Id]=q;a=by[id];}return a;}
 public static bool Held(string id)=>Keyboard.current[Of(id).Now].isPressed;
 public static bool Down(string id)=>Waiting==null&&Keyboard.current[Of(id).Now].wasPressedThisFrame;
 /// <summary>L'azione che aspetta un tasto nuovo.</summary>
 public static Act Waiting;static int since;
 public static void Ask(Act a){Waiting=a;since=Time.frameCount;}
 /// <summary>Mentre si aspetta: il primo tasto premuto diventa il suo; se era di un'altra azione, le due si scambiano. Esc annulla.</summary>
 public static void Listen(){
  if(Waiting==null||Time.frameCount<=since+1||Keyboard.current==null)return;
  foreach(var k in Keyboard.current.allKeys){
   if(k==null||!k.wasPressedThisFrame)continue;var key=k.keyCode;if(key==Key.Escape){Waiting=null;return;}if(key>=Key.Digit1&&key<=Key.Digit0||key>=Key.F1&&key<=Key.F12||key==Key.None)continue;
   foreach(var o in All)if(o!=Waiting&&o.Now==key){o.Now=Waiting.Now;Save(o);}Waiting.Now=key;Save(Waiting);Waiting=null;return;}
 }
 static void Save(Act a){PlayerPrefs.SetInt("tasto_"+a.Id,(int)a.Now);}
 public static void Reset(){foreach(var a in All){a.Now=a.Def;Save(a);}Waiting=null;}
 public static bool Changed{get{foreach(var a in All)if(a.Now!=a.Def)return true;return false;}}
 public static string Label(Act a){
  switch(a.Now){case Key.Space:return "Spazio";case Key.LeftShift:case Key.RightShift:return "Shift";case Key.LeftCtrl:case Key.RightCtrl:return "Ctrl";case Key.LeftAlt:case Key.RightAlt:return "Alt";case Key.Enter:return "Invio";case Key.Tab:return "Tab";case Key.UpArrow:return "↑";case Key.DownArrow:return "↓";case Key.LeftArrow:return "←";case Key.RightArrow:return "→";}
  string s=Keyboard.current!=null?Keyboard.current[a.Now].displayName:null;if(string.IsNullOrEmpty(s))s=a.Now.ToString();return s.Length>7?s.Substring(0,7):s.ToUpperInvariant();
 }
 static readonly Dictionary<string,string> pad=new Dictionary<string,string>{{"E","X"},{"Q","LB"},{"F","RB"},{"T","Y"},{"M","Select"},{"V","R3"},{"B","L3"},{"Esc","Start"},{"Spazio","A"},{"Shift","L3"},{"Ctrl","B"},{"SX","RT"},{"DX","LT"},{"WASD","Levetta"},{"A / D","Levetta"},{"F / SX","RB"},{"1-9","Croce"}};
 /// <summary>Il nome giusto per quello che si ha in mano: tasto scelto o pulsante del controller.</summary>
 public static string Name(string mark){
  if(Pad.Active)return pad.TryGetValue(mark,out var p)?p:mark;
  if(mark=="WASD"){string s=Label(Of("avanti"))+Label(Of("sinistra"))+Label(Of("indietro"))+Label(Of("destra"));return s.Length>8?"Frecce":s;}if(mark=="A / D")return Label(Of("sinistra"))+" / "+Label(Of("destra"));if(mark=="F / SX")return Label(Of("esegui"))+" / SX";
  foreach(var a in All)if(a.Mark==mark)return Label(a);return mark;
 }
}
/// <summary>Il controller: nei menu la levetta sinistra muove una freccia e A fa clic, in gioco fa tutto il resto.</summary>
public static class Pad {
 /// <summary>Ultimo apparecchio toccato: decide le scritte e la freccia.</summary>
 public static bool Active{get;private set;}
 /// <summary>C'è una finestra aperta, oppure si guida: lo dice il gioco a ogni fotogramma.</summary>
 public static bool Free,Wheels;
 /// <summary>Freccia in punti dello schermo, origine in basso a sinistra come il mouse.</summary>
 public static Vector2 Cursor;
 public static bool Holding;static bool click;static int seen=-1;
 /// <summary>Posto scelto nella barra con la croce, da uno a nove.</summary>
 public static int Pick=1;public static float PickAge=99;
 static bool run;
 public static void Tick(){
  if(seen==Time.frameCount)return;seen=Time.frameCount;PickAge+=Time.unscaledDeltaTime;click=false;var g=Gamepad.current;if(g==null){Active=Holding=false;return;}
  var l=g.leftStick.ReadValue();var r=g.rightStick.ReadValue();bool any=l.sqrMagnitude>.09f||r.sqrMagnitude>.09f||g.leftTrigger.ReadValue()>.3f||g.rightTrigger.ReadValue()>.3f;foreach(var b in new[]{g.buttonSouth,g.buttonEast,g.buttonWest,g.buttonNorth,g.startButton,g.selectButton,g.leftShoulder,g.rightShoulder,g.dpad.left,g.dpad.right,g.dpad.up,g.dpad.down,g.leftStickButton,g.rightStickButton})any|=b.wasPressedThisFrame;
  var m=Mouse.current;var k=Keyboard.current;if(any){if(!Active)Cursor=new Vector2(Screen.width*.5f,Screen.height*.5f);Active=true;}else if(m!=null&&(m.delta.ReadValue().sqrMagnitude>9||m.leftButton.wasPressedThisFrame)||k!=null&&k.anyKey.wasPressedThisFrame)Active=false;
  Holding=Active&&Free&&g.buttonSouth.isPressed;if(!Active||!Free)return;
  float v=Mathf.Max(0,l.magnitude-.15f)/.85f;if(v>0)Cursor+=l.normalized*(v*v*1500+v*220)*Screen.height/1080f*Time.unscaledDeltaTime;Cursor=new Vector2(Mathf.Clamp(Cursor.x,0,Screen.width-1),Mathf.Clamp(Cursor.y,0,Screen.height-1));click=g.buttonSouth.wasPressedThisFrame;
 }
 /// <summary>La freccia nelle misure della finestra che si sta disegnando.</summary>
 public static Vector2 Point{get{var p=GUI.matrix.inverse.MultiplyPoint(new Vector3(Cursor.x,Screen.height-Cursor.y,0));return new Vector2(p.x,p.y);}}
 /// <summary>Un clic vale una volta sola, per il primo tasto che lo prende.</summary>
 public static bool Take(Rect r){if(!click||Event.current.type!=EventType.Repaint||!r.Contains(Point))return false;click=false;return true;}
 static float Dead(float v)=>Mathf.Abs(v)<.18f?0:Mathf.Sign(v)*(Mathf.Abs(v)-.18f)/.82f;
 /// <summary>Aggiunge i comandi del controller a quelli di tastiera e mouse.</summary>
 public static void Add(ref Controls c){
  Tick();var g=Gamepad.current;if(g==null||!Active)return;var l=g.leftStick.ReadValue();var r=g.rightStick.ReadValue();
  if(!Free||Wheels){c.move+=new Vector2(Dead(l.x),Dead(l.y));if(Wheels)c.move.y=Mathf.Clamp(c.move.y+g.rightTrigger.ReadValue()-g.leftTrigger.ReadValue(),-1,1);c.move=Vector2.ClampMagnitude(c.move,1);}else c.move.x+=(g.dpad.right.isPressed?1:0)-(g.dpad.left.isPressed?1:0);
  var t=new Vector2(Dead(r.x),Dead(r.y));c.look+=new Vector2(t.x*Mathf.Abs(t.x)*.7f+t.x*.3f,(t.y*Mathf.Abs(t.y)*.7f+t.y*.3f)*.75f)*2100*Time.unscaledDeltaTime;
  if(g.leftStickButton.wasPressedThisFrame)run=!run;if(l.sqrMagnitude<.09f)run=false;c.sprint|=run;
  c.use|=g.buttonWest.wasPressedThisFrame;c.jump|=!Free&&g.buttonSouth.wasPressedThisFrame;c.up|=!Free&&g.buttonSouth.isPressed;c.escape|=g.startButton.wasPressedThisFrame||Free&&g.buttonEast.wasPressedThisFrame;c.low|=!Free&&g.buttonEast.isPressed;
  c.phone|=g.buttonNorth.wasPressedThisFrame;c.map|=g.selectButton.wasPressedThisFrame;c.view|=g.rightStickButton.wasPressedThisFrame;c.pulse|=g.leftShoulder.wasPressedThisFrame;c.fire|=g.rightShoulder.wasPressedThisFrame;c.talk|=g.dpad.up.isPressed;
  if(Free){c.pointer=Cursor;c.press|=g.buttonSouth.wasPressedThisFrame||g.rightTrigger.wasPressedThisFrame;c.held|=g.buttonSouth.isPressed||g.rightTrigger.isPressed;c.lift|=g.leftTrigger.isPressed;return;}
  if(!Wheels){c.press|=g.rightTrigger.wasPressedThisFrame;c.held|=g.rightTrigger.isPressed;c.lift|=g.leftTrigger.isPressed;}
  if(g.dpad.left.wasPressedThisFrame||g.dpad.right.wasPressedThisFrame){Pick=(Pick+(g.dpad.left.wasPressedThisFrame?7:9))%9+1;if(Pick>Most)Pick=g.dpad.left.wasPressedThisFrame?Most:1;PickAge=0;}if(g.dpad.down.wasPressedThisFrame){c.slot=Pick;PickAge=0;}
 }
 /// <summary>Quanti posti sono pieni nella barra adesso.</summary>
 public static int Most=9;
 /// <summary>La freccia si disegna sopra a tutto.</summary>
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Boot(){if(Object.FindAnyObjectByType<PadArrow>())return;var o=new GameObject("Freccia del controller");Object.DontDestroyOnLoad(o);o.AddComponent<PadArrow>();}
}
/// <summary>Disegna la freccia del controller e ascolta il tasto nuovo quando se ne sta scegliendo uno.</summary>
public sealed class PadArrow:MonoBehaviour {
 void Update(){Pad.Tick();Tasti.Listen();}
 void OnGUI(){
  if(!Pad.Active||!Pad.Free||Event.current.type!=EventType.Repaint)return;GUI.depth=-900;var old=GUI.matrix;Ui.Begin(true);var p=Pad.Point;float s=Pad.Holding?15:20;
  Ui.Panel(p.x-s/2-3,p.y-s/2-3,s+6,s+6,Ui.Night,s);Ui.Panel(p.x-s/2,p.y-s/2,s,s,Ui.Gold,s);Ui.Panel(p.x-3,p.y-3,6,6,Ui.Night,3);GUI.matrix=old;
 }
}
}
