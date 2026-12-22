@echo off
cd /d "%~dp0"
echo === SambaSMP Launcher derleniyor ===

set "PY=python"
python --version >nul 2>&1
if errorlevel 1 set "PY=py"

%PY% -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto hata

rem Videoyu hazirlar. Klip vermek icin: build.bat "C:\yol\a.mp4" "C:\yol\b.mp4" (sirayla baglanir)
%PY% video_hazirla.py %*
if errorlevel 1 goto hata

if exist dist\SambaLauncher.exe del dist\SambaLauncher.exe
%PY% -m PyInstaller --noconfirm --clean SambaLauncher.spec

if not exist dist\SambaLauncher.exe goto hata

set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"

if not exist SambaSMP.iss goto inno_yok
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
echo Kurulum paketi atlandi. Tek dosya hazir: dist\SambaLauncher.exe
echo Bu dosyayi direkt siteye koyabilirsin, cift tiklayinca calisir.
goto son

:hata
echo.
echo HATA: exe olusturulamadi. Yukaridaki hata mesajina bak.

:son
pause
