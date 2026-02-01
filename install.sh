#!/bin/bash

# Colors
ORANGE='\033[38;5;208m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color
BOLD='\033[1m'

print_banner() {
    echo -e "${ORANGE}"
    cat << "EOF"
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║   ██╗  ██╗██╗  ██╗ █████╗ ████████╗ █████╗ ██████╗ ███╗   ██╗ █████╗ ██╗  ██╗║
║   ██║ ██╔╝██║  ██║██╔══██╗╚══██╔══╝██╔══██╗██╔══██╗████╗  ██║██╔══██╗██║ ██╔╝║
║   █████╔╝ ███████║███████║   ██║   ███████║██████╔╝██╔██╗ ██║███████║█████╔╝ ║
║   ██╔═██╗ ██╔══██║██╔══██║   ██║   ██╔══██║██╔══██╗██║╚██╗██║██╔══██║██╔═██╗ ║
║   ██║  ██╗██║  ██║██║  ██║   ██║   ██║  ██║██║  ██║██║ ╚████║██║  ██║██║  ██╗║
║   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝  ╚═╝║
║                                                                              ║
║                    🔥 SERVER MONITOR - AUTO INSTALLER 🔥                      ║
║                         Real-Time System Monitoring                          ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}"
}

print_step() {
    echo -e "\n${ORANGE}[$1]${NC} ${BOLD}$2${NC}"
}

print_success() {
    echo -e "  ${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "  ${RED}✗${NC} $1"
}

print_info() {
    echo -e "  ${CYAN}ℹ${NC} $1"
}

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

print_banner

print_step "1/5" "Checking system requirements..."

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_success "Python $PYTHON_VERSION detected"
else
    print_error "Python 3 is not installed!"
    echo "Please install Python 3.7+ first"
    exit 1
fi

# Check pip
if command -v pip3 &> /dev/null; then
    print_success "pip3 found"
else
    print_info "Installing pip..."
    sudo apt-get install python3-pip -y || sudo yum install python3-pip -y
fi

print_step "2/5" "Installing required packages..."

pip3 install flask flask-socketio psutil gevent gevent-websocket requests py-cpuinfo --quiet --user

print_success "All packages installed"

print_step "3/5" "Creating startup scripts..."

# Create start script
cat > "$SCRIPT_DIR/start_monitor.sh" << 'STARTSCRIPT'
#!/bin/bash
cd "$(dirname "$0")"
echo "🔥 Starting Khatarnak Server Monitor..."
python3 app.py
STARTSCRIPT

chmod +x "$SCRIPT_DIR/start_monitor.sh"
print_success "Created start_monitor.sh"

print_step "4/5" "Creating systemd service..."

# Create systemd service file
cat > "$SCRIPT_DIR/khatarnak-monitor.service" << EOF
[Unit]
Description=Khatarnak Server Monitor
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$SCRIPT_DIR
ExecStart=$(which python3) $SCRIPT_DIR/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

print_success "Created khatarnak-monitor.service"
print_info "To enable as system service:"
print_info "  sudo cp khatarnak-monitor.service /etc/systemd/system/"
print_info "  sudo systemctl enable khatarnak-monitor"
print_info "  sudo systemctl start khatarnak-monitor"

# Get local IP
LOCAL_IP=$(hostname -I | awk '{print $1}')
if [ -z "$LOCAL_IP" ]; then
    LOCAL_IP="127.0.0.1"
fi

print_step "5/5" "Installation Complete!"

echo -e "
${GREEN}╔══════════════════════════════════════════════════════════════════════════════╗
║                     🎉 INSTALLATION COMPLETE! 🎉                              ║
╚══════════════════════════════════════════════════════════════════════════════╝${NC}

${ORANGE}╔══════════════════════════════════════════════════════════════════════════════╗
║                          📋 ACCESS INFORMATION                                ║
╠══════════════════════════════════════════════════════════════════════════════╣${NC}
${CYAN}║${NC}  Local Access:      ${GREEN}http://localhost:5000${NC}
${CYAN}║${NC}  Network Access:    ${GREEN}http://$LOCAL_IP:5000${NC}
${CYAN}║${NC}  Installation Dir:  ${YELLOW}$SCRIPT_DIR${NC}
${ORANGE}╚══════════════════════════════════════════════════════════════════════════════╝${NC}

${ORANGE}╔══════════════════════════════════════════════════════════════════════════════╗
║                           🚀 HOW TO START                                    ║
╠══════════════════════════════════════════════════════════════════════════════╣${NC}
${CYAN}║${NC}  Option 1: ${YELLOW}python3 app.py${NC}
${CYAN}║${NC}  Option 2: ${YELLOW}./start_monitor.sh${NC}
${CYAN}║${NC}  Option 3: ${YELLOW}sudo systemctl start khatarnak-monitor${NC}
${ORANGE}╚══════════════════════════════════════════════════════════════════════════════╝${NC}
"

read -p "Do you want to start the server now? (y/n): " START_NOW
if [[ "$START_NOW" =~ ^[Yy]$ ]]; then
    echo -e "
${GREEN}╔══════════════════════════════════════════════════════════════════════════════╗
║                    🔥 SERVER STARTING... 🔥                                   ║
║                                                                              ║
║   Open your browser and go to: http://localhost:5000                         ║
║   Press Ctrl+C to stop the server                                            ║
╚══════════════════════════════════════════════════════════════════════════════╝${NC}
"
    cd "$SCRIPT_DIR"
    python3 app.py
fi
