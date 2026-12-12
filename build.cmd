@echo off
rem Пересборка exe. Запускать только по необходимости (после правок кода).
rem Перед сборкой закрывает работающий экземпляр.
setlocal
cd /d "%~dp0"

echo Закрываю работающий экземпляр...
taskkill /F /IM LlmSpeedTray.exe >nul 2>&1
timeout /t 1 >nul

echo Сборка...
"C:\Python315\python.exe" -m PyInstaller --noconfirm --onefile --noconsole ^
  --name LlmSpeedTray --icon app.ico --add-data "app.ico;." ^
  --add-data "locales;locales" ^
  --version-file version_info.txt ^
  --distpath . --workpath build --specpath . llmspeed_tray.py

if errorlevel 1 (
    echo.
    echo СБОРКА НЕ УДАЛАСЬ
    pause
    exit /b 1
)

rmdir /s /q build 2>nul
del /q LlmSpeedTray.spec 2>nul
echo.
echo Готово: LlmSpeedTray.exe
