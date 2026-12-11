@echo off
setlocal
chcp 65001 >nul
title 🦆 Вутька Секретар
cd /d "%~dp0"

set "PYTHON=%CD%\venv\Scripts\python.exe"

echo ========================================
echo        🦆 ВУТЬКА СЕКРЕТАР
echo ========================================
echo.

if not exist "%PYTHON%" (
    echo [X] Не знайдено: venv\Scripts\python.exe
    echo.
    echo Запустіть один раз:
    echo   py -m venv venv
    echo   venv\Scripts\python.exe -m pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

if not exist ".env" (
    echo [X] Не знайдено файл .env
    echo.
    echo Скопіюйте .env.example в .env та заповніть токени.
    pause
    exit /b 1
)

set "GEMINI_API_KEY="
set "TELEGRAM_BOT_TOKEN="
for /f "usebackq tokens=1,* delims==" %%A in (".env") do (
    if /i "%%A"=="GEMINI_API_KEY" set "GEMINI_API_KEY=%%B"
    if /i "%%A"=="TELEGRAM_BOT_TOKEN" set "TELEGRAM_BOT_TOKEN=%%B"
)

if not defined GEMINI_API_KEY (
    echo [X] У .env не задано GEMINI_API_KEY
    echo.
    pause
    exit /b 1
)

if not defined TELEGRAM_BOT_TOKEN (
    echo [X] У .env не задано TELEGRAM_BOT_TOKEN
    echo.
    pause
    exit /b 1
)

echo [OK] Налаштування перевірено
echo [..] Запуск Telegram Bot...
echo.

"%PYTHON%" telegram_bot.py
set "EXIT_CODE=%ERRORLEVEL%"

echo.
echo ========================================
if not "%EXIT_CODE%"=="0" (
    echo [X] Вутька завершилась з помилкою (код %EXIT_CODE%)
) else (
    echo [OK] Вутька завершила роботу
)
echo ========================================
echo.

if not "%EXIT_CODE%"=="0" pause
exit /b %EXIT_CODE%