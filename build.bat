@echo off
cd /d "%~dp0"
echo === SambaSMP Launcher derleniyor ===

set "SCRIPT=samba_launcher.py"
if exist "%SCRIPT%" goto script_ok
set "SCRIPT="
for %%f in (*.py) do set "SCRIPT=%%f"
if not defined SCRIPT goto script_yok
:script_ok
echo Kullanilan dosya: %SCRIPT%

set "PY=python"
python --version >nul 2>&1
if errorlevel 1 set "PY=py"

%PY% -m pip install pyinstaller psutil minecraft-launcher-lib PyQt5 opencv-python numpy imageio-ffmpeg

set "ICON="
if exist samba.ico set "ICON=--icon samba.ico"

set "VIDEO="
for %%e in (mp4 mov avi wmv mkv webm m4v) do for %%n in (backroundvideo backgroundvideo) do if exist %%n.%%e set "VIDEO=%%n.%%e"
set VIDEOARG=
if defined VIDEO set VIDEOARG=--add-data "%VIDEO%;."
if defined VIDEO echo Arka plan videosu bulundu: %VIDEO%
if not defined VIDEO echo UYARI: backroundvideo dosyasi bulunamadi, video olmadan derleniyor!

set WAVARG=
if defined VIDEO %PY% "%SCRIPT%" --extract-audio
for %%f in (backroundvideo.wav backgroundvideo.wav) do if exist %%f set WAVARG=--add-data "%%f;."

set IMGARG=
if exist arkaplan.jpg set IMGARG=--add-data "arkaplan.jpg;."

%PY% -m PyInstaller --onefile --noconsole --clean --collect-binaries cv2 --name SambaLauncher %ICON% --add-data "samba.png;." %VIDEOARG% %WAVARG% %IMGARG% "%SCRIPT%"

if not exist dist\SambaLauncher.exe goto hata

set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"

if not defined ISCC goto inno_yok

"%ISCC%" SambaSMP.iss
echo.
echo ===== BITTI =====
echo Kurulum dosyasi: Output\SambaSMP-Kurulum.exe
echo Tek dosya (kurulumsuz): dist\SambaLauncher.exe
goto son

:inno_yok
echo.
echo ===== BITTI =====
echo Inno Setup kurulu degil, sorun degil. Tek dosya hazir: dist\SambaLauncher.exe
echo Bu dosyayi direkt siteye koyabilirsin, cift tiklayinca calisir.
goto son

:script_yok
echo.
echo HATA: Bu klasorde .py dosyasi yok.
echo Python kodunu (samba_launcher.py) build.bat ile AYNI klasore koy.
goto son

:hata
echo.
echo HATA: exe olusturulamadi. Yukaridaki hata mesajina bak.

:son
pause