param([int[]]$Widths=@(1280,1920))
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
foreach($width in $Widths){
 $height=[int]($width*9/16)
 $log="$PWD/Logs/live-$width.log"
 $start=Get-Date
 $process=Start-Process -FilePath "$PWD/Builds/v0.3/HUSTLE v0.3.exe" -WindowStyle Normal -ArgumentList "-hustleQA -screen-fullscreen 0 -screen-width $width -screen-height $height -logFile `"$log`"" -PassThru
 if(!$process.WaitForExit(120000)){throw "Timeout QA $width"}
 Select-String 'HUSTLE QA|HUSTLE RESULT|Exception:|ERROR:' $log | ForEach-Object {$_.Line}
 if($process.ExitCode -or (Select-String 'Exception:' $log -Quiet) -or !(Select-String "HUSTLE RESULT ReactToResult moves 1 pot 0" $log -Quiet)){throw "Player QA failed $width"}
 $shots=Get-ChildItem "Logs/v03/$width/*.png" | Where-Object LastWriteTime -ge $start
 if(($shots | Where-Object Length -lt 40000)){throw "Empty frame $width"}
 if($shots.Count -lt 16){throw "Missing screenshots $width"}
}
