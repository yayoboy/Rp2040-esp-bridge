"""
File di configurazione di esempio
Copia questo file come config.py e personalizza con i tuoi valori
"""

# Configurazione WiFi
WIFI_SSID = "TuoSSID"
WIFI_PASSWORD = "TuaPassword"

# Configurazione UART per ESP8266
# Per Raspberry Pi Pico standard:
# UART0: TX=GP0, RX=GP1
# UART1: TX=GP4, RX=GP5
UART_ID = 0
UART_TX_PIN = 0
UART_RX_PIN = 1
UART_BAUDRATE = 115200

# Configurazione Debug
DEBUG_MODE = False  # Imposta a True per vedere i comandi AT

# Configurazione Server (per esempi HTTP)
# Esempio ThingSpeak
THINGSPEAK_API_KEY = "TUAAPIKEY"
THINGSPEAK_CHANNEL_ID = "TUOCHANNELID"

# Server personalizzato
SERVER_URL = "http://tuo-server.com/api/data"
SERVER_API_KEY = "tuaapikey"

# Configurazione Timing
# Intervallo di upload dati (millisecondi)
UPLOAD_INTERVAL = 20000  # 20 secondi

# Timeout per operazioni HTTP (millisecondi)
HTTP_TIMEOUT = 15000  # 15 secondi

# Timeout per connessione WiFi (millisecondi)
WIFI_CONNECT_TIMEOUT = 20000  # 20 secondi

# Configurazione Pin (opzionale)
# LED per indicazione stato
LED_PIN = 25  # LED onboard Pico (GP25)

# Pulsanti o sensori
# BUTTON_PIN = 14
# SENSOR_PIN = 26

# Configurazione Sensori
# Temperatura: fattore di conversione per ADC interno RP2040
TEMP_CONVERSION_FACTOR = 3.3 / 65535

# Altri sensori analogici
# ANALOG_CONVERSION_FACTOR = 3.3 / 65535

# Note:
# - Non committare config.py con credenziali reali!
# - Aggiungi config.py al .gitignore
# - Crea config.py basato su questo template per uso locale
