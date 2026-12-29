using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Hustle.City.Editing
{
    /// <summary>Fixed views used to judge the scene at every stage. Reads the scene, never saves it.</summary>
    public static class CityShots
    {
        const int Width = 1920, Height = 1080;

        readonly struct View
        {
            public readonly string Name;
            public readonly Vector3 Position, Target;
            public readonly float Fov;

            public View(string name, Vector3 position, Vector3 target, float fov)
            {
                Name = name;
                Position = position;
                Target = target;
                Fov = fov;
            }
        }

        static readonly View[] Views =
        {
            new("1-vicolo-casino", new Vector3(0, 1.69f, -9), new Vector3(1.4f, 3.4f, 10), 60),
            new("2-tavolino", new Vector3(0, 1.39f, -1.1f), new Vector3(0, 0.946f, 0.9f), 55),
            new("3-lavanderia", new Vector3(2.2f, 1.75f, 13.6f), new Vector3(7.6f, 2, 4.5f), 60),
            new("4-dall-alto", new Vector3(-13, 19, 1), new Vector3(4, 9, 40), 60)
        };

        [MenuItem("HUSTLE/City Slice/Take fixed views")]
        public static void Take()
        {
            string folder = "Logs/v04";
            Directory.CreateDirectory(folder);
            ShaderUtil.allowAsyncCompilation = false;
            EditorSceneManager.OpenScene(CitySliceBuilder.ScenePath);
            var street = Object.FindAnyObjectByType<Street>();
            var atmosphere = Object.FindAnyObjectByType<CityAtmosphere>();
            street.Dress(Street.Outfit.Milo);
            street.die.gameObject.SetActive(false);

            var camera = street.player.eye;
            var target = new RenderTexture(Width, Height, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            camera.targetTexture = target;
            foreach (bool night in new[] { false, true })
            {
                atmosphere.Apply(night ? 1 : 0);
                foreach (var view in Views)
                {
                    bool seated = view.Name.StartsWith("2");
                    street.milo.SetPositionAndRotation(seated ? new Vector3(0, 0, 0.925f) : new Vector3(2, 0, 2), Quaternion.Euler(0, 180, 0));
                    camera.transform.SetPositionAndRotation(view.Position, Quaternion.LookRotation(view.Target - view.Position));
                    camera.fieldOfView = view.Fov;
                    for (int warmup = 0; warmup < 3; warmup++) camera.Render();
                    Save(target, $"{folder}/{view.Name}{(night ? "-notte" : "")}.png");
                }
            }
            camera.targetTexture = null;
            Object.DestroyImmediate(target);
            Debug.Log("CITY shots done");
        }

        public static void BuildAndTake()
        {
            CitySliceBuilder.Build();
            Take();
        }

        static void Save(RenderTexture source, string path)
        {
            var previous = RenderTexture.active;
            RenderTexture.active = source;
            var image = new Texture2D(source.width, source.height, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, source.width, source.height), 0, 0);
            image.Apply();
            RenderTexture.active = previous;
            File.WriteAllBytes(path, image.EncodeToPNG());
            Object.DestroyImmediate(image);
        }
    }
}
