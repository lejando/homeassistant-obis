import json
from pathlib import Path

import yaml

ADDON_CONFIG = Path(__file__).parent.parent / 'obis-d0-reader' / 'config.yaml'

CUSTOM_OPTIONS = {
    'mqtt_topic_mode': 'custom',
    'mqtt_base_topic': 'base',
    'meter_name': 'winterfell',
    'mqtt_custom_topics': [
        {'source': 'power_total', 'topic': 'nodered/power'},
        {'source': '1-0:1.8.0*255', 'topic': 'grafana/import'},
    ],
}


def test_every_option_is_declared_in_schema():
    """Der Supervisor verwirft Optionen, die nicht im Schema stehen."""
    addon = yaml.safe_load(ADDON_CONFIG.read_text(encoding='utf-8'))

    assert set(addon['options']) - set(addon['schema']) == set()


def test_values_are_published_to_custom_topics(make_reader, recording_client):
    reader = make_reader(**CUSTOM_OPTIONS)
    reader.mqtt_client = recording_client
    reader.connected = True

    reader.publish_values({
        '1-0:16.7.0*255': '500',
        '1-0:1.8.0*255': '1234.5',
        '1-0:32.7.0*255': '230.1',
    })

    assert recording_client.messages['nodered/power'] == '500'
    assert recording_client.messages['grafana/import'] == '1234.5'
    assert recording_client.messages['base/voltage_l1/state'] == '230.1'


def test_discovery_announces_custom_topics(make_reader, recording_client):
    reader = make_reader(**CUSTOM_OPTIONS)
    reader.mqtt_client = recording_client

    reader.publish_discovery()

    def state_topic(sensor):
        return json.loads(recording_client.messages[f'homeassistant/sensor/winterfell_{sensor}/config'])['state_topic']

    assert state_topic('power_total') == 'nodered/power'
    assert state_topic('total_energy_import') == 'grafana/import'
    assert state_topic('voltage_l1') == 'base/voltage_l1/state'
