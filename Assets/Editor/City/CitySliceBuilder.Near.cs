using UnityEngine;

namespace Hustle.City.Editing
{
    // Buildings the player can walk up to.
    public static partial class CitySliceBuilder
    {
        static Material WindowDark => CityPalette.Matte("WindowDark", "2F3850", 0.75f);
        static Material WindowWarm => CityPalette.Glowing("WindowWarm", "FFB057", 1);
        static Material Lampshade => CityPalette.Glowing("Lampshade", "FFD9A0", 2.5f);
        static Material NeonMagenta => CityPalette.Glowing("NeonMagenta", "FF3DA2", 2.4f);
        static Material NeonCyan => CityPalette.Glowing("NeonCyan", "45E0F0", 2.2f);
        static Material NeonGold => CityPalette.Glowing("NeonGold", "FF9A1F", 1.5f);
        static Material Coral => CityPalette.Matte("Coral", "DF6650");
        static Material Mustard => CityPalette.Matte("Mustard", "E9B23C");
        static Material Teal => CityPalette.Matte("Teal", "4FA39B");

        static void Window(Transform parent, Vector3 center, float width, float height, Vector3 facing, Material pane, Material frame)
        {
            var window = CityKit.Group("Finestra", parent);
            window.localPosition = center;
            window.localRotation = Quaternion.LookRotation(facing);
            CityKit.Box(window, "Telaio", Vector3.zero, new Vector3(width + 0.24f, height + 0.24f, 0.16f), frame, 0.04f);
            CityKit.Box(window, "Vetro", Vector3.forward * 0.06f, new Vector3(width, height, 0.08f), pane, 0.01f);
            CityKit.Box(window, "Traversa", Vector3.forward * 0.1f, new Vector3(0.06f, height, 0.06f), frame, 0.01f);
            CityKit.Box(window, "Davanzale", new Vector3(0, -height / 2 - 0.12f, 0.12f), new Vector3(width + 0.44f, 0.1f, 0.34f), frame, 0.03f);
        }

        static void Door(Transform parent, Vector3 foot, Vector3 facing, Material leaf, Material frame)
        {
            var door = CityKit.Group("Porta", parent);
            door.localPosition = foot;
            door.localRotation = Quaternion.LookRotation(facing);
            CityKit.Box(door, "Telaio", new Vector3(0, 1.13f, 0), new Vector3(1.24f, 2.3f, 0.16f), frame, 0.04f);
            CityKit.Box(door, "Anta", new Vector3(0, 1.08f, 0.06f), new Vector3(0.98f, 2.12f, 0.1f), leaf, 0.04f);
            CityKit.Box(door, "Maniglia", new Vector3(0.36f, 1.05f, 0.15f), new Vector3(0.06f, 0.24f, 0.08f), NeonGoldMatte, 0.02f);
        }

        static Material NeonGoldMatte => CityPalette.Matte("Gold", "F6B93B", 0.55f, 0.35f);

        static void Awning(Transform parent, Vector3 center, float width, Material first, Material second)
        {
            int stripes = Mathf.RoundToInt(width / 0.5f);
            float step = width / stripes;
            var awning = CityKit.Group("Tenda", parent);
            awning.localPosition = center;
            for (int i = 0; i < stripes; i++)
            {
                float x = (i + 0.5f) * step - width / 2;
                var cloth = CityKit.Box(awning, "Telo", new Vector3(x, 0, 0), new Vector3(step, 0.06f, 1.25f), i % 2 == 0 ? first : second, 0.015f);
                cloth.localRotation = Quaternion.Euler(-24, 0, 0);
                CityKit.Box(awning, "Balza", new Vector3(x, -0.36f, -0.56f), new Vector3(step, 0.24f, 0.05f), i % 2 == 0 ? first : second, 0.02f);
            }
        }

