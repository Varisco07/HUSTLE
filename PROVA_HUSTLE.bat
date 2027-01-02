@echo off
rem Gioco normale: scarica l'ultima versione, crea l'exe e avvia HUSTLE. Doppio clic.
rem Per provare tutto in fretta (volo, soldi, scorciatoie) c'e' SVILUPPATORE_HUSTLE.bat.
rem Lavora da una copia temporanea: il pull potrebbe aggiornare questo stesso file.
if "%~1"=="run" goto run
copy /y "%~f0" "%TEMP%\hustle_prova.bat" >nul
"%TEMP%\hustle_prova.bat" run "%~dp0." %1
exit /b

:run
title HUSTLE - aggiorna e prova
cd /d "%~2"
set "MODO="
if /i "%~3"=="sviluppatore" set "MODO=-hustleSviluppatore"
if defined MODO title HUSTLE - sviluppatore
set "UNITY=C:\Program Files\Unity 6000.6.12f1\Editor\Unity.exe"
if not exist "%UNITY%" set "UNITY=C:\Program Files\Unity\Hub\Editor\6000.6.12f1\Editor\Unity.exe"
set "EXE=%CD%\Builds\v0.4\HUSTLE v0.4.exe"
set "LOG=%CD%\Logs\Windows.log"
set "FATTO=%CD%\Builds\v0.4\versione.txt"
if not exist "%UNITY%" goto nounity

echo [1/3] Scarico le modifiche...
git switch main
if errorlevel 1 goto nopull
git fetch origin main
if errorlevel 1 goto nopull
git merge-base --is-ancestor FETCH_HEAD HEAD
if not errorlevel 1 goto pulled
rem Unity riscrive da solo impostazioni e file .meta: li metto da parte, recuperabili con git stash list.
rem Le modifiche ad altri file non si toccano: se sono in conflitto git si ferma.
set "DIUNITY=ProjectSettings Assets/Settings Packages/packages-lock.json Assets/*.meta"
set "SPORCO="
for /f "delims=" %%i in ('git status --porcelain -- %DIUNITY%') do set "SPORCO=1"
if not defined SPORCO goto clean
echo Metto da parte i file cambiati da Unity.
git stash push -u -m "File di Unity prima dell'aggiornamento" -- %DIUNITY%
if errorlevel 1 goto nopull
rem Se resta diverso solo il fine riga, si riprende la copia buona: il contenuto e' gia' al sicuro nello stash.
git checkout -f HEAD -- ProjectSettings Assets/Settings Packages/packages-lock.json
:clean
git merge --ff-only FETCH_HEAD
if errorlevel 1 goto nopull
:pulled

rem Se l'exe e' gia' di questa versione non serve rifarlo: si passa da normale a sviluppatore in pochi secondi.
set "ORA="
set "PRIMA="
for /f %%i in ('git rev-parse HEAD') do set "ORA=%%i"
if exist "%FATTO%" set /p PRIMA=<"%FATTO%"
if not exist "%EXE%" goto build
if not "%ORA%"=="%PRIMA%" goto build
git diff --quiet HEAD -- Assets Packages
if errorlevel 1 goto build
echo [2/3] L'exe e' gia' aggiornato.
goto launch

:build
echo [2/3] Creo l'exe. La prima volta serve parecchio tempo, non chiudere...
if not exist Logs mkdir Logs
if exist "%LOG%" del "%LOG%"
start "" /wait "%UNITY%" -batchmode -quit -projectPath "%CD%" -executeMethod StreetMaker.Build -logFile "%LOG%"
if errorlevel 1 goto nobuild
if not exist "%EXE%" goto nobuild

>"%FATTO%" echo %ORA%

:launch
echo [3/3] Avvio il gioco.
start "" "%EXE%" %MODO%
exit /b 0

:nounity
echo Unity 6000.6.12f1 non trovato. Si apre Unity Hub per installarlo, poi riprova.
start "" "unityhub://6000.6.12f1/ab2f669eaf9f"
goto fine

:nopull
echo.
echo Aggiornamento non riuscito: niente e' stato sovrascritto. Copia il messaggio qui sopra e mandalo a Claude.
goto fine

:nobuild
echo.
echo Exe non creato. Se il progetto e' aperto in Unity, chiudilo e riprova.
echo Altrimenti manda a Claude le righe seguenti, o il file Logs\Windows.log
echo.
if exist "%LOG%" findstr /C:"error CS" /C:"Exception" /C:"Build failed" /C:"No valid Unity" /C:"another Unity instance" "%LOG%"

:fine
echo.
pause
exit /b 1
