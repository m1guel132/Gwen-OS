# ============================================================
# Script de Instalación: WSL2 + Docker Desktop
# Ejecutar como ADMINISTRADOR: Click derecho → Ejecutar como administrador
# ============================================================

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Instalando WSL2 + Docker Desktop" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Verificar que estamos corriendo como admin
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[ERROR] Este script necesita permisos de administrador." -ForegroundColor Red
    Write-Host "Click derecho en el archivo → 'Ejecutar con PowerShell como administrador'" -ForegroundColor Yellow
    Read-Host "Presiona Enter para salir"
    exit 1
}

# Paso 1: Habilitar WSL
Write-Host "[1/4] Habilitando Windows Subsystem for Linux..." -ForegroundColor Yellow
Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux -NoRestart -ErrorAction SilentlyContinue
Write-Host "  ✓ WSL habilitado" -ForegroundColor Green

# Paso 2: Habilitar Virtual Machine Platform
Write-Host "[2/4] Habilitando Virtual Machine Platform..." -ForegroundColor Yellow
Enable-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform -NoRestart -ErrorAction SilentlyContinue
Write-Host "  ✓ Virtual Machine Platform habilitado" -ForegroundColor Green

# Paso 3: Instalar WSL2
Write-Host "[3/4] Instalando WSL2 (Ubuntu por defecto)..." -ForegroundColor Yellow
wsl --install --no-launch
wsl --set-default-version 2
Write-Host "  ✓ WSL2 configurado" -ForegroundColor Green

# Paso 4: Instalar Docker Desktop
Write-Host "[4/4] Instalando Docker Desktop via winget..." -ForegroundColor Yellow
winget install -e --id Docker.DockerDesktop --accept-package-agreements --accept-source-agreements
Write-Host "  ✓ Docker Desktop instalado" -ForegroundColor Green

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  INSTALACIÓN COMPLETADA" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "⚠️  REINICIA TU PC para completar la configuración." -ForegroundColor Yellow
Write-Host "Después del reinicio, Docker Desktop se iniciará automáticamente." -ForegroundColor White
Write-Host ""
Read-Host "Presiona Enter para cerrar"
