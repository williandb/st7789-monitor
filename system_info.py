"""
System Information Collector for Raspberry Pi
Collects network, CPU, memory and disk information
"""
import psutil
import socket
import subprocess
import re
from datetime import datetime

def get_network_info():
    """Get network status and signal strength"""
    info = {
        'interface': None,
        'connected': False,
        'ip': 'N/A',
        'signal': 'N/A',
        'ssid': 'N/A'
    }
    
    try:
        # Check for active network interfaces
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        
        # Priority: wlan0, eth0, wlx* (USB WiFi), enp*, others
        priority_prefixes = ['wlan', 'eth', 'wlx', 'enp', 'ens', 'wlp']
        
        active_interfaces = []
        for interface in stats:
            if stats[interface].isup and interface != 'lo':
                active_interfaces.append(interface)
        
        # Sort by priority
        def interface_priority(iface):
            for idx, prefix in enumerate(priority_prefixes):
                if iface.startswith(prefix):
                    return idx
            return 999
        
        active_interfaces.sort(key=interface_priority)
        
        # Get info from first active interface
        for interface in active_interfaces:
            if interface in addrs:
                info['interface'] = interface
                info['connected'] = True
                
                # Get IP address
                for addr in addrs[interface]:
                    if addr.family == socket.AF_INET:
                        info['ip'] = addr.address
                        break
                
                # Check if wireless (wlan*, wlx*)
                is_wireless = interface.startswith('wlan') or interface.startswith('wlx') or interface.startswith('wlp')
                
                if is_wireless:
                    try:
                        # Get SSID
                        result = subprocess.run(['iwgetid', interface, '-r'], 
                                              capture_output=True, text=True, timeout=2)
                        if result.returncode == 0 and result.stdout.strip():
                            info['ssid'] = result.stdout.strip()
                        
                        # Get signal strength
                        result = subprocess.run(['iwconfig', interface], 
                                              capture_output=True, text=True, timeout=2)
                        if result.returncode == 0:
                            match = re.search(r'Signal level=(-\d+)', result.stdout)
                            if match:
                                signal_dbm = int(match.group(1))
                                # Convert to quality percentage (approximate)
                                if signal_dbm >= -50:
                                    quality = 100
                                elif signal_dbm <= -100:
                                    quality = 0
                                else:
                                    quality = 2 * (signal_dbm + 100)
                                info['signal'] = f"{quality}%"
                            else:
                                # Try alternative format
                                match = re.search(r'Link Quality=(\d+)/(\d+)', result.stdout)
                                if match:
                                    quality = int(match.group(1))
                                    max_quality = int(match.group(2))
                                    percent = int((quality / max_quality) * 100)
                                    info['signal'] = f"{percent}%"
                    except Exception:
                        info['signal'] = 'WiFi'
                        if info['ssid'] == 'N/A':
                            info['ssid'] = 'Wireless'
                else:
                    # Wired connection
                    info['signal'] = 'Wired'
                    info['ssid'] = 'Ethernet'
                
                break
    except Exception as e:
        print(f"Network info error: {e}")
    
    return info

def get_cpu_temp():
    """Get CPU temperature"""
    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            temp = float(f.read()) / 1000.0
            return f"{temp:.1f}°C"
    except Exception:
        return "N/A"

def get_memory_usage():
    """Get memory usage"""
    try:
        mem = psutil.virtual_memory()
        used_gb = mem.used / (1024**3)
        total_gb = mem.total / (1024**3)
        percent = mem.percent
        return {
            'used': f"{used_gb:.1f}GB",
            'total': f"{total_gb:.1f}GB",
            'percent': f"{percent:.0f}%"
        }
    except Exception:
        return {'used': 'N/A', 'total': 'N/A', 'percent': 'N/A'}

def get_disk_usage():
    """Get disk usage for root partition"""
    try:
        disk = psutil.disk_usage('/')
        used_gb = disk.used / (1024**3)
        total_gb = disk.total / (1024**3)
        percent = disk.percent
        return {
            'used': f"{used_gb:.1f}GB",
            'total': f"{total_gb:.1f}GB",
            'percent': f"{percent:.0f}%"
        }
    except Exception:
        return {'used': 'N/A', 'total': 'N/A', 'percent': 'N/A'}

def get_cpu_usage():
    """Get CPU usage percentage"""
    try:
        return f"{psutil.cpu_percent(interval=1):.0f}%"
    except Exception:
        return "N/A"

def get_all_info():
    """Collect all system information"""
    now = datetime.now()
    return {
        'network': get_network_info(),
        'cpu_temp': get_cpu_temp(),
        'cpu_usage': get_cpu_usage(),
        'memory': get_memory_usage(),
        'disk': get_disk_usage(),
        'time': now.strftime('%H:%M'),
        'date': now.strftime('%d/%m/%Y')
    }
