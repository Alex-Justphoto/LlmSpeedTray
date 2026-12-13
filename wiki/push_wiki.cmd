@echo off
rem Заливка страниц в GitHub Wiki.
rem Требует: вики уже инициализирована (создана хотя бы одна страница через браузер).
setlocal
cd /d "%~dp0.."

set WIKI_URL=https://github.com/Alex-Justphoto/LlmSpeedTray.wiki.git
set WORK=%TEMP%\llmspeedtray-wiki

echo [1/3] Проверка, что вики существует...
git ls-remote "%WIKI_URL%" >nul 2>&1
if errorlevel 1 (
    echo.
    echo   Вики ещё не создана.
    echo   Откройте https://github.com/Alex-Justphoto/LlmSpeedTray/wiki
    echo   и нажмите "Create the first page", сохраните любую страницу.
    echo   Потом запустите этот файл снова.
    pause & exit /b 1
)

echo [2/3] Клонирование вики...
if exist "%WORK%" rmdir /s /q "%WORK%"
git clone "%WIKI_URL%" "%WORK%" || (echo ОШИБКА клонирования & pause & exit /b 1)

echo [3/3] Копирование страниц...
copy /y "wiki\*.md" "%WORK%\" >nul || (echo ОШИБКА копирования & pause & exit /b 1)

cd /d "%WORK%"
git add -A
git -c user.name="Alexey Kleymenov" -c user.email="alexsheady@gmail.com" ^
    commit -m "Страницы вики: установка, значок, настройки, языки, проблемы"
git push origin master 2>nul || git push origin main

cd /d "%~dp0.."
rmdir /s /q "%WORK%"

echo.
echo Готово: https://github.com/Alex-Justphoto/LlmSpeedTray/wiki
pause
