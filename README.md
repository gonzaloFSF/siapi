# SIAPI

Python library that provides a single interface to interact with:

- heat pump providers: Airzone (Aidoo), Daikin, and NIBE
- flow control devices: Shelly

The package exposes high-level device classes so consuming services can read and update attributes (setpoint, mode, power, flow status, etc.) without handling each vendor API directly.

## Features

- Unified Python API for multiple vendors
- Built-in authentication helpers (`from_credentials`, `from_auth_code`, `from_tokens`)
- Read and write support for common HVAC/flow-control attributes
- Token refresh support for providers that require it
- Automated test suite with mocked provider responses

## Requirements

- Python `>=3.10`
- `pip`

## Installation

### Local development install

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e ".[tests]"
```

### Install as a library

```bash
pip install .
```

## Quick Start

The package exports the main device classes directly from `siapi`:

```python
from siapi import AidooDevice, DaikinDevice, NibeDevice, ShellyDevice
```

### Airzone (Aidoo) example

```python
from siapi import AidooDevice

device = AidooDevice.from_credentials(
    host="https://airzone-host",
    username="user",
    user_password="password",
    device_id="your_device_id",
    client_id="client_id",
    client_secret="client_secret",
)

print(device.to_dict())
device.setpoint = 31
```

### Daikin example

```python
from siapi import DaikinDevice

device = DaikinDevice.from_auth_code(
    auth_host="https://auth.daikin",
    api_host="https://api.daikin",
    device_id="your_device_id",
    auth_code="oauth_code",
    client_id="client_id",
    client_secret="client_secret",
    redirect_uri="https://your-redirect-uri",
)

print(device.to_dict())
device.setpoint = 29
```

### NIBE example

```python
from siapi import NibeDevice

device = NibeDevice.from_tokens(
    host="https://nibe-host",
    device_id="your_device_id",
    access_token="access_token",
    refresh_token="refresh_token",  # optional
    client_id="client_id",          # optional
    client_secret="client_secret",  # optional
    refresh_attributes=True,
)

print(device.to_dict())
```

### Shelly example

```python
from siapi import ShellyDevice

device = ShellyDevice.from_credentials(
    host="https://shelly-host",
    username="user",
    sha1_password="sha1_password",
    client_id="client_id",
)

print(device.to_dict())
device.set_flow_status("device_id", True)
```

## Run Examples

The `examples/` folder includes runnable scripts for each provider. For instance:

```bash
python examples/print_daikin_device.py
python examples/print_nibe_attributes.py
python examples/set_airzone_setpoint.py
python examples/set_shelly_flow_status.py
```

Most examples read credentials and IDs from environment variables. Set those variables before running them.

## Testing

Run all tests:

```bash
pytest
```

Run a subset:

```bash
pytest tests/apis/daikin
pytest tests/components/flowcontrol
```

## Docker

Build and start the container:

```bash
docker compose up --build
```

The provided compose service runs with `bash` entrypoint for interactive usage in development.

## Project Structure

```text
siapi/
  apis/          # provider-specific HTTP/auth clients
  devices/       # high-level device abstractions
  utils/         # decorators, enums, constants, helpers
examples/        # sample scripts
tests/           # unit tests and fixture payloads
docker/          # container build files
```

## Development Notes

- Keep provider-specific logic inside `siapi/apis` and `siapi/devices`.
- Add/update tests under `tests/apis` and `tests/components` for every behavior change.
- Prefer using provider examples to validate integration flows quickly.

## License

Proprietary - Uponor Integrations Team
