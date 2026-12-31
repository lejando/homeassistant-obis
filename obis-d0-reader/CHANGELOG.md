# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- `mqtt_custom_topics` is now a list of entries with `source` and `topic` instead of a dictionary
  - The previous format never reached the add-on, so existing entries have to be added again

### Fixed
- Connections to the MQTT and openWB brokers are now retried if the broker is not reachable when the add-on starts
  - Previously all values were discarded until the add-on was restarted manually
- `mqtt_topic_mode: custom` had no effect because the Supervisor removed `mqtt_custom_topics` from the configuration
- MQTT Discovery now announces the custom topic for redirected sensors

## [1.3.2] - 2026-11-24

### Changed
- Base image updated to Python 3.13 and Alpine 3.22
  - Previously Python 3.11 and Alpine 3.18
  - Applies to all architectures (aarch64, amd64, armhf, armv7, i386)

## [1.3.1] - 2025-11-23

### Fixed
- MQTT Callback API VERSION2 compatibility
  - Fixed callback signatures for on_connect and on_disconnect
  - Changed from (client, userdata, flags, rc) to (client, userdata, flags, reason_code, properties)
  - Fixed TypeError: "takes 5 positional arguments but 6 were given"
  - Applies to both Home Assistant and openWB MQTT clients

## [1.3.0] - 2025-11-23

### Added
- **Automatic current calculation** for meters that don't provide current values
  - Calculates current from power and voltage using I = P / U
  - Applies to all three phases (L1, L2, L3)
  - Only calculates if current values are missing but power and voltage are available
  - Logged in debug mode: "Berechnet L1 Strom: X.XX A (aus XXX W / XXX V)"

### Improved
- Raw data logging in debug mode (first 200 characters)
  - Helps troubleshooting meter compatibility issues
  - Shows actual OBIS codes received from meter

### Fixed
- Current sensors showing "unknown" when meter doesn't provide current measurements
  - Many easyMeter and similar models only provide power and voltage
  - Calculated values now appear as proper sensor readings

## [1.2.4] - 2025-11-23

### Security
- Removed debug logging that could expose sensitive configuration information
  - No password or credential information is logged anymore
  - Improved security and privacy

## [1.2.3] - 2025-11-23

### Fixed
- Password field persistence issue
  - Changed schema from `password?` to `str?` for better compatibility
  - Passwords and usernames should now persist across restarts

## [1.2.2] - 2025-11-23

### Fixed
- Updated MQTT Callback API from VERSION1 to VERSION2
  - Removed deprecation warning
  - Compatible with paho-mqtt 2.x

## [1.2.1] - 2025-11-23

### Fixed
- Schema validation error in config.yaml
  - Removed invalid regex pattern for `mqtt_custom_topics` field
  - Fixed "unbalanced parenthesis" error during add-on update
  - Dictionary fields (like `mqtt_custom_topics`) are validated in Python code, not in schema

## [1.2.0] - 2025-11-23

### Added
- **openWB Integration** - Direct integration with openWB (Open Wallbox) for EV charging control
  - Dual MQTT support: Send data to Home Assistant AND openWB simultaneously
  - Two independent MQTT client connections running in parallel
  - Automatic format conversion for openWB requirements
  - Configuration options:
    - `openwb_enabled` - Enable/disable openWB integration
    - `openwb_mqtt_host` - openWB MQTT broker hostname/IP
    - `openwb_mqtt_port` - openWB MQTT broker port
    - `openwb_mqtt_user` - Optional authentication username
    - `openwb_mqtt_password` - Optional authentication password
    - `openwb_device_id` - Counter device ID in openWB (default: 8)

### Features
- **openWB MQTT Topics** - Automatic publishing to openWB-specific topics:
  - `openWB/set/mqtt/counter/{id}/get/power` - Total power in W
  - `openWB/set/mqtt/counter/{id}/get/imported` - Imported energy in Wh
  - `openWB/set/mqtt/counter/{id}/get/exported` - Exported energy in Wh
  - `openWB/set/mqtt/counter/{id}/get/currents` - Phase currents as JSON array
  - `openWB/set/mqtt/counter/{id}/get/frequency` - Grid frequency in Hz
  - `openWB/set/mqtt/counter/{id}/get/voltages` - Phase voltages as JSON array
  - `openWB/set/mqtt/counter/{id}/get/powers` - Phase powers as JSON array
- **Automatic data conversion**:
  - Energy values: kWh → Wh (multiply by 1000)
  - Phase data: Formatted as JSON arrays `[L1, L2, L3]`
  - Decimal format: International format with decimal point
  - Retain flag: All topics published with `retain=true`
- **Phase-based load management** - Supports openWB's intelligent charging control
- **Independent MQTT connections** - Home Assistant and openWB operate independently

