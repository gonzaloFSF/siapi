import os
import sys
import pytest
import requests
import responses
import importlib
from unittest.mock import MagicMock
from tests.utils import decorate_class
from siapi.utils.exceptions import AttemptLoopLimit

AUTH_CODE = "auth_code"
REFRESH_TOKEN = "test_refresh_token"
ACCESS_TOKEN = "test_access_token"
GET_AUTH_TOKENS = "https://{HOST}/oauth/token"
GET_DEVICE_BY_ID:str = "https://{HOST}/v2/devices/{device_id}/points"
GET_DEVICE_METADATA:str = "https://{HOST}/v2/devices/{device_id}"
GET_AUTH_TOKENS_ARGS = ('test_nibe_host', 'auth_code', 'test_nibe_client_id', 'test_nibe_client_secret', 'https://redirect.com')
REFRESH_TOKENS_ARGS = ('test_nibe_host', 'test_refresh_token', 'test_nibe_client_id', 'test_nibe_client_secret')
TOKENS = {"access_token": "test_access_token", "expires_in": 3600, "token_type": "Bearer", "refresh_token": "test_refresh_token", "scope": "READSYSTEM WRITESYSTEM offline_access"}

PARAM_IDS = {'supply_temperature': '10', 'return_temperature': '8', 'power_consumption': '22130', 'heat_curve': '3671'}
DEVICE_TO_DICT = {"setpoint": 29.5, "supply_temperature": 27.3, "return_temperature": 27.1, "power_consumption": 24.0, "outdoor_temperature": 15.7, "heat_curve": 3.0, "hourly_power_consumption_hotwater": 0.0, "hourly_power_consumption_heating": 0.02, "hourly_power_consumption_cooling": None, "hourly_energy_produced_hotwater": 0.0, "hourly_energy_produced_heating": 0.08, "hourly_energy_produced_cooling": None, "total_power_consumption_global": 22364.3, "total_power_consumption_hotwater": None, "total_power_consumption_heating": None, "total_power_consumption_cooling": None, "total_energy_produced_hotwater": 12657.2, "total_energy_produced_heating": 83297.8, "total_energy_produced_cooling": None}
PRELOAD_ATTRIBUTES = {"heat_curve_parameter_id":"3671"}
DICT_VARIABLES = [
    "supply_temperature",
    "return_temperature",
    "power_consumption",
    "heat_curve",
    "setpoint"
]

ALFA_PATH_DIRECT_SETPOINT = '{"25009": 20.0}'
ALFA_PATH_CONTROLLER_HEATING_MODE = '{"25008": 1}'

@responses.activate
def test_nibe_api(nibe_device_data, nibe_device_metadata):

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"]
    )

    device_dict = device.to_dict()
    device.setpoint = 10
    device.heat_curve = 9

    assert device._NibeDevice__heat_curve == 9
    assert device._NibeDevice__setpoint == 10

    assert device_dict == DEVICE_TO_DICT

@responses.activate
def test_nibe_api_refresh_handler_true(nibe_device_data, nibe_device_metadata):

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=401, json=nibe_device_data)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    
    
    NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"]
    )


    mock_calls = list(map(lambda x: x[0], mock.mock_calls))

    assert "from_auth_code" in mock_calls
    assert "refresh_attributes" in mock_calls
    assert "_NibeDevice__get_all_parameter_ids" in mock_calls
    assert "refresh_tokens" in mock_calls

@responses.activate
def test_nibe_api_refresh_handler_false(nibe_device_data, nibe_device_metadata):

    from siapi.devices.heatpump.nibe import NibeDevice
    from siapi.utils.exceptions import DeviceApiNotAuthorized

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=401, json=nibe_device_data)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    
    with pytest.raises(DeviceApiNotAuthorized):
        NibeDevice.from_auth_code(
            host=os.environ["NIBE_HOST"],
            device_id=os.environ["NIBE_DEVICE_ID"],
            auth_code=AUTH_CODE,
            client_id=os.environ["NIBE_CLIENT_ID"],
            client_secret=os.environ["NIBE_CLIENT_SECRET"],
            redirect_uri=os.environ["NIBE_REDIRECT_URI"],
            refresh_token_handler=False
        )


    mock_calls = list(map(lambda x: x[0], mock.mock_calls))

    assert "from_auth_code" in mock_calls
    assert "refresh_attributes" in mock_calls
    assert "_NibeDevice__get_all_parameter_ids" in mock_calls

