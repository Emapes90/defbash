# 🔥 KHATARNAK Server Monitor v2.0

> **Real-Time System Monitoring Dashboard for DevOps**

![Premium Orange Theme](https://img.shields.io/badge/Theme-Premium%20Orange-FF6B00)
![Real-Time](https://img.shields.io/badge/Updates-Real--Time-00D26A)
![Python](https://img.shields.io/badge/Python-3.7+-blue)

## 🚀 Features

### Real-Time Monitoring
- **CPU Usage** - Per-core monitoring with live graphs
- **Memory (RAM)** - Detailed breakdown (used, available, cached, buffers)
- **Swap Memory** - Complete swap statistics
- **Disk Storage** - All partitions with usage stats
- **Network I/O** - Upload/Download speeds and totals

### System Information
- Operating System details
- CPU specifications (name, cores, frequency)
- Server location (IP, country, city, ISP)
- System uptime and boot time

### DevOps Dashboard
- 🟢 **Health Score** - Overall system health rating
- 📊 **Live Graphs** - Real-time CPU, Memory, Network charts
- 💡 **Blinking Indicators** - Status lights for quick monitoring
- 📋 **Process List** - Top processes by CPU/Memory
- 🎨 **Premium Theme** - Creamy white background with orange accents

## 📦 Quick Installation

### Windows
```batch
# Run the installer
install.bat
```

### Linux/Mac
```bash
# Make installer executable
chmod +x install.sh

# Run installer
./install.sh
```

### Manual Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

## 🌐 Access Dashboard

After starting the server:

| Access Type | URL |
|------------|-----|
| Local | http://localhost:5000 |
| Network | http://YOUR_IP:5000 |

## 📂 Project Structure

```
server-monitor/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── install.py          # Python auto-installer
├── install.bat         # Windows installer
├── install.sh          # Linux/Mac installer
├── templates/
│   └── dashboard.html  # Dashboard UI
└── README.md           # This file
```

## 🎨 Dashboard Features

### Health Monitoring
- Overall health score (0-100)
- Color-coded indicators (Green/Yellow/Red)
- Automatic status updates

### Real-Time Graphs
- CPU & Memory combined chart
- Network traffic chart
- 30-second rolling window
- Smooth animations

### CPU Cores Display
- Individual core usage
- Visual activity indicators
- Color changes based on load

### Process Monitoring
- Top 10 processes by CPU
- PID, Name, CPU%, Memory%, Status
- Real-time updates

## ⚙️ API Endpoints

| Endpoint | Description |
|----------|-------------|
| `/api/system` | System information |
| `/api/location` | Server location |
| `/api/memory` | Memory statistics |
| `/api/disk` | Disk information |
| `/api/network` | Network stats |
| `/api/processes` | Process list |
| `/api/health` | Health status |
| `/api/all` | All data combined |

## 🔧 Configuration

### Change Port
Edit `app.py`:
```python
socketio.run(app, host='0.0.0.0', port=YOUR_PORT)
```

### Run as Service (Linux)
```bash
# Copy service file
sudo cp khatarnak-monitor.service /etc/systemd/system/

# Enable service
sudo systemctl enable khatarnak-monitor

# Start service
sudo systemctl start khatarnak-monitor

# Check status
sudo systemctl status khatarnak-monitor
```

## 🛡️ Requirements

- Python 3.7+
- Flask 3.0+
- Flask-SocketIO
- psutil
- gevent
- py-cpuinfo

## 📸 Screenshots

### Dashboard Overview
- Premium creamy white background
- Orange accent theme
- Blinking status indicators
- Real-time graphs

### Features
- Live CPU cores visualization
- Memory breakdown display
- Disk partition info
- Network activity meters

## 🤝 For DevOps

This monitor is perfect for:
- Server health monitoring
- Resource usage tracking
- Performance analysis
- Capacity planning
- Real-time alerts visualization

## 📝 License

MIT License - Free to use and modify

---

Made with ❤️ for DevOps Engineers

**🔥 KHATARNAK Server Monitor - Because Your Server Deserves the Best!**
