using UnityEngine;

namespace Hustle.City.Editing
{
    // Everything seen from a distance: rooftops, casino, viaduct, woods and mountains.
    public static partial class CitySliceBuilder
    {
        static readonly Vector3 CasinoCenter = new(8.5f, 0, 90);

        static void BuildFarBlocks(Transform world)
        {
            var blocks = CityKit.Group("Isolati lontani", world);
            var plum = CityPalette.Matte("Plum", "6A4F70");
            var sage = CityPalette.Matte("Sage", "7F9A86");
            var lilac = CityPalette.Matte("Lilac", "8A7FAE");

            // Corner apartments: L shape with a water tank.
            CityKit.Block(blocks, "Case salvia", -21, -8.5f, 0, 8.4f, 34, 44, sage, 0.1f);
            CityKit.Block(blocks, "Ala salvia", -21, -14, 0, 11.4f, 34.6f, 48, sage, 0.1f);
            CityKit.Block(blocks, "Cornice salvia", -21.3f, -8.2f, 8.2f, 8.7f, 33.7f, 44.2f, Cream, 0.06f, false);
            WindowGrid(blocks, new Vector3(-12.2f, 2, 33.98f), 4, 2.6f, 3, 2.5f, 3);
            CityKit.Cylinder(blocks, "Cisterna", new Vector3(-17.5f, 12.4f, 40), 1.5f, 2.4f, Wood);
            CityKit.Shape(blocks, "Tetto cisterna", CityShapes.Lathe("Tank roof", 14, new Vector2(1.7f, 0), new Vector2(0, 1.1f)), Roof, new Vector3(-17.5f, 14.8f, 40));
            foreach (int side in new[] { -1, 1 })
                CityKit.Beam(blocks, "Gamba cisterna", new Vector3(-17.5f + side, 11.3f, 40), new Vector3(-17.5f + side, 12.5f, 40), 0.1f, Metal);

            // Garage with a saw-tooth roof.
            CityKit.Block(blocks, "Garage", 12.5f, 27, 0, 4.2f, 38, 52, plum, 0.1f);
            for (int tooth = 0; tooth < 3; tooth++)
            {
                var slope = CityKit.Box(blocks, "Shed", new Vector3(15 + tooth * 4.8f, 4.9f, 45), new Vector3(5, 0.3f, 13.6f), Roof, 0.05f);
                slope.localRotation = Quaternion.Euler(0, 0, 18);
            }
            CityKit.Block(blocks, "Portone", 15, 19.5f, 0, 3.2f, 37.9f, 38.1f, Metal, 0.04f, false);

            // Long low houses that keep the horizon from emptying at the sides.
            CityKit.Block(blocks, "Schiera ovest", -46, -25, 0, 6.2f, 22, 31, lilac, 0.1f);
            CityKit.Block(blocks, "Tetto schiera", -46.4f, -24.6f, 6.1f, 6.6f, 21.6f, 31.4f, Roof, 0.08f, false);
            WindowGrid(blocks, new Vector3(-35.5f, 1.9f, 21.98f), 6, 3.2f, 2, 2.7f, 5);
            CityKit.Block(blocks, "Deposito est", 21, 42, 0, 6.8f, 21.5f, 32, sage, 0.1f);
            CityKit.Block(blocks, "Tetto deposito", 20.6f, 42.4f, 6.7f, 7.2f, 21.1f, 32.4f, Roof, 0.08f, false);
            WindowGrid(blocks, new Vector3(31, 2, 21.48f), 6, 3.1f, 2, 2.8f, 4);
            CityKit.Block(blocks, "Isolato sud est", 13.5f, 40, 0, 7.4f, -12, 5.5f, plum, 0.1f);
            CityKit.Block(blocks, "Tetto sud est", 13.2f, 40.3f, 7.3f, 7.8f, -12.3f, 5.8f, Roof, 0.08f, false);
            WindowGrid(blocks, new Vector3(25, 2, 5.52f), 6, 3.4f, 2, 2.9f, 2, true);
            CityKit.Block(blocks, "Isolato sud ovest", -40, -14, 0, 6.8f, -12, 6, sage, 0.1f);
            CityKit.Block(blocks, "Tetto sud ovest", -40.3f, -13.7f, 6.7f, 7.2f, -12.3f, 6.3f, Roof, 0.08f, false);
            WindowGrid(blocks, new Vector3(-27, 2, 6.02f), 6, 3.4f, 2, 2.7f, 4, true);

            var rooftops = new[]
            {
                new Vector3(-9, 9.75f, -8), new Vector3(-6, 9.75f, 1), new Vector3(8, 4.85f, -3), new Vector3(10.6f, 5.4f, 26),
                new Vector3(-11, 4.4f, 26), new Vector3(28, 7.2f, 27), new Vector3(-32, 6.6f, 27), new Vector3(24, 7.8f, -3)
            };
            for (int i = 0; i < rooftops.Length; i++)
            {
                CityKit.Box(blocks, "Condizionatore", rooftops[i] + Vector3.up * 0.5f, new Vector3(1.8f, 1, 1.3f), i % 2 == 0 ? Cream : Metal, 0.08f);
                CityKit.Cylinder(blocks, "Sfiato", rooftops[i] + new Vector3(1.7f, 0, 0.8f), 0.24f, 1.2f, Metal, 10);
            }
        }

