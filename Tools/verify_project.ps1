param([switch]$Build,[switch]$ArtOnly,[string]$Unity="C:/Program Files/Unity 6000.6.12f1/Editor/Unity.exe",[string]$Blender="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
New-Item Logs,Tools/Blender/Previews,Assets/Art/Models,Assets/Art/Materials,Assets/Art/Prefabs -ItemType Directory -Force | Out-Null
$report="Logs/report.txt"
"$(Get-Date) | compile, EditMode, PlayMode, build: pending or skipped" | Set-Content $report
function Write-Result($line){$line | Tee-Object -FilePath $report -Append}
function Invoke-EditorJob($stage,$options){
 $log="$PWD/Logs/$stage.log"
 $process=Start-Process $Unity -WindowStyle Hidden -ArgumentList "-batchmode -projectPath `"$PWD`" -logFile `"$log`" $options" -PassThru -Wait
 Write-Result "$stage exit $($process.ExitCode)"
 Select-String 'error CS|warning CS|No valid Unity|Exception:|missing script|Failed to resolve' $log | Select-Object -First 8 | ForEach-Object {Write-Result $_.Line}
 if($process.ExitCode){throw "$stage failed"}
}
try{
 if((Test-Path Temp/UnityLockfile) -and (Get-Process Unity -ErrorAction SilentlyContinue)){throw 'Unity lock present'}
 $generator='Tools/Blender/Generators/street.py'
 $key=(Get-FileHash $generator).Hash+(Get-Item $Blender).VersionInfo.FileVersion
 $names='Table','Cup','Die','Front','Lamp','Bin','Milo','Walk'
 function Get-MissingArt {foreach($n in $names){foreach($file in "Assets/Art/Models/$n.fbx","Tools/Blender/Previews/$n.png"){if(!(Test-Path $file)){$file}}}}
 $missing=Get-MissingArt
 if($missing){Write-Result "Missing: $missing"}
 if($missing -or !(Test-Path Logs/art.cache) -or (Get-Content Logs/art.cache) -ne $key){
 $bp=Start-Process $Blender -WindowStyle Hidden -ArgumentList "--background --factory-startup --python-exit-code 1 --python $generator" -Wait -PassThru -RedirectStandardOutput Logs/art.log -RedirectStandardError Logs/art.err
 if($bp.ExitCode -or (Get-MissingArt)){throw "Export failed: $(Get-MissingArt) see Logs/art.log"}
 $key | Set-Content Logs/art.cache
 Write-Result 'Export OK'
 }else{Write-Result 'Export cached'}
 if($ArtOnly){return}
 if(!(Test-Path Assets/Art/Prefabs/Table.prefab)){Invoke-EditorJob compile '-quit -executeMethod StreetMaker.Generate'}else{Invoke-EditorJob compile '-quit'}
 foreach($mode in 'EditMode','PlayMode'){
 $xml="$PWD/Logs/$mode.xml"
 $start=Get-Date
 Invoke-EditorJob $mode "-runTests -testPlatform $mode -testResults `"$xml`""
 $r=([xml](Get-Content $xml -Raw)).'test-run'
 Write-Result "$mode $($r.result) passed $($r.passed) failed $($r.failed)"
 if((Get-Item $xml).LastWriteTime -lt $start -or $r.result -ne 'Passed' -or [int]$r.passed -lt 1){throw "$mode invalid"}
 }
 if($Build){Invoke-EditorJob Windows '-quit -executeMethod StreetMaker.Build'}
}catch{Write-Result "STOP $_";throw}
