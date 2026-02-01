#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║           🔥 KHATARNAK SERVER MONITOR - AUTO INSTALLER 🔥                    ║
║                     One-Click Installation Script                             ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import subprocess
import sys
import os
import time
import socket
import platform

# Colors for terminal
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    ORANGE = '\033[38;5;208m'

def print_banner():
    banner = f"""
{Colors.ORANGE}╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║   ██╗  ██╗██╗  ██╗ █████╗ ████████╗ █████╗ ██████╗ ███╗   ██╗ █████╗ ██╗  ██╗║
║   ██║ ██╔╝██║  ██║██╔══██╗╚══██╔══╝██╔══██╗██╔══██╗████╗  ██║██╔══██╗██║ ██╔╝║
║   █████╔╝ ███████║███████║   ██║   ███████║██████╔╝██╔██╗ ██║███████║█████╔╝ ║
║   ██╔═██╗ ██╔══██║██╔══██║   ██║   ██╔══██║██╔══██╗██║╚██╗██║██╔══██║██╔═██╗ ║
║   ██║  ██╗██║  ██║██║  ██║   ██║   ██║  ██║██║  ██║██║ ╚████║██║  ██║██║  ██╗║
║   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝  ╚═╝║
║                                                                              ║
║                    🔥 SERVER MONITOR v2.0 - AUTO INSTALLER 🔥                ║
║                         Real-Time System Monitoring                          ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝{Colors.ENDC}
    """
    print(banner)

def print_step(step, message):
    print(f"\n{Colors.ORANGE}[{step}]{Colors.ENDC} {Colors.BOLD}{message}{Colors.ENDC}")

def print_success(message):
    print(f"  {Colors.GREEN}✓{Colors.ENDC} {message}")

def print_error(message):
    print(f"  {Colors.RED}✗{Colors.ENDC} {message}")

def print_info(message):
    print(f"  {Colors.CYAN}ℹ{Colors.ENDC} {message}")

def print_warning(message):
    print(f"  {Colors.YELLOW}⚠{Colors.ENDC} {message}")

