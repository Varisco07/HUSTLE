using System.Collections.Generic;
using UnityEngine;

namespace Hustle.City.Editing
{
    // Layout: alley z -14..7, near pavement 7..9.5, cross street 9.5..17.5, far pavement 17.5..20,
    // then the avenue leaves north and bends right towards the casino.
    public static partial class CitySliceBuilder
    {
        static readonly Vector3[] Avenue =
        {
            new(0, 0, 13.5f), new(0, 0, 24), new(-0.6f, 0, 34), new(-0.4f, 0, 43), new(1.6f, 0, 52),
            new(4.8f, 0, 60), new(7.4f, 0, 67), new(8.5f, 0, 76)
        };

        static Material Asphalt => CityPalette.Matte("Asphalt", "3D414F", 0.18f);
        static Material Pavement => CityPalette.Matte("Pavement", "8E8A97", 0.12f);
        static Material Curb => CityPalette.Matte("Curb", "B5AEB0", 0.12f);
        static Material Paint => CityPalette.Matte("RoadPaint", "EDE6DA", 0.12f);
        static Material Metal => CityPalette.Matte("Metal", "39404F", 0.35f);
        static Material Wood => CityPalette.Matte("Wood", "7A5648", 0.12f);
        static Material Cream => CityPalette.Matte("Cream", "F2E4CB", 0.12f);
        static Material Roof => CityPalette.Matte("Roof", "565069", 0.08f);

        static void BuildGround(Transform world)
        {
            var ground = CityKit.Group("Strade", world);
            CityKit.Block(ground, "Prato", -150, 150, -0.6f, -0.04f, -40, 260, CityPalette.Matte("Grass", "66805F", 0.05f), 0.01f);
            CityKit.Block(ground, "Asfalto vicolo", -3, 3, -0.3f, 0, -14, 7, Asphalt, 0.01f);
            CityKit.Block(ground, "Asfalto strada", -60, 60, -0.3f, 0.001f, 9.5f, 17.5f, Asphalt, 0.01f);
            CityKit.Shape(ground, "Viale", CityShapes.Ribbon("Avenue", 8, Smooth(Avenue, Vector3.up * 0.004f)), Asphalt, Vector3.zero);

            PavementSlab(ground, -60, 60, 7, 9.5f);
            CityKit.Block(ground, "Piazzale ovest", -60, -3, -0.2f, 0.13f, 5, 7.1f, Pavement, 0.01f);
            CityKit.Block(ground, "Piazzale est", 3, 60, -0.2f, 0.13f, 4.4f, 7.1f, Pavement, 0.01f);
            PavementSlab(ground, -60, -4, 17.5f, 20);
            PavementSlab(ground, 4, 60, 17.5f, 20);
            foreach (int side in new[] { -1, 1 })
            {
                var edge = Offset(Avenue, side * 5.2f, 2, 0.1f);
                CityKit.Shape(ground, "Marciapiede viale", CityShapes.Ribbon("Avenue pavement " + side, 2.4f, edge), Pavement, Vector3.zero);
            }
            CityKit.Block(ground, "Lotto ovest", -60, -4.2f, -0.2f, 0.05f, 20, 60, CityPalette.Matte("Lot", "77748A"), 0.01f);
            CityKit.Block(ground, "Lotto est", 5, 60, -0.2f, 0.05f, 20, 42, CityPalette.Matte("Lot", "77748A"), 0.01f);

            for (int x = -56; x <= 56; x += 4)
                if (Mathf.Abs(x) > 5) CityKit.Block(ground, "Mezzeria", x - 0.9f, x + 0.9f, 0, 0.012f, 13.42f, 13.58f, Paint, 0.002f, false);
            for (int i = 0; i < 8; i++)
            {
                float x = -3.5f + i;
                CityKit.Block(ground, "Strisce", x - 0.28f, x + 0.28f, 0, 0.014f, 17.7f, 20.2f, Paint, 0.002f, false);
            }
            var path = Smooth(Avenue, Vector3.up * 0.014f);
            for (int i = 10; i + 2 < path.Count; i += 4)
                CityKit.Shape(ground, "Mezzeria viale", CityShapes.Ribbon("Dash " + i, 0.16f, path.GetRange(i, 3)), Paint, Vector3.zero);
            BuildBoundaries(ground);
        }

        static void PavementSlab(Transform parent, float x0, float x1, float z0, float z1)
        {
            CityKit.Block(parent, "Marciapiede", x0, x1, -0.2f, 0.14f, z0 + 0.16f, z1 - 0.16f, Pavement, 0.01f);
            CityKit.Block(parent, "Cordolo", x0, x1, -0.2f, 0.15f, z0, z0 + 0.18f, Curb, 0.03f);
            CityKit.Block(parent, "Cordolo", x0, x1, -0.2f, 0.15f, z1 - 0.18f, z1, Curb, 0.03f);
            for (float x = x0 + 2; x < x1; x += 2)
                CityKit.Block(parent, "Fuga", x - 0.012f, x + 0.012f, 0.13f, 0.143f, z0 + 0.2f, z1 - 0.2f, Metal, 0.001f, false);
        }

        static void BuildBoundaries(Transform parent)
        {
            void Barrier(Vector3 center, Vector3 size)
            {
                var barrier = CityKit.Group("Limite", parent);
                barrier.localPosition = center;
                barrier.gameObject.AddComponent<BoxCollider>().size = size;
            }
            Barrier(new Vector3(-30, 2, 13), new Vector3(1, 6, 16));
            Barrier(new Vector3(30, 2, 13), new Vector3(1, 6, 16));
            Barrier(new Vector3(0, 2, 40), new Vector3(24, 6, 1));
        }

        static List<Vector3> Smooth(Vector3[] points, Vector3 lift)
        {
            var result = new List<Vector3>();
            for (int i = 0; i + 1 < points.Length; i++)
            {
                Vector3 a = points[Mathf.Max(i - 1, 0)], b = points[i], c = points[i + 1], d = points[Mathf.Min(i + 2, points.Length - 1)];
                for (int step = 0; step < 6; step++)
                {
                    float t = step / 6f;
                    result.Add(lift + 0.5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t));
                }
            }
            result.Add(points[^1] + lift);
            return result;
        }

        static List<Vector3> Offset(Vector3[] points, float distance, int skip, float height)
        {
            var path = Smooth(points, Vector3.up * height);
            var result = new List<Vector3>();
            for (int i = skip; i < path.Count; i++)
            {
                if (path[i].z < 19.8f) continue;
                Vector3 forward = path[Mathf.Min(i + 1, path.Count - 1)] - path[Mathf.Max(i - 1, 0)];
                result.Add(path[i] + Vector3.Cross(Vector3.up, forward).normalized * distance);
            }
            return result;
        }
    }
}
