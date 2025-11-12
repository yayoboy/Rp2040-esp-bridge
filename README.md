# RP2040 ESP8266 WiFi Bridge

Libreria Python non bloccante per usare l'ESP8266 ESP-01 come modulo WiFi con RP2040 (MicroPython).

## Caratteristiche

- **Completamente non bloccante**: La libreria usa callback e una macchina a stati per non bloccare l'esecuzione del programma principale
- **Facile da usare**: WiFiManager semplifica l'uso della libreria
- **Controllo avanzato**: Possibilità di accesso diretto alla classe ESP8266WiFi per controllo totale
- **Comandi AT**: Comunicazione via UART con comandi AT standard
- **Supporto HTTP**: Richieste HTTP GET integrate
- **Debug mode**: Output di debug opzionale per troubleshooting

## Requisiti Hardware

### Componenti Necessari

1. **RP2040** (es. Raspberry Pi Pico)
2. **ESP8266 ESP-01** (modulo WiFi)
3. **Regolatore di tensione 3.3V** (se necessario)
4. **Resistenze** per divisore di tensione (opzionale, per sicurezza)

### Schema Collegamenti

```
RP2040 Pico          ESP8266 ESP-01
┌─────────┐         ┌──────────┐
│         │         │          │
│  3.3V   ├─────────┤ VCC      │
│  3.3V   ├─────────┤ CH_PD    │
│  GND    ├─────────┤ GND      │
│  GP0(TX)├─────────┤ RX       │
│  GP1(RX)├─────────┤ TX       │
│         │         │          │
└─────────┘         └──────────┘
```

#### Note sui Collegamenti:

1. **Alimentazione**: L'ESP-01 richiede 3.3V e può consumare fino a 300mA. Assicurati che la tua alimentazione sia sufficiente.

2. **CH_PD (Chip Enable)**: Deve essere collegato a 3.3V per abilitare l'ESP8266.

3. **GPIO0 e GPIO2**:
   - GPIO0: Lasciare scollegato o collegare a 3.3V (LOW per modalità flash)
   - GPIO2: Lasciare scollegato o collegare a 3.3V

4. **UART**:
   - TX del Pico va a RX dell'ESP-01
   - RX del Pico va a TX dell'ESP-01

5. **Livelli Logici**: Entrambi i dispositivi usano 3.3V, quindi non servono level shifter.

## Installazione

### 1. Installare MicroPython sul RP2040

Scarica e installa MicroPython sul tuo Raspberry Pi Pico:
- Vai su https://micropython.org/download/rp2-pico/
- Scarica l'ultima versione stable
- Tieni premuto il pulsante BOOTSEL e collega il Pico al PC
- Copia il file .uf2 sul drive che appare

### 2. Copiare la Libreria

Copia la cartella `lib` sul tuo RP2040:

```bash
# Con rshell
rshell
> connect serial /dev/ttyACM0  # o COM3 su Windows
> mkdir /pyboard/lib
> cp lib/esp8266_wifi.py /pyboard/lib/

# O con Thonny
# Apri Thonny e copia il file nella cartella lib del dispositivo
```

### 3. Testare la Connessione

Copia uno degli esempi e modificalo con le tue credenziali WiFi:

```python
WIFI_SSID = "TuoSSID"
WIFI_PASSWORD = "TuaPassword"
```

## Uso Base

### Esempio Semplice

```python
from esp8266_wifi import ESP8266WiFi, WiFiManager
import time

# Inizializza ESP8266
esp = ESP8266WiFi(uart_id=0, tx_pin=0, rx_pin=1, debug=True)
wifi_manager = WiFiManager(esp)

# Callback per la connessione
def on_connected(success):
    if success:
        print("Connesso alla WiFi!")

# Connetti alla rete
wifi_manager.set_mode(1)  # Modalità Station
time.sleep(2)
wifi_manager.connect("MioSSID", "MiaPassword", on_connected)

# Loop principale non bloccante
while True:
    wifi_manager.update()
    # Il tuo codice qui
    time.sleep_ms(10)
```

## API Reference

### Classe ESP8266WiFi

Classe di basso livello per comunicazione diretta con ESP8266.

#### Metodi Principali

```python
__init__(uart_id=0, tx_pin=0, rx_pin=1, baudrate=115200, debug=False)
```
Inizializza la comunicazione UART.

```python
test_connection(callback=None)
```
Testa la connessione con ESP8266 (invia comando AT).

```python
reset(callback=None)
```
Resetta l'ESP8266.

```python
set_mode(mode, callback=None)
```
Imposta la modalità WiFi (1=Station, 2=AP, 3=Both).

```python
connect_wifi(ssid, password, callback=None)
```
Connette a una rete WiFi.

```python
disconnect_wifi(callback=None)
```
Disconnette dalla rete WiFi.

```python
get_ip(callback=None)
```
Ottiene l'indirizzo IP assegnato.

```python
http_get(url, callback=None)
```
Esegue una richiesta HTTP GET.

#### Metodi Update

Per ogni operazione, esiste un metodo `update_*` da chiamare nel loop:

- `update_test()`
- `update_reset()`
- `update_set_mode()`
- `update_connect_wifi()`
- `update_disconnect_wifi()`
- `update_get_ip()`
- `update_http_get()`

### Classe WiFiManager

Classe di alto livello che semplifica l'uso gestendo automaticamente gli update.

#### Metodi

```python
__init__(esp8266)
```
Inizializza il manager con un'istanza di ESP8266WiFi.

```python
update()
```
Aggiorna lo stato. **Chiamare continuamente nel loop principale.**

```python
reset(callback=None)
connect(ssid, password, callback=None)
disconnect(callback=None)
get_ip(callback=None)
http_get(url, callback=None)
```

Tutti i metodi sono non bloccanti e usano callback.

```python
is_busy()
```
Restituisce True se un'operazione è in corso.

## Esempi

Il repository include 4 esempi completi:

### 1. Connessione Base (`examples/01_basic_connection.py`)
Mostra come connettersi a una rete WiFi e ottenere l'indirizzo IP.

### 2. Richiesta HTTP (`examples/02_http_request.py`)
Dimostra come fare richieste HTTP GET periodiche.

### 3. Upload Dati Sensore (`examples/03_sensor_data_upload.py`)
Esempio completo che legge la temperatura interna del RP2040 e la carica periodicamente a un server (es. ThingSpeak).

### 4. Controllo Diretto Avanzato (`examples/04_advanced_direct_control.py`)
Mostra come usare direttamente la classe ESP8266WiFi per il massimo controllo.

## Configurazione ESP8266

### Baudrate

Per impostazione predefinita, l'ESP-01 usa 115200 baud. Se il tuo modulo usa un baudrate diverso, puoi:

1. Cambiare il baudrate nella libreria:
```python
esp = ESP8266WiFi(uart_id=0, tx_pin=0, rx_pin=1, baudrate=9600)
```

2. Oppure riconfigurare l'ESP8266 via comandi AT:
```
AT+UART_DEF=115200,8,1,0,0
```

### Firmware

Assicurati che l'ESP-01 abbia un firmware AT aggiornato. Puoi aggiornarlo usando:
- ESP Flash Download Tool
- esptool.py

Firmware consigliato: ESP8266 NonOS AT (versione 2.0 o superiore)

## Troubleshooting

### ESP8266 non risponde

1. Verifica i collegamenti hardware
2. Controlla che CH_PD sia collegato a 3.3V
3. Verifica l'alimentazione (minimo 300mA)
4. Prova a resettare l'ESP8266 (scollega e ricollega l'alimentazione)
5. Abilita il debug: `ESP8266WiFi(debug=True)`

### Connessione WiFi fallisce

1. Verifica SSID e password
2. Assicurati che la rete sia a 2.4GHz (ESP8266 non supporta 5GHz)
3. Controlla la distanza dal router
4. Verifica che la rete non abbia autenticazione enterprise

### Richieste HTTP non funzionano

1. L'ESP-01 base supporta solo HTTP (non HTTPS)
2. Verifica che l'URL sia corretto
3. Alcuni server richiedono header specifici
4. Timeout potrebbe essere troppo breve per server lenti

### Debug

Abilita il debug mode per vedere tutti i comandi AT e le risposte:

```python
esp = ESP8266WiFi(uart_id=0, tx_pin=0, rx_pin=1, debug=True)
```

## Limitazioni

- **Solo HTTP**: ESP-01 non supporta HTTPS nativamente
- **Memoria limitata**: ESP-01 ha solo 1MB di flash
- **Connessioni simultanee**: Limitato a 4-5 connessioni TCP
- **WiFi 2.4GHz**: Non supporta 5GHz

## Roadmap

- [ ] Supporto per TCP/UDP socket
- [ ] Modalità Access Point
- [ ] Server HTTP semplice
- [ ] OTA update tramite WiFi
- [ ] Supporto per MQTT
- [ ] Esempi con sensori comuni

## Contribuire

Contributi benvenuti! Sentiti libero di aprire issue o pull request.

## Licenza

MIT License - Vedi LICENSE per dettagli.

## Crediti

Sviluppato per il progetto RP2040-ESP-Bridge.

## Supporto

Per domande o problemi, apri un issue su GitHub.

## Collegamenti Utili

- [MicroPython Documentation](https://docs.micropython.org/)
- [ESP8266 AT Commands](https://www.espressif.com/sites/default/files/documentation/4a-esp8266_at_instruction_set_en.pdf)
- [RP2040 Datasheet](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf)
- [ESP-01 Module Info](https://www.esp8266.com/wiki/doku.php?id=esp8266-module-family)