        static void WindowGrid(Transform parent, Vector3 firstRowCenter, int columns, float stepX, int rows, float stepY, int litEvery, bool facesNorth = false)
        {
            Vector3 facing = facesNorth ? Vector3.forward : Vector3.back;
            for (int row = 0; row < rows; row++)
                for (int column = 0; column < columns; column++)
                {
                    var position = firstRowCenter + new Vector3((column - (columns - 1) / 2f) * stepX, row * stepY, 0);
                    bool lit = (column * 2 + row * 3) % litEvery == 0;
                    Window(parent, position, 1.2f, 1.4f, facing, lit ? WindowWarm : WindowDark, Cream);
                }
        }

        static void BuildCasino(Transform world)
        {
            var casino = CityKit.Group("Casino Golden Goose", world);
            casino.localPosition = CasinoCenter;
            var violet = CityPalette.Glowing("CasinoViolet", "5A2C91", 0.25f);
            var gold = NeonGoldMatte;

            CityKit.Block(casino, "Podio", -15, 15, 0, 9, -8, 14, violet, 0.25f);
            CityKit.Block(casino, "Cornice podio", -15.5f, 15.5f, 8.6f, 9.5f, -8.5f, 14.5f, gold, 0.2f, false);
            for (int arch = -3; arch <= 3; arch++)
            {
                CityKit.Block(casino, "Arco luminoso", arch * 4 - 1.2f, arch * 4 + 1.2f, 0.4f, 6.4f, -8.25f, -7.9f, NeonGold, 0.1f, false);
                CityKit.Block(casino, "Colonna", arch * 4 + 1.6f, arch * 4 + 2.4f, 0, 8.6f, -8.9f, -8, gold, 0.15f, false);
            }

            float[] radii = { 8.2f, 7, 5.8f };
            float floor = 9.4f;
            for (int tier = 0; tier < radii.Length; tier++)
            {
                CityKit.Cylinder(casino, "Torre", new Vector3(0, floor, 1), radii[tier], 7.2f, violet, 28);
                CityKit.Cylinder(casino, "Anello d'oro", new Vector3(0, floor + 6.9f, 1), radii[tier] + 0.45f, 0.6f, NeonGold, 28);
                for (int fin = 0; fin < 14; fin++)
                {
                    float angle = (fin + 0.5f) / 14 * Mathf.PI * 2;
                    var direction = new Vector3(Mathf.Cos(angle), 0, Mathf.Sin(angle));
                    var blade = CityKit.Box(casino, "Neon verticale", new Vector3(0, floor + 3.5f, 1) + direction * (radii[tier] + 0.08f),
                        new Vector3(0.34f, 6, 0.3f), fin % 2 == 0 ? NeonMagenta : NeonGold, 0.05f);
                    blade.localRotation = Quaternion.LookRotation(direction);
                }
                floor += 7.4f;
            }

            CityKit.Box(casino, "Pannello insegna", new Vector3(0, 15.6f, -8.2f), new Vector3(17.5f, 8.4f, 0.8f), CityPalette.Matte("SignPanel", "2C1650"), 0.3f);
            CityKit.Box(casino, "Cornice insegna", new Vector3(0, 15.6f, -7.9f), new Vector3(18.5f, 9.4f, 0.7f), NeonMagenta, 0.4f);
            CityKit.Sign(casino, "SignGolden", new Vector3(0, 17.5f, -8.7f), 2.7f, 180, NeonGold);
            CityKit.Sign(casino, "SignGoose", new Vector3(0, 13.7f, -8.7f), 2.7f, 180, NeonGold);
            BuildGoose(casino, new Vector3(0, floor, 1));
        }

