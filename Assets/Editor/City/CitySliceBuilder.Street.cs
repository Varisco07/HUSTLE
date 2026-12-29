using System.Collections.Generic;
using UnityEngine;

namespace Hustle.City.Editing
{
    // Objects at human scale: lamps, cables, bins, the parked car and a passer-by for scale.
    public static partial class CitySliceBuilder
    {
        static readonly List<Light> StreetLights = new();

        static void BuildStreetFurniture(Transform world)
        {
            StreetLights.Clear();
            var furniture = CityKit.Group("Arredi", world);
            StreetLamp(furniture, new Vector3(-9.5f, 0.14f, 9.1f), Vector3.forward);
            StreetLamp(furniture, new Vector3(14, 0.14f, 9.1f), Vector3.forward);
            StreetLamp(furniture, new Vector3(17.4f, 0.14f, 18), Vector3.back);
            StreetLamp(furniture, new Vector3(-17.5f, 0.14f, 18), Vector3.back);
            StreetLamp(furniture, new Vector3(-4.7f, 0.1f, 36), Vector3.right);

            var poles = new[] { new Vector3(-20, 0, 8.4f), new Vector3(-4.6f, 0, 8.2f), new Vector3(20, 0, 8.4f), new Vector3(-6.3f, 0, 33) };
            foreach (var pole in poles)
            {
                CityKit.Beam(furniture, "Palo", pole, pole + Vector3.up * 8.4f, 0.13f, Wood);
                CityKit.Box(furniture, "Traversa", pole + Vector3.up * 7.8f, new Vector3(2, 0.14f, 0.14f), Wood, 0.03f);
            }
            foreach (float side in new[] { -0.8f, 0.8f })
            {
                Vector3 hook = new(side, 7.9f, 0);
                CityKit.Cable(furniture, poles[0] + hook, poles[1] + hook, 1.1f, Metal);
                CityKit.Cable(furniture, poles[1] + hook, poles[2] + hook, 0.7f, Metal);
                CityKit.Cable(furniture, poles[1] + hook, poles[3] + hook, 1, Metal);
            }

            Dumpster(furniture, new Vector3(-2.05f, 0, -9.9f), 90);
            foreach (var bag in new[] { new Vector3(-2.3f, 0, -7.9f), new Vector3(-1.75f, 0, -8.15f), new Vector3(2.5f, 0, -12.9f) })
                CityKit.Shape(furniture, "Sacco", CityShapes.Lathe("Bag", 9, new Vector2(0.25f, 0), new Vector2(0.38f, 0.18f), new Vector2(0.27f, 0.45f), new Vector2(0.05f, 0.58f), new Vector2(0.12f, 0.7f)), Metal, bag);
            Crate(furniture, new Vector3(2.45f, 0, -6.9f), 8);
            Crate(furniture, new Vector3(2.45f, 0.52f, -6.95f), -12);
            Crate(furniture, new Vector3(-2.4f, 0, 4.9f), 15);

            Hydrant(furniture, new Vector3(-6.4f, 0.14f, 9));
            ParkedCar(furniture, new Vector3(13.6f, 0, 10.9f), 90, Coral);
            Bench(furniture, new Vector3(-8.4f, 0.14f, 7.7f));
            Passerby(furniture, new Vector3(5.4f, 0.14f, 7.7f), -22);
        }

        static void StreetLamp(Transform parent, Vector3 foot, Vector3 arm)
        {
            var lamp = CityKit.Group("Lampione", parent);
            lamp.localPosition = foot;
            lamp.localRotation = Quaternion.LookRotation(arm);
            CityKit.Cylinder(lamp, "Base", Vector3.zero, 0.17f, 0.5f, Metal);
            CityKit.Beam(lamp, "Fusto", Vector3.zero, Vector3.up * 5.4f, 0.075f, Metal);
            CityKit.Beam(lamp, "Braccio", Vector3.up * 5.35f, new Vector3(0, 5.65f, 1.5f), 0.055f, Metal);
            CityKit.Box(lamp, "Testa", new Vector3(0, 5.68f, 1.75f), new Vector3(0.34f, 0.16f, 0.8f), Metal, 0.05f);
            CityKit.Box(lamp, "Diffusore", new Vector3(0, 5.59f, 1.78f), new Vector3(0.26f, 0.08f, 0.62f), Lampshade, 0.03f);
            StreetLights.Add(CityKit.PointLight(lamp, "Luce lampione", new Vector3(0, 5.3f, 1.8f), "FFC98A", 11));
        }

