@echo off
rem Due finestre sullo stesso computer, gia' nella stessa partita: serve a vedere il multiplayer senza un amico.
title HUSTLE - prova in due
cd /d "%~dp0"
set "EXE=%CD%\Builds\v0.4\HUSTLE v0.4.exe"
if not exist "%EXE%" (
 echo Prima serve il gioco: avvia PROVA_HUSTLE.bat, poi torna qui.
 pause
 exit /b 1
)
echo Si aprono due finestre: la prima ospita, la seconda entra da sola dopo qualche secondo.
echo Se Windows chiede il permesso di rete, scegli "Consenti".
start "" "%EXE%" -hustleOspita -screen-fullscreen 0 -screen-width 1100 -screen-height 660
timeout /t 12 /nobreak >nul
start "" "%EXE%" -hustleEntra -screen-fullscreen 0 -screen-width 1100 -screen-height 660
