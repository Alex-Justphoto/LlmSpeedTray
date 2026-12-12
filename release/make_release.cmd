@echo off
rem Сборка релиза: самораспаковывающийся LlmSpeedTray-Setup.exe
rem Внутри: программа, локали, оба README, иконка. Файлы кладутся
rem в подпапку "LlmSpeedTray" рядом с тем местом, куда положили setup.
setlocal enabledelayedexpansion
cd /d "%~dp0.."

set PY=C:\Python315\python.exe
set CSC=C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe
set SEVENZIP=C:\Program Files\7-Zip\7z.exe
set STAGE=release\stage
set OUT=release\LlmSpeedTray-Setup.exe

echo [1/5] Сборка exe...
if not exist "LlmSpeedTray.exe" (
    echo   нет LlmSpeedTray.exe — сначала выполните build.cmd
    pause & exit /b 1
)

echo [2/5] Компиляция распаковщика...
rem Пересобираем всегда: нужны свежие метаданные и иконка.
"%CSC%" /nologo /target:winexe /out:release\SfxStub.exe ^
  /win32icon:app.ico ^
  /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll ^
  /r:System.Windows.Forms.dll release\Sfx.cs || (echo ОШИБКА сборки SFX & pause & exit /b 1)

echo [3/5] Подготовка содержимого...
rem Только программа и README: иконка и локали уже вшиты в LlmSpeedTray.exe.
if exist "%STAGE%" rmdir /s /q "%STAGE%"
mkdir "%STAGE%"
copy /y "LlmSpeedTray.exe" "%STAGE%\" >nul
copy /y "README.md" "%STAGE%\" >nul
copy /y "README.en.md" "%STAGE%\" >nul

echo [4/5] Упаковка...
if exist "release\payload.zip" del /q "release\payload.zip"
"%PY%" -c "import shutil; shutil.make_archive(r'release/payload', 'zip', r'%STAGE%')" || (echo ОШИБКА упаковки & pause & exit /b 1)

echo [5/5] Склейка setup...
"%PY%" release\make_sfx.py || (echo ОШИБКА склейки & pause & exit /b 1)

rmdir /s /q "%STAGE%"
del /q "release\payload.zip"
echo.
echo Готово: %OUT%
dir /b release
pause
