"""
Esempio 3: Caricamento Dati Sensore
Dimostra come usare la libreria per leggere un sensore e caricare i dati
periodicamente via HTTP, tutto in modo non bloccante.
"""

import sys
import time
import machine

# Aggiungi la libreria al path
sys.path.append('../lib')

from esp8266_wifi import ESP8266WiFi, WiFiManager

# Configurazione WiFi
WIFI_SSID = "TuoSSID"
WIFI_PASSWORD = "TuaPassword"

# Configurazione server (esempio con ThingSpeak, RequestBin, o tuo server)
SERVER_URL = "http://api.thingspeak.com/update"
API_KEY = "TUAAPIKEY"  # Sostituisci con la tua API key

# Configurazione UART per ESP8266
UART_ID = 0
TX_PIN = 0
RX_PIN = 1

# Configurazione sensore (esempio con sensore di temperatura interno RP2040)
sensor_temp = machine.ADC(4)  # ADC interno per temperatura
conversion_factor = 3.3 / 65535

# Stato dell'applicazione
app_state = {
    'connected': False,
    'last_upload_time': 0,
    'upload_interval': 20000,  # Carica ogni 20 secondi
    'uploading': False,
    'last_temperature': 0,
    'upload_count': 0
}

def read_temperature():
    """
    Legge la temperatura dal sensore interno del RP2040.

    Returns:
        Temperatura in gradi Celsius
    """
    reading = sensor_temp.read_u16() * conversion_factor
    temperature = 27 - (reading - 0.706) / 0.001721
    return round(temperature, 2)

def on_connected(success):
    """Callback per connessione WiFi."""
    if success:
        print("✓ Connesso alla WiFi!")
        wifi_manager.get_ip(on_ip_received)
    else:
        print("✗ Errore connessione WiFi - riprovo tra 5 secondi")

def on_ip_received(success, ip):
    """Callback per ricezione IP."""
    if success:
        print(f"✓ IP: {ip}")
        app_state['connected'] = True
        print("\n✓ Sistema pronto - inizio monitoraggio temperatura")
    else:
        print("✗ Errore IP")

def on_upload_complete(success, response):
    """Callback per completamento upload."""
    if success:
        app_state['upload_count'] += 1
        print(f"  ✓ Upload #{app_state['upload_count']} completato!")
    else:
        print(f"  ✗ Upload fallito")

    app_state['uploading'] = False

def upload_sensor_data():
    """Carica i dati del sensore al server."""
    if not app_state['connected'] or wifi_manager.is_busy():
        return

    current_time = time.ticks_ms()

    # Controlla se è ora di caricare i dati
    if not app_state['uploading'] and \
       time.ticks_diff(current_time, app_state['last_upload_time']) > app_state['upload_interval']:

        # Leggi temperatura
        temperature = read_temperature()
        app_state['last_temperature'] = temperature

        # Crea URL con parametri (esempio ThingSpeak)
        url = f"{SERVER_URL}?api_key={API_KEY}&field1={temperature}"

        print(f"\n>>> Caricamento dati: Temp={temperature}°C")

        # Invia richiesta HTTP
        wifi_manager.http_get(url, on_upload_complete)

        app_state['uploading'] = True
        app_state['last_upload_time'] = current_time

def display_status():
    """Mostra lo stato del sistema periodicamente."""
    print(f"\r[Status] Temp: {app_state['last_temperature']}°C | "
          f"Uploads: {app_state['upload_count']} | "
          f"Connected: {'Yes' if app_state['connected'] else 'No'}", end='')

# Inizializzazione
print("="*60)
print(" ESP8266 Sensor Data Upload Example")
print("="*60)
print("\nQuesto esempio legge la temperatura interna del RP2040")
print("e la carica periodicamente a un server web.\n")

# Inizializza ESP8266
print("Inizializzazione ESP8266...")
esp = ESP8266WiFi(uart_id=UART_ID, tx_pin=TX_PIN, rx_pin=RX_PIN, debug=False)
wifi_manager = WiFiManager(esp)

# Setup WiFi
print("Setup modalità Station...")
wifi_manager.set_mode(1)
time.sleep(2)

print(f"Connessione a {WIFI_SSID}...")
wifi_manager.connect(WIFI_SSID, WIFI_PASSWORD, on_connected)

# LED onboard per indicazione visiva (opzionale)
try:
    led = machine.Pin(25, machine.Pin.OUT)  # LED onboard Pico
    led_available = True
except:
    led_available = False

# Loop principale
print("\nLoop principale attivo (premi Ctrl+C per uscire)\n")

counter = 0
last_status_display = 0

try:
    while True:
        # Aggiorna WiFiManager
        wifi_manager.update()

        # Carica dati sensore
        upload_sensor_data()

        # Lampeggia LED se connesso (feedback visivo)
        if led_available and app_state['connected']:
            if counter % 50000 == 0:
                led.toggle()

        # Mostra status ogni secondo
        current_time = time.ticks_ms()
        if time.ticks_diff(current_time, last_status_display) > 1000:
            display_status()
            last_status_display = current_time

        counter += 1
        time.sleep_ms(10)

except KeyboardInterrupt:
    print("\n\n✓ Programma terminato dall'utente")
    if led_available:
        led.off()
