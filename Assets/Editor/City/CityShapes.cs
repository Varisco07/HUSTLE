using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace Hustle.City.Editing
{
    /// <summary>Small library of low-poly shapes with soft edges, stored once in a shared asset.</summary>
    public static class CityShapes
    {
        const string LibraryPath = "Assets/Art/City/CityMeshes.asset";
        static readonly Dictionary<string, Mesh> Cache = new();
        static Mesh library;

        public static void Begin()
        {
            Cache.Clear();
            AssetDatabase.DeleteAsset(LibraryPath);
            library = new Mesh { name = "CityMeshes" };
            AssetDatabase.CreateAsset(library, LibraryPath);
        }

        static Mesh Store(string key, List<Vector3> vertices, List<Vector3> normals, List<int> triangles)
        {
            var mesh = new Mesh { name = key };
            mesh.SetVertices(vertices);
            mesh.SetTriangles(triangles, 0);
            if (normals != null) mesh.SetNormals(normals);
            else mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            AssetDatabase.AddObjectToAsset(mesh, library);
            Cache[key] = mesh;
            return mesh;
        }

        /// <summary>Box whose edges are chamfered and smoothly shaded, so they catch the light.</summary>
        public static Mesh Box(Vector3 size, float bevel)
        {
            string key = $"Box {size.x:F3} {size.y:F3} {size.z:F3} {bevel:F3}";
            if (Cache.TryGetValue(key, out var cached)) return cached;

            Vector3 half = size / 2;
            bevel = Mathf.Min(bevel, Mathf.Min(half.x, Mathf.Min(half.y, half.z)) * 0.9f);
            var vertices = new List<Vector3>();
            var normals = new List<Vector3>();
            var triangles = new List<int>();

            for (int corner = 0; corner < 8; corner++)
            {
                Vector3 sign = CornerSign(corner);
                for (int axis = 0; axis < 3; axis++)
                {
                    Vector3 position = Vector3.Scale(half - Vector3.one * bevel, sign);
                    position[axis] = half[axis] * sign[axis];
                    Vector3 normal = Vector3.zero;
                    normal[axis] = sign[axis];
                    vertices.Add(position);
                    normals.Add(normal);
                }
            }

            void Triangle(int a, int b, int c, Vector3 outward)
            {
                Vector3 facing = Vector3.Cross(vertices[b] - vertices[a], vertices[c] - vertices[a]);
                bool flip = Vector3.Dot(facing, outward) < 0;
                triangles.AddRange(flip ? new[] { a, c, b } : new[] { a, b, c });
            }

            void Quad(int a, int b, int c, int d, Vector3 outward)
            {
                Triangle(a, b, c, outward);
                Triangle(a, c, d, outward);
            }

            for (int axis = 0; axis < 3; axis++)
            {
                int u = 1 << ((axis + 1) % 3), v = 1 << ((axis + 2) % 3), w = 1 << axis;
                foreach (int side in new[] { 0, w })
                    Quad(side * 3 + axis, (side | u) * 3 + axis, (side | u | v) * 3 + axis, (side | v) * 3 + axis,
                        normals[side * 3 + axis]);

                int first = (axis + 1) % 3, second = (axis + 2) % 3;
                foreach (int start in new[] { 0, u, v, u | v })
                    Quad(start * 3 + first, start * 3 + second, (start | w) * 3 + second, (start | w) * 3 + first,
                        normals[start * 3 + first] + normals[start * 3 + second]);
            }
            for (int corner = 0; corner < 8; corner++)
                Triangle(corner * 3, corner * 3 + 1, corner * 3 + 2, CornerSign(corner));

            return Store(key, vertices, normals, triangles);
        }

        static Vector3 CornerSign(int corner) =>
            new((corner & 1) == 0 ? -1 : 1, (corner & 2) == 0 ? -1 : 1, (corner & 4) == 0 ? -1 : 1);

        /// <summary>Round body described by (radius, height) pairs from bottom to top.</summary>
        public static Mesh Lathe(string name, int sides, params Vector2[] profile)
        {
            string key = $"Lathe {name}";
            if (Cache.TryGetValue(key, out var cached)) return cached;
            var vertices = new List<Vector3>();
            var triangles = new List<int>();
            for (int ring = 0; ring + 1 < profile.Length; ring++)
            {
                int start = vertices.Count;
                for (int side = 0; side <= sides; side++)
                {
                    float angle = side * Mathf.PI * 2 / sides;
                    var direction = new Vector3(Mathf.Cos(angle), 0, Mathf.Sin(angle));
                    vertices.Add(direction * profile[ring].x + Vector3.up * profile[ring].y);
                    vertices.Add(direction * profile[ring + 1].x + Vector3.up * profile[ring + 1].y);
                }
                for (int side = 0; side < sides; side++)
                {
                    int a = start + side * 2;
                    triangles.AddRange(new[] { a, a + 1, a + 2, a + 2, a + 1, a + 3 });
                }
            }
            return Store(key, vertices, null, triangles);
        }

        /// <summary>Unit sphere with analytic normals, stretched by the caller through its scale.</summary>
        public static Mesh Ball()
        {
            const int sides = 24, rings = 14;
            if (Cache.TryGetValue("Ball", out var cached)) return cached;
            var vertices = new List<Vector3>();
            var triangles = new List<int>();
            for (int ring = 0; ring <= rings; ring++)
                for (int side = 0; side <= sides; side++)
                {
                    float up = Mathf.Lerp(-90, 90, ring / (float)rings) * Mathf.Deg2Rad;
                    float around = side * Mathf.PI * 2 / sides;
                    vertices.Add(new Vector3(Mathf.Cos(up) * Mathf.Cos(around), Mathf.Sin(up), Mathf.Cos(up) * Mathf.Sin(around)));
                    if (ring == rings || side == sides) continue;
                    int a = ring * (sides + 1) + side, b = a + sides + 1;
                    triangles.AddRange(new[] { a, b, a + 1, a + 1, b, b + 1 });
                }
            return Store("Ball", vertices, new List<Vector3>(vertices), triangles);
        }

        /// <summary>Flat strip following a path on the ground.</summary>
        public static Mesh Ribbon(string name, float width, IReadOnlyList<Vector3> path)
        {
            var vertices = new List<Vector3>();
            var normals = new List<Vector3>();
            var triangles = new List<int>();
            for (int i = 0; i < path.Count; i++)
            {
                Vector3 forward = path[Mathf.Min(i + 1, path.Count - 1)] - path[Mathf.Max(i - 1, 0)];
                Vector3 right = Vector3.Cross(Vector3.up, forward).normalized * (width / 2);
                vertices.Add(path[i] - right);
                vertices.Add(path[i] + right);
                normals.Add(Vector3.up);
                normals.Add(Vector3.up);
                if (i == 0) continue;
                int a = i * 2 - 2;
                triangles.AddRange(new[] { a, a + 2, a + 1, a + 1, a + 2, a + 3 });
            }
            return Store("Ribbon " + name, vertices, normals, triangles);
        }

        /// <summary>Wide silhouette of hills or mountains curved around the scene.</summary>
        public static Mesh Ridge(string name, float radius, float baseHeight, float peakHeight, float detail, int seed)
        {
            const int steps = 140;
            var vertices = new List<Vector3>();
            var triangles = new List<int>();
            for (int i = 0; i <= steps; i++)
            {
                float angle = Mathf.Lerp(-100, 100, i / (float)steps) * Mathf.Deg2Rad;
                float broad = Mathf.PerlinNoise(seed + i * detail * 0.05f, seed * 0.37f);
                float peaks = 1 - Mathf.Abs(2 * Mathf.PerlinNoise(seed * 1.7f + i * detail * 0.11f, 3.1f) - 1);
                float height = baseHeight + (peakHeight - baseHeight) * Mathf.Clamp01(broad * 0.55f + peaks * peaks * 0.55f);
                var ground = new Vector3(Mathf.Sin(angle), 0, Mathf.Cos(angle)) * radius;
                vertices.Add(ground + Vector3.down * 10);
                vertices.Add(ground + Vector3.up * height);
                if (i == 0) continue;
                int a = i * 2 - 2;
                triangles.AddRange(new[] { a, a + 1, a + 2, a + 2, a + 1, a + 3 });
            }
            return Store("Ridge " + name, vertices, null, triangles);
        }
    }
}