@responses.activate
def test_nibe_api_preload_attributes_true_and_refresh_attributes_false(nibe_device_data, nibe_device_metadata):

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=PRELOAD_ATTRIBUTES,
        refresh_attributes=False
    )

    device.heat_curve = 10
    mock_calls = list(map(lambda x: x[0], mock.mock_calls))
    
    assert get_device_by_id.call_count == 1
    assert "from_auth_code" in mock_calls
    assert "_NibeDevice__load_preload_attributes" in mock_calls
    assert "_NibeDevice__get_attribute" in mock_calls
    assert "_NibeDevice__load_attribute" in mock_calls
    assert "_NibeDevice__set_heat_curve_offset" in mock_calls
    assert "_NibeDevice__set_attribute" in mock_calls

@responses.activate
def test_nibe_api_preload_attributes_false_and_refresh_attributes_false(nibe_device_data):

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=None,
        refresh_attributes=False
    )

    device.heat_curve = 10
    mock_calls = list(map(lambda x: x[0], mock.mock_calls))

    assert get_device_by_id.call_count == 1
    assert "from_auth_code" in mock_calls
    assert "_NibeDevice__get_attribute" in mock_calls
    assert "_NibeDevice__load_attribute" in mock_calls
    assert "_NibeDevice__set_heat_curve_offset" in mock_calls
    assert "_NibeDevice__set_attribute" in mock_calls

@responses.activate
def test_nibe_api_preload_attributes_true_and_refresh_attributes_true_1(nibe_device_data, nibe_device_metadata):

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=PRELOAD_ATTRIBUTES,
        refresh_attributes=True
    )

    device.heat_curve = 10
    mock_calls = list(map(lambda x: x[0], mock.mock_calls))

    assert get_device_by_id.call_count == 1
    assert "from_auth_code" in mock_calls
    assert "_NibeDevice__load_preload_attributes" in mock_calls
    assert "refresh_attributes" in mock_calls
    assert "_NibeDevice__get_all_parameter_ids" in mock_calls
    assert "_NibeDevice__load_attributtes" in mock_calls
    assert "_NibeDevice__load_attribute" in mock_calls
    assert "_NibeDevice__load_device_metadata" in mock_calls
    assert "_NibeDevice__set_heat_curve_offset" in mock_calls
    assert "_NibeDevice__set_attribute" in mock_calls

@responses.activate
def test_nibe_api_refresh_attributes_false_access_all_attributes(nibe_device_data, nibe_device_metadata):

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        refresh_attributes=False
    )

    supply_temperature = device.supply_temperature
    return_temperature = device.return_temperature
    power_consumption = device.power_consumption
    heat_curve = device.heat_curve
    heat_curve_min = device.heat_curve_min
    heat_curve_max = device.heat_curve_max
    calculated_supply_temperature = device.calculated_supply_temperature
    setpoint = device.setpoint
    outdoor_temperature = device.outdoor_temperature
    total_power_consumption_global = device.total_power_consumption_global
    total_power_consumption_hotwater = device.total_power_consumption_hotwater
    total_power_consumption_heating = device.total_power_consumption_heating
    total_power_consumption_cooling = device.total_power_consumption_cooling
    total_energy_produced_hotwater = device.total_energy_produced_hotwater
    total_energy_produced_heating = device.total_energy_produced_heating
    total_energy_produced_cooling = device.total_energy_produced_cooling

    mock_calls = list(map(lambda x: x[0], mock.mock_calls))

    assert get_device_by_id.call_count == 13
    assert "from_auth_code" in mock_calls
    assert "_NibeDevice__get_attribute" in mock_calls
    assert "_NibeDevice__load_attribute" in mock_calls
    assert "_NibeDevice__calculate_supply_temperature" in mock_calls
    assert supply_temperature == 27.3
    assert return_temperature == 27.1
    assert power_consumption == 24
    assert heat_curve == 3.0
    assert heat_curve_min == -10
    assert heat_curve_max == 10
    assert calculated_supply_temperature == 29.5
    assert setpoint == 29.5
    assert outdoor_temperature == 15.7
    assert total_power_consumption_global == 22364.3
    assert total_power_consumption_hotwater == None
    assert total_power_consumption_heating == None
    assert total_power_consumption_cooling == None
    assert total_energy_produced_hotwater == 12657.2
    assert total_energy_produced_heating == 83297.8
    assert total_energy_produced_cooling == None

