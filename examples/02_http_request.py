"""
Esempio 2: Richiesta HTTP
Dimostra come fare richieste HTTP GET in modo non bloccante.
"""

import sys
import time

# Aggiungi la libreria al path
sys.path.append('../lib')

from esp8266_wifi import ESP8266WiFi, WiFiManager

# Configurazione WiFi
WIFI_SSID = "TuoSSID"
WIFI_PASSWORD = "TuaPassword"

# URL per la richiesta HTTP
TEST_URL = "http://httpbin.org/get"

# Configurazione UART
UART_ID = 0
TX_PIN = 0
RX_PIN = 1

# Stato dell'applicazione
app_state = {
    'connected': False,
    'request_sent': False,
    'last_request_time': 0,
    'request_interval': 10000  # Richiesta ogni 10 secondi
}

def on_connected(success):
    """Callback chiamato quando la connessione WiFi è completata."""
    if success:
        print("✓ Connesso alla WiFi!")
        wifi_manager.get_ip(on_ip_received)
    else:
        print("✗ Errore nella connessione WiFi!")

def on_ip_received(success, ip):
    """Callback chiamato quando l'IP è ricevuto."""
    if success:
        print(f"✓ Indirizzo IP: {ip}")
        app_state['connected'] = True
        print("\nPronto per inviare richieste HTTP!")
    else:
        print("✗ Errore nell'ottenere l'IP!")

def on_http_response(success, data):
    """Callback chiamato quando la risposta HTTP è ricevuta."""
    print("\n" + "="*50)
    if success:
        print("✓ Risposta HTTP ricevuta:")
        print("-"*50)
        print(data[:500])  # Stampa primi 500 caratteri
        if len(data) > 500:
            print(f"\n... (altri {len(data)-500} caratteri)")
        print("-"*50)
    else:
        print("✗ Errore nella richiesta HTTP!")
        print(f"Errore: {data}")
    print("="*50 + "\n")

    app_state['request_sent'] = False

def make_http_request():
    """Invia una richiesta HTTP."""
    if app_state['connected'] and not wifi_manager.is_busy():
        current_time = time.ticks_ms()

        if not app_state['request_sent'] and \
           time.ticks_diff(current_time, app_state['last_request_time']) > app_state['request_interval']:

            print(f"\n>>> Invio richiesta HTTP a {TEST_URL}")
            wifi_manager.http_get(TEST_URL, on_http_response)
            app_state['request_sent'] = True
            app_state['last_request_time'] = current_time

# Inizializzazione
print("=== ESP8266 HTTP Request Example ===")
print("Inizializzazione ESP8266...")

# Crea istanza ESP8266
esp = ESP8266WiFi(uart_id=UART_ID, tx_pin=TX_PIN, rx_pin=RX_PIN, debug=False)

# Crea WiFiManager
wifi_manager = WiFiManager(esp)

# Setup iniziale
print("Configurazione WiFi...")
wifi_manager.set_mode(1)  # Modalità Station

# Aspetta un momento per il setup
time.sleep(2)

print(f"Connessione a {WIFI_SSID}...")
wifi_manager.connect(WIFI_SSID, WIFI_PASSWORD, on_connected)

# Loop principale
print("\nLoop principale attivo (premi Ctrl+C per uscire)")

counter = 0
try:
    while True:
        # Aggiorna lo stato del WiFiManager
        wifi_manager.update()

        # Invia richieste HTTP periodicamente
        make_http_request()

        # Il tuo codice principale continua qui
        counter += 1
        if counter % 100000 == 0 and not app_state['request_sent']:
            print(f"Loop attivo... ({counter} iterazioni)")

        time.sleep_ms(10)

except KeyboardInterrupt:
    print("\n\nProgramma terminato dall'utente")
