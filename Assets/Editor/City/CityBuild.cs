using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace Hustle.City.Editing
{
    /// <summary>Windows build of City_Slice only.</summary>
    public static class CityBuild
    {
        const string Folder = "Builds/v0.4";

        [MenuItem("HUSTLE/City Slice/Build Windows")]
        public static void Windows()
        {
            Directory.CreateDirectory(Folder);
            var report = BuildPipeline.BuildPlayer(new[] { CitySliceBuilder.ScenePath }, Folder + "/HUSTLE v0.4.exe",
                BuildTarget.StandaloneWindows64, BuildOptions.None);
            if (report.summary.result != BuildResult.Succeeded) throw new System.Exception("City build failed");
            File.Copy("Assets/Fonts/OFL.txt", Folder + "/Lato-LICENSE.txt", true);
            Debug.Log($"CITY windows build {report.summary.totalSize / 1048576} MB");
        }

        public static void RebuildAndBuild()
        {
            CitySliceBuilder.Build();
            Windows();
        }
    }
}
