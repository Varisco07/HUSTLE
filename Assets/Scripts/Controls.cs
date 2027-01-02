using UnityEngine;
using UnityEngine.InputSystem;
namespace Hustle {
public struct Controls {
 public Vector2 move,look,pointer;
 public int slot;/// <summary>Tasti F1…F5 della modalità sviluppatore, e spazio tenuto premuto per salire in volo.</summary>
 public int dev;public bool up;public float wheel;
 public bool phone,map,view,low,sprint,jump,use,escape,pulse,fire,press,held,lift,talk;
 public static Controls Read(){
  var k=Keyboard.current;var m=Mouse.current;var c=default(Controls);
  if(k!=null)c=new Controls{
   move=new Vector2((Tasti.Held("destra")?1:0)-(Tasti.Held("sinistra")?1:0),(Tasti.Held("avanti")?1:0)-(Tasti.Held("indietro")?1:0)),
   phone=Tasti.Down("telefono"),map=Tasti.Down("mappa"),view=Tasti.Down("vista"),
   slot=k.digit1Key.wasPressedThisFrame?1:k.digit2Key.wasPressedThisFrame?2:k.digit3Key.wasPressedThisFrame?3:k.digit4Key.wasPressedThisFrame?4:k.digit5Key.wasPressedThisFrame?5:k.digit6Key.wasPressedThisFrame?6:k.digit7Key.wasPressedThisFrame?7:k.digit8Key.wasPressedThisFrame?8:k.digit9Key.wasPressedThisFrame?9:0,
   dev=!Dev.On?0:k.f1Key.wasPressedThisFrame?1:k.f2Key.wasPressedThisFrame?2:k.f3Key.wasPressedThisFrame?3:k.f4Key.wasPressedThisFrame?4:k.f5Key.wasPressedThisFrame?5:0,up=Tasti.Held("salta"),
   low=Tasti.Held("basso"),sprint=Tasti.Held("corri"),jump=Tasti.Down("salta"),
   use=Tasti.Down("usa"),escape=Tasti.Waiting==null&&k.escapeKey.wasPressedThisFrame,pulse=Tasti.Down("trucco"),fire=Tasti.Down("esegui"),talk=Tasti.Held("parla")
  };
  if(m!=null){c.look=m.delta.ReadValue();c.wheel=Mathf.Clamp(m.scroll.ReadValue().y,-1,1);c.pointer=m.position.ReadValue();c.press=m.leftButton.wasPressedThisFrame;c.held=m.leftButton.isPressed;c.lift=m.rightButton.isPressed;}
  Pad.Add(ref c);return c;
 }
}
}