        static void Dumpster(Transform parent, Vector3 position, float yaw)
        {
            var bin = CityKit.Group("Cassonetto", parent);
            bin.localPosition = position;
            bin.localRotation = Quaternion.Euler(0, yaw, 0);
            CityKit.Box(bin, "Vasca", new Vector3(0, 0.68f, 0), new Vector3(1.7f, 1, 1), Teal, 0.08f, true);
            var lid = CityKit.Box(bin, "Coperchio", new Vector3(0, 1.26f, 0), new Vector3(1.78f, 0.12f, 1.1f), Metal, 0.05f);
            lid.localRotation = Quaternion.Euler(6, 0, 0);
            foreach (float x in new[] { -0.6f, 0.6f })
            {
                CityKit.Box(bin, "Rinforzo", new Vector3(x, 0.7f, 0.52f), new Vector3(0.1f, 0.86f, 0.06f), Metal, 0.02f);
                CityKit.Box(bin, "Ruota", new Vector3(x, 0.1f, 0.3f), new Vector3(0.12f, 0.2f, 0.2f), Metal, 0.05f);
                CityKit.Box(bin, "Ruota", new Vector3(x, 0.1f, -0.3f), new Vector3(0.12f, 0.2f, 0.2f), Metal, 0.05f);
            }
        }

        static void Crate(Transform parent, Vector3 position, float yaw)
        {
            var crate = CityKit.Group("Cassa", parent);
            crate.localPosition = position;
            crate.localRotation = Quaternion.Euler(0, yaw, 0);
            for (int slat = 0; slat < 3; slat++)
                CityKit.Box(crate, "Assi", new Vector3(0, 0.09f + slat * 0.17f, 0), new Vector3(0.74f, 0.14f, 0.52f), Wood, 0.025f, slat == 1);
        }

        static void Hydrant(Transform parent, Vector3 position)
        {
            CityKit.Shape(parent, "Idrante", CityShapes.Lathe("Hydrant", 12, new Vector2(0.2f, 0), new Vector2(0.2f, 0.08f), new Vector2(0.13f, 0.1f),
                new Vector2(0.13f, 0.55f), new Vector2(0.18f, 0.58f), new Vector2(0.15f, 0.7f), new Vector2(0.04f, 0.82f), new Vector2(0, 0.86f)), Coral, position);
            CityKit.Box(parent, "Bocchette", position + Vector3.up * 0.42f, new Vector3(0.46f, 0.14f, 0.14f), Coral, 0.04f);
        }

        static void Bench(Transform parent, Vector3 position)
        {
            for (int slat = 0; slat < 3; slat++)
            {
                CityKit.Box(parent, "Seduta", position + new Vector3(0, 0.45f, slat * 0.17f - 0.1f), new Vector3(1.8f, 0.06f, 0.14f), Wood, 0.02f);
                CityKit.Box(parent, "Schienale", position + new Vector3(0, 0.62f + slat * 0.16f, -0.22f), new Vector3(1.8f, 0.13f, 0.05f), Wood, 0.02f);
            }
            foreach (float x in new[] { -0.7f, 0.7f })
                CityKit.Box(parent, "Gamba", position + new Vector3(x, 0.22f, 0.04f), new Vector3(0.08f, 0.44f, 0.46f), Metal, 0.02f);
        }

