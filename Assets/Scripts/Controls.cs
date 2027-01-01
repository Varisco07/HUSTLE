using UnityEngine;
using UnityEngine.InputSystem;
namespace Hustle {
public struct Controls {
 public Vector2 move,look,pointer;
 public int slot;/// <summary>Tasti F1…F5 della modalità sviluppatore, e spazio tenuto premuto per salire in volo.</summary>
 public int dev;public bool up;public float wheel;
 public bool phone,map,view,low,sprint,jump,use,escape,pulse,fire,press,held,lift,talk;
 public static Controls Read(){
  var k=Keyboard.current;var m=Mouse.current;
  if(k==null||m==null)return default;
  return new Controls{
   move=new Vector2((k.dKey.isPressed?1:0)-(k.aKey.isPressed?1:0),(k.wKey.isPressed?1:0)-(k.sKey.isPressed?1:0)),
   look=m.delta.ReadValue(),wheel=Mathf.Clamp(m.scroll.ReadValue().y,-1,1),pointer=m.position.ReadValue(),
   phone=k.tKey.wasPressedThisFrame,map=k.mKey.wasPressedThisFrame,view=k.vKey.wasPressedThisFrame,
   slot=k.digit1Key.wasPressedThisFrame?1:k.digit2Key.wasPressedThisFrame?2:k.digit3Key.wasPressedThisFrame?3:k.digit4Key.wasPressedThisFrame?4:k.digit5Key.wasPressedThisFrame?5:k.digit6Key.wasPressedThisFrame?6:k.digit7Key.wasPressedThisFrame?7:k.digit8Key.wasPressedThisFrame?8:k.digit9Key.wasPressedThisFrame?9:0,
   dev=!Dev.On?0:k.f1Key.wasPressedThisFrame?1:k.f2Key.wasPressedThisFrame?2:k.f3Key.wasPressedThisFrame?3:k.f4Key.wasPressedThisFrame?4:k.f5Key.wasPressedThisFrame?5:0,up=k.spaceKey.isPressed,
   low=k.leftCtrlKey.isPressed,sprint=k.leftShiftKey.isPressed,jump=k.spaceKey.wasPressedThisFrame,
   use=k.eKey.wasPressedThisFrame,escape=k.escapeKey.wasPressedThisFrame,pulse=k.qKey.wasPressedThisFrame,fire=k.fKey.wasPressedThisFrame,talk=k.bKey.isPressed,
   press=m.leftButton.wasPressedThisFrame,held=m.leftButton.isPressed,lift=m.rightButton.isPressed
  };
 }
}
}