@responses.activate
def test_nibe_api_calculate_supply_temperature_alpha(nibe_device_data, nibe_device_metadata):

    import random
    from siapi.devices.heatpump.nibe import NibeDevice

    old_randint = random.randint
    random.randint = MagicMock(return_value=4.5)
    nibe_device_data[4]["parameterId"] = "2"

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        refresh_attributes=False
    )

    supply_temperature = device.supply_temperature
    return_temperature = device.return_temperature
    power_consumption = device.power_consumption
    heat_curve = device.heat_curve
    heat_curve_min = device.heat_curve_min
    heat_curve_max = device.heat_curve_max
    calculated_supply_temperature = device.calculated_supply_temperature
    setpoint = device.setpoint
    outdoor_temperature = device.outdoor_temperature

    mock_calls = list(map(lambda x: x[0], mock.mock_calls))
    assert get_device_by_id.call_count == 6
    assert "from_auth_code" in mock_calls
    assert "_NibeDevice__get_attribute" in mock_calls
    assert "_NibeDevice__load_attribute" in mock_calls
    assert "_NibeDevice__calculate_supply_temperature" in mock_calls
    assert supply_temperature == 27.3
    assert return_temperature == 27.1
    assert power_consumption == 24
    assert heat_curve == 3.0
    assert heat_curve_min == -10
    assert heat_curve_max == 10
    assert calculated_supply_temperature == 34.5
    assert setpoint == 34.5
    assert outdoor_temperature == 15.7
    random.randint = old_randint


@responses.activate
def test_nibe_api_refresh_attributes_false_access_all_attributes_as_a_dict(nibe_device_data, nibe_device_metadata):

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        refresh_attributes=False
    )

    (
        supply_temperature,
        return_temperature,
        power_consumption,
        heat_curve,
        setpoint
    ) = device[DICT_VARIABLES]

    mock_calls = list(map(lambda x: x[0], mock.mock_calls))
    assert get_device_by_id.call_count == 1
    assert "from_auth_code" in mock_calls
    assert "get_attributes" in mock_calls
    assert "refresh_attributes" in mock_calls
    assert "_NibeDevice__get_all_parameter_ids" in mock_calls
    assert "_NibeDevice__load_attributtes" in mock_calls
    assert "_NibeDevice__load_attribute" in mock_calls
    assert "_NibeDevice__load_device_metadata" in mock_calls
    assert supply_temperature == 27.3
    assert return_temperature == 27.1
    assert power_consumption == 24
    assert heat_curve == 3.0
    assert setpoint == 29.5

@responses.activate
def test_nibe_api_set_setpoint(nibe_device_data, nibe_device_metadata):

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=PRELOAD_ATTRIBUTES,
        refresh_attributes=False
    )

    device.setpoint = 10

    assert get_device_by_id.call_count == 1
    assert device._NibeDevice__setpoint == 10

@responses.activate
def test_nibe_api_preload_attributes_true_and_refresh_attributes_true_2(nibe_device_data, nibe_device_metadata):
    
    from siapi.devices.heatpump.nibe import NibeDevice

    def raise_http_error(*_, **___):
        
        call_count[0] += 1
        mock = MagicMock()
        mock.status_code = 500
        raise requests.HTTPError(response = mock)
    
    call_count = [0]
    mock_1 = MagicMock()
    mock_2 = MagicMock()
    sys.modules["siapi.utils.decorators"].ATTEMPT_SLEEP = 0.1
    mock_1.side_effect = sys.modules["siapi.utils.decorators"].__attempt_loop
    mock_2.side_effect = raise_http_error
    save_value = sys.modules["siapi.devices.heatpump.nibe"].NibeApi.get_device_data_points
    sys.modules["siapi.utils.decorators"].__attempt_loop = mock_1
    sys.modules["siapi.devices.heatpump.nibe"].NibeApi.get_device_data_points = mock_2

    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    with pytest.raises(AttemptLoopLimit) as e:  
        NibeDevice.from_auth_code(
            host=os.environ["NIBE_HOST"],
            device_id=os.environ["NIBE_DEVICE_ID"],
            auth_code=AUTH_CODE,
            client_id=os.environ["NIBE_CLIENT_ID"],
            client_secret=os.environ["NIBE_CLIENT_SECRET"],
            redirect_uri=os.environ["NIBE_REDIRECT_URI"]
        )

    assert mock_1.call_count == 1 
    assert mock_1.call_args_list[0][0][0].__name__ == "refresh_attributes"
    assert isinstance(mock_1.call_args_list[0][0][2], requests.HTTPError)
    assert isinstance(e.value.orginal_exception, requests.HTTPError)
    assert mock_1.call_args_list[0][0][2].response.status_code == 500
    assert call_count[0] == 4

    sys.modules["siapi.utils.decorators"].__attempt_loop = mock_1.side_effect
    sys.modules["siapi.devices.heatpump.nibe"].NibeApi.get_device_data_points = save_value


