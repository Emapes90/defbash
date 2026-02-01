#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    🔥 KHATARNAK SERVER MONITOR 🔥                            ║
║                     Real-Time System Monitoring                               ║
║                        Premium DevOps Dashboard                               ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import psutil
import platform
import socket
import time
import threading
import json
import os
import requests
from datetime import datetime
import cpuinfo

app = Flask(__name__)
app.config['SECRET_KEY'] = 'khatarnak-server-monitor-2024'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='gevent')

# Global data store for history
metrics_history = {
    'cpu': [],
    'ram': [],
    'disk': [],
    'network_sent': [],
    'network_recv': [],
    'timestamps': []
}
MAX_HISTORY = 60  # Keep 60 data points

def get_size(bytes_val):
    """Convert bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_val < 1024:
            return f"{bytes_val:.2f} {unit}"
        bytes_val /= 1024
    return f"{bytes_val:.2f} PB"

def get_location_info():
    """Get VPS/Server location information"""
    try:
        response = requests.get('http://ip-api.com/json/', timeout=5)
        data = response.json()
        return {
            'ip': data.get('query', 'N/A'),
            'country': data.get('country', 'N/A'),
            'region': data.get('regionName', 'N/A'),
            'city': data.get('city', 'N/A'),
            'isp': data.get('isp', 'N/A'),
            'timezone': data.get('timezone', 'N/A'),
            'lat': data.get('lat', 0),
            'lon': data.get('lon', 0)
        }
    except:
        return {
            'ip': 'N/A',
            'country': 'N/A',
            'region': 'N/A',
            'city': 'N/A',
            'isp': 'N/A',
            'timezone': 'N/A',
            'lat': 0,
            'lon': 0
        }

def get_system_info():
    """Get complete system information"""
    uname = platform.uname()
    cpu_info = cpuinfo.get_cpu_info()
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot_time
    
    return {
        'os': {
            'system': uname.system,
            'release': uname.release,
            'version': uname.version,
            'machine': uname.machine,
            'hostname': uname.node,
            'processor': uname.processor
        },
        'cpu': {
            'name': cpu_info.get('brand_raw', 'Unknown'),
            'arch': cpu_info.get('arch', 'Unknown'),
            'bits': cpu_info.get('bits', 'Unknown'),
            'cores_physical': psutil.cpu_count(logical=False),
            'cores_logical': psutil.cpu_count(logical=True),
            'frequency_max': psutil.cpu_freq().max if psutil.cpu_freq() else 0,
            'frequency_min': psutil.cpu_freq().min if psutil.cpu_freq() else 0,
            'frequency_current': psutil.cpu_freq().current if psutil.cpu_freq() else 0
        },
        'boot_time': boot_time.strftime("%Y-%m-%d %H:%M:%S"),
        'uptime': str(uptime).split('.')[0],
        'python_version': platform.python_version()
    }

def get_memory_info():
    """Get detailed memory information"""
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    
    return {
        'ram': {
            'total': mem.total,
            'total_hr': get_size(mem.total),
            'available': mem.available,
            'available_hr': get_size(mem.available),
            'used': mem.used,
            'used_hr': get_size(mem.used),
            'percent': mem.percent,
            'free': mem.free,
            'free_hr': get_size(mem.free),
            'cached': getattr(mem, 'cached', 0),
            'cached_hr': get_size(getattr(mem, 'cached', 0)),
            'buffers': getattr(mem, 'buffers', 0),
            'buffers_hr': get_size(getattr(mem, 'buffers', 0))
        },
        'swap': {
            'total': swap.total,
            'total_hr': get_size(swap.total),
            'used': swap.used,
            'used_hr': get_size(swap.used),
            'free': swap.free,
            'free_hr': get_size(swap.free),
            'percent': swap.percent
        }
    }

def get_disk_info():
    """Get disk partition and usage information"""
    partitions = []
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            partitions.append({
                'device': partition.device,
                'mountpoint': partition.mountpoint,
                'fstype': partition.fstype,
                'total': usage.total,
                'total_hr': get_size(usage.total),
                'used': usage.used,
                'used_hr': get_size(usage.used),
                'free': usage.free,
                'free_hr': get_size(usage.free),
                'percent': usage.percent
            })
        except:
            continue
    
    # Disk I/O
    disk_io = psutil.disk_io_counters()
    io_stats = {
        'read_bytes': disk_io.read_bytes if disk_io else 0,
        'read_bytes_hr': get_size(disk_io.read_bytes) if disk_io else '0 B',
        'write_bytes': disk_io.write_bytes if disk_io else 0,
        'write_bytes_hr': get_size(disk_io.write_bytes) if disk_io else '0 B',
        'read_count': disk_io.read_count if disk_io else 0,
        'write_count': disk_io.write_count if disk_io else 0
    }
    
    return {'partitions': partitions, 'io': io_stats}

def get_network_info():
    """Get network information"""
    net_io = psutil.net_io_counters()
    interfaces = []
    
    for interface, addrs in psutil.net_if_addrs().items():
        for addr in addrs:
            if addr.family == socket.AF_INET:
                interfaces.append({
                    'name': interface,
                    'ip': addr.address,
                    'netmask': addr.netmask
                })
    
    return {
        'io': {
            'bytes_sent': net_io.bytes_sent,
            'bytes_sent_hr': get_size(net_io.bytes_sent),
            'bytes_recv': net_io.bytes_recv,
            'bytes_recv_hr': get_size(net_io.bytes_recv),
            'packets_sent': net_io.packets_sent,
            'packets_recv': net_io.packets_recv,
            'errin': net_io.errin,
            'errout': net_io.errout,
            'dropin': net_io.dropin,
            'dropout': net_io.dropout
        },
        'interfaces': interfaces
    }

def get_process_info():
    """Get top processes by CPU and Memory"""
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
        try:
            processes.append(proc.info)
        except:
            continue
    
    # Sort by CPU usage
    top_cpu = sorted(processes, key=lambda x: x['cpu_percent'] or 0, reverse=True)[:10]
    # Sort by Memory usage
    top_memory = sorted(processes, key=lambda x: x['memory_percent'] or 0, reverse=True)[:10]
    
    return {
        'top_cpu': top_cpu,
        'top_memory': top_memory,
        'total_processes': len(processes),
        'running': len([p for p in processes if p['status'] == 'running'])
    }

def get_realtime_metrics():
    """Get real-time metrics for live updates"""
    cpu_percent = psutil.cpu_percent(interval=0)
    cpu_per_core = psutil.cpu_percent(interval=0, percpu=True)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    net = psutil.net_io_counters()
    
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    # Update history
    metrics_history['cpu'].append(cpu_percent)
    metrics_history['ram'].append(mem.percent)
    metrics_history['disk'].append(disk.percent)
    metrics_history['network_sent'].append(net.bytes_sent)
    metrics_history['network_recv'].append(net.bytes_recv)
    metrics_history['timestamps'].append(timestamp)
    
    # Keep only last MAX_HISTORY items
    for key in metrics_history:
        if len(metrics_history[key]) > MAX_HISTORY:
            metrics_history[key] = metrics_history[key][-MAX_HISTORY:]
    
    return {
        'timestamp': timestamp,
        'cpu': {
            'percent': cpu_percent,
            'per_core': cpu_per_core,
            'frequency': psutil.cpu_freq().current if psutil.cpu_freq() else 0
        },
        'memory': {
            'percent': mem.percent,
            'used': get_size(mem.used),
            'available': get_size(mem.available)
        },
        'disk': {
            'percent': disk.percent,
            'used': get_size(disk.used),
            'free': get_size(disk.free)
        },
        'network': {
            'sent': get_size(net.bytes_sent),
            'recv': get_size(net.bytes_recv),
            'packets_sent': net.packets_sent,
            'packets_recv': net.packets_recv
        },
        'history': metrics_history
    }

def get_health_status():
    """Calculate overall system health"""
    cpu = psutil.cpu_percent(interval=0)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    
    # Calculate health score (lower is better)
    avg_usage = (cpu + mem + disk) / 3
    
    if avg_usage < 50:
        status = 'EXCELLENT'
        color = '#00ff00'
    elif avg_usage < 70:
        status = 'GOOD'
        color = '#ffff00'
    elif avg_usage < 85:
        status = 'WARNING'
        color = '#ff9900'
    else:
        status = 'CRITICAL'
        color = '#ff0000'
    
    return {
        'status': status,
        'color': color,
        'score': round(100 - avg_usage, 1),
        'cpu_status': 'OK' if cpu < 80 else 'HIGH',
        'mem_status': 'OK' if mem < 80 else 'HIGH',
        'disk_status': 'OK' if disk < 80 else 'HIGH'
    }

# Routes
@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/system')
def api_system():
    return jsonify(get_system_info())

@app.route('/api/location')
def api_location():
    return jsonify(get_location_info())

@app.route('/api/memory')
def api_memory():
    return jsonify(get_memory_info())

@app.route('/api/disk')
def api_disk():
    return jsonify(get_disk_info())

@app.route('/api/network')
def api_network():
    return jsonify(get_network_info())

@app.route('/api/processes')
def api_processes():
    return jsonify(get_process_info())

@app.route('/api/health')
def api_health():
    return jsonify(get_health_status())

@app.route('/api/all')
def api_all():
    return jsonify({
        'system': get_system_info(),
        'location': get_location_info(),
        'memory': get_memory_info(),
        'disk': get_disk_info(),
        'network': get_network_info(),
        'processes': get_process_info(),
        'health': get_health_status(),
        'realtime': get_realtime_metrics()
    })

# WebSocket events
@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'status': 'Connected to Khatarnak Server Monitor'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

def background_metrics():
    """Background thread to emit real-time metrics"""
    while True:
        try:
            metrics = get_realtime_metrics()
            health = get_health_status()
            processes = get_process_info()
            socketio.emit('metrics', {
                'realtime': metrics,
                'health': health,
                'processes': processes
            })
            socketio.sleep(1)  # Update every second
        except Exception as e:
            print(f"Error in background metrics: {e}")
            socketio.sleep(1)

@socketio.on('start_monitoring')
def start_monitoring():
    """Start the monitoring thread"""
    emit('monitoring_started', {'status': 'Monitoring started'})

if __name__ == '__main__':
    # Start background thread
    thread = threading.Thread(target=background_metrics, daemon=True)
    thread.start()
    
    print("""
    ╔══════════════════════════════════════════════════════════════════════════════╗
    ║                    🔥 KHATARNAK SERVER MONITOR 🔥                            ║
    ║                                                                              ║
    ║  Server running at: http://localhost:5000                                    ║
    ║  Real-time monitoring active!                                                ║
    ╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