        static void BuildAlley(Transform world)
        {
            var alley = CityKit.Group("Vicolo", world);
            var brick = CityPalette.Matte("AlleyBrick", "6B5664");
            var wall = CityPalette.Matte("AlleyWall", "59627A");

            // West: tall tenement with a darker base and a stepped cornice.
            CityKit.Block(alley, "Palazzina", -13, -3, 0, 9.6f, -14, 7, brick, 0.1f);
            CityKit.Block(alley, "Zoccolo", -13.1f, -2.9f, 0, 0.9f, -14, 7.1f, wall, 0.05f, false);
            CityKit.Block(alley, "Cornicione", -13.25f, -2.7f, 9.3f, 9.75f, -14.2f, 7.3f, wall, 0.08f, false);
            for (int floor = 0; floor < 2; floor++)
                for (int column = 0; column < 4; column++)
                {
                    bool lit = floor == 1 && column == 2;
                    Window(alley, new Vector3(-2.98f, 4.5f + floor * 2.8f, -10.5f + column * 4.6f), 1.1f, 1.5f, Vector3.right, lit ? WindowWarm : WindowDark, wall);
                }
            for (int column = 0; column < 3; column++)
                for (int floor = 0; floor < 3; floor++)
                    Window(alley, new Vector3(-11 + column * 3, 1.9f + floor * 2.8f, 7.02f), 1.2f, 1.5f, Vector3.forward, (column + floor) % 3 == 0 ? WindowWarm : WindowDark, wall);
            Door(alley, new Vector3(-2.98f, 0, -3.4f), Vector3.right, CityPalette.Matte("DoorPlum", "6A4F70"), wall);
            BuildFireEscape(alley);

            // East, behind the laundry: a low workshop with a roller shutter.
            CityKit.Block(alley, "Officina", 3, 12, 0, 4.2f, -14, -6, wall, 0.1f);
            CityKit.Block(alley, "Bordo officina", 2.85f, 12.1f, 4.05f, 4.4f, -14.1f, -6, brick, 0.06f, false);
            for (int slat = 0; slat < 9; slat++)
                CityKit.Block(alley, "Serranda", 2.9f, 3.02f, 0.05f + slat * 0.29f, 0.32f + slat * 0.29f, -12, -8.6f, Metal, 0.03f, false);
            CityKit.Block(alley, "Muro di fondo", -3, 3, 0, 3.2f, -14.4f, -14, brick, 0.05f);

            foreach (float z in new[] { -11.5f, 2.2f, 6.6f })
            {
                CityKit.Beam(alley, "Pluviale", new Vector3(-2.88f, 0, z), new Vector3(-2.88f, 9.4f, z), 0.07f, Metal);
            }
            CityKit.Cable(alley, new Vector3(-3, 7.2f, -5), new Vector3(3, 5.3f, -2), 0.5f, Metal);
            CityKit.Cable(alley, new Vector3(-3, 6.4f, 1), new Vector3(3, 5.3f, 3.6f), 0.45f, Metal);
        }

        static void BuildFireEscape(Transform parent)
        {
            var escape = CityKit.Group("Scala antincendio", parent);
            for (int floor = 0; floor < 2; floor++)
            {
                float y = 3.4f + floor * 2.8f;
                CityKit.Block(escape, "Piano", -2.95f, -1.95f, y, y + 0.09f, -8.2f, -4.2f, Metal, 0.02f, false);
                CityKit.Beam(escape, "Corrimano", new Vector3(-1.98f, y + 0.95f, -8.2f), new Vector3(-1.98f, y + 0.95f, -4.2f), 0.028f, Metal);
                for (int post = 0; post <= 8; post++)
                    CityKit.Beam(escape, "Montante", new Vector3(-1.98f, y, -8.2f + post * 0.5f), new Vector3(-1.98f, y + 0.95f, -8.2f + post * 0.5f), 0.018f, Metal);
            }
            foreach (float x in new[] { -2.75f, -2.2f })
                CityKit.Beam(escape, "Scala", new Vector3(x, 3.45f, -7.8f), new Vector3(x, 6.25f, -5f), 0.035f, Metal);
            for (int step = 1; step < 11; step++)
                CityKit.Block(escape, "Gradino", -2.75f, -2.2f, 3.45f + step * 0.255f, 3.49f + step * 0.255f, -7.9f + step * 0.255f, -7.7f + step * 0.255f, Metal, 0.01f, false);
        }

