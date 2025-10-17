# ST7789V2 System Monitor para Raspberry Pi 5

Monitor de sistema em tempo real que exibe informações do Raspberry Pi em um display ST7789V2 (240x290).

## Informações Exibidas

- **Rede**: Status de conexão, SSID, força do sinal WiFi, endereço IP
- **CPU**: Temperatura e uso percentual
- **Memória**: Uso de RAM com barra de progresso
- **Disco**: Uso do disco com barra de progresso
- **Hora**: Timestamp atualizado

## Hardware Necessário

- Raspberry Pi 5
- Display ST7789V2 (240x290)
- Jumpers para conexão

## Conexões do Display

Conecte o display ST7789V2 ao Raspberry Pi usando os seguintes pinos (numeração BCM):

| Display | GPIO (BCM) | Pino Físico | Descrição |
|---------|------------|-------------|-----------|
| VCC     | 3.3V       | 1 ou 17     | Alimentação 3.3V |
| GND     | GND        | 6, 9, 14, 20, 25, 30, 34, 39 | Terra |
| DIN     | GPIO10     | 19          | SPI MOSI (Data In) |
| CLK     | GPIO11     | 23          | SPI Clock |
| CS      | GPIO8      | 24          | SPI Chip Select |
| DC      | GPIO24     | 18          | Data/Command |
| RST     | GPIO25     | 22          | Reset |
| BL      | GPIO18     | 12          | Backlight |

## Instalação

### 1. Habilitar SPI

```bash
sudo raspi-config
```

- Navegue para: **Interface Options** → **SPI** → **Yes**
- Reinicie: `sudo reboot`

### 2. Instalar Dependências do Sistema

```bash
sudo apt update
sudo apt install -y python3-pip python3-dev python3-pil
sudo apt install -y python3-rpi.gpio wireless-tools
```

### 3. Configurar Permissões

```bash
sudo usermod -a -G spi,gpio $USER
```

**Importante**: Faça logout e login novamente para aplicar as permissões.

### 4. Instalar Dependências Python

```bash
cd ~/st7789-monitor
pip3 install -r requirements.txt
```

Ou instale manualmente:

```bash
pip3 install Pillow psutil spidev RPi.GPIO
```

### 5. Tornar o Script Executável

```bash
chmod +x monitor.py
```

## Uso

### Executar Manualmente

```bash
cd ~/st7789-monitor
python3 monitor.py
```

Ou:

```bash
./monitor.py
```

Para parar, pressione **Ctrl+C**.

### Executar na Inicialização (Systemd)

O serviço já está configurado! Use os seguintes comandos:

**Verificar status:**
```bash
sudo systemctl status st7789-monitor.service
```

**Parar o serviço:**
```bash
sudo systemctl stop st7789-monitor.service
```

**Reiniciar o serviço:**
```bash
sudo systemctl restart st7789-monitor.service
```

**Desabilitar inicialização automática:**
```bash
sudo systemctl disable st7789-monitor.service
```

**Ver logs em tempo real:**
```bash
sudo journalctl -u st7789-monitor.service -f
```

**Reabilitar inicialização automática:**
```bash
sudo systemctl enable st7789-monitor.service
sudo systemctl start st7789-monitor.service
```

## Configuração

Edite `monitor.py` para personalizar:

```python
# Tamanho do display
DISPLAY_WIDTH = 240
DISPLAY_HEIGHT = 290

# Intervalo de atualização (segundos)
UPDATE_INTERVAL = 2

# Rotação (0, 90, 180, 270)
ROTATION = 0
```

### Ajustar Pinos GPIO

Edite `st7789_driver.py`:

```python
DC_PIN = 24
RST_PIN = 25
BL_PIN = 18
```

### Cores e Layout

Edite `display_manager.py` para personalizar cores:

```python
self.bg_color = (0, 0, 20)           # Fundo azul escuro
self.text_color = (255, 255, 255)    # Texto branco
self.label_color = (150, 200, 255)   # Labels azul claro
self.accent_color = (0, 200, 100)    # Destaque verde
self.warning_color = (255, 180, 0)   # Aviso laranja
self.critical_color = (255, 50, 50)  # Crítico vermelho
```

## Solução de Problemas

### Display não funciona

1. Verifique se o SPI está habilitado:
   ```bash
   lsmod | grep spi
   ```

2. Verifique as conexões físicas

3. Teste a comunicação SPI:
   ```bash
   ls -l /dev/spidev*
   ```

### Erro de permissão

```bash
sudo usermod -a -G spi,gpio $USER
```

Faça logout e login novamente.

### Sinal WiFi não aparece

Certifique-se de que `wireless-tools` está instalado:

```bash
sudo apt install wireless-tools
```

### Fontes não carregam

Instale fontes TrueType:

```bash
sudo apt install fonts-dejavu-core
```

## Estrutura do Projeto

```
st7789-monitor/
├── st7789_driver.py      # Driver do display ST7789V2
├── system_info.py        # Coleta informações do sistema
├── display_manager.py    # Renderização e layout
├── monitor.py            # Script principal
├── requirements.txt      # Dependências Python
└── README.md            # Este arquivo
```

## Recursos Adicionais

- Indicadores visuais coloridos (verde/laranja/vermelho) baseados em thresholds
- Barras de progresso para memória e disco
- Atualização automática a cada 2 segundos
- Shutdown graceful com Ctrl+C
- Suporte para WiFi e Ethernet

## Licença

Projeto de código aberto para uso educacional e pessoal.