        static void BuildGoose(Transform parent, Vector3 position)
        {
            var goose = CityKit.Group("Oca d'oro", parent);
            goose.localPosition = position;
            goose.localRotation = Quaternion.Euler(0, 205, 0);
            goose.localScale = Vector3.one * 1.35f;
            var feathers = CityPalette.Glowing("GooseGold", "FFA82E", 0.5f);
            var ball = CityShapes.Ball();

            Transform Blob(string name, Vector3 center, Vector3 size, Vector3 angles, Material material)
            {
                var blob = CityKit.Shape(goose, name, ball, material, center);
                blob.localScale = size;
                blob.localRotation = Quaternion.Euler(angles);
                return blob;
            }
            Blob("Corpo", new Vector3(0, 2.1f, 0), new Vector3(1.75f, 1.7f, 2.5f), new Vector3(-14, 0, 0), feathers);
            Blob("Coda", new Vector3(0, 2.9f, -2.3f), new Vector3(0.8f, 0.5f, 1.2f), new Vector3(32, 0, 0), feathers);
            foreach (int side in new[] { -1, 1 })
            {
                Blob("Ala", new Vector3(side * 1.6f, 2.4f, -0.3f), new Vector3(0.4f, 1.05f, 1.8f), new Vector3(-20, 0, side * -12), feathers);
                Blob("Occhio", new Vector3(side * 0.55f, 6.55f, 2.35f), Vector3.one * 0.42f, Vector3.zero, Cream);
                Blob("Pupilla", new Vector3(side * 0.62f, 6.58f, 2.7f), Vector3.one * 0.19f, Vector3.zero, Metal);
            }
            for (int i = 0; i < 6; i++)
                Blob("Collo", new Vector3(0, 3.1f + i * 0.58f, 1.65f + Mathf.Sin(i * 0.7f) * 0.25f), Vector3.one * (0.86f - i * 0.045f), Vector3.zero, feathers);
            Blob("Testa", new Vector3(0, 6.45f, 1.95f), new Vector3(0.86f, 0.82f, 1), Vector3.zero, feathers);
            Blob("Becco", new Vector3(0, 6.2f, 3.1f), new Vector3(0.46f, 0.26f, 0.85f), new Vector3(10, 0, 0), Coral);
            Blob("Cilindro tesa", new Vector3(0, 7.2f, 1.85f), new Vector3(1.05f, 0.12f, 1.05f), new Vector3(0, 0, -8), Metal);
            var hat = CityKit.Cylinder(goose, "Cilindro", new Vector3(0, 7.2f, 1.85f), 0.68f, 1.25f, Metal, 18);
            hat.localRotation = Quaternion.Euler(0, 0, -8);
        }

        static void BuildViaduct(Transform world)
        {
            var viaduct = CityKit.Group("Sopraelevata", world);
            viaduct.localPosition = new Vector3(0, 0, 116);
            viaduct.localRotation = Quaternion.Euler(0, 7, 0);
            var steel = CityPalette.Matte("ViaductSteel", "7C7894");
            CityKit.Block(viaduct, "Impalcato", -130, 130, 13.4f, 15, -4, 4, steel, 0.1f, false);
            CityKit.Block(viaduct, "Bordo", -130, 130, 14.9f, 15.7f, -4.3f, -3.9f, CityPalette.Matte("Lilac", "8A7FAE"), 0.05f, false);
            for (int x = -120; x <= 120; x += 15)
            {
                CityKit.Block(viaduct, "Pilone", x - 0.9f, x + 0.9f, 0, 13.5f, -2.8f, 2.8f, steel, 0.12f, false);
                CityKit.Block(viaduct, "Pulvino", x - 2.4f, x + 2.4f, 12.2f, 13.5f, -3.4f, 3.4f, steel, 0.12f, false);
                CityKit.Beam(viaduct, "Palo", new Vector3(x + 7, 15, -3.9f), new Vector3(x + 7, 19.5f, -3.9f), 0.09f, steel);
            }
        }