@responses.activate
def test_nibe_api_set_setpoint_directly(alfa_device_data, nibe_device_metadata):

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]
  
    alfa_device_data[2]["parameterId"] = "25009"
    alfa_device_data[2]["minValue"] = 200
    alfa_device_data[2]["maxValue"] = 650
    alfa_device_data[2]["scaleValue"] = "0.1"

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=alfa_device_data)
    path_device_by_id = responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=PRELOAD_ATTRIBUTES,
        refresh_attributes=False
    )

    device.setpoint = 10
    mock_calls = list(map(lambda x: x[0], mock.mock_calls))

    assert get_device_by_id.call_count == 1
    assert "from_auth_code" in mock_calls
    assert "_NibeDevice__load_preload_attributes" in mock_calls
    assert "refresh_attributes" in mock_calls
    assert "_NibeDevice__get_all_parameter_ids" in mock_calls
    assert "_NibeDevice__load_attributtes" in mock_calls
    assert "_NibeDevice__load_attribute" in mock_calls
    assert "_NibeDevice__load_device_metadata" in mock_calls
    assert "_NibeDevice__set_setpoint_directly" in mock_calls
    assert "_NibeDevice__set_attribute" in mock_calls

    assert device.setpoint == 10
    assert device.heat_curve == 0.0
    assert device.controller_heating_mode == 1
    patch_url = GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id)
    patch_calls = [c for c in responses.calls if c.request.method == "PATCH" and c.request.url == patch_url]
    assert patch_calls[0].request.body.decode() == ALFA_PATH_DIRECT_SETPOINT
    assert patch_calls[1].request.body.decode() == ALFA_PATH_CONTROLLER_HEATING_MODE

@responses.activate
def test_alpha_api_set_setpoint_serie_s(alfa_device_data, nibe_device_metadata):

    
    importlib.reload(sys.modules["siapi.devices.heatpump.nibe"])

    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    alfa_device_data[2]["parameterId"] = "103"
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=alfa_device_data)
    path_device_by_id = responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=PRELOAD_ATTRIBUTES,
        refresh_attributes=False
    )

    device.setpoint = 10
    mock_calls = list(map(lambda x: x[0], mock.mock_calls))

    assert get_device_by_id.call_count == 1
    assert "from_auth_code" in mock_calls
    assert "_NibeDevice__load_preload_attributes" in mock_calls
    assert "refresh_attributes" in mock_calls
    assert "_NibeDevice__get_all_parameter_ids" in mock_calls
    assert "_NibeDevice__load_attributtes" in mock_calls
    assert "_NibeDevice__load_attribute" in mock_calls
    assert "_NibeDevice__load_device_metadata" in mock_calls
    assert "_NibeDevice__set_heat_curve_offset" in mock_calls
    assert "_NibeDevice__set_attribute" in mock_calls

    assert device.setpoint == 10
    assert device.heat_curve == -5
    assert device.controller_heating_mode == 0


@responses.activate
def test_nibe_api_preload_attributes_with_sub_client_alpha(alfa_device_data, nibe_device_metadata):
    """
    Test that when preload_attributes contains sub_client="Alpha Innotec",
    __get_all_parameter_ids returns only AiT parameter IDs
    """
    from siapi.devices.heatpump.nibe import NibeDevice
    from siapi.utils.enums import AiTAttributtesParamsIds, NibeSubClientAttributes

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]
    
    preload_attributes_alpha = {
        "sub_client": NibeSubClientAttributes.ALPHA.value
    }
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=alfa_device_data)
    path_device_by_id = responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=preload_attributes_alpha
    )

    mock_calls = list(map(lambda x: x[0], mock.mock_calls))
    
    # Verify preload attributes were loaded
    assert "_NibeDevice__load_preload_attributes" in mock_calls
    
    # Verify sub_client was set correctly
    assert device._NibeDevice__sub_client == NibeSubClientAttributes.ALPHA.value
    
    # Verify heat_curve preloaded values
    assert device._NibeDevice__heat_curve_parameter_id == "5001"
    assert device._NibeDevice__heat_curve_min == -50
    assert device._NibeDevice__heat_curve_max == 50

    # Verify only AiT parameter IDs are used
    expected_param_ids = sum([param_ids.value for param_ids in AiTAttributtesParamsIds], [])
    actual_param_ids = device._NibeDevice__get_all_parameter_ids()
    assert actual_param_ids == expected_param_ids


