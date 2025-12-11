# PowerShell script for running the entire Social Media Platform project
# Updated version with Web Flask Client support

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  🚀 SocialVibe - Social Media Platform" -ForegroundColor Green
Write-Host "  Multi-Client Startup Script" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

$projectRoot = $PSScriptRoot
$pythonCmd = "python"

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
} catch {
    try {
        $pythonVersion = python3 --version 2>&1
        Write-Host "Found: $pythonVersion" -ForegroundColor Green
        $pythonCmd = "python3"
    } catch {
        Write-Host "ERROR: Python not found!" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
}

Write-Host ""

# Function to run process in new window
function Start-InNewWindow {
    param([string]$Title, [string]$Command, [string]$WorkingDirectory)
    Write-Host "Starting: $Title" -ForegroundColor Yellow
    if (-not (Test-Path $WorkingDirectory)) {
        Write-Host "ERROR: Directory not found!" -ForegroundColor Red
        return
    }
    $cmdToRun = "cd '$WorkingDirectory'; $Command"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $cmdToRun
    Start-Sleep -Seconds 2
}

# Show menu
Write-Host "Select components to run:" -ForegroundColor Cyan
Write-Host ""
Write-Host "  1. 🖥️  C++ Server only" -ForegroundColor Yellow
Write-Host "  2. 🖥️  Server + Desktop Client (PyQt6)" -ForegroundColor Yellow
Write-Host "  3. 🌐 Server + Web Client (Flask)" -ForegroundColor Yellow
Write-Host "  4. 🌐 All components (Server + Desktop + Web)" -ForegroundColor Yellow
Write-Host "  5. ❌ Exit" -ForegroundColor Yellow
Write-Host ""
$choice = Read-Host "Your choice (1-5)"

switch ($choice) {
    "1" {
        $serverPath = Join-Path $projectRoot "server_cpp\build\server.exe"
        if ((Test-Path $serverPath) -or (Test-Path (Join-Path $projectRoot "server_cpp\build\Release\server.exe"))) {
            if (Test-Path $serverPath) {
                Start-InNewWindow "C++ Server" ".\build\server.exe" (Join-Path $projectRoot "server_cpp")
            } else {
                Start-InNewWindow "C++ Server" ".\build\Release\server.exe" (Join-Path $projectRoot "server_cpp")
            }
        } else {
            Write-Host "ERROR: Server not found!" -ForegroundColor Red
        }
    }
    "2" {
        $serverPath = Join-Path $projectRoot "server_cpp\build\server.exe"
        if (Test-Path $serverPath) {
            Start-InNewWindow "C++ Server" ".\build\server.exe" (Join-Path $projectRoot "server_cpp")
        } elseif (Test-Path (Join-Path $projectRoot "server_cpp\build\Release\server.exe")) {
            Start-InNewWindow "C++ Server" ".\build\Release\server.exe" (Join-Path $projectRoot "server_cpp")
        }
        Start-Sleep -Seconds 3
        Start-InNewWindow "Desktop Client" "$pythonCmd main.py" (Join-Path $projectRoot "desktop_client_py")
    }
    "3" {
        $serverPath = Join-Path $projectRoot "server_cpp\build\server.exe"
        if (Test-Path $serverPath) {
            Start-InNewWindow "C++ Server" ".\build\server.exe" (Join-Path $projectRoot "server_cpp")
        } elseif (Test-Path (Join-Path $projectRoot "server_cpp\build\Release\server.exe")) {
            Start-InNewWindow "C++ Server" ".\build\Release\server.exe" (Join-Path $projectRoot "server_cpp")
        }
        Start-Sleep -Seconds 3
        
        # Check and install Flask dependencies if needed
        $webFlaskPath = Join-Path $projectRoot "web_flask"
        Write-Host "Checking Flask dependencies..." -ForegroundColor Yellow
        $flaskCheck = & $pythonCmd -c "import flask; import flask_session; import requests" 2>&1
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Installing Flask dependencies..." -ForegroundColor Yellow
            & $pythonCmd -m pip install -r (Join-Path $webFlaskPath "requirements.txt") | Out-Null
        }
        
        Start-InNewWindow "Web Client (Flask)" "$pythonCmd app.py" $webFlaskPath
        Write-Host ""
        Write-Host "✓ Web Client starting..." -ForegroundColor Green
        Write-Host "Open browser: http://127.0.0.1:5000" -ForegroundColor Cyan
    }
    "4" {
        Write-Host ""
        Write-Host "Starting all components..." -ForegroundColor Yellow
        Write-Host ""
        
        # Start C++ Server
        $serverPath = Join-Path $projectRoot "server_cpp\build\server.exe"
        if (Test-Path $serverPath) {
            Start-InNewWindow "C++ Server" ".\build\server.exe" (Join-Path $projectRoot "server_cpp")
        } elseif (Test-Path (Join-Path $projectRoot "server_cpp\build\Release\server.exe")) {
            Start-InNewWindow "C++ Server" ".\build\Release\server.exe" (Join-Path $projectRoot "server_cpp")
        } else {
            Write-Host "ERROR: C++ Server executable not found!" -ForegroundColor Red
            Write-Host "Please build the server first: cd server_cpp\build && cmake --build ." -ForegroundColor Yellow
        }
        
        Start-Sleep -Seconds 3
        
        # Start Desktop Client
        Write-Host "✓ Starting Desktop Client..." -ForegroundColor Green
        Start-InNewWindow "Desktop Client (PyQt6)" "$pythonCmd main.py" (Join-Path $projectRoot "desktop_client_py")
        
        Start-Sleep -Seconds 2
        
        # Check and install Flask dependencies if needed
        $webFlaskPath = Join-Path $projectRoot "web_flask"
        Write-Host "✓ Starting Web Client..." -ForegroundColor Green
        Write-Host "Checking Flask dependencies..." -ForegroundColor Yellow
        $flaskCheck = & $pythonCmd -c "import flask; import flask_session; import requests" 2>&1
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Installing Flask dependencies..." -ForegroundColor Yellow
            & $pythonCmd -m pip install -r (Join-Path $webFlaskPath "requirements.txt") | Out-Null
        }
        
        Start-InNewWindow "Web Client (Flask)" "$pythonCmd app.py" $webFlaskPath
        
        Write-Host ""
        Write-Host "All components started! Open browser: http://127.0.0.1:5000" -ForegroundColor Cyan
    }
    "5" {
        exit 0
    }
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  ✓ Components started successfully!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Available endpoints:" -ForegroundColor Yellow
Write-Host "  • C++ API Server:        http://127.0.0.1:18080" -ForegroundColor Cyan
Write-Host "  • Web Client (Flask):    http://127.0.0.1:5000" -ForegroundColor Cyan
Write-Host "  • Desktop Client:        Running separately" -ForegroundColor Cyan
Write-Host ""
Write-Host "Open your browser and go to:" -ForegroundColor Green
Write-Host "  http://localhost:5000" -ForegroundColor White -BackgroundColor DarkBlue
Write-Host ""
Write-Host "Press any key to exit this window..." -ForegroundColor Yellow
Write-Host ""
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
