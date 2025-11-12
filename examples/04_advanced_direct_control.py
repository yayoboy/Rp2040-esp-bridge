"""
Esempio 4: Controllo Diretto Avanzato
Dimostra come usare direttamente la classe ESP8266WiFi senza WiFiManager
per avere il massimo controllo sulla macchina a stati.
"""

import sys
import time

# Aggiungi la libreria al path
sys.path.append('../lib')

from esp8266_wifi import ESP8266WiFi

# Configurazione
WIFI_SSID = "TuoSSID"
WIFI_PASSWORD = "TuaPassword"

UART_ID = 0
TX_PIN = 0
RX_PIN = 1

# Stati dell'applicazione
STATE_INIT = 0
STATE_TESTING = 1
STATE_SET_MODE = 2
STATE_CONNECTING = 3
STATE_GET_IP = 4
STATE_READY = 5
STATE_ERROR = 6

class WiFiApp:
    """Applicazione di esempio con controllo diretto."""

    def __init__(self):
        self.esp = ESP8266WiFi(uart_id=UART_ID, tx_pin=TX_PIN, rx_pin=RX_PIN, debug=True)
        self.state = STATE_INIT
        self.ip_address = None

    def start(self):
        """Avvia la sequenza di connessione."""
        print("Avvio test ESP8266...")
        self.esp.test_connection(self.on_test_complete)
        self.state = STATE_TESTING

    def on_test_complete(self, success):
        """Callback per test completato."""
        if success:
            print("✓ Test OK - imposto modalità Station")
            self.esp.set_mode(1, self.on_mode_set)
            self.state = STATE_SET_MODE
        else:
            print("✗ Test fallito!")
            self.state = STATE_ERROR

    def on_mode_set(self, success):
        """Callback per modalità impostata."""
        if success:
            print(f"✓ Modalità OK - connessione a {WIFI_SSID}")
            self.esp.connect_wifi(WIFI_SSID, WIFI_PASSWORD, self.on_connected)
            self.state = STATE_CONNECTING
        else:
            print("✗ Errore impostazione modalità!")
            self.state = STATE_ERROR

    def on_connected(self, success):
        """Callback per connessione completata."""
        if success:
            print("✓ Connesso! - richiedo IP")
            self.esp.get_ip(self.on_ip_received)
            self.state = STATE_GET_IP
        else:
            print("✗ Connessione fallita!")
            self.state = STATE_ERROR

    def on_ip_received(self, success, ip):
        """Callback per IP ricevuto."""
        if success:
            self.ip_address = ip
            print(f"✓ IP ottenuto: {ip}")
            print("\n✓ Sistema pronto!")
            self.state = STATE_READY
        else:
            print("✗ Errore ottenimento IP!")
            self.state = STATE_ERROR

    def update(self):
        """
        Aggiorna lo stato dell'applicazione.
        Chiamare continuamente nel loop principale.
        """
        if self.state == STATE_TESTING:
            self.esp.update_test()
        elif self.state == STATE_SET_MODE:
            self.esp.update_set_mode()
        elif self.state == STATE_CONNECTING:
            self.esp.update_connect_wifi()
        elif self.state == STATE_GET_IP:
            self.esp.update_get_ip()

    def is_ready(self):
        """Verifica se il sistema è pronto."""
        return self.state == STATE_READY

    def has_error(self):
        """Verifica se c'è stato un errore."""
        return self.state == STATE_ERROR

# Inizializzazione
print("="*60)
print(" ESP8266 Advanced Direct Control Example")
print("="*60)
print("\nQuesto esempio mostra come gestire manualmente")
print("la macchina a stati per il massimo controllo.\n")

# Crea applicazione
app = WiFiApp()
app.start()

# Loop principale
print("\nLoop principale attivo (premi Ctrl+C per uscire)\n")

counter = 0
task_counter = 0

try:
    while True:
        # Aggiorna l'applicazione WiFi
        app.update()

        # Quando il sistema è pronto, esegui compiti
        if app.is_ready():
            # Esempio: esegui un task ogni 100000 iterazioni
            task_counter += 1
            if task_counter >= 100000:
                print(f"\n[Task] Sistema pronto - IP: {app.ip_address}")
                print(f"[Task] Iterazioni: {counter}")
                print("[Task] Qui puoi eseguire i tuoi compiti...\n")
                task_counter = 0

        # Gestisci errori
        if app.has_error():
            print("\n✗ Errore rilevato - uscita dal programma")
            break

        counter += 1

        # Piccola pausa
        time.sleep_ms(10)

except KeyboardInterrupt:
    print("\n\n✓ Programma terminato dall'utente")
