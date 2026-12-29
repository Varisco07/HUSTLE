using UnityEngine;
using UnityEngine.InputSystem;
namespace Hustle {
public struct Controls {
 public Vector2 move,look,pointer;
 public bool tutorial,low,sprint,jump,use,escape,pulse,fire,press,held,lift;
 public static Controls Read(){
  var k=Keyboard.current;var m=Mouse.current;
  if(k==null||m==null)return default;
  return new Controls{
   tutorial=k.tKey.wasPressedThisFrame,move=new Vector2((k.dKey.isPressed?1:0)-(k.aKey.isPressed?1:0),(k.wKey.isPressed?1:0)-(k.sKey.isPressed?1:0)),
   look=m.delta.ReadValue(),pointer=m.position.ReadValue(),
   low=k.leftCtrlKey.isPressed,sprint=k.leftShiftKey.isPressed,jump=k.spaceKey.wasPressedThisFrame,
   use=k.eKey.wasPressedThisFrame,escape=k.escapeKey.wasPressedThisFrame,pulse=k.qKey.wasPressedThisFrame,fire=k.fKey.wasPressedThisFrame,
   press=m.leftButton.wasPressedThisFrame,held=m.leftButton.isPressed,lift=m.rightButton.isPressed
  };
 }
}
}