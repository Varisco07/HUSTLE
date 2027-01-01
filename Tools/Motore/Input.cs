namespace UnityEngine.InputSystem{public class ButtonControl{public bool isPressed,wasPressedThisFrame;}
public class V2{public UnityEngine.Vector2 ReadValue()=>default;}
public class Keyboard{public static Keyboard current;public ButtonControl tKey,mKey,digit1Key,digit2Key,digit3Key,digit4Key,digit5Key,digit6Key,digit7Key,digit8Key,digit9Key,vKey,dKey,aKey,wKey,sKey,leftCtrlKey,leftShiftKey,spaceKey,eKey,escapeKey,qKey,fKey,bKey;}
public class Mouse{public V2 scroll;public static Mouse current;public V2 delta,position;public ButtonControl leftButton,rightButton;}}
namespace UnityEngine.InputSystem.LowLevel{}
