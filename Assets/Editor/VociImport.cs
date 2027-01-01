using UnityEditor;
using UnityEngine;
namespace Hustle {
/// <summary>Le voci sono tante e corte: restano compresse in memoria e si aprono solo quando servono.</summary>
public sealed class VociImport:AssetPostprocessor {
 void OnPreprocessAudio(){
  if(!assetPath.Contains("/City/Voci/"))return;var a=(AudioImporter)assetImporter;a.forceToMono=true;a.loadInBackground=false;var s=a.defaultSampleSettings;s.loadType=AudioClipLoadType.CompressedInMemory;s.compressionFormat=AudioCompressionFormat.Vorbis;s.quality=.55f;s.preloadAudioData=true;a.defaultSampleSettings=s;
 }
}
}
