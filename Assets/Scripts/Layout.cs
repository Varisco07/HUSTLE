using System;
using UnityEngine;
namespace Hustle {
/// <summary>Planimetria generata da Tools/Blender/Generators/city04.py.</summary>
[Serializable] public class Layout {
 [Serializable] public class Item {public string m,tint;public float x,y,z,r,s=1;}
 [Serializable] public class Solid {public float x,y,z,sx,sy,sz,r;}
 [Serializable] public class Point {public string m;public float x,y,z;public Vector3 Pos=>new Vector3(x,y,z);}
 [Serializable] public class Link {public int a,b;}
 [Serializable] public class Place {public string id,title;public float x,y,z,r,w,cx,cz;}
 /// <summary>Porta posteriore e strada per arrivarci: p va dal marciapiede alla sala, d è l'indice del punto davanti alla porta.</summary>
 [Serializable] public class Rear {public string place;public float x,y,z,r,w;public int d;public Point[] p;}
 [Serializable] public class Act {public string kind,place;public float x,y,z,reach;public Vector3 Pos=>new Vector3(x,y,z);}
 [Serializable] public class Find {public string id;public float x,y,z,reach;public Vector3 Pos=>new Vector3(x,y,z);}
 [Serializable] public class Spot {public int node;public string kind,place;public float r;}
 [Serializable] public class Glow {public float x,y,z,range,power;public string color;public int night;}
 [Serializable] public class Mount {public string kind,place,model;public float x,y,z,r;}
 [Serializable] public class Loop {public Point[] p;}
 [Serializable] public class Signal {public int cross,phase;public float cx,cz,hx,hz,lx,lz,x,z,r;}
 /// <summary>Lotto poligonale: k 0 piano a quota y, 1 segue la strada, 2 scalinata. h sono i punti dei fori.</summary>
 [Serializable] public class Pad {
  public int k;public float y;public float[] p,h;[NonSerialized] public float x0,z0,x1,z1;
  public void Fit(){x0=z0=1e9f;x1=z1=-1e9f;for(int i=0;i<p.Length;i+=2){x0=Mathf.Min(x0,p[i]);x1=Mathf.Max(x1,p[i]);z0=Mathf.Min(z0,p[i+1]);z1=Mathf.Max(z1,p[i+1]);}}
  public bool Holds(float x,float z){
   if(x<x0||x>x1||z<z0||z>z1)return false;bool inside=false;for(int i=0,j=p.Length-2;i<p.Length;j=i,i+=2)if(p[i+1]>z!=p[j+1]>z&&x<(p[j]-p[i])*(z-p[i+1])/(p[j+1]-p[i+1])+p[i])inside=!inside;return inside;
  }
 }
 /// <summary>Scalinata lungo z: alta in a, bassa in b.</summary>
 [Serializable] public class Stair {public float x0,z0,x1,z1,a,b,h;}
 /// <summary>Superficie di collisione del terreno.</summary>
 [Serializable] public class Hull {public float[] v;public int[] t;}
 /// <summary>Contorno dello specchio d'acqua e ingombri dei piloni.</summary>
 public float[] water,piers,lane;public Signal[] signals;public Pad[] pads;public Stair[] stairs;public Hull[] hulls;
 public Item[] items,parked;public Solid[] solids;public Point[] nodes,cans;public Link[] links;public Place[] places;public Act[] acts;/// <summary>Porte sul retro: dal marciapiede fin dentro la sala.</summary>
 public Rear[] rears;public Find[] finds;
 public Spot[] spots;public Glow[] lights;public Mount[] mounts;public Loop[] loops;
 public static Layout Read(){var l=JsonUtility.FromJson<Layout>(Resources.Load<TextAsset>("City/Layout").text);foreach(var p in l.pads)p.Fit();return l;}
}
}