        static void BuildLaundry(Transform world)
        {
            var laundry = CityKit.Group("Lavanderia", world);
            const float back = -6, front = 4.5f, left = 3, right = 12.5f, height = 4.6f;
            var tile = CityPalette.Matte("LaundryFloor", "C9D8D2", 0.45f);
            var inside = CityPalette.Matte("LaundryWall", "FFE3BD", 0.08f);

            CityKit.Block(laundry, "Pavimento", left, right, -0.1f, 0.06f, back, front, tile, 0.01f);
            CityKit.Block(laundry, "Tetto", left - 0.1f, right + 0.1f, height, height + 0.25f, back, front + 0.1f, Roof, 0.05f);
            foreach (float z in new[] { back, front }) 
                CityKit.Block(laundry, "Parapetto", left - 0.12f, right + 0.12f, height, height + 0.75f, z - 0.14f, z + 0.14f, Cream, 0.06f, false);
            foreach (float x in new[] { left, right })
                CityKit.Block(laundry, "Parapetto", x - 0.14f, x + 0.14f, height, height + 0.75f, back, front, Cream, 0.06f, false);
            CityKit.Block(laundry, "Muro dietro", left, right, 0, height, back, back + 0.2f, inside, 0.02f);
            CityKit.Block(laundry, "Muro est", right - 0.2f, right, 0, height, back, front, Teal, 0.05f);

            // Alley side: solid at the back, with a window beside the gaming table.
            CityKit.Block(laundry, "Muro vicolo", left, left + 0.2f, 0, height, back, 0.6f, Teal, 0.03f);
            CityKit.Block(laundry, "Sotto vetrina vicolo", left, left + 0.2f, 0, 1, 0.6f, 3.7f, Teal, 0.03f);
            CityKit.Block(laundry, "Sopra vetrina vicolo", left, left + 0.2f, 2.9f, height, 0.6f, 3.7f, Teal, 0.03f);
            CityKit.Block(laundry, "Angolo", left, left + 0.8f, 0, height, 3.7f, front, Teal, 0.05f);

            // Street side: big shop window and an entrance.
            CityKit.Block(laundry, "Sotto vetrina", left + 0.8f, 9.6f, 0, 0.7f, front - 0.2f, front, Teal, 0.03f);
            CityKit.Block(laundry, "Sopra vetrina", left + 0.8f, right, 3, height, front - 0.2f, front, Teal, 0.03f);
            CityKit.Block(laundry, "Pilastro", 9.6f, 10.1f, 0, 3, front - 0.2f, front, Teal, 0.03f);
            CityKit.Block(laundry, "Pilastro", 11.5f, right, 0, 3, front - 0.2f, front, Teal, 0.03f);
            var glass = CityPalette.Glass("Glass", "BFE3E6", 0.13f);
            CityKit.Block(laundry, "Vetrina", left + 0.8f, 9.6f, 0.7f, 3, front - 0.12f, front - 0.08f, glass, 0.005f);
            CityKit.Block(laundry, "Vetrina vicolo", left + 0.08f, left + 0.12f, 1, 2.9f, 0.6f, 3.7f, glass, 0.005f);
            foreach (float x in new[] { 3.86f, 5.75f, 7.65f, 9.54f })
                CityKit.Block(laundry, "Montante", x - 0.05f, x + 0.05f, 0.7f, 3, front - 0.16f, front + 0.04f, Cream, 0.02f, false);
            foreach (float z in new[] { 0.65f, 2.15f, 3.65f })
                CityKit.Block(laundry, "Montante", left - 0.04f, left + 0.16f, 1, 2.9f, z - 0.05f, z + 0.05f, Cream, 0.02f, false);
            CityKit.Block(laundry, "Davanzale", left - 0.14f, left + 0.2f, 0.92f, 1.02f, 0.5f, 3.8f, Cream, 0.03f, false);
            CityKit.Block(laundry, "Davanzale", left + 0.7f, 9.7f, 0.62f, 0.72f, front - 0.2f, front + 0.16f, Cream, 0.03f, false);
            CityKit.Block(laundry, "Porta vetrata", 10.15f, 11.45f, 0.1f, 2.6f, front - 0.14f, front - 0.08f, glass, 0.01f);
            CityKit.Block(laundry, "Fascia insegna", left + 0.4f, right - 0.1f, 3.25f, 4.25f, front, front + 0.14f, CityPalette.Matte("SignTeal", "17353F"), 0.05f, false);
            CityKit.Sign(laundry, "SignLaundry", new Vector3(7.7f, 3.75f, front + 0.22f), 0.72f, 0, NeonCyan);
            CityKit.Block(laundry, "Fodera est", right - 0.26f, right - 0.2f, 0.06f, height, back, front - 0.2f, inside, 0.01f, false);
            BuildLaundryInterior(laundry, back, right);

            Door(laundry, new Vector3(left - 0.02f, 0, -4.2f), Vector3.left, CityPalette.Matte("DoorPlum", "6A4F70"), Metal);
            CityKit.Box(laundry, "Lampada retro", new Vector3(left - 0.16f, 2.6f, -4.2f), new Vector3(0.24f, 0.14f, 0.34f), NeonMagenta, 0.04f);
        }

