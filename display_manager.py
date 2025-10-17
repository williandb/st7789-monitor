"""
Display Manager for ST7789V2
Creates visual layouts for system information
"""
from PIL import Image, ImageDraw, ImageFont
import os
import io
import cairosvg

class DisplayManager:
    """Manages display rendering and layout"""
    
    def __init__(self, width=240, height=240):
        self.width = width
        self.height = height
        
        # Color scheme
        self.bg_color = (0, 0, 20)  # Dark blue background
        self.text_color = (255, 255, 255)  # White text
        self.label_color = (150, 200, 255)  # Light blue labels
        self.accent_color = (0, 200, 100)  # Green accent
        self.warning_color = (255, 180, 0)  # Orange warning
        self.critical_color = (255, 50, 50)  # Red critical
        
        # Icon colors
        self.icon_wifi = (33, 150, 243)  # Blue
        self.icon_ethernet = (76, 175, 80)  # Green
        self.icon_temp = (244, 67, 54)  # Red
        self.icon_memory = (156, 39, 176)  # Purple
        self.icon_disk = (255, 152, 0)  # Orange
        self.icon_calendar = (33, 150, 243)  # Blue
        self.icon_clock = (3, 169, 244)  # Light Blue
        
        # Try to load fonts
        self.font_small = self._load_font(12)
        self.font_medium = self._load_font(14)
        self.font_large = self._load_font(18)
        self.font_title = self._load_font(20)
        self.font_datetime = self._load_font(16)  # Larger font for date/time
        
        # Load SVG icons
        self.icons_dir = os.path.join(os.path.dirname(__file__), 'icons')
        self.svg_icons = {}
        self._load_svg_icons()
    
    def _load_font(self, size):
        """Load TrueType font or fallback to default"""
        font_paths = [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
        ]
        
        for path in font_paths:
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    pass
        
        # Fallback to default
        return ImageFont.load_default()
    
    def _load_svg_icons(self):
        """Load and cache SVG icons as PIL Images"""
        icon_files = ['wifi', 'ethernet', 'thermometer', 'memory', 'storage', 'calendar', 'clock']
        icon_size = 20  # Size for rendered icons
        
        for icon_name in icon_files:
            svg_path = os.path.join(self.icons_dir, f'{icon_name}.svg')
            if os.path.exists(svg_path):
                try:
                    # Read SVG and convert to PNG in memory
                    png_data = cairosvg.svg2png(
                        url=svg_path,
                        output_width=icon_size,
                        output_height=icon_size
                    )
                    # Load as PIL Image
                    self.svg_icons[icon_name] = Image.open(io.BytesIO(png_data)).convert('RGBA')
                except Exception as e:
                    print(f"Warning: Could not load icon {icon_name}: {e}")
        
        # Load Raspberry Pi logo
        logo_path = os.path.join(self.icons_dir, 'raspberry_pi_logo.png')
        if os.path.exists(logo_path):
            try:
                self.raspberry_pi_logo = Image.open(logo_path).convert('RGBA')
            except Exception as e:
                print(f"Warning: Could not load Raspberry Pi logo: {e}")
                self.raspberry_pi_logo = None
        else:
            self.raspberry_pi_logo = None
    
    def draw_svg_icon(self, img, x, y, icon_name, color=None):
        """Draw SVG icon at position with optional color tint"""
        if icon_name not in self.svg_icons:
            return
        
        icon = self.svg_icons[icon_name].copy()
        
        # Apply color tint if specified
        if color:
            # Create colored version
            icon_data = icon.getdata()
            new_data = []
            for item in icon_data:
                # If pixel is not transparent, apply color
                if item[3] > 0:  # Alpha channel
                    new_data.append((*color, item[3]))
                else:
                    new_data.append(item)
            icon.putdata(new_data)
        
        # Paste icon onto image
        img.paste(icon, (x, y), icon)
    
    def render_splash_screen(self):
        """Render initial splash screen with Raspberry Pi logo"""
        img = Image.new('RGB', (self.width, self.height), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        # Draw Raspberry Pi logo if available
        if self.raspberry_pi_logo:
            # Resize logo to fit nicely
            logo_size = 80
            logo = self.raspberry_pi_logo.copy()
            logo.thumbnail((logo_size, logo_size), Image.Resampling.LANCZOS)
            
            # Center logo
            logo_x = (self.width - logo.width) // 2
            logo_y = (self.height - logo.height) // 2 - 20
            
            img.paste(logo, (logo_x, logo_y), logo)
        
        # Draw text
        title_text = "Raspberry Pi"
        subtitle_text = "System Monitor"
        
        # Calculate centered position for text
        bbox_title = draw.textbbox((0, 0), title_text, font=self.font_title)
        bbox_subtitle = draw.textbbox((0, 0), subtitle_text, font=self.font_medium)
        
        title_width = bbox_title[2] - bbox_title[0]
        subtitle_width = bbox_subtitle[2] - bbox_subtitle[0]
        
        title_x = (self.width - title_width) // 2
        subtitle_x = (self.width - subtitle_width) // 2
        
        title_y = self.height // 2 + 40
        subtitle_y = title_y + 25
        
        draw.text((title_x, title_y), title_text, font=self.font_title, fill=self.text_color)
        draw.text((subtitle_x, subtitle_y), subtitle_text, font=self.font_medium, fill=self.label_color)
        
        # Loading text
        loading_text = "Initializing..."
        bbox_loading = draw.textbbox((0, 0), loading_text, font=self.font_small)
        loading_width = bbox_loading[2] - bbox_loading[0]
        loading_x = (self.width - loading_width) // 2
        loading_y = self.height - 40
        
        draw.text((loading_x, loading_y), loading_text, font=self.font_small, fill=self.accent_color)
        
        return img
    
    def _get_signal_color(self, signal_str):
        """Get color based on signal strength"""
        if signal_str == 'Wired':
            return self.accent_color
        if signal_str == 'N/A':
            return self.critical_color
        
        try:
            percent = int(signal_str.rstrip('%'))
            if percent >= 70:
                return self.accent_color
            elif percent >= 40:
                return self.warning_color
            else:
                return self.critical_color
        except Exception:
            return self.text_color
    
    def _get_usage_color(self, percent_str):
        """Get color based on usage percentage"""
        try:
            percent = int(percent_str.rstrip('%'))
            if percent >= 90:
                return self.critical_color
            elif percent >= 70:
                return self.warning_color
            else:
                return self.accent_color
        except Exception:
            return self.text_color
    
    def draw_progress_bar(self, draw, x, y, width, height, percent_str, color):
        """Draw a progress bar"""
        try:
            percent = int(percent_str.rstrip('%'))
            percent = max(0, min(100, percent))
        except Exception:
            percent = 0
        
        # Draw border
        draw.rectangle([x, y, x + width, y + height], outline=self.label_color, width=1)
        
        # Draw fill
        if percent > 0:
            fill_width = int((width - 2) * percent / 100)
            draw.rectangle([x + 1, y + 1, x + 1 + fill_width, y + height - 1], fill=color)
    
    def draw_wifi_icon(self, draw, x, y, color):
        """Draw WiFi icon with arcs"""
        # Draw 3 signal arcs
        for i in range(3):
            radius = 4 + i * 3
            draw.arc([x + 6 - radius, y + 10 - radius, x + 6 + radius, y + 10 + radius], 
                    start=200, end=340, fill=color, width=2)
        # Draw base dot
        draw.ellipse([x + 4, y + 10, x + 8, y + 14], fill=color)
    
    def draw_ethernet_icon(self, draw, x, y, color):
        """Draw Ethernet icon"""
        # Cable connector
        draw.rectangle([x + 2, y + 4, x + 10, y + 12], outline=color, width=1, fill=color)
        # Pins
        for i in range(4):
            draw.line([(x + 3 + i * 2, y + 4), (x + 3 + i * 2, y + 2)], fill=color, width=1)
        # Cable
        draw.rectangle([x + 4, y + 12, x + 8, y + 14], fill=color)
    
    def draw_thermometer_icon(self, draw, x, y, color):
        """Draw thermometer icon"""
        # Bulb
        draw.ellipse([x + 3, y + 8, x + 9, y + 14], fill=color)
        # Tube
        draw.rectangle([x + 4, y + 2, x + 8, y + 10], fill=color)
        draw.rectangle([x + 4, y + 2, x + 8, y + 10], outline=color, width=1)
        # Mercury line
        draw.line([(x + 6, y + 10), (x + 6, y + 4)], fill=(255, 255, 255), width=1)
    
    def draw_memory_icon(self, draw, x, y, color):
        """Draw RAM chip icon"""
        # Main chip body
        draw.rectangle([x + 2, y + 3, x + 10, y + 11], fill=color)
        # Pins on sides
        for i in range(3):
            # Left pins
            draw.rectangle([x, y + 4 + i * 3, x + 2, y + 5 + i * 3], fill=color)
            # Right pins
            draw.rectangle([x + 10, y + 4 + i * 3, x + 12, y + 5 + i * 3], fill=color)
        # Chip details
        draw.rectangle([x + 3, y + 4, x + 9, y + 10], outline=(0, 0, 20), width=1)
    
    def draw_disk_icon(self, draw, x, y, color):
        """Draw HDD/storage icon"""
        # Main disk body
        draw.rectangle([x + 1, y + 3, x + 11, y + 13], fill=color, outline=color)
        # Top detail
        draw.rectangle([x + 1, y + 3, x + 11, y + 6], fill=(255, 255, 255))
        # Platter circle
        draw.ellipse([x + 4, y + 8, x + 8, y + 12], outline=(0, 0, 20), width=1)
        # Read head
        draw.line([(x + 3, y + 10), (x + 6, y + 10)], fill=(0, 0, 20), width=1)
    
    def draw_calendar_icon(self, draw, x, y, color):
        """Draw calendar icon"""
        # Main body
        draw.rectangle([x + 1, y + 4, x + 11, y + 14], fill=color)
        # Header
        draw.rectangle([x + 1, y + 4, x + 11, y + 7], fill=(255, 255, 255))
        # Binding rings
        draw.rectangle([x + 2, y + 2, x + 3, y + 5], fill=color)
        draw.rectangle([x + 9, y + 2, x + 10, y + 5], fill=color)
        # Grid dots (date markers)
        for row in range(2):
            for col in range(3):
                px = x + 3 + col * 3
                py = y + 8 + row * 3
                draw.rectangle([px, py, px + 1, py + 1], fill=(0, 0, 20))
    
    def draw_clock_icon(self, draw, x, y, color):
        """Draw clock icon"""
        # Clock face
        draw.ellipse([x + 1, y + 1, x + 13, y + 13], fill=color)
        # Clock hands
        draw.line([(x + 7, y + 7), (x + 7, y + 4)], fill=(0, 0, 20), width=2)  # Hour
        draw.line([(x + 7, y + 7), (x + 10, y + 7)], fill=(0, 0, 20), width=2)  # Minute
        # Center dot
        draw.ellipse([x + 6, y + 6, x + 8, y + 8], fill=(0, 0, 20))
    
    def render_system_info(self, info):
        """Render system information to an image"""
        img = Image.new('RGB', (self.width, self.height), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        y_pos = 20  # Moved down to avoid rounded corners
        line_spacing = 2
        
        # Network section
        net = info['network']
        if net['connected']:
            # Network icon (WiFi or Ethernet symbol)
            is_wireless = net['ssid'] not in ['Ethernet', 'N/A']
            
            icon_x, icon_y = 5, y_pos
            if is_wireless:
                self.draw_svg_icon(img, icon_x, icon_y, 'wifi', self.icon_wifi)
            else:
                self.draw_svg_icon(img, icon_x, icon_y, 'ethernet', self.icon_ethernet)
            
            # Network status
            status_text = "● CONECTADO"
            draw.text((30, y_pos), status_text, 
                     font=self.font_medium, fill=self.accent_color)
            y_pos += 18
            
            # SSID/Connection type
            if net['ssid'] != 'N/A':
                ssid_text = net['ssid'][:20]  # Truncate if too long
                draw.text((5, y_pos), f"SSID: {ssid_text}", 
                         font=self.font_small, fill=self.label_color)
                y_pos += 14
            
            # Signal strength
            signal_color = self._get_signal_color(net['signal'])
            draw.text((5, y_pos), f"Sinal: {net['signal']}", 
                     font=self.font_small, fill=signal_color)
            y_pos += 14
            
            # IP Address
            draw.text((5, y_pos), f"IP: {net['ip']}", 
                     font=self.font_small, fill=self.text_color)
            y_pos += 18
        else:
            # Disconnected icon (X symbol)
            icon_x, icon_y = 8, y_pos + 2
            draw.line([(icon_x, icon_y), (icon_x+10, icon_y+10)], fill=self.critical_color, width=2)
            draw.line([(icon_x+10, icon_y), (icon_x, icon_y+10)], fill=self.critical_color, width=2)
            
            draw.text((25, y_pos), "● DESCONECTADO", 
                     font=self.font_medium, fill=self.critical_color)
            y_pos += 22
        
        # Separator line
        draw.line([(5, y_pos), (self.width - 5, y_pos)], 
                 fill=self.label_color, width=1)
        y_pos += 5
        
                # CPU Temperature section with thermometer icon
        icon_x, icon_y = 5, y_pos
        self.draw_svg_icon(img, icon_x, icon_y, 'thermometer', self.icon_temp)
        
        draw.text((30, y_pos), "CPU", font=self.font_medium, fill=self.label_color)
        y_pos += 16
        
        # Temperature
        temp_text = f"Temp: {info['cpu_temp']}"
        try:
            temp_val = float(info['cpu_temp'].rstrip('°C'))
            temp_color = self.critical_color if temp_val > 75 else \
                        self.warning_color if temp_val > 60 else self.accent_color
        except Exception:
            temp_color = self.text_color
        
        draw.text((5, y_pos), temp_text, font=self.font_small, fill=temp_color)
        y_pos += 14
        
        # CPU Usage
        cpu_color = self._get_usage_color(info['cpu_usage'])
        draw.text((5, y_pos), f"Uso: {info['cpu_usage']}", 
                 font=self.font_small, fill=cpu_color)
        y_pos += 18
        
        # Separator line
        draw.line([(5, y_pos), (self.width - 5, y_pos)], 
                 fill=self.label_color, width=1)
        y_pos += 5
        
        # Memory and Disk side by side
        mem = info['memory']
        disk = info['disk']
        
        # Calculate column widths
        col_width = (self.width - 15) // 2  # Divide in 2 columns with spacing
        left_x = 5
        right_x = self.width // 2 + 5
        
        # LEFT COLUMN - Memory
        icon_x, icon_y = left_x, y_pos
        self.draw_svg_icon(img, icon_x, icon_y, 'memory', self.icon_memory)
        
        draw.text((left_x + 25, y_pos), "MEM", font=self.font_medium, fill=self.label_color)
        
        # RIGHT COLUMN - Disk
        icon_x, icon_y = right_x, y_pos
        self.draw_svg_icon(img, icon_x, icon_y, 'storage', self.icon_disk)
        
        draw.text((right_x + 25, y_pos), "DISCO", font=self.font_medium, fill=self.label_color)
        y_pos += 16
        
        # Memory usage text
        mem_text = f"{mem['used']}/{mem['total']}"
        draw.text((left_x, y_pos), mem_text, font=self.font_small, fill=self.text_color)
        
        # Disk usage text
        disk_text = f"{disk['used']}/{disk['total']}"
        draw.text((right_x, y_pos), disk_text, font=self.font_small, fill=self.text_color)
        y_pos += 14
        
        # Memory progress bar
        mem_color = self._get_usage_color(mem['percent'])
        bar_width = col_width - 35
        self.draw_progress_bar(draw, left_x, y_pos, bar_width, 12, mem['percent'], mem_color)
        draw.text((left_x + bar_width + 5, y_pos), mem['percent'], 
                 font=self.font_small, fill=mem_color)
        
        # Disk progress bar
        disk_color = self._get_usage_color(disk['percent'])
        self.draw_progress_bar(draw, right_x, y_pos, bar_width, 12, disk['percent'], disk_color)
        draw.text((right_x + bar_width + 5, y_pos), disk['percent'], 
                 font=self.font_small, fill=disk_color)
        y_pos += 18
        
        # Footer with date and time
        draw.line([(5, self.height - 28), (self.width - 5, self.height - 28)], 
                 fill=self.label_color, width=1)
        
        # Date and time text
        datetime_text = f"{info['date']}  {info['time']}"
        
        # Calculate text width for centering
        bbox = draw.textbbox((0, 0), datetime_text, font=self.font_datetime)
        text_width = bbox[2] - bbox[0]
        icon_width = 20  # SVG icon size
        total_width = icon_width + 5 + text_width  # icon + spacing + text
        
        # Center the entire group (icon + text)
        start_x = (self.width - total_width) // 2
        
        # Calendar icon aligned with text
        icon_x = start_x
        icon_y = self.height - 20
        self.draw_svg_icon(img, icon_x, icon_y, 'calendar', self.icon_calendar)
        
        # Date and time text, vertically aligned with icon
        draw.text((start_x + icon_width + 5, self.height - 18), datetime_text, 
                 font=self.font_datetime, fill=self.text_color)
        
        return img
