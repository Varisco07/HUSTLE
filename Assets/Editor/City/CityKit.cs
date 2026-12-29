using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Hustle.City.Editing
{
    /// <summary>Placing helpers shared by every part of the City_Slice generator.</summary>
    public static class CityKit
    {
        public static Transform Group(string name, Transform parent = null)
        {
            var group = new GameObject(name).transform;
            group.SetParent(parent, false);
            return group;
        }

        public static Transform Shape(Transform parent, string name, Mesh mesh, Material material, Vector3 position)
        {
            var item = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer)).transform;
            item.SetParent(parent, false);
            item.localPosition = position;
            item.GetComponent<MeshFilter>().sharedMesh = mesh;
            item.GetComponent<MeshRenderer>().sharedMaterial = material;
            return item;
        }

        public static Transform Box(Transform parent, string name, Vector3 center, Vector3 size, Material material,
            float bevel = 0.03f, bool solid = false)
        {
            var item = Shape(parent, name, CityShapes.Box(size, bevel), material, center);
            if (solid) item.gameObject.AddComponent<BoxCollider>().size = size;
            return item;
        }

        /// <summary>Box positioned by the ranges it fills, which is easier to read for walls.</summary>
        public static Transform Block(Transform parent, string name, float x0, float x1, float y0, float y1, float z0, float z1,
            Material material, float bevel = 0.05f, bool solid = true) =>
            Box(parent, name, new Vector3(x0 + x1, y0 + y1, z0 + z1) / 2, new Vector3(x1 - x0, y1 - y0, z1 - z0),
                material, bevel, solid);

        public static Transform Cylinder(Transform parent, string name, Vector3 position, float radius, float height,
            Material material, int sides = 14)
        {
            float edge = Mathf.Min(radius * 0.18f, 0.06f);
            var mesh = CityShapes.Lathe($"Cylinder {radius:F3} {height:F3} {sides}", sides,
                new Vector2(0, 0), new Vector2(radius - edge, 0), new Vector2(radius, edge),
                new Vector2(radius, height - edge), new Vector2(radius - edge, height), new Vector2(0, height));
            return Shape(parent, name, mesh, material, position);
        }

        public static Transform Beam(Transform parent, string name, Vector3 from, Vector3 to, float radius, Material material)
        {
            var beam = Cylinder(parent, name, from, radius, Vector3.Distance(from, to), material, 8);
            beam.localRotation = Quaternion.FromToRotation(Vector3.up, to - from);
            return beam;
        }

        public static void Cable(Transform parent, Vector3 from, Vector3 to, float sag, Material material)
        {
            const int points = 18;
            var line = new GameObject("Cavo").AddComponent<LineRenderer>();
            line.transform.SetParent(parent, false);
            line.useWorldSpace = false;
            line.widthMultiplier = 0.035f;
            line.sharedMaterial = material;
            line.positionCount = points;
            for (int i = 0; i < points; i++)
            {
                float t = i / (points - 1f);
                line.SetPosition(i, Vector3.Lerp(from, to, t) + Vector3.down * (sag * 4 * t * (1 - t)));
            }
        }

        public static Light PointLight(Transform parent, string name, Vector3 position, string hex, float range,
            bool shadows = false)
        {
            var light = new GameObject(name).AddComponent<Light>();
            light.transform.SetParent(parent, false);
            light.transform.localPosition = position;
            light.type = LightType.Point;
            light.color = CityPalette.Hex(hex);
            light.range = range;
            light.shadows = shadows ? LightShadows.Soft : LightShadows.None;
            return light;
        }

        public static Transform Sign(Transform parent, string mesh, Vector3 position, float height, float yaw, Material material)
        {
            var meshes = AssetDatabase.LoadAllAssetsAtPath("Assets/Art/City/Models/Signs.fbx").OfType<Mesh>();
            var letters = Shape(parent, mesh, meshes.First(item => item.name == mesh), material, position);
            letters.localRotation = Quaternion.Euler(0, yaw, 0);
            letters.localScale = Vector3.one * (height / 0.55f);
            return letters;
        }

        public static Transform Prefab(string name, Vector3 position, float yaw = 0)
        {
            var asset = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Art/Prefabs/{name}.prefab");
            var item = ((GameObject)PrefabUtility.InstantiatePrefab(asset)).transform;
            item.SetPositionAndRotation(position, Quaternion.Euler(0, yaw, 0));
            return item;
        }
    }
}