def run_command(command, shell=True):
    """Run a command and return success status"""
    try:
        result = subprocess.run(command, shell=shell, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def check_python_version():
    """Check if Python version is 3.7+"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        return True
    return False

def get_local_ip():
    """Get local IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def install_requirements():
    """Install required packages"""
    print_step("2/5", "Installing required packages...")
    
    requirements = [
        "flask==3.0.0",
        "flask-socketio==5.3.6",
        "psutil==5.9.7",
        "gevent==23.9.1",
        "gevent-websocket==0.10.1",
        "requests==2.31.0",
        "py-cpuinfo==9.0.0"
    ]
    
    for package in requirements:
        print_info(f"Installing {package}...")
        success, stdout, stderr = run_command(f"{sys.executable} -m pip install {package} --quiet")
        if success:
            print_success(f"Installed {package}")
        else:
            print_warning(f"Issue with {package}, trying anyway...")
    
    return True

def create_start_script():
    """Create startup script"""
    print_step("3/5", "Creating startup scripts...")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Windows batch file
    if platform.system() == "Windows":
        bat_content = f'''@echo off
title Khatarnak Server Monitor
cd /d "{script_dir}"
echo Starting Khatarnak Server Monitor...
python app.py
pause
'''
        with open(os.path.join(script_dir, "start_monitor.bat"), "w") as f:
            f.write(bat_content)
        print_success("Created start_monitor.bat")
    
    # Unix shell script
    sh_content = f'''#!/bin/bash
cd "{script_dir}"
echo "Starting Khatarnak Server Monitor..."
python3 app.py
'''
    with open(os.path.join(script_dir, "start_monitor.sh"), "w") as f:
        f.write(sh_content)
    
    # Make executable on Unix
    if platform.system() != "Windows":
        os.chmod(os.path.join(script_dir, "start_monitor.sh"), 0o755)
    
    print_success("Created start_monitor.sh")
    return True

def create_systemd_service():
    """Create systemd service file for Linux"""
    if platform.system() != "Linux":
        return True
    
    print_step("4/5", "Creating systemd service (Linux)...")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    python_path = sys.executable
    
    service_content = f'''[Unit]
Description=Khatarnak Server Monitor
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={script_dir}
ExecStart={python_path} {os.path.join(script_dir, "app.py")}
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
'''
    
    service_path = "/etc/systemd/system/khatarnak-monitor.service"
    
    try:
        with open(os.path.join(script_dir, "khatarnak-monitor.service"), "w") as f:
            f.write(service_content)
        print_success("Created khatarnak-monitor.service")
        print_info(f"To enable as system service, run:")
        print_info(f"  sudo cp khatarnak-monitor.service /etc/systemd/system/")
        print_info(f"  sudo systemctl enable khatarnak-monitor")
        print_info(f"  sudo systemctl start khatarnak-monitor")
    except Exception as e:
        print_warning(f"Could not create service file: {e}")
    
    return True

def display_final_info():
    """Display installation complete info"""
    local_ip = get_local_ip()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    print(f"""
{Colors.GREEN}╔══════════════════════════════════════════════════════════════════════════════╗
║                     🎉 INSTALLATION COMPLETE! 🎉                              ║
╚══════════════════════════════════════════════════════════════════════════════╝{Colors.ENDC}

{Colors.ORANGE}╔══════════════════════════════════════════════════════════════════════════════╗
║                          📋 ACCESS INFORMATION                                ║
╠══════════════════════════════════════════════════════════════════════════════╣{Colors.ENDC}
{Colors.CYAN}║{Colors.ENDC}  Local Access:      {Colors.GREEN}http://localhost:5000{Colors.ENDC}
{Colors.CYAN}║{Colors.ENDC}  Network Access:    {Colors.GREEN}http://{local_ip}:5000{Colors.ENDC}
{Colors.CYAN}║{Colors.ENDC}  Installation Dir:  {Colors.YELLOW}{script_dir}{Colors.ENDC}
{Colors.ORANGE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.ENDC}

{Colors.ORANGE}╔══════════════════════════════════════════════════════════════════════════════╗
║                           🚀 HOW TO START                                    ║
╠══════════════════════════════════════════════════════════════════════════════╣{Colors.ENDC}
{Colors.CYAN}║{Colors.ENDC}  Option 1: {Colors.YELLOW}python app.py{Colors.ENDC}
{Colors.CYAN}║{Colors.ENDC}  Option 2: {Colors.YELLOW}start_monitor.bat{Colors.ENDC} (Windows)
{Colors.CYAN}║{Colors.ENDC}  Option 3: {Colors.YELLOW}./start_monitor.sh{Colors.ENDC} (Linux/Mac)
{Colors.ORANGE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.ENDC}

{Colors.ORANGE}╔══════════════════════════════════════════════════════════════════════════════╗
║                          🔥 FEATURES INCLUDED                                ║
╠══════════════════════════════════════════════════════════════════════════════╣{Colors.ENDC}
{Colors.CYAN}║{Colors.ENDC}  ✓ Real-Time CPU Monitoring (Per Core)
{Colors.CYAN}║{Colors.ENDC}  ✓ Memory (RAM) Usage with Categories
{Colors.CYAN}║{Colors.ENDC}  ✓ Disk Storage & I/O Statistics
{Colors.CYAN}║{Colors.ENDC}  ✓ Network Traffic Monitoring
{Colors.CYAN}║{Colors.ENDC}  ✓ System Health Score
{Colors.CYAN}║{Colors.ENDC}  ✓ Server Location & IP Info
{Colors.CYAN}║{Colors.ENDC}  ✓ Live Real-Time Graphs
{Colors.CYAN}║{Colors.ENDC}  ✓ Process Monitoring
{Colors.CYAN}║{Colors.ENDC}  ✓ Blinking Status Indicators
{Colors.CYAN}║{Colors.ENDC}  ✓ Premium Orange Theme Dashboard
{Colors.ORANGE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.ENDC}
""")

def start_server():
    """Ask user if they want to start server now"""
    print(f"\n{Colors.YELLOW}Do you want to start the server now? (y/n): {Colors.ENDC}", end="")
    try:
        response = input().strip().lower()
        if response in ['y', 'yes']:
            print_step("5/5", "Starting server...")
            script_dir = os.path.dirname(os.path.abspath(__file__))
            os.chdir(script_dir)
            
            print(f"""
{Colors.GREEN}╔══════════════════════════════════════════════════════════════════════════════╗
║                    🔥 SERVER STARTING... 🔥                                   ║
║                                                                              ║
║   Open your browser and go to: http://localhost:5000                         ║
║   Press Ctrl+C to stop the server                                            ║
╚══════════════════════════════════════════════════════════════════════════════╝{Colors.ENDC}
""")
            time.sleep(2)
            
            # Import and run the app
            from app import app, socketio, background_metrics
            import threading
            
            thread = threading.Thread(target=background_metrics, daemon=True)
            thread.start()
            
            socketio.run(app, host='0.0.0.0', port=5000, debug=False)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Installation complete. Run 'python app.py' to start the server.{Colors.ENDC}")
    except Exception as e:
        print_error(f"Could not start automatically: {e}")
        print_info("Run 'python app.py' manually to start the server.")

def main():
    print_banner()
    
    print_step("1/5", "Checking system requirements...")
    
    # Check Python version
    if check_python_version():
        print_success(f"Python {sys.version.split()[0]} detected")
    else:
        print_error("Python 3.7+ required!")
        sys.exit(1)
    
    # Check OS
    os_name = platform.system()
    print_success(f"Operating System: {os_name}")
    
    # Install requirements
    install_requirements()
    
    # Create start scripts
    create_start_script()
    
    # Create systemd service (Linux only)
    create_systemd_service()
    
    # Display final info
    display_final_info()
    
    # Offer to start server
    start_server()

if __name__ == "__main__":
    main()
