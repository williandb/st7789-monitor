"""
Download Material Icons from Google
"""
import os
import requests

# Material Symbols API - Outlined style
ICONS_BASE_URL = "https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined"

# Icons we need with their names
ICONS = {
    'wifi': 'wifi',
    'ethernet': 'settings_ethernet',
    'thermometer': 'device_thermostat',
    'memory': 'memory',
    'storage': 'storage',
    'calendar': 'calendar_today',
    'clock': 'schedule'
}

# Raspberry Pi logo URL
RASPBERRY_PI_LOGO_URL = "https://www.raspberrypi.com/app/uploads/2022/02/COLOUR-Raspberry-Pi-Symbol-Registered.png"

def download_icon(icon_name, filename):
    """Download a Material Icon SVG"""
    # Material Symbols uses this URL pattern
    url = f"{ICONS_BASE_URL}/{icon_name}/default/24px.svg"
    
    print(f"Downloading {filename}...")
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            with open(f'icons/{filename}.svg', 'wb') as f:
                f.write(response.content)
            print(f"✓ {filename}.svg saved")
            return True
        else:
            print(f"✗ Failed to download {filename}: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error downloading {filename}: {e}")
        return False

def main():
    """Download all icons"""
    print("Downloading Material Icons...\n")
    
    if not os.path.exists('icons'):
        os.makedirs('icons')
    
    success = 0
    for key, icon_name in ICONS.items():
        if download_icon(icon_name, key):
            success += 1
    
    print(f"\nDownloaded {success}/{len(ICONS)} icons successfully!")
    
    # Download Raspberry Pi logo
    print("\nDownloading Raspberry Pi logo...")
    try:
        response = requests.get(RASPBERRY_PI_LOGO_URL, timeout=10)
        if response.status_code == 200:
            with open('icons/raspberry_pi_logo.png', 'wb') as f:
                f.write(response.content)
            print("✓ Raspberry Pi logo saved")
        else:
            print(f"✗ Failed to download logo: HTTP {response.status_code}")
    except Exception as e:
        print(f"✗ Error downloading logo: {e}")

if __name__ == '__main__':
    main()