        static void ParkedCar(Transform parent, Vector3 position, float yaw, Material paint)
        {
            var car = CityKit.Group("Auto", parent);
            car.localPosition = position;
            car.localRotation = Quaternion.Euler(0, yaw, 0);
            CityKit.Box(car, "Scocca", new Vector3(0, 0.62f, 0), new Vector3(1.8f, 0.52f, 4.2f), paint, 0.16f, true);
            CityKit.Box(car, "Cofano", new Vector3(0, 0.84f, 1.35f), new Vector3(1.62f, 0.16f, 1.3f), paint, 0.07f);
            CityKit.Box(car, "Vetri", new Vector3(0, 1.1f, -0.25f), new Vector3(1.48f, 0.52f, 2.1f), WindowDark, 0.16f);
            CityKit.Box(car, "Tetto", new Vector3(0, 1.38f, -0.3f), new Vector3(1.5f, 0.12f, 1.7f), Cream, 0.05f);
            foreach (float z in new[] { -2.1f, 2.1f })
                CityKit.Box(car, "Paraurti", new Vector3(0, 0.44f, z), new Vector3(1.74f, 0.18f, 0.18f), Cream, 0.06f);
            foreach (int side in new[] { -1, 1 })
            {
                CityKit.Box(car, "Faro", new Vector3(side * 0.62f, 0.7f, 2.09f), new Vector3(0.34f, 0.2f, 0.08f), Lampshade, 0.04f);
                CityKit.Box(car, "Stop", new Vector3(side * 0.66f, 0.7f, -2.09f), new Vector3(0.3f, 0.16f, 0.08f), NeonMagenta, 0.03f);
                foreach (float z in new[] { -1.3f, 1.3f })
                {
                    var wheel = CityKit.Cylinder(car, "Ruota", new Vector3(side * 0.76f - 0.11f, 0.35f, z), 0.35f, 0.22f, Metal, 18);
                    wheel.localRotation = Quaternion.Euler(0, 0, -90);
                    var hub = CityKit.Cylinder(car, "Coppa", new Vector3(side * 0.76f - 0.125f, 0.35f, z), 0.18f, 0.25f, Cream, 14);
                    hub.localRotation = Quaternion.Euler(0, 0, -90);
                }
            }
        }

        /// <summary>Blockout figure: checks proportions and scale before the skinned character of phase C.</summary>
        static void Passerby(Transform parent, Vector3 position, float yaw)
        {
            var figure = CityKit.Group("Omino blockout", parent);
            figure.localPosition = position;
            figure.localRotation = Quaternion.Euler(0, yaw, 0);
            var skin = CityPalette.Matte("SkinSage", "9DBB8F");
            var coat = CityPalette.Matte("CoatPlum", "6A4F70");
            var ball = CityShapes.Ball();
            Transform Ball(Vector3 center, Vector3 size, Material material)
            {
                var item = CityKit.Shape(figure, "Volume", ball, material, center);
                item.localScale = size;
                return item;
            }
            CityKit.Shape(figure, "Corpo", CityShapes.Lathe("Figure body", 16, new Vector2(0.2f, 0.16f), new Vector2(0.3f, 0.3f), new Vector2(0.27f, 0.7f), new Vector2(0.17f, 0.98f), new Vector2(0, 1.02f)), coat, Vector3.zero);
            Ball(new Vector3(0, 1.24f, 0), new Vector3(0.31f, 0.33f, 0.29f), skin);
            CityKit.Cylinder(figure, "Cappello", new Vector3(0, 1.47f, 0), 0.24f, 0.2f, Mustard, 16);
            CityKit.Cylinder(figure, "Tesa", new Vector3(0, 1.45f, 0), 0.37f, 0.05f, Mustard, 16);
            Ball(new Vector3(0, 1.17f, 0.3f), new Vector3(0.065f, 0.055f, 0.07f), Coral);
            foreach (int side in new[] { -1, 1 })
            {
                Ball(new Vector3(side * 0.12f, 1.29f, 0.235f), new Vector3(0.115f, 0.13f, 0.07f), Cream);
                Ball(new Vector3(side * 0.105f, 1.28f, 0.29f), new Vector3(0.045f, 0.055f, 0.03f), Metal);
                Ball(new Vector3(side * 0.38f, 0.5f, 0.06f), new Vector3(0.13f, 0.15f, 0.12f), skin);
                Ball(new Vector3(side * 0.13f, 0.08f, 0.05f), new Vector3(0.13f, 0.09f, 0.2f), Metal);
                CityKit.Beam(figure, "Braccio", new Vector3(side * 0.2f, 0.88f, 0), new Vector3(side * 0.37f, 0.55f, 0.05f), 0.065f, coat);
            }
        }
    }
}
