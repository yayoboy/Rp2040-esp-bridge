# Riferimento Comandi AT per ESP8266

Questa è una guida rapida ai comandi AT più utili per ESP8266 ESP-01.

## Comandi Base

### Test Connessione
```
AT
```
Risposta: `OK`

Verifica che l'ESP8266 risponda ai comandi.

### Reset
```
AT+RST
```
Risposta: `OK` seguito da `ready`

Resetta il modulo.

### Informazioni Versione
```
AT+GMR
```
Mostra la versione del firmware AT.

### Modalità Sleep
```
AT+SLEEP=<sleep_mode>
```
- 0: Disabilita sleep mode
- 1: Light sleep
- 2: Modem sleep

## Configurazione WiFi

### Imposta Modalità WiFi
```
AT+CWMODE=<mode>
```
- 1: Station mode (client)
- 2: SoftAP mode (access point)
- 3: SoftAP + Station mode

Esempio:
```
AT+CWMODE=1
```

### Connetti a Rete WiFi
```
AT+CWJAP="<ssid>","<password>"
```

Esempio:
```
AT+CWJAP="MiaRete","MiaPassword"
```

Risposta: `WIFI CONNECTED` seguito da `WIFI GOT IP` e `OK`

### Disconnetti da Rete
```
AT+CWQAP
```

### Lista Reti Disponibili
```
AT+CWLAP
```

Mostra tutte le reti WiFi disponibili.

### Ottieni Indirizzo IP
```
AT+CIFSR
```

Risposta:
```
+CIFSR:STAIP,"192.168.1.100"
+CIFSR:STAMAC,"xx:xx:xx:xx:xx:xx"
OK
```

### Configura IP Statico
```
AT+CIPSTA="<ip>","<gateway>","<netmask>"
```

Esempio:
```
AT+CIPSTA="192.168.1.100","192.168.1.1","255.255.255.0"
```

### Modalità DHCP
```
AT+CWDHCP=<mode>,<en>
```
- mode: 0=SoftAP, 1=Station, 2=Both
- en: 0=Disable, 1=Enable

Esempio (abilita DHCP per Station):
```
AT+CWDHCP=1,1
```

## Comandi TCP/IP

### Modalità Connessione
```
AT+CIPMUX=<mode>
```
- 0: Connessione singola
- 1: Connessioni multiple

### Avvia Connessione TCP
```
AT+CIPSTART="<type>","<remote_ip>",<remote_port>
```

Esempio:
```
AT+CIPSTART="TCP","192.168.1.1",80
```

### Avvia Connessione UDP
```
AT+CIPSTART="UDP","<remote_ip>",<remote_port>,<local_port>
```

### Invia Dati
```
AT+CIPSEND=<length>
```

Dopo aver ricevuto `>`, invia i dati.

Esempio:
```
AT+CIPSEND=5
>HELLO
```

### Chiudi Connessione
```
AT+CIPCLOSE
```

### Ottieni Stato Connessione
```
AT+CIPSTATUS
```

### Imposta Timeout
```
AT+CIPSTO=<time>
```

Tempo in secondi (0-7200). Default: 180

## Comandi Server TCP

### Abilita Server
```
AT+CIPSERVER=<mode>,<port>
```
- mode: 0=Chiudi server, 1=Apri server
- port: Porta del server (default 333)

Esempio (server su porta 80):
```
AT+CIPSERVER=1,80
```

### Imposta Timeout Server
```
AT+CIPSTO=<time>
```

## Configurazione UART

### Imposta Baudrate (Temporaneo)
```
AT+UART_CUR=<baudrate>,<databits>,<stopbits>,<parity>,<flow_control>
```

Esempio (115200, 8N1, no flow control):
```
AT+UART_CUR=115200,8,1,0,0
```

### Imposta Baudrate (Permanente)
```
AT+UART_DEF=<baudrate>,<databits>,<stopbits>,<parity>,<flow_control>
```

Salvato in flash, persiste dopo reset.

## Comandi Avanzati

### Modalità Trasparente
```
AT+CIPMODE=<mode>
```
- 0: Modalità normale
- 1: Modalità trasparente (passthrough)

### Invia Ping
```
AT+PING="<host>"
```

Esempio:
```
AT+PING="www.google.com"
```

### Imposta DNS
```
AT+CIPDNS=<enable>,<DNS_server1>,<DNS_server2>
```

Esempio:
```
AT+CIPDNS=1,"8.8.8.8","8.8.4.4"
```

