@echo off
echo ================================================
echo   INICIANDO CHROME EN MODO DEBUG (FULLSCREEN)
echo ================================================
echo.
echo Cerrando Chrome existente...
taskkill /F /IM chrome.exe 2>nul
timeout /t 2 /nobreak >nul

echo Iniciando Chrome en pantalla completa...
echo Las descargas iran a: C:\Users\pollo\Desktop\Photoboot\PHOTOSTOMADA
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --start-fullscreen --user-data-dir="%USERPROFILE%\ChromeDebug" --download-default-directory="C:\Users\pollo\Desktop\Photoboot\PHOTOSTOMADA" https://airbrush.com/camera-online/result

echo.
echo Chrome iniciado! 
echo.
echo SIGUIENTE PASO:
echo 1. Permite acceso a la camara si lo pide
echo 2. Ejecuta: python photobooth_playwright.py
echo.
pause
