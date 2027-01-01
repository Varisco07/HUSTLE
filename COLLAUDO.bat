@echo off
rem Il gioco si prova da solo: gira la citta', fotografa, misura e scrive un rapporto. Doppio clic e non toccare niente.
title HUSTLE - collaudo
cd /d "%~dp0"
set "EXE=%CD%\Builds\v0.4\HUSTLE v0.4.exe"
if not exist "%EXE%" (
 echo Prima serve il gioco: avvia PROVA_HUSTLE.bat, poi torna qui.
 pause
 exit /b 1
)
echo Il collaudo dura circa quattro minuti. Non toccare mouse e tastiera: alla fine si chiude da solo.
if exist "Logs\collaudo\rapporto.txt" del "Logs\collaudo\rapporto.txt"
start "" /wait "%EXE%" -hustleQA -screen-fullscreen 0 -screen-width 1600 -screen-height 900
if not exist "Logs\collaudo\rapporto.txt" (
 echo.
 echo Il gioco si e' chiuso prima della fine. Manda a Claude il file Player.log che si apre adesso.
 start "" notepad "%USERPROFILE%\AppData\LocalLow\Unity Technologies\HUSTLE\Player.log"
 pause
 exit /b 1
)
echo.
type "Logs\collaudo\rapporto.txt"
echo.
echo Il rapporto e le foto sono nella cartella che si apre: manda a Claude rapporto.txt e le foto che non ti convincono.
start "" "Logs\collaudo"
pause
