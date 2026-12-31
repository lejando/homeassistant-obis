import time

import pytest


def wait_for(condition, timeout: float = 10) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.05)
    return False


@pytest.mark.parametrize(
    ('setup', 'connected', 'options'),
    [
        (
            'setup_mqtt',
            'connected',
            lambda port: {'mqtt_host': '127.0.0.1', 'mqtt_port': port, 'mqtt_discovery': False},
        ),
        (
            'setup_openwb_mqtt',
            'openwb_connected',
            lambda port: {'openwb_enabled': True, 'openwb_mqtt_host': '127.0.0.1', 'openwb_mqtt_port': port},
        ),
    ],
    ids=['home_assistant', 'openwb'],
)
def test_connects_when_broker_becomes_available_after_start(
    make_reader, free_port, start_broker, caplog, setup, connected, options
):
    reader = make_reader(**options(free_port))

    getattr(reader, setup)()
    assert wait_for(lambda: 'fehlgeschlagen' in caplog.text), 'erster Versuch muss scheitern und geloggt werden'
    assert not getattr(reader, connected)

    start_broker(free_port)

    assert wait_for(lambda: getattr(reader, connected))
