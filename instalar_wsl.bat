@echo off
:: Auto-elevate to admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Solicitando permisos de administrador...
    powershell -Command "Start-Process cmd -ArgumentList '/c \"%~f0\"' -Verb RunAs"
    exit /b
)

echo.
echo =============================================
echo   INSTALANDO WSL2 (con permisos de admin)
echo =============================================
echo.

echo [1/3] Habilitando WSL...
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart

echo.
echo [2/3] Habilitando Virtual Machine Platform...
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart

echo.
echo [3/3] Instalando WSL2...
wsl --install --no-launch
wsl --set-default-version 2

echo.
echo =============================================
echo   WSL2 INSTALADO CORRECTAMENTE
echo =============================================
echo.
echo IMPORTANTE: Reinicia tu PC para completar.
echo Despues del reinicio, ejecuta post_reinicio.ps1
echo.
pause