@responses.activate
def test_nibe_api_preload_attributes_with_sub_client_nibe(nibe_device_data, nibe_device_metadata):
    """
    Test that when preload_attributes contains sub_client="Nibe",
    __get_all_parameter_ids returns only Nibe parameter IDs
    """
    from siapi.devices.heatpump.nibe import NibeDevice
    from siapi.utils.enums import NibeAttributtesParamsIds, NibeSubClientAttributes

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]
    
    preload_attributes_nibe = {
        "sub_client": NibeSubClientAttributes.NIBE.value
    }
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    path_device_by_id = responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=preload_attributes_nibe,
        refresh_attributes=True
    )

    mock_calls = list(map(lambda x: x[0], mock.mock_calls))
    
    # Verify preload attributes were loaded
    assert "_NibeDevice__load_preload_attributes" in mock_calls
    
    # Verify sub_client was set correctly
    assert device._NibeDevice__sub_client == NibeSubClientAttributes.NIBE.value
    
    # Verify heat_curve preloaded values
    assert device._NibeDevice__heat_curve_parameter_id == "3671"
    assert device._NibeDevice__heat_curve_min == -10
    assert device._NibeDevice__heat_curve_max == 10

    # Verify only Nibe parameter IDs are used
    expected_param_ids = sum([param_ids.value for param_ids in NibeAttributtesParamsIds], [])
    actual_param_ids = device._NibeDevice__get_all_parameter_ids()
    assert actual_param_ids == expected_param_ids


@responses.activate
def test_nibe_api_preload_attributes_without_sub_client(nibe_device_data, nibe_device_metadata):
    """
    Test that when preload_attributes does not contain sub_client,
    __get_all_parameter_ids returns both AiT and Nibe parameter IDs combined
    """
    from siapi.devices.heatpump.nibe import NibeDevice, FIELD_START_VALUE
    from siapi.utils.enums import TotalAttributesParamsIds

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]
    
    # preload_attributes without sub_client
    preload_attributes_no_sub_client = {
    }
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    path_device_by_id = responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=preload_attributes_no_sub_client,
        refresh_attributes=True
    )

    mock_calls = list(map(lambda x: x[0], mock.mock_calls))
    
    # Verify preload attributes were loaded
    assert "_NibeDevice__load_preload_attributes" not in mock_calls
    
    # Verify sub_client defaults to FIELD_START_VALUE (not set)
    assert device._NibeDevice__sub_client == FIELD_START_VALUE
    
    # Verify heat_curve preloaded values
    assert device._NibeDevice__heat_curve_parameter_id == "3671"
    assert device._NibeDevice__heat_curve_min == -10
    assert device._NibeDevice__heat_curve_max == 10

    # Verify both AiT and Nibe parameter IDs are returned (combined)
    expected_param_ids = sum([param_ids.value for param_ids in TotalAttributesParamsIds], [])
    actual_param_ids = device._NibeDevice__get_all_parameter_ids()
    assert actual_param_ids == expected_param_ids


@responses.activate
def test_nibe_api_no_preload_attributes_uses_all_parameter_ids(nibe_device_data, nibe_device_metadata):
    """
    Test that when preload_attributes is None,
    __get_all_parameter_ids returns both AiT and Nibe parameter IDs combined
    """
    from siapi.devices.heatpump.nibe import NibeDevice, FIELD_START_VALUE
    from siapi.utils.enums import TotalAttributesParamsIds

    mock = MagicMock()
    decorate_class(NibeDevice, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    path_device_by_id = responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json={})
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)

    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"],
        preload_attributes=None,
        refresh_attributes=True
    )

    mock_calls = list(map(lambda x: x[0], mock.mock_calls))
    
    # Verify preload attributes was NOT called (preload_attributes is None)
    assert "_NibeDevice__load_preload_attributes" not in mock_calls
    
    # Verify sub_client remains as FIELD_START_VALUE
    assert device._NibeDevice__sub_client == FIELD_START_VALUE

    # Verify both AiT and Nibe parameter IDs are returned (combined)
    expected_param_ids = [param_ids.value for param_ids in TotalAttributesParamsIds], []
    actual_param_ids = device._NibeDevice__get_all_parameter_ids()
    assert actual_param_ids == sum([param_ids.value for param_ids in TotalAttributesParamsIds], [])