### Auto-Connect all'avvio
```
AT+CWAUTOCONN=<enable>
```
- 0: Disabilita auto-connect
- 1: Abilita auto-connect

### Imposta Hostname
```
AT+CWHOSTNAME="<hostname>"
```

### Imposta Potenza RF
```
AT+RFPOWER=<power>
```
- power: 0-82 (0.25dBm per step)

Esempio (massima potenza):
```
AT+RFPOWER=82
```

## Comandi di Sistema

### Salva Configurazione
```
AT+SYSSTORE=<mode>
```
- 0: Non salvare configurazione in flash
- 1: Salva configurazione in flash

### Factory Reset
```
AT+RESTORE
```

Ripristina le impostazioni di fabbrica.

### Deep Sleep
```
AT+GSLP=<time>
```

Tempo in millisecondi.

### Aggiorna Firmware (OTA)
```
AT+CIUPDATE
```

Aggiorna il firmware via OTA.

## Risposte Comuni

### Risposte di Successo
- `OK`: Comando eseguito con successo
- `SEND OK`: Dati inviati con successo
- `>`: Pronto per ricevere dati

### Risposte di Errore
- `ERROR`: Comando non valido o errore generico
- `FAIL`: Operazione fallita
- `busy p...`: Modulo occupato, riprova

### Messaggi di Stato
- `WIFI CONNECTED`: Connesso alla rete WiFi
- `WIFI GOT IP`: IP assegnato
- `WIFI DISCONNECT`: Disconnesso dalla rete
- `+IPD,<len>:<data>`: Dati ricevuti
- `CLOSED`: Connessione chiusa

## Richiesta HTTP Completa (Esempio)

### GET Request

1. Imposta modalità connessione singola:
```
AT+CIPMUX=0
```

2. Connetti al server:
```
AT+CIPSTART="TCP","httpbin.org",80
```

3. Prepara invio:
```
AT+CIPSEND=60
```

4. Invia richiesta HTTP (dopo aver ricevuto `>`):
```
GET /get HTTP/1.1
Host: httpbin.org
Connection: close

```

5. Attendi risposta (inizierà con `+IPD,<len>:`)

6. Chiudi connessione (se non si chiude automaticamente):
```
AT+CIPCLOSE
```

## Note Importanti

1. **Terminator**: Tutti i comandi devono terminare con `\r\n` (CR+LF)

2. **Case Sensitive**: I comandi AT NON sono case-sensitive, ma i parametri potrebbero esserlo

3. **Timeout**: Alcuni comandi richiedono tempo per completare (es. CWJAP può richiedere 20 secondi)

4. **Echo**: Di default, l'ESP8266 fa echo dei comandi. Può essere disabilitato con `ATE0`

5. **Risposte Multiple**: Alcuni comandi generano più righe di risposta

6. **Buffer**: L'ESP-01 ha buffer limitato, non inviare dati troppo velocemente

## Sequenza Tipica di Setup

```
1. AT                      // Test
2. AT+RST                  // Reset
3. AT+CWMODE=1             // Modalità Station
4. AT+CWJAP="ssid","pwd"   // Connetti WiFi
5. AT+CIFSR                // Verifica IP
6. AT+CIPMUX=0             // Connessione singola
```

## Debugging

### Abilita Echo
```
ATE1
```

### Disabilita Echo
```
ATE0
```

### Verifica Configurazione
```
AT+CWMODE?    // Modalità WiFi corrente
AT+CWJAP?     // SSID connesso
AT+CIPSTATUS  // Stato connessioni
AT+GMR        // Versione firmware
```

## Risorse Aggiuntive

- [Espressif AT Command Set](https://www.espressif.com/sites/default/files/documentation/4a-esp8266_at_instruction_set_en.pdf)
- [ESP8266 Community Forum](https://www.esp8266.com/viewforum.php?f=13)

## Tips & Tricks

1. **Aumentare Stabilità**: Aggiungi delay tra i comandi (almeno 100ms)

2. **Gestione Errori**: Implementa sempre retry logic per comandi critici

3. **Buffer Overflow**: Se ricevi `busy p...`, aspetta più tempo tra i comandi

4. **Memoria**: L'ESP-01 ha memoria limitata, non tenere troppe connessioni aperte

5. **Wifi Instabile**: Se CWJAP fallisce spesso, prova a:
   - Ridurre potenza TX (AT+RFPOWER)
   - Aumentare timeout
   - Verificare alimentazione

6. **HTTP**: Per richieste HTTP robuste, controlla sempre:
   - Content-Length nell'header
   - Connection: close per chiusura automatica
   - Timeout adeguati per server lenti
