using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Hustle.City.Editing
{
    /// <summary>Rebuilds City_Slice from scratch. It never opens Prototype_Street.</summary>
    public static partial class CitySliceBuilder
    {
        public const string ScenePath = "Assets/Scenes/City_Slice.unity";

        [MenuItem("HUSTLE/City Slice/Rebuild scene")]
        public static void Build()
        {
            CityPalette.Begin();
            CityShapes.Begin();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var world = CityKit.Group("Angolo di citta");
            BuildGround(world);
            BuildAlley(world);
            BuildLaundry(world);
            BuildShop(world);
            BuildPawnshop(world);
            BuildFarBlocks(world);
            BuildCasino(world);
            BuildViaduct(world);
            BuildNature(world);
            BuildStreetFurniture(world);
            foreach (Transform part in world.GetComponentsInChildren<Transform>())
                if (part.GetComponent<MeshRenderer>())
                    GameObjectUtility.SetStaticEditorFlags(part.gameObject, StaticEditorFlags.BatchingStatic | StaticEditorFlags.ReflectionProbeStatic);

            var player = BuildGameplay();
            BuildAtmosphere(world, player);

            EditorSceneManager.SaveScene(scene, ScenePath);
            RegisterScene();
            AssetDatabase.SaveAssets();
            Debug.Log($"CITY built, renderers {Object.FindObjectsByType<Renderer>().Length}, lights {Object.FindObjectsByType<Light>().Length}");
        }

        static void RegisterScene()
        {
            var scenes = EditorBuildSettings.scenes.ToList();
            if (scenes.Any(item => item.path == ScenePath)) return;
            scenes.Add(new EditorBuildSettingsScene(ScenePath, true));
            EditorBuildSettings.scenes = scenes.ToArray();
        }
    }
}
