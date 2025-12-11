# PowerShell скрипт для встановлення всіх Python залежностей

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "  Встановлення Python залежностей" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

# Перевірка Python
Write-Host "Перевірка наявності Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Знайдено: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python не знайдено!" -ForegroundColor Red
    Write-Host "  Завантажте та встановіть Python 3.8+ з https://www.python.org/" -ForegroundColor Yellow
    exit
}

Write-Host ""

# Перевірка pip
Write-Host "Перевірка pip..." -ForegroundColor Yellow
try {
    $pipVersion = pip --version 2>&1
    Write-Host "✓ Знайдено: $pipVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ pip не знайдено!" -ForegroundColor Red
    exit
}

Write-Host ""
Write-Host "Оновлення pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip
Write-Host ""

# Встановлення залежностей для Desktop Client
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Встановлення для Desktop Client" -ForegroundColor Yellow
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

$desktopPath = Join-Path $PSScriptRoot "desktop_client_py"

if (Test-Path (Join-Path $desktopPath "requirements.txt")) {
    Write-Host "Встановлення з requirements.txt..." -ForegroundColor Yellow
    pip install -r (Join-Path $desktopPath "requirements.txt")
} else {
    Write-Host "Встановлення PyQt6 та requests..." -ForegroundColor Yellow
    pip install PyQt6 requests
}

Write-Host ""
Write-Host "✓ Desktop Client залежності встановлено!" -ForegroundColor Green
Write-Host ""

# Встановлення залежностей для Web Client
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Встановлення для Web Client" -ForegroundColor Yellow
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

$webPath = Join-Path $PSScriptRoot "web_client_py"

if (Test-Path (Join-Path $webPath "requirements.txt")) {
    Write-Host "Встановлення з requirements.txt..." -ForegroundColor Yellow
    pip install -r (Join-Path $webPath "requirements.txt")
} else {
    Write-Host "Встановлення Flask та requests..." -ForegroundColor Yellow
    pip install Flask requests
}

Write-Host ""
Write-Host "✓ Web Client залежності встановлено!" -ForegroundColor Green
Write-Host ""

# Перевірка встановлених пакетів
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Перевірка встановлених пакетів" -ForegroundColor Yellow
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

$requiredPackages = @("PyQt6", "Flask", "requests")

foreach ($package in $requiredPackages) {
    try {
        $installed = pip show $package 2>&1
        if ($installed -match "Name: $package") {
            Write-Host "✓ $package встановлено" -ForegroundColor Green
        } else {
            Write-Host "✗ $package НЕ встановлено" -ForegroundColor Red
        }
    } catch {
        Write-Host "✗ $package НЕ встановлено" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "  Встановлення завершено!" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Наступні кроки:" -ForegroundColor Yellow
Write-Host "1. Зберіть C++ сервер (див. server_cpp/README.md)" -ForegroundColor Gray
Write-Host "2. Запустіть сервер" -ForegroundColor Gray
Write-Host "3. Запустіть клієнти за допомогою start_all.ps1" -ForegroundColor Gray
Write-Host ""
