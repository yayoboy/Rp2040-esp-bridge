# Guida al Setup Hardware

## Schema Collegamenti Dettagliato

### Collegamento Base

```
RP2040 (Raspberry Pi Pico)
═══════════════════════════════════════════════════════════

Pin 36 (3V3 OUT) ──────────────┬──────────> ESP-01 VCC
                               │
                               └──────────> ESP-01 CH_PD

Pin 38 (GND) ──────────────────────────────> ESP-01 GND

Pin 1 (GP0/UART0 TX) ──────────────────────> ESP-01 RX

Pin 2 (GP1/UART0 RX) ──────────────────────> ESP-01 TX


ESP-01 Pinout (vista dall'alto con antenna verso l'alto):
═══════════════════════════════════════════════════════════

    ┌───────────┐
    │  ANTENNA  │
    └───────────┘
    ┌───────────┐
    │ • •       │  • = Pin header
    │ • •   ESP │
    │ • • 8266  │
    │ • •  01   │
    └───────────┘
    │ │ │ │ │ │ │ │
    1 2 3 4 5 6 7 8

Pin 1: GND
Pin 2: GPIO2 (non usato)
Pin 3: GPIO0 (non usato, lasciare scollegato o HIGH per boot normale)
Pin 4: RX (riceve da TX del Pico)
Pin 5: TX (trasmette a RX del Pico)
Pin 6: CH_PD (chip enable, collegare a 3.3V)
Pin 7: RESET (non usato, può essere collegato a 3.3V o lasciato scollegato)
Pin 8: VCC (alimentazione 3.3V)
```

## Alimentazione

### Opzione 1: Alimentazione Diretta dal Pico (per test)

Se usi solo il Pico connesso via USB per test leggeri:

```
USB (Computer) ──> Pico (3V3 OUT) ──> ESP-01 (VCC)
```

**ATTENZIONE**: L'ESP-01 può consumare fino a 300mA durante la trasmissione.
Il regolatore del Pico potrebbe non essere sufficiente per uso prolungato.

### Opzione 2: Alimentazione Esterna (consigliato)

Per progetti stabili, usa un'alimentazione dedicata:

```
Battery/Power Supply (3.7V-5V)
    │
    ├──> Regolatore 3.3V (es. AMS1117-3.3)
    │         │
    │         ├──> Condensatore 10µF ──> GND
    │         │
    │         └──> ESP-01 VCC + Pico 3V3 IN
    │
    └──> GND comune
```

**Componenti consigliati:**
- Regolatore: AMS1117-3.3 o LD1117V33
- Condensatori: 10µF (input), 22µF (output)
- Corrente minima: 500mA

## Schema Completo con Alimentazione Esterna

```
                     ┌────────────┐
    5V Power ────────┤ AMS1117    │
                     │  3.3V      │
    GND ─────────────┤            ├──── 3.3V ────┬───> Pico 3V3
                     └────────────┘              │
                            │                    ├───> ESP-01 VCC
                          10µF                   │
                            │                    └───> ESP-01 CH_PD
                           GND
                                                 22µF
                                                  │
                                                 GND

    Pico GP0 (TX) ─────────────────────────────> ESP-01 RX
    Pico GP1 (RX) ─────────────────────────────> ESP-01 TX
    Common GND ─────────────────────────────────> ESP-01 GND
```

## Lista Componenti

### Essenziali
- [ ] Raspberry Pi Pico (o altro board RP2040)
- [ ] ESP8266 ESP-01 (o ESP-01S)
- [ ] Breadboard
- [ ] Cavetti jumper (maschio-maschio e maschio-femmina)
- [ ] Cavo USB per Pico

### Per Alimentazione Stabile (consigliato)
- [ ] Regolatore 3.3V (AMS1117-3.3 o simile)
- [ ] Condensatore 10µF
- [ ] Condensatore 22µF
- [ ] Alimentatore 5V

### Opzionali
- [ ] Pulsante per reset ESP-01
- [ ] LED + resistenza 220Ω per indicazione stato
- [ ] Header da 2x4 pin (2mm) per ESP-01

## Procedura di Collegamento

### Step 1: Verifica i Componenti

Prima di iniziare, verifica che:
1. Il Pico abbia MicroPython installato
2. L'ESP-01 abbia il firmware AT (versione 2.0+)
3. Tutti i componenti siano funzionanti

### Step 2: Monta sulla Breadboard

1. Inserisci il Pico sulla breadboard
2. Inserisci l'ESP-01 (usa un adapter se necessario)
3. Lascia spazio sufficiente tra i componenti

### Step 3: Collegamenti di Alimentazione

**ATTENZIONE**: Collega sempre prima il GND!

1. Collega GND comune
2. Collega VCC (3.3V)
3. Collega CH_PD a VCC

