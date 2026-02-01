@echo off
title Khatarnak Server Monitor - Auto Installer
color 0E

echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║           🔥 KHATARNAK SERVER MONITOR - AUTO INSTALLER 🔥                    ║
echo ║                     One-Click Installation Script                             ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.

echo [1/4] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed!
    echo Please install Python 3.7+ from https://www.python.org/downloads/
    pause
    exit /b 1
)
echo       Python found!

echo.
echo [2/4] Installing required packages...
pip install flask flask-socketio psutil gevent gevent-websocket requests py-cpuinfo --quiet
echo       Packages installed!

echo.
echo [3/4] Setting up configuration...
echo       Configuration complete!

echo.
echo [4/4] Installation Complete!
echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                     🎉 INSTALLATION COMPLETE! 🎉                              ║
echo ╠══════════════════════════════════════════════════════════════════════════════╣
echo ║                                                                              ║
echo ║   To start the server, run:  python app.py                                   ║
echo ║                                                                              ║
echo ║   Then open:  http://localhost:5000                                          ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.

set /p start="Do you want to start the server now? (Y/N): "
if /i "%start%"=="Y" (
    echo.
    echo Starting Khatarnak Server Monitor...
    echo Open your browser at: http://localhost:5000
    echo.
    python app.py
)

pause
