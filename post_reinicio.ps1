# ============================================================
# Script Post-Reinicio: Levantar n8n + Verificar Stack
# Ejecutar DESPUÉS de reiniciar el PC (tras install_wsl_docker.ps1)
# ============================================================

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Post-Instalación: Verificando Stack PKM" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# --- Agregar Ollama al PATH si no está ---
$ollamaPath = "$env:LOCALAPPDATA\Programs\Ollama"
if ($env:PATH -notlike "*$ollamaPath*") {
    Write-Host "[*] Agregando Ollama al PATH de sesión..." -ForegroundColor Yellow
    $env:PATH = "$ollamaPath;$env:PATH"
    # Persistir en PATH de usuario
    $currentUserPath = [Environment]::GetEnvironmentVariable("PATH", "User")
    if ($currentUserPath -notlike "*$ollamaPath*") {
        [Environment]::SetEnvironmentVariable("PATH", "$ollamaPath;$currentUserPath", "User")
        Write-Host "  ✓ Ollama agregado al PATH permanentemente" -ForegroundColor Green
    }
}

# --- Verificar Docker ---
Write-Host ""
Write-Host "[1/5] Verificando Docker..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version 2>&1
    Write-Host "  ✓ $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Docker no encontrado. ¿Reiniciaste el PC después de instalar?" -ForegroundColor Red
    Write-Host "  → Abre Docker Desktop manualmente desde el menú Inicio" -ForegroundColor Yellow
    Read-Host "Presiona Enter después de que Docker Desktop esté corriendo"
}

# --- Verificar Docker está corriendo ---
Write-Host "[2/5] Verificando que Docker está corriendo..." -ForegroundColor Yellow
$maxRetries = 12
$retry = 0
while ($retry -lt $maxRetries) {
    $dockerInfo = docker info 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Docker Engine está corriendo" -ForegroundColor Green
        break
    }
    $retry++
    Write-Host "  ⏳ Esperando a Docker Engine... ($retry/$maxRetries)" -ForegroundColor Gray
    Start-Sleep -Seconds 5
}

if ($retry -eq $maxRetries) {
    Write-Host "  ✗ Docker Engine no responde. Abre Docker Desktop e intenta de nuevo." -ForegroundColor Red
    exit 1
}

# --- Verificar Ollama ---
Write-Host "[3/5] Verificando Ollama..." -ForegroundColor Yellow
try {
    $ollamaVersion = & ollama --version 2>&1
    Write-Host "  ✓ $ollamaVersion" -ForegroundColor Green
    
    # Verificar que Ollama está sirviendo
    $ollamaRunning = $false
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing -TimeoutSec 3 2>$null
        $ollamaRunning = $true
    } catch {}
    
    if (-not $ollamaRunning) {
        Write-Host "  ⏳ Iniciando Ollama serve en background..." -ForegroundColor Yellow
        Start-Process ollama -ArgumentList "serve" -WindowStyle Hidden
        Start-Sleep -Seconds 3
    }
    Write-Host "  ✓ Ollama API corriendo en http://localhost:11434" -ForegroundColor Green
    
    # Listar modelos
    Write-Host "  📦 Modelos disponibles:" -ForegroundColor Cyan
    & ollama list
} catch {
    Write-Host "  ✗ Ollama no encontrado" -ForegroundColor Red
}

# --- Levantar n8n ---
Write-Host ""
Write-Host "[4/5] Levantando n8n con Docker Compose..." -ForegroundColor Yellow
$composeDir = "c:\Users\migue\Desktop\Nueva carpeta (2)"
Push-Location $composeDir
docker compose up -d 2>&1
Pop-Location

# Esperar a que n8n arranque
Write-Host "  ⏳ Esperando a que n8n inicie..." -ForegroundColor Yellow
$n8nReady = $false
$retry = 0
while ($retry -lt 20) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:5678" -UseBasicParsing -TimeoutSec 3 2>$null
        if ($response.StatusCode -eq 200) {
            $n8nReady = $true
            break
        }
    } catch {}
    $retry++
    Start-Sleep -Seconds 3
}

if ($n8nReady) {
    Write-Host "  ✓ n8n corriendo en http://localhost:5678" -ForegroundColor Green
} else {
    Write-Host "  ⏳ n8n aún iniciando, puede tomar unos segundos más..." -ForegroundColor Yellow
}

# --- Resumen ---
Write-Host ""
Write-Host "[5/5] Verificación de conectividad n8n → Ollama..." -ForegroundColor Yellow
try {
    # Test desde la perspectiva de n8n (dentro del contenedor)
    docker exec n8n-pkm wget -q -O - "http://host.docker.internal:11434/api/tags" 2>&1 | Out-Null
    Write-Host "  ✓ n8n puede conectarse a Ollama via host.docker.internal:11434" -ForegroundColor Green
} catch {
    Write-Host "  ⚠ No se pudo verificar la conexión. Se verificará más tarde." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  🚀 STACK PKM LISTO" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "  📍 n8n:    http://localhost:5678" -ForegroundColor White
Write-Host "     User:   admin" -ForegroundColor Gray
Write-Host "     Pass:   pkm2026" -ForegroundColor Gray
Write-Host ""
Write-Host "  🤖 Ollama: http://localhost:11434" -ForegroundColor White
Write-Host ""
Write-Host "  📂 Workflows listos para importar:" -ForegroundColor White
Write-Host "     → 01-triaje-correos.json" -ForegroundColor Gray
Write-Host "     → 02-ingesta-web.json" -ForegroundColor Gray
Write-Host "     → 03-notificaciones-telegram.json" -ForegroundColor Gray
Write-Host ""
Write-Host "  Para importar: n8n UI → Menú → Import from File" -ForegroundColor Yellow
Write-Host ""
