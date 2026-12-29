using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace Hustle.City.Editing
{
    /// <summary>The only place where City_Slice colours are declared. Keep in step with ART_DIRECTION.md.</summary>
    public static class CityPalette
    {
        const string Folder = "Assets/Art/City/Materials/";
        static readonly Dictionary<string, Material> Cache = new();

        public static void Begin()
        {
            Cache.Clear();
            Directory.CreateDirectory(Folder);
        }

        public static Color Hex(string value)
        {
            ColorUtility.TryParseHtmlString("#" + value, out var color);
            return color;
        }

        static Material Load(string name, string shader)
        {
            if (Cache.TryGetValue(name, out var cached)) return cached;
            string path = Folder + name + ".mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!material)
            {
                material = new Material(Shader.Find(shader));
                AssetDatabase.CreateAsset(material, path);
            }
            material.enableInstancing = true;
            Cache[name] = material;
            EditorUtility.SetDirty(material);
            return material;
        }

        public static Material Matte(string name, string hex, float smoothness = 0.12f, float metallic = 0)
        {
            var material = Load(name, "Universal Render Pipeline/Lit");
            material.color = Hex(hex);
            material.SetFloat("_Smoothness", smoothness);
            material.SetFloat("_Metallic", metallic);
            return material;
        }

        public static Material Glowing(string name, string hex, float intensity)
        {
            var material = Matte(name, hex, 0.3f);
            material.color = Color.Lerp(Color.black, Hex(hex), 0.35f); // dark base, so the glow keeps its hue
            material.EnableKeyword("_EMISSION");
            material.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            material.SetColor("_EmissionColor", Hex(hex).linear * intensity);
            return material;
        }

        public static Material Glass(string name, string hex, float alpha)
        {
            var material = Matte(name, hex, 0.92f);
            Color color = Hex(hex);
            color.a = alpha;
            material.color = color;
            material.SetFloat("_Surface", 1);
            material.SetFloat("_ZWrite", 0);
            material.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
            material.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            material.SetOverrideTag("RenderType", "Transparent");
            material.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            material.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
            return material;
        }

        public static Material Backdrop(string name, string hex, float hazeHeight)
        {
            var material = Load(name, "Hustle/Backdrop");
            material.SetColor("_BaseColor", Hex(hex));
            material.SetFloat("_HazeHeight", hazeHeight);
            return material;
        }

        public static Material Sky() => Load("Sky", "Hustle/GradientSky");
    }
}
