"""
ESP8266 WiFi Library per RP2040 (MicroPython)
Libreria non bloccante per comunicare con ESP8266 ESP-01 tramite comandi AT

Autore: RP2040-ESP-Bridge Project
Licenza: MIT
"""

import machine
import time


class ESP8266WiFi:
    """
    Classe per gestire la comunicazione con ESP8266 ESP-01 in modo non bloccante.

    Utilizza comandi AT per controllare il modulo WiFi senza bloccare l'esecuzione
    del programma principale.
    """

    # Costanti per gli stati
    STATE_IDLE = 0
    STATE_WAITING = 1
    STATE_READY = 2
    STATE_ERROR = 3

    # Timeout predefiniti (in millisecondi)
    DEFAULT_TIMEOUT = 5000
    CONNECT_TIMEOUT = 20000

    def __init__(self, uart_id=0, tx_pin=0, rx_pin=1, baudrate=115200, debug=False):
        """
        Inizializza la connessione UART con l'ESP8266.

        Args:
            uart_id: ID dell'UART da utilizzare (0 o 1)
            tx_pin: Pin TX per UART
            rx_pin: Pin RX per UART
            baudrate: Velocità di comunicazione (default 115200)
            debug: Abilita output di debug
        """
        self.uart = machine.UART(uart_id, baudrate=baudrate, tx=machine.Pin(tx_pin), rx=machine.Pin(rx_pin))
        self.debug = debug
        self.state = self.STATE_IDLE
        self.response_buffer = ""
        self.command_start_time = 0
        self.current_timeout = self.DEFAULT_TIMEOUT
        self.callback = None
        self.is_connected = False

        # Buffer per richieste HTTP
        self.http_response = ""
        self.http_receiving = False

    def _log(self, message):
        """Stampa messaggi di debug se abilitato."""
        if self.debug:
            print(f"[ESP8266] {message}")

    def _send_command(self, command, timeout=None):
        """
        Invia un comando AT all'ESP8266.

        Args:
            command: Comando AT da inviare (senza \\r\\n)
            timeout: Timeout in millisecondi (opzionale)
        """
        if timeout is None:
            timeout = self.DEFAULT_TIMEOUT

        self.state = self.STATE_WAITING
        self.response_buffer = ""
        self.current_timeout = timeout
        self.command_start_time = time.ticks_ms()

        cmd = command + "\r\n"
        self.uart.write(cmd.encode())
        self._log(f"Sent: {command}")

    def _read_response(self):
        """Legge la risposta dall'ESP8266 in modo non bloccante."""
        if self.uart.any():
            data = self.uart.read()
            if data:
                try:
                    self.response_buffer += data.decode('utf-8', 'ignore')
                except:
                    pass

    def _check_response(self, expected_responses):
        """
        Controlla se la risposta contiene uno dei risultati attesi.

        Args:
            expected_responses: Lista di stringhe da cercare nella risposta

        Returns:
            True se trovata una risposta attesa, False altrimenti
        """
        for response in expected_responses:
            if response in self.response_buffer:
                self._log(f"Response: {self.response_buffer.strip()}")
                self.state = self.STATE_READY
                return True

        # Controlla errori
        if "ERROR" in self.response_buffer or "FAIL" in self.response_buffer:
            self._log(f"Error: {self.response_buffer.strip()}")
            self.state = self.STATE_ERROR
            return True

        # Controlla timeout
        if time.ticks_diff(time.ticks_ms(), self.command_start_time) > self.current_timeout:
            self._log("Timeout!")
            self.state = self.STATE_ERROR
            return True

        return False

    def is_busy(self):
        """Verifica se la libreria è occupata con un'operazione."""
        return self.state == self.STATE_WAITING

    def reset(self, callback=None):
        """
        Resetta l'ESP8266 (non bloccante).

        Args:
            callback: Funzione da chiamare al completamento (success: bool)
        """
        self.callback = callback
        self._send_command("AT+RST", timeout=10000)
        self.reset_step = "reset"

    def update_reset(self):
        """Aggiorna lo stato del reset. Chiamare in loop."""
        if self.state != self.STATE_WAITING:
            return

        self._read_response()

        if self.reset_step == "reset":
            if self._check_response(["ready", "OK"]):
                if self.callback:
                    self.callback(self.state == self.STATE_READY)
                return True

        return False

    def test_connection(self, callback=None):
        """
        Testa la connessione con l'ESP8266 (non bloccante).

        Args:
            callback: Funzione da chiamare al completamento (success: bool)
        """
        self.callback = callback
        self._send_command("AT")

    def update_test(self):
        """Aggiorna lo stato del test. Chiamare in loop."""
        if self.state != self.STATE_WAITING:
            return

        self._read_response()

        if self._check_response(["OK"]):
            if self.callback:
                self.callback(self.state == self.STATE_READY)
            return True

        return False

    def set_mode(self, mode, callback=None):
        """
        Imposta la modalità WiFi (non bloccante).

        Args:
            mode: 1=Station, 2=AP, 3=Both
            callback: Funzione da chiamare al completamento (success: bool)
        """
        self.callback = callback
        self._send_command(f"AT+CWMODE={mode}")

    def update_set_mode(self):
        """Aggiorna lo stato del set_mode. Chiamare in loop."""
        if self.state != self.STATE_WAITING:
            return

        self._read_response()

        if self._check_response(["OK"]):
            if self.callback:
                self.callback(self.state == self.STATE_READY)
            return True

        return False

    def connect_wifi(self, ssid, password, callback=None):
        """
        Connette l'ESP8266 a una rete WiFi (non bloccante).

        Args:
            ssid: Nome della rete WiFi
            password: Password della rete
            callback: Funzione da chiamare al completamento (success: bool)
        """
        self.callback = callback
        self._send_command(f'AT+CWJAP="{ssid}","{password}"', timeout=self.CONNECT_TIMEOUT)

    def update_connect_wifi(self):
        """Aggiorna lo stato della connessione WiFi. Chiamare in loop."""
        if self.state != self.STATE_WAITING:
            return

        self._read_response()

        if self._check_response(["WIFI GOT IP", "OK"]):
            self.is_connected = (self.state == self.STATE_READY)
            if self.callback:
                self.callback(self.state == self.STATE_READY)
            return True

        return False

    def disconnect_wifi(self, callback=None):
        """
        Disconnette l'ESP8266 dalla rete WiFi (non bloccante).

        Args:
            callback: Funzione da chiamare al completamento (success: bool)
        """
        self.callback = callback
        self._send_command("AT+CWQAP")

    def update_disconnect_wifi(self):
        """Aggiorna lo stato della disconnessione WiFi. Chiamare in loop."""
        if self.state != self.STATE_WAITING:
            return

        self._read_response()

        if self._check_response(["OK"]):
            self.is_connected = False
            if self.callback:
                self.callback(self.state == self.STATE_READY)
            return True

        return False

    def get_ip(self, callback=None):
        """
        Ottiene l'indirizzo IP assegnato (non bloccante).

        Args:
            callback: Funzione da chiamare al completamento (success: bool, ip: str)
        """
        self.callback = callback
        self._send_command("AT+CIFSR")

    def update_get_ip(self):
        """Aggiorna lo stato della richiesta IP. Chiamare in loop."""
        if self.state != self.STATE_WAITING:
            return

        self._read_response()

        if self._check_response(["OK"]):
            # Estrai l'IP dalla risposta
            ip = "0.0.0.0"
            if "STAIP" in self.response_buffer:
                lines = self.response_buffer.split('\n')
                for line in lines:
                    if "STAIP" in line:
                        ip = line.split('"')[1] if '"' in line else "0.0.0.0"
                        break

            if self.callback:
                self.callback(self.state == self.STATE_READY, ip)
            return True

        return False

    def http_get(self, url, callback=None):
        """
        Esegue una richiesta HTTP GET (non bloccante).

        Args:
            url: URL da richiedere (es: "http://api.example.com/data")
            callback: Funzione da chiamare al completamento (success: bool, data: str)
        """
        self.callback = callback
        self.http_response = ""

        # Parsing URL
        if url.startswith("http://"):
            url = url[7:]
        elif url.startswith("https://"):
            # ESP-01 base non supporta HTTPS
            if self.callback:
                self.callback(False, "HTTPS non supportato")
            return

        parts = url.split('/', 1)
        host = parts[0]
        path = '/' + parts[1] if len(parts) > 1 else '/'

        self.http_host = host
        self.http_path = path
        self.http_step = "start"

        # Inizia connessione TCP
        self._send_command(f'AT+CIPSTART="TCP","{host}",80', timeout=10000)

    def update_http_get(self):
        """Aggiorna lo stato della richiesta HTTP. Chiamare in loop."""
        if self.state != self.STATE_WAITING and self.http_step != "receiving":
            return

        self._read_response()

        if self.http_step == "start":
            if self._check_response(["CONNECT", "OK", "ALREADY CONNECTED"]):
                if self.state == self.STATE_READY or "ALREADY CONNECTED" in self.response_buffer:
                    # Connessione riuscita, invia richiesta HTTP
                    request = f"GET {self.http_path} HTTP/1.1\r\nHost: {self.http_host}\r\nConnection: close\r\n\r\n"
                    self._send_command(f"AT+CIPSEND={len(request)}")
                    self.http_step = "send_length"
                else:
                    if self.callback:
                        self.callback(False, "Connessione TCP fallita")
                    return True

        elif self.http_step == "send_length":
            if self._check_response([">", "OK"]):
                if self.state == self.STATE_READY or ">" in self.response_buffer:
                    # Invia dati
                    request = f"GET {self.http_path} HTTP/1.1\r\nHost: {self.http_host}\r\nConnection: close\r\n\r\n"
                    self.uart.write(request.encode())
                    self.http_step = "receiving"
                    self.http_receiving = True
                    self.state = self.STATE_WAITING
                    self.command_start_time = time.ticks_ms()
                    self.current_timeout = 15000
                else:
                    if self.callback:
                        self.callback(False, "Invio dati fallito")
                    return True

        elif self.http_step == "receiving":
            # Continua a leggere fino a quando non ricevi CLOSED o timeout
            if "+IPD," in self.response_buffer:
                self.http_response = self.response_buffer

            if "CLOSED" in self.response_buffer or time.ticks_diff(time.ticks_ms(), self.command_start_time) > self.current_timeout:
                self.http_receiving = False
                self.state = self.STATE_READY

                # Estrai il body della risposta HTTP
                body = ""
                if "+IPD," in self.http_response:
                    # Cerca l'header/body separator
                    parts = self.http_response.split("\r\n\r\n")
                    if len(parts) > 1:
                        body = parts[1]

                if self.callback:
                    self.callback(True, body)
                return True

        return False


