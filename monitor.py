#!/usr/bin/env python3
"""
ST7789V2 System Monitor for Raspberry Pi 5
Displays network, CPU, memory and disk information
"""
import time
import signal
import sys
from st7789_driver import ST7789
from system_info import get_all_info
from display_manager import DisplayManager

# Configuration
DISPLAY_WIDTH = 240
DISPLAY_HEIGHT = 280
UPDATE_INTERVAL = 2  # seconds
ROTATION = 0  # 0, 90, 180, or 270

class SystemMonitor:
    """Main system monitor application"""
    
    def __init__(self):
        self.running = False
        self.display = None
        self.manager = None
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print("\nShutting down...")
        self.stop()
        sys.exit(0)
    
    def start(self):
        """Initialize and start the monitor"""
        print("Initializing ST7789V2 System Monitor...")
        
        try:
            # Initialize display
            print(f"Setting up display ({DISPLAY_WIDTH}x{DISPLAY_HEIGHT})...")
            self.display = ST7789(
                width=DISPLAY_WIDTH,
                height=DISPLAY_HEIGHT,
                rotation=ROTATION,
                offset_top=20,
                offset_left=0
            )
            
            # Initialize display manager
            self.manager = DisplayManager(DISPLAY_WIDTH, DISPLAY_HEIGHT)
            
            # Show splash screen
            splash_img = self.manager.render_splash_screen()
            self.display.display_pil_image(splash_img)
            time.sleep(2)  # Show splash for 2 seconds
            
            print("Display initialized successfully!")
            print(f"Update interval: {UPDATE_INTERVAL} seconds")
            print("Press Ctrl+C to stop\n")
            
            # Start monitoring loop directly after splash
            self.running = True
            self.run()
            
        except Exception as e:
            print(f"Error initializing display: {e}")
            print("\nTroubleshooting:")
            print("1. Check that SPI is enabled: sudo raspi-config")
            print("2. Verify wiring connections")
            print("3. Check permissions: sudo usermod -a -G spi,gpio $USER")
            self.stop()
            sys.exit(1)
    
    def _show_startup(self):
        """Show startup screen"""
        from PIL import Image, ImageDraw
        
        img = Image.new('RGB', (DISPLAY_WIDTH, DISPLAY_HEIGHT), (0, 0, 20))
        draw = ImageDraw.Draw(img)
        
        # Title
        draw.text((DISPLAY_WIDTH // 2, DISPLAY_HEIGHT // 2 - 20), 
                 "Sistema Monitor", 
                 font=self.manager.font_title, 
                 fill=(0, 200, 100), 
                 anchor="mm")
        
        # Subtitle
        draw.text((DISPLAY_WIDTH // 2, DISPLAY_HEIGHT // 2 + 10), 
                 "Raspberry Pi 5", 
                 font=self.manager.font_medium, 
                 fill=(150, 200, 255), 
                 anchor="mm")
        
        self.display.display_pil_image(img)
    
    def run(self):
        """Main monitoring loop"""
        error_count = 0
        max_errors = 5
        
        while self.running:
            try:
                # Collect system information
                info = get_all_info()
                
                # Render to image
                img = self.manager.render_system_info(info)
                
                # Display on ST7789
                self.display.display_pil_image(img)
                
                # Reset error count on success
                error_count = 0
                
                # Wait before next update
                time.sleep(UPDATE_INTERVAL)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                error_count += 1
                print(f"Error updating display: {e}")
                
                if error_count >= max_errors:
                    print(f"Too many errors ({max_errors}), stopping...")
                    break
                
                time.sleep(UPDATE_INTERVAL)
    
    def stop(self):
        """Stop monitoring and cleanup"""
        self.running = False
        
        if self.display:
            try:
                print("Cleaning up display...")
                self.display.fill((0, 0, 0))  # Clear screen
                self.display.cleanup()
            except Exception as e:
                print(f"Error during cleanup: {e}")
        
        print("Monitor stopped.")

def main():
    """Main entry point"""
    monitor = SystemMonitor()
    monitor.start()

if __name__ == "__main__":
    main()