### Documentation
- Comprehensive openWB integration guide in DOCS.md
  - What is openWB and use cases
  - Detailed configuration parameter descriptions
  - MQTT topic mapping tables
  - OBIS code to openWB topic conversion
  - Configuration examples (basic, with auth, multi-counter)
  - Troubleshooting guide for openWB integration
  - Setup instructions for openWB web interface
- Updated README.md with openWB integration section
  - Quick start configuration
  - Feature overview
  - Setup instructions
- Added translations for openWB configuration fields (English & German)
  - Detailed field descriptions in configuration UI
  - Contextual help for all openWB parameters

### Technical Details
- Second MQTT client instance (`openwb_client`) with independent connection management
- Connection callbacks for monitoring openWB MQTT status
- Automatic reconnection handling for both MQTT connections
- Proper cleanup on shutdown for both clients
- Logging of all openWB publish operations

### Use Cases
This update enables:
- **EV Charging Control** - Use your electricity meter for intelligent wallbox control
- **PV Surplus Charging** - Optimize solar power usage for EV charging
- **Grid Load Management** - Prevent overload with phase-based charging control
- **Home Energy Monitoring** - Track total household consumption including EV charging

## [1.1.1] - 2025-11-23

### Added
- Translation files for configuration UI (en.yaml, de.yaml)
  - Field descriptions appear below each configuration parameter in Home Assistant
  - Multi-language support (English and German)
  - Detailed help texts for all configuration options
  - Contextual guidance and examples for each parameter

### Improved
- Configuration UI experience in Home Assistant
- User guidance with inline help texts like professional add-ons
- Better discoverability of configuration options
- Reduced need to consult external documentation

## [1.1.0] - 2025-11-23

### Added
- Complete English translation of all documentation
- Comprehensive configuration documentation (DOCS.md)
  - Detailed parameter explanations with examples
  - Configuration examples for different use cases
  - Troubleshooting guide for common issues
  - Best practices and recommendations
- Extensive inline comments in config.yaml
  - Clear descriptions for each parameter
  - Practical examples and default values
  - How to find/test each value
- Release process documentation (.dev/RELEASE_PROCESS.md)
  - How Home Assistant detects updates
  - Step-by-step release workflow
  - Versioning best practices

### Changed
- All documentation now in English (README.md, INSTALL.md, etc.)
- Improved configuration UI experience in Home Assistant
- Enhanced user guidance for setup and configuration

### Documentation
- README.md: Fully translated to English
- INSTALL.md: Complete step-by-step guide in English
- repository.yaml: English descriptions
- obis-d0-reader/README.md: English add-on documentation
- obis-d0-reader/CHANGELOG.md: English changelog
- obis-d0-reader/DOCS.md: New comprehensive configuration guide
- obis-d0-reader/config.yaml: Enhanced with detailed comments

## [1.0.0] - 2025-11-23

### Added
- Initial release
- Updated to paho-mqtt 2.x for future compatibility
- D0 protocol parser for OBIS electricity meters
- TCP/IP connection to ser2net
- MQTT Auto-Discovery for Home Assistant
- Support for 15+ OBIS codes
- Configurable MQTT topics (auto/custom mode)
- JSON export of all values
- Energy Dashboard integration
- Multi-architecture support (amd64, aarch64, armv7, armhf, i386)
- Comprehensive documentation
- Protocol detection tool
- Diagnostic scripts for Raspberry Pi

### Supported OBIS Codes
- 1-0:0.0.0*255 - Device ID
- 1-0:96.1.0*255 - Meter ID
- 1-0:1.8.0*255 - Total Energy Import (kWh)
- 1-0:2.8.0*255 - Total Energy Export (kWh)
- 1-0:16.7.0*255 - Total Power (W)
- 1-0:36.7.0*255 - Power L1 (W)
- 1-0:56.7.0*255 - Power L2 (W)
- 1-0:76.7.0*255 - Power L3 (W)
- 1-0:32.7.0*255 - Voltage L1 (V)
- 1-0:52.7.0*255 - Voltage L2 (V)
- 1-0:72.7.0*255 - Voltage L3 (V)
- 1-0:31.7.0*255 - Current L1 (A)
- 1-0:51.7.0*255 - Current L2 (A)
- 1-0:71.7.0*255 - Current L3 (A)
- 1-0:14.7.0*255 - Frequency (Hz)
- 1-0:96.5.0*255 - Device Status
- 0-0:96.8.0*255 - Operating Time

### Configuration Options
- TCP connection settings (host, port)
- MQTT broker configuration
- MQTT topic customization
- Auto-discovery enable/disable
- Configurable poll interval
- Adjustable log level

[1.3.2]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.3.2
[1.3.1]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.3.1
[1.3.0]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.3.0
[1.2.4]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.2.4
[1.2.3]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.2.3
[1.2.2]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.2.2
[1.2.1]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.2.1
[1.2.0]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.2.0
[1.1.1]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.1.1
[1.1.0]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.1.0
[1.0.0]: https://github.com/lejando/homeassistant-obis/releases/tag/v1.0.0