        static void BuildLaundryInterior(Transform laundry, float back, float right)
        {
            var white = CityPalette.Matte("Enamel", "EDEFF0", 0.5f);
            for (int i = 0; i < 6; i++)
            {
                var washer = CityKit.Group("Lavatrice", laundry);
                washer.localPosition = new Vector3(4.3f + i * 1.12f, 0.06f, back + 0.75f + 1.6f);
                CityKit.Box(washer, "Corpo", new Vector3(0, 0.62f, 0), new Vector3(1.02f, 1.24f, 0.95f), white, 0.07f, true);
                CityKit.Box(washer, "Comandi", new Vector3(0, 1.36f, -0.12f), new Vector3(1.02f, 0.3f, 0.7f), i % 2 == 0 ? Coral : Teal, 0.05f);
                var rim = CityKit.Cylinder(washer, "Oblo", new Vector3(0, 0.62f, 0.44f), 0.34f, 0.1f, Metal, 20);
                rim.localRotation = Quaternion.Euler(90, 0, 0);
                var pane = CityKit.Cylinder(washer, "Vetro oblo", new Vector3(0, 0.62f, 0.5f), 0.25f, 0.07f, WindowDark, 20);
                pane.localRotation = Quaternion.Euler(90, 0, 0);
            }
            CityKit.Block(laundry, "Parete sala", 3.2f, right - 0.2f, 0.06f, 4.6f, back + 1.5f, back + 1.62f, CityPalette.Matte("LaundryWall", "FFE3BD"), 0.01f);
            Door(laundry, new Vector3(11.3f, 0.06f, back + 1.64f), Vector3.forward, CityPalette.Matte("DoorPlum", "6A4F70"), Wood);
            CityKit.Box(laundry, "Luce sala", new Vector3(11.3f, 2.52f, back + 1.72f), new Vector3(1.1f, 0.07f, 0.07f), NeonMagenta, 0.02f);
            CityKit.Box(laundry, "Panca", new Vector3(6.6f, 0.5f, 1.4f), new Vector3(3.2f, 0.12f, 0.6f), Coral, 0.05f, true);
            foreach (float x in new[] { 5.3f, 7.9f })
                CityKit.Box(laundry, "Gamba panca", new Vector3(x, 0.25f, 1.4f), new Vector3(0.12f, 0.42f, 0.5f), Metal, 0.02f);
            foreach (float x in new[] { 5.2f, 8.6f })
                CityKit.Box(laundry, "Plafoniera", new Vector3(x, 4.42f, 0.4f), new Vector3(2.2f, 0.12f, 0.32f), Lampshade, 0.04f);
        }

