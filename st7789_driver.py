"""
ST7789V2 Display Driver for Raspberry Pi
Optimized for 240x240 or 240x135 displays
Compatible with Raspberry Pi 5 using lgpio
"""
from time import sleep
import spidev

# Try to import GPIO library - prefer lgpio for Pi 5 compatibility
try:
    import lgpio as GPIO
    USE_LGPIO = True
except ImportError:
    try:
        import RPi.GPIO as GPIO
        USE_LGPIO = False
    except ImportError:
        raise ImportError("No GPIO library found. Install lgpio or RPi.GPIO")

# Pin configuration (BCM numbering)
DC_PIN = 24
RST_PIN = 25
BL_PIN = 18

# SPI configuration
SPI_BUS = 0
SPI_DEVICE = 0
SPI_SPEED_HZ = 40_000_000  # 40 MHz for stability

class ST7789:
    """ST7789V2 Display Driver"""
    
    def __init__(self, width=240, height=240, dc=DC_PIN, rst=RST_PIN, bl=BL_PIN,
                 spi_bus=SPI_BUS, spi_device=SPI_DEVICE, spi_speed=SPI_SPEED_HZ,
                 rotation=0, offset_top=10, offset_left=0):
        self.width = width
        self.height = height
        self.dc = dc
        self.rst = rst
        self.bl = bl
        self.rotation = rotation
        self.offset_top = offset_top
        self.offset_left = offset_left
        self.gpio_chip = None
        
        # Setup GPIO
        if USE_LGPIO:
            # lgpio (for Pi 5)
            self.gpio_chip = GPIO.gpiochip_open(4)  # /dev/gpiochip4 for Pi 5
            GPIO.gpio_claim_output(self.gpio_chip, self.dc)
            GPIO.gpio_claim_output(self.gpio_chip, self.rst)
            GPIO.gpio_claim_output(self.gpio_chip, self.bl)
            GPIO.gpio_write(self.gpio_chip, self.bl, 1)
        else:
            # RPi.GPIO (for older Pi models)
            GPIO.setmode(GPIO.BCM)
            GPIO.setwarnings(False)
            GPIO.setup(self.dc, GPIO.OUT)
            GPIO.setup(self.rst, GPIO.OUT)
            GPIO.setup(self.bl, GPIO.OUT)
            GPIO.output(self.bl, GPIO.HIGH)
        
        # Setup SPI
        self.spi = spidev.SpiDev()
        self.spi.open(spi_bus, spi_device)
        self.spi.max_speed_hz = spi_speed
        self.spi.mode = 0
        
        self._init_display()
    
    def _reset(self):
        """Hardware reset"""
        if USE_LGPIO:
            GPIO.gpio_write(self.gpio_chip, self.rst, 1)
            sleep(0.01)
            GPIO.gpio_write(self.gpio_chip, self.rst, 0)
            sleep(0.01)
            GPIO.gpio_write(self.gpio_chip, self.rst, 1)
            sleep(0.12)
        else:
            GPIO.output(self.rst, GPIO.HIGH)
            sleep(0.01)
            GPIO.output(self.rst, GPIO.LOW)
            sleep(0.01)
            GPIO.output(self.rst, GPIO.HIGH)
            sleep(0.12)
    
    def _write_command(self, cmd):
        """Write command byte"""
        if USE_LGPIO:
            GPIO.gpio_write(self.gpio_chip, self.dc, 0)
        else:
            GPIO.output(self.dc, GPIO.LOW)
        self.spi.writebytes([cmd])
    
    def _write_data(self, data):
        """Write data byte(s)"""
        if USE_LGPIO:
            GPIO.gpio_write(self.gpio_chip, self.dc, 1)
        else:
            GPIO.output(self.dc, GPIO.HIGH)
        if isinstance(data, int):
            self.spi.writebytes([data])
        else:
            self.spi.writebytes(list(data))
    
    def _init_display(self):
        """Initialize ST7789V2 display"""
        self._reset()
        
        # Sleep out
        self._write_command(0x11)
        sleep(0.12)
        
        # Color mode - 16bit (RGB565)
        self._write_command(0x3A)
        self._write_data(0x55)
        
        # Memory Data Access Control (rotation)
        self._write_command(0x36)
        if self.rotation == 0:
            self._write_data(0x00)
        elif self.rotation == 90:
            self._write_data(0x60)
        elif self.rotation == 180:
            self._write_data(0xC0)
        elif self.rotation == 270:
            self._write_data(0xA0)
        else:
            self._write_data(0x00)
        
        # Porch Setting
        self._write_command(0xB2)
        self._write_data([0x0C, 0x0C, 0x00, 0x33, 0x33])
        
        # Gate Control
        self._write_command(0xB7)
        self._write_data(0x35)
        
        # VCOM Setting
        self._write_command(0xBB)
        self._write_data(0x19)
        
        # LCM Control
        self._write_command(0xC0)
        self._write_data(0x2C)
        
        # VDV and VRH Command Enable
        self._write_command(0xC2)
        self._write_data(0x01)
        
        # VRH Set
        self._write_command(0xC3)
        self._write_data(0x12)
        
        # VDV Set
        self._write_command(0xC4)
        self._write_data(0x20)
        
        # Frame Rate Control
        self._write_command(0xC6)
        self._write_data(0x0F)
        
        # Power Control 1
        self._write_command(0xD0)
        self._write_data([0xA4, 0xA1])
        
        # Positive Voltage Gamma Control
        self._write_command(0xE0)
        self._write_data([0xD0, 0x04, 0x0D, 0x11, 0x13, 0x2B, 0x3F, 0x54,
                         0x4C, 0x18, 0x0D, 0x0B, 0x1F, 0x23])
        
        # Negative Voltage Gamma Control
        self._write_command(0xE1)
        self._write_data([0xD0, 0x04, 0x0C, 0x11, 0x13, 0x2C, 0x3F, 0x44,
                         0x51, 0x2F, 0x1F, 0x1F, 0x20, 0x23])
        
        # Inversion On
        self._write_command(0x21)
        
        # Display On
        self._write_command(0x29)
        sleep(0.01)
    
    def set_window(self, x0, y0, x1, y1):
        """Set active drawing window"""
        # Apply offsets
        x0 += self.offset_left
        x1 += self.offset_left
        y0 += self.offset_top
        y1 += self.offset_top
        
        # Column address set
        self._write_command(0x2A)
        self._write_data([x0 >> 8, x0 & 0xFF, x1 >> 8, x1 & 0xFF])
        
        # Row address set
        self._write_command(0x2B)
        self._write_data([y0 >> 8, y0 & 0xFF, y1 >> 8, y1 & 0xFF])
        
        # Write to RAM
        self._write_command(0x2C)
    
    @staticmethod
    def rgb_to_565(r, g, b):
        """Convert RGB888 to RGB565"""
        return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
    
    def display_pil_image(self, image):
        """Display a PIL Image"""
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        if image.size != (self.width, self.height):
            image = image.resize((self.width, self.height))
        
        self.set_window(0, 0, self.width - 1, self.height - 1)
        
        pixels = image.load()
        buffer = bytearray(self.width * self.height * 2)
        idx = 0
        
        for y in range(self.height):
            for x in range(self.width):
                r, g, b = pixels[x, y]
                color = self.rgb_to_565(r, g, b)
                buffer[idx] = (color >> 8) & 0xFF
                buffer[idx + 1] = color & 0xFF
                idx += 2
        
        # Send in chunks
        if USE_LGPIO:
            GPIO.gpio_write(self.gpio_chip, self.dc, 1)
        else:
            GPIO.output(self.dc, GPIO.HIGH)
        chunk_size = 4096
        for i in range(0, len(buffer), chunk_size):
            self.spi.writebytes(buffer[i:i + chunk_size])
    
    def fill(self, color):
        """Fill entire display with color (r, g, b)"""
        self.set_window(0, 0, self.width - 1, self.height - 1)
        
        rgb565 = self.rgb_to_565(*color)
        hi = (rgb565 >> 8) & 0xFF
        lo = rgb565 & 0xFF
        
        buffer = bytearray([hi, lo] * self.width)
        if USE_LGPIO:
            GPIO.gpio_write(self.gpio_chip, self.dc, 1)
        else:
            GPIO.output(self.dc, GPIO.HIGH)
        
        for _ in range(self.height):
            self.spi.writebytes(buffer)
    
    def backlight(self, on=True):
        """Control backlight"""
        if USE_LGPIO:
            GPIO.gpio_write(self.gpio_chip, self.bl, 1 if on else 0)
        else:
            GPIO.output(self.bl, GPIO.HIGH if on else GPIO.LOW)
    
    def cleanup(self):
        """Clean up resources"""
        self.backlight(False)
        self.spi.close()
        if USE_LGPIO and self.gpio_chip is not None:
            GPIO.gpio_free(self.gpio_chip, self.dc)
            GPIO.gpio_free(self.gpio_chip, self.rst)
            GPIO.gpio_free(self.gpio_chip, self.bl)
            GPIO.gpiochip_close(self.gpio_chip)
        else:
            GPIO.cleanup([self.dc, self.rst, self.bl])
