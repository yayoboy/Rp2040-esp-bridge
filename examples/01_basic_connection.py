"""
Esempio 1: Connessione WiFi Base
Dimostra come connettersi a una rete WiFi in modo non bloccante.
"""

import sys
import time

# Aggiungi la libreria al path
sys.path.append('../lib')

from esp8266_wifi import ESP8266WiFi, WiFiManager

# Configurazione WiFi
WIFI_SSID = "TuoSSID"
WIFI_PASSWORD = "TuaPassword"

# Configurazione UART
# Modifica questi valori in base ai tuoi collegamenti hardware
# Per Raspberry Pi Pico: TX=GP0, RX=GP1 (UART0)
UART_ID = 0
TX_PIN = 0
RX_PIN = 1

def on_test_complete(success):
    """Callback chiamato quando il test è completato."""
    if success:
        print("✓ ESP8266 risponde correttamente!")
        # Imposta modalità Station
        wifi_manager.set_mode(1, on_mode_set)
    else:
        print("✗ ESP8266 non risponde!")

def on_mode_set(success):
    """Callback chiamato quando la modalità è impostata."""
    if success:
        print("✓ Modalità Station impostata!")
        # Connetti alla WiFi
        print(f"Connessione a {WIFI_SSID}...")
        wifi_manager.connect(WIFI_SSID, WIFI_PASSWORD, on_connected)
    else:
        print("✗ Errore nell'impostare la modalità!")

def on_connected(success):
    """Callback chiamato quando la connessione è completata."""
    if success:
        print("✓ Connesso alla WiFi!")
        # Ottieni l'indirizzo IP
        wifi_manager.get_ip(on_ip_received)
    else:
        print("✗ Errore nella connessione WiFi!")

def on_ip_received(success, ip):
    """Callback chiamato quando l'IP è ricevuto."""
    if success:
        print(f"✓ Indirizzo IP: {ip}")
        print("\nConnessione completata con successo!")
    else:
        print("✗ Errore nell'ottenere l'IP!")

# Inizializzazione
print("=== ESP8266 WiFi Connection Example ===")
print("Inizializzazione ESP8266...")

# Crea istanza ESP8266
esp = ESP8266WiFi(uart_id=UART_ID, tx_pin=TX_PIN, rx_pin=RX_PIN, debug=True)

# Crea WiFiManager per gestione semplificata
wifi_manager = WiFiManager(esp)

# Inizia il test di connessione
print("Test connessione con ESP8266...")
wifi_manager.test(on_test_complete)

# Loop principale non bloccante
print("\nLoop principale attivo (premi Ctrl+C per uscire)")
print("Il programma continua ad eseguire mentre gestisce la WiFi...\n")

counter = 0
try:
    while True:
        # Aggiorna lo stato del WiFiManager
        wifi_manager.update()

        # Il tuo codice principale può continuare ad eseguire qui
        # Questo è solo un esempio per dimostrare che il loop non è bloccato
        counter += 1
        if counter % 100000 == 0:
            print(f"Loop principale attivo... ({counter} iterazioni)")

        # Piccola pausa per non sovraccaricare la CPU
        time.sleep_ms(10)

except KeyboardInterrupt:
    print("\n\nProgramma terminato dall'utente")