        static void BuildNature(Transform world)
        {
            var nature = CityKit.Group("Natura", world);
            CityKit.Shape(nature, "Bosco", CityShapes.Ridge("Woods", 170, 11, 19, 6, 11), CityPalette.Backdrop("BackdropWoods", "5C7391", 24), Vector3.zero);
            CityKit.Shape(nature, "Colline", CityShapes.Ridge("Hills", 230, 17, 36, 1.1f, 23), CityPalette.Backdrop("BackdropHills", "7682AC", 40), Vector3.zero);
            CityKit.Shape(nature, "Monti", CityShapes.Ridge("Mountains", 330, 34, 88, 0.95f, 37), CityPalette.Backdrop("BackdropMountains", "7C86B4", 95), Vector3.zero);

            var random = new System.Random(41);
            float Range(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            for (int i = 0; i < 150; i++)
            {
                float x = Range(-105, 105), z = Range(98, 150);
                Pine(nature, new Vector3(x, 0, z), Range(7, 13), i);
            }
            var nearby = new[]
            {
                new Vector3(-6.6f, 0, 31.6f), new Vector3(-23, 0, 20.9f), new Vector3(-22.4f, 0, 33), new Vector3(19, 0, 22), new Vector3(19.6f, 0, 34),
                new Vector3(9.6f, 0, 34.6f), new Vector3(10.8f, 0, 38), new Vector3(-6.8f, 0, 48), new Vector3(-9, 0, 53), new Vector3(-5, 0, 58),
                new Vector3(-10, 0, 64), new Vector3(-3, 0, 68), new Vector3(20, 0, 60), new Vector3(24, 0, 66), new Vector3(-15, 0, 58), new Vector3(29, 0, 58)
            };
            for (int i = 0; i < nearby.Length; i++) Pine(nature, nearby[i], 5.2f + i * 1.7f % 3.4f, i);
            foreach (var position in new[] { new Vector3(-5, 0, 21.4f), new Vector3(5.6f, 0, 21.2f), new Vector3(-16.6f, 0, 21), new Vector3(18.4f, 0, 21), new Vector3(-24, 0, 7.8f) })
                CityKit.Shape(nature, "Cespuglio", CityShapes.Lathe("Bush", 9, new Vector2(0.55f, 0), new Vector2(0.85f, 0.35f), new Vector2(0.62f, 0.8f), new Vector2(0, 1)), CityPalette.Matte("Bush", "557A58"), position);
        }

        static void Pine(Transform parent, Vector3 position, float height, int seed)
        {
            var needles = CityPalette.Matte(seed % 3 == 0 ? "PineLight" : "Pine", seed % 3 == 0 ? "4C7A63" : "3C6757", 0.05f);
            var crown = CityShapes.Lathe("Pine", 8,
                new Vector2(0.05f, 0.1f), new Vector2(0.27f, 0.14f), new Vector2(0.12f, 0.42f), new Vector2(0.22f, 0.4f),
                new Vector2(0.08f, 0.68f), new Vector2(0.15f, 0.66f), new Vector2(0, 1));
            var tree = CityKit.Shape(parent, "Pino", crown, needles, position);
            tree.localScale = Vector3.one * height;
            tree.localRotation = Quaternion.Euler(0, seed * 47, 0);
            var trunk = CityShapes.Lathe("Pine trunk", 6, new Vector2(0.03f, 0), new Vector2(0.025f, 0.16f));
            CityKit.Shape(tree, "Tronco", trunk, Wood, Vector3.zero);
        }
    }
}
