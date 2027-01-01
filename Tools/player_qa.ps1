param([int[]]$Widths=@(1280,1920))
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
foreach($width in $Widths){
 $height=[int]($width*9/16)
 $log="$PWD/Logs/live-$width.log"
 $report="$PWD/Logs/collaudo/rapporto.txt"
 if(Test-Path $report){Remove-Item $report}
 $process=Start-Process -FilePath "$PWD/Builds/v0.4/HUSTLE v0.4.exe" -WindowStyle Normal -ArgumentList "-hustleQA -screen-fullscreen 0 -screen-width $width -screen-height $height -logFile `"$log`"" -PassThru
 if(!$process.WaitForExit(600000)){throw "Timeout collaudo $width"}
 if(!(Test-Path $report)){throw "Collaudo senza rapporto $width"}
 Get-Content $report
 if($process.ExitCode -or !(Select-String '^ERRORI: 0' $report -Quiet)){throw "Collaudo con errori $width"}
 $shots=Get-ChildItem "Logs/collaudo/*.png"
 if(($shots | Where-Object Length -lt 40000)){throw "Fotogramma vuoto $width"}
 if($shots.Count -lt 80){throw "Mancano fotografie $width"}
}
