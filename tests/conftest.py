import os
import pytest
import importlib
from tests.utils import get_content_file


@pytest.fixture(autouse=True)
def clean_mock_class():
    
    importlib.reload(importlib.import_module("siapi.apis.daikin.auth"))
    importlib.reload(importlib.import_module("siapi.apis.daikin.device"))
    importlib.reload(importlib.import_module("siapi.devices.heatpump.daikin"))
    
    importlib.reload(importlib.import_module("siapi.apis.airzone.auth"))
    importlib.reload(importlib.import_module("siapi.apis.airzone.device"))
    importlib.reload(importlib.import_module("siapi.devices.heatpump.aidoo"))


@pytest.fixture(autouse=True)
def set_attemp_loop():
    import sys
    sys.modules["siapi.utils.decorators"].ATTEMPT_SLEEP = 0.1

@pytest.fixture(scope="session", autouse=True)
def setup_environ():

    # Airzone
    os.environ["AIRZONE_HOST"] = "test_airzone_host"
    os.environ["AIRZONE_USERNAME"] = "test_airzone_username"
    os.environ["AIRZONE_USER_PASSWORD"] = "test_airzone_user_password"
    os.environ["AIRZONE_DEVICE_ID"] = "000000000000000000000e03"
    os.environ["AIRZONE_CLIENT_ID"] = "test_airzone_client_id"
    os.environ["AIRZONE_CLIENT_SECRET"] = "test_airzone_client_secret"

    # Daikin
    
    os.environ["DAIKIN_HOST"] = "test_daikin_host"
    os.environ["DAIKIN_DEVICE_ID"] = "000000000000000000000e03"
    os.environ["DAIKIN_CLIENT_ID"] = "test_daikin_client_id"
    os.environ["DAIKIN_CLIENT_SECRET"] = "test_daikin_client_secret"
    os.environ["DAIKIN_REDIRECT_URI"] = "https://redirect.com"

    # Nibe
    
    os.environ["NIBE_HOST"] = "test_nibe_host"
    os.environ["NIBE_DEVICE_ID"] = "000000000000000000000e03"
    os.environ["NIBE_CLIENT_ID"] = "test_nibe_client_id"
    os.environ["NIBE_CLIENT_SECRET"] = "test_nibe_client_secret"
    os.environ["NIBE_REDIRECT_URI"] = "https://redirect.com"
    
    # Shelly
    os.environ["SHELLY_HOST"] = "test_shelly_host"
    os.environ["SHELLY_USERNAME"] = "test_shelly_username"
    os.environ["SHELLY_USER_PASSWORD"] = "test_shelly_user_password"
    os.environ["SHELLY_CLIENT_ID"] = "test_shelly_client_id"

@pytest.fixture
def daikin_device_data():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    event = get_content_file(f"{current_dir}/files/daikin_device_data.json")
    return event

@pytest.fixture
def nibe_device_data():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    event = get_content_file(f"{current_dir}/files/nibe_device_data.json")
    return event

@pytest.fixture
def nibe_device_metadata():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    event = get_content_file(f"{current_dir}/files/nibe_device_metadata.json")
    return event

@pytest.fixture
def alfa_device_data():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    event = get_content_file(f"{current_dir}/files/alfa_device_data.json")
    return event

@pytest.fixture
def airzone_config():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    event = get_content_file(f"{current_dir}/files/airzone_device_config.json")
    return event

@pytest.fixture
def airzone_status():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    event = get_content_file(f"{current_dir}/files/airzone_device_status.json")
    return event

@pytest.fixture
def airzone_all_devices_status():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    event = get_content_file(f"{current_dir}/files/shelly_devices_status.json")
    return event