### Step 4: Collegamenti UART

1. Pico GP0 (TX) → ESP-01 RX
2. Pico GP1 (RX) → ESP-01 TX

**ATTENZIONE**: Non invertire TX e RX!

### Step 5: Verifica

Prima di dare alimentazione:

1. Verifica che non ci siano cortocircuiti
2. Controlla che VCC sia a 3.3V (NON 5V!)
3. Verifica tutti i collegamenti con un multimetro

### Step 6: Prima Accensione

1. Collega l'alimentazione
2. Il LED rosso dell'ESP-01 dovrebbe accendersi
3. Apri un terminale seriale sul Pico
4. Esegui uno degli esempi

## Test del Setup

### Test 1: Alimentazione

```python
from machine import Pin
import time

# Il LED dell'ESP-01 dovrebbe essere acceso
print("ESP-01 alimentato: LED rosso acceso?")
time.sleep(2)
```

### Test 2: Comunicazione UART

```python
from machine import UART, Pin

uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1))

# Invia comando AT
uart.write(b'AT\r\n')
time.sleep(0.5)

# Leggi risposta
if uart.any():
    response = uart.read()
    print("Risposta:", response)
    if b'OK' in response:
        print("✓ Comunicazione OK!")
    else:
        print("✗ Risposta inaspettata")
else:
    print("✗ Nessuna risposta")
```

## Troubleshooting Hardware

### Problema: ESP-01 non si accende (LED spento)

**Possibili cause:**
- Alimentazione insufficiente
- VCC non collegato correttamente
- ESP-01 difettoso

**Soluzioni:**
1. Verifica tensione VCC con multimetro (deve essere 3.3V)
2. Controlla collegamenti alimentazione
3. Prova con alimentazione esterna
4. Testa l'ESP-01 su un altro setup

### Problema: LED acceso ma nessuna risposta ai comandi AT

**Possibili cause:**
- CH_PD non collegato a VCC
- Baudrate errato
- TX/RX invertiti
- ESP-01 in modalità flash (GPIO0 LOW)

**Soluzioni:**
1. Verifica CH_PD collegato a 3.3V
2. Prova baudrate diversi (9600, 115200)
3. Controlla TX/RX (TX Pico → RX ESP01)
4. Assicurati che GPIO0 sia HIGH o scollegato

### Problema: Reset casuali dell'ESP-01

**Possibili cause:**
- Alimentazione instabile
- Condensatori mancanti
- Picchi di corrente

**Soluzioni:**
1. Aggiungi condensatore 100µF vicino a VCC/GND dell'ESP-01
2. Usa alimentazione esterna dedicata
3. Riduci lunghezza cavi di alimentazione

### Problema: Connessione WiFi instabile

**Possibili cause:**
- Alimentazione insufficiente durante TX
- Interferenze
- Distanza dal router

**Soluzioni:**
1. Usa alimentazione esterna con almeno 500mA
2. Aggiungi condensatori di decoupling
3. Avvicina il setup al router per test
4. Riduci potenza trasmissione (comando AT+RFPOWER)

## Schemi Alternativi

### Uso con UART1 invece di UART0

```python
# Nel codice, cambia:
esp = ESP8266WiFi(uart_id=1, tx_pin=4, rx_pin=5)

# Collegamenti:
# Pico GP4 (UART1 TX) → ESP-01 RX
# Pico GP5 (UART1 RX) → ESP-01 TX
```

### Aggiunta Reset Button

```
                    ┌────┐
    3.3V ───────────┤    ├───────> ESP-01 RESET
                    └────┘
                      │
                      │ Push Button
                      │
                     GND
```

### Aggiunta LED Indicatore Stato

```
    Pico GP15 ──────┐
                    │
                   ╱│  LED
                  ╲ │
                   ╲│
                    │
                   220Ω
                    │
                   GND
```

## Consigli Pratici

1. **Usa un breadboard dedicato** per ESP-01 per evitare scollegamenti accidentali
2. **Aggiungi sempre condensatori** vicino all'ESP-01 (almeno 10µF)
3. **Usa cavi corti** per i collegamenti di alimentazione
4. **Tieni l'antenna libera** da ostacoli metallici
5. **Non alimentare mai l'ESP-01 a 5V** - danneggerà il modulo!
6. **Usa header adapter** per ESP-01 se disponibile

## Risorse Aggiuntive

- [ESP-01 Datasheet](https://www.esp8266.com/wiki/doku.php?id=esp8266-module-family)
- [RP2040 Pinout](https://datasheets.raspberrypi.com/pico/Pico-R3-A4-Pinout.pdf)
- [MicroPython UART Documentation](https://docs.micropython.org/en/latest/library/machine.UART.html)
