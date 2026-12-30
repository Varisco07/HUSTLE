using System;
using UnityEngine;
namespace Hustle {
/// <summary>Planimetria generata da Tools/Blender/Generators/city04.py.</summary>
[Serializable] public class Layout {
 [Serializable] public class Item {public string m,tint;public float x,y,z,r,s=1;}
 [Serializable] public class Solid {public float x,y,z,sx,sy,sz,r;}
 [Serializable] public class Point {public float x,y,z;public Vector3 Pos=>new Vector3(x,y,z);}
 [Serializable] public class Link {public int a,b;}
 [Serializable] public class Place {public string id,title;public float x,z,r,w,cx,cz;}
 [Serializable] public class Act {public string kind,place;public float x,y,z,reach;public Vector3 Pos=>new Vector3(x,y,z);}
 [Serializable] public class Spot {public int node;public string kind,place;public float r;}
 [Serializable] public class Glow {public float x,y,z,range,power;public string color;public int night;}
 [Serializable] public class Mount {public string kind,place,model;public float x,y,z,r;}
 [Serializable] public class Loop {public Point[] p;}
 [Serializable] public class Signal {public int cross,phase;public float cx,cz,hx,hz,lx,lz,x,z,r;}
 [Serializable] public class Pad {public float x0,z0,x1,z1;}
 public Signal[] signals;public Pad[] pads;public Point[] shore;
 public Item[] items,parked;public Solid[] solids;public Point[] nodes,cans;public Link[] links;public Place[] places;public Act[] acts;
 public Spot[] spots;public Glow[] lights;public Mount[] mounts;public Loop[] loops;
 public static Layout Read()=>JsonUtility.FromJson<Layout>(Resources.Load<TextAsset>("City/Layout").text);
}
}
