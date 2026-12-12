@echo off
rem Запуск ТЕКУЩЕЙ версии из исходника (llmspeed_tray.py).
rem Правки в коде действуют сразу, пересборка exe не нужна.
rem Закрывает только свой предыдущий процесс — по running.pid, который
rem пишет сама программа. Чужие pythonw/exe не трогает.
setlocal enabledelayedexpansion
cd /d "%~dp0"

if exist "running.pid" (
    set /p OLDPID=<running.pid
    if defined OLDPID taskkill /F /PID !OLDPID! >nul 2>&1
    del /q "running.pid" >nul 2>&1
)

taskkill /F /IM LlmSpeedTray.exe >nul 2>&1

rem ждём освобождения мьютекса
ping -n 2 127.0.0.1 >nul

set PYW=
if exist "C:\Python315\pythonw.exe" set PYW=C:\Python315\pythonw.exe

if defined PYW (
    start "" "!PYW!" "llmspeed_tray.py"
    exit /b 0
)

echo Не найден pythonw.exe — укажите путь в этом файле.
pause