class WiFiManager:
    """
    Gestore di alto livello per semplificare l'uso dell'ESP8266.
    Gestisce automaticamente la macchina a stati in modo non bloccante.
    """

    def __init__(self, esp8266):
        """
        Inizializza il WiFiManager.

        Args:
            esp8266: Istanza di ESP8266WiFi
        """
        self.esp = esp8266
        self.current_operation = None
        self.operation_callback = None

    def update(self):
        """
        Aggiorna lo stato delle operazioni. Chiamare continuamente nel loop principale.

        Returns:
            True se un'operazione è completata, False altrimenti
        """
        if self.current_operation == "reset":
            return self.esp.update_reset()
        elif self.current_operation == "test":
            return self.esp.update_test()
        elif self.current_operation == "set_mode":
            return self.esp.update_set_mode()
        elif self.current_operation == "connect":
            return self.esp.update_connect_wifi()
        elif self.current_operation == "disconnect":
            return self.esp.update_disconnect_wifi()
        elif self.current_operation == "get_ip":
            return self.esp.update_get_ip()
        elif self.current_operation == "http_get":
            return self.esp.update_http_get()

        return False

    def reset(self, callback=None):
        """Resetta l'ESP8266."""
        self.current_operation = "reset"
        self.operation_callback = callback
        self.esp.reset(callback)

    def test(self, callback=None):
        """Testa la connessione."""
        self.current_operation = "test"
        self.operation_callback = callback
        self.esp.test_connection(callback)

    def set_mode(self, mode, callback=None):
        """Imposta la modalità WiFi."""
        self.current_operation = "set_mode"
        self.operation_callback = callback
        self.esp.set_mode(mode, callback)

    def connect(self, ssid, password, callback=None):
        """Connette alla rete WiFi."""
        self.current_operation = "connect"
        self.operation_callback = callback
        self.esp.connect_wifi(ssid, password, callback)

    def disconnect(self, callback=None):
        """Disconnette dalla rete WiFi."""
        self.current_operation = "disconnect"
        self.operation_callback = callback
        self.esp.disconnect_wifi(callback)

    def get_ip(self, callback=None):
        """Ottiene l'indirizzo IP."""
        self.current_operation = "get_ip"
        self.operation_callback = callback
        self.esp.get_ip(callback)

    def http_get(self, url, callback=None):
        """Esegue una richiesta HTTP GET."""
        self.current_operation = "http_get"
        self.operation_callback = callback
        self.esp.http_get(url, callback)

    def is_busy(self):
        """Verifica se il manager è occupato."""
        return self.esp.is_busy() or self.current_operation is not None
