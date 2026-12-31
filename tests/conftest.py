import json
import socket
import threading
from pathlib import Path

import pytest

from obis_reader import OBISReader, load_config

MQTT_CONNACK_ACCEPTED = b'\x20\x02\x00\x00'


class MiniBroker:
    """Nimmt MQTT-Verbindungen an und bestätigt sie, mehr nicht."""

    def __init__(self, port: int):
        self._server = socket.create_server(('127.0.0.1', port))
        self._connections = []
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while True:
            try:
                connection, _ = self._server.accept()
            except OSError:
                return
            self._connections.append(connection)
            connection.recv(4096)
            connection.sendall(MQTT_CONNACK_ACCEPTED)

    def close(self):
        self._server.close()
        for connection in self._connections:
            connection.close()


class RecordingClient:
    """Ersetzt den paho-Client und merkt sich die gesendeten Nachrichten."""

    def __init__(self):
        self.messages = {}

    def publish(self, topic, payload, retain=False):
        self.messages[topic] = payload


@pytest.fixture
def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        return probe.getsockname()[1]


@pytest.fixture
def start_broker():
    brokers = []

    def start(port: int) -> MiniBroker:
        brokers.append(MiniBroker(port))
        return brokers[-1]

    yield start
    for broker in brokers:
        broker.close()


@pytest.fixture
def make_reader(tmp_path: Path):
    """Erzeugt einen Reader aus Optionen, wie der Supervisor sie schreibt."""
    readers = []

    def make(**options) -> OBISReader:
        path = tmp_path / 'options.json'
        path.write_text(json.dumps(options), encoding='utf-8')
        readers.append(OBISReader(load_config(str(path))))
        return readers[-1]

    yield make
    for reader in readers:
        for client in (reader.mqtt_client, reader.openwb_client):
            if client and not isinstance(client, RecordingClient):
                client.disconnect()
                client.loop_stop()
        reader.logger.handlers.clear()


@pytest.fixture
def recording_client() -> RecordingClient:
    return RecordingClient()
