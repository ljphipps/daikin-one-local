# Daikin ONE Local

A read-only Home Assistant custom integration for Daikin ONE Touch thermostats using Daikin's Local API v1.

## Features

- Local HTTP polling; no Daikin cloud account or credentials.
- Indoor temperature converted from Celsius to Fahrenheit.
- Indoor relative humidity.
- Equipment state: Cooling, Overcooling for dehumidification, Heating, Fan, Idle, Waiting to Cool, Waiting to Heat, Auxiliary Heat.
- Read-only: this integration never sends POST requests or changes thermostat settings.
- Configurable host and port through Home Assistant's integration setup flow.

## Installation with HACS (custom repository)

1. In HACS, open **Integrations**.
2. Open the three-dot menu and choose **Custom repositories**.
3. Add this GitHub repository URL and select category **Integration**.
4. Find **Daikin ONE Local** in HACS and install it.
5. Restart Home Assistant.
6. Go to **Settings → Devices & services → Add integration**, search for **Daikin ONE Local**, and enter the thermostat IP address and port.

Default port is **80**, matching the observed response from this user's thermostat. Daikin's published Local API documentation also contains examples using port 8081, so the port is configurable.

## API

- `GET /` validates API version and thermostat identity.
- `GET /query/info` reads thermostat status.
- Poll interval: 60 seconds.

The integration currently expects Local API v1 and a `model` value of `ONETOUCH` or `oneplus`. It does not implement controls.

## Network

Home Assistant must be able to initiate TCP connections to the thermostat's IP and configured port. For VLAN setups, allow only the Home Assistant host to reach the thermostat if possible. No inbound internet access is required.

## Entities

- `sensor.<device>_indoor_temperature` (°F)
- `sensor.<device>_indoor_humidity` (%)
- `sensor.<device>_equipment_state`

## Troubleshooting

- Confirm `http://THERMOSTAT_IP:PORT/` returns JSON.
- Confirm `http://THERMOSTAT_IP:PORT/query/info` returns JSON containing `spaceTemp`, `spaceHum`, and `state`.
- Check Home Assistant logs for `Daikin ONE Local`.
- If the thermostat is unreachable, verify its IP reservation and VLAN firewall rules.

## Safety

This release is intentionally read-only. It only issues HTTP GET requests.