        static void BuildShop(Transform world)
        {
            var shop = CityKit.Group("Negozietto", world);
            CityKit.Block(shop, "Corpo", -15.5f, -6, 0, 4.4f, 20.6f, 30, Mustard, 0.08f);
            CityKit.Block(shop, "Facciata", -15.7f, -5.8f, 0, 5.2f, 20.3f, 20.8f, Mustard, 0.08f);
            CityKit.Block(shop, "Frontone", -13, -8.5f, 5, 6.1f, 20.3f, 20.8f, Mustard, 0.12f, false);
            CityKit.Block(shop, "Zoccolo", -15.75f, -5.75f, 0, 0.6f, 20.2f, 20.9f, Coral, 0.04f, false);
            CityKit.Block(shop, "Vetrina", -14.7f, -9.6f, 0.8f, 2.8f, 20.2f, 20.4f, WindowWarm, 0.02f, false);
            foreach (float x in new[] { -14.7f, -13, -11.3f, -9.6f })
                CityKit.Block(shop, "Montante", x - 0.06f, x + 0.06f, 0.7f, 2.9f, 20.12f, 20.3f, Cream, 0.02f, false);
            Door(shop, new Vector3(-7.7f, 0.05f, 20.28f), Vector3.back, Coral, Cream);
            Awning(shop, new Vector3(-10.8f, 3.25f, 19.75f), 9, Coral, Cream);
            CityKit.Sign(shop, "SignShop", new Vector3(-10.75f, 4.45f, 20.2f), 0.72f, 180, NeonCyanSoft);
            for (int crate = 0; crate < 4; crate++)
            {
                float x = -14.2f + crate * 1.05f;
                CityKit.Box(shop, "Cassetta", new Vector3(x, 0.5f, 19.6f), new Vector3(0.92f, 0.34f, 0.6f), Wood, 0.03f);
                var fruit = crate % 2 == 0 ? Coral : CityPalette.Matte("Sage", "7F9A86");
                for (int i = 0; i < 6; i++)
                    CityKit.Box(shop, "Frutta", new Vector3(x - 0.28f + i % 3 * 0.28f, 0.72f, 19.46f + i / 3 * 0.27f), Vector3.one * 0.24f, fruit, 0.1f);
            }
        }

        static Material NeonCyanSoft => CityPalette.Glowing("SignIvory", "FFF0D0", 1.1f);

        static void BuildPawnshop(Transform world)
        {
            var pawn = CityKit.Group("Banco dei pegni", world);
            var lilac = CityPalette.Matte("Lilac", "8A7FAE");
            CityKit.Block(pawn, "Corpo", 6.8f, 17, 0, 5.4f, 20.8f, 31, lilac, 0.1f);
            for (int step = 0; step < 3; step++)
                CityKit.Block(pawn, "Facciata a gradoni", 6.7f + step * 1.5f, 17.1f - step * 1.5f, 0, 5.6f + step * 0.6f, 20.4f, 20.9f, lilac, 0.06f, step == 0);
            CityKit.Block(pawn, "Zoccolo", 6.6f, 17.2f, 0, 0.7f, 20.3f, 21, Roof, 0.04f, false);
            Window(pawn, new Vector3(9, 1.9f, 20.36f), 2.4f, 1.7f, Vector3.back, WindowWarm, Cream);
            Window(pawn, new Vector3(15, 1.9f, 20.36f), 2.4f, 1.7f, Vector3.back, WindowDark, Cream);
            Door(pawn, new Vector3(12, 0.05f, 20.38f), Vector3.back, Teal, Cream);
            CityKit.Sign(pawn, "SignPawn", new Vector3(11.9f, 4.2f, 20.3f), 0.95f, 180, NeonGold);
            foreach (int i in new[] { -1, 0, 1 })
            {
                CityKit.Shape(pawn, "Sfera", CityShapes.Ball(), NeonGoldMatte, new Vector3(6.35f, i == 0 ? 3.1f : 3.55f, 19.9f + i * 0.3f)).localScale = Vector3.one * 0.24f;
            }
            CityKit.Beam(pawn, "Staffa", new Vector3(6.35f, 3.95f, 19.4f), new Vector3(6.35f, 3.95f, 20.5f), 0.04f, Metal);
        }
    }
}
