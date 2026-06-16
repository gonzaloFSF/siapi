import os
import pytest
import requests
import responses
from unittest.mock import MagicMock
from tests.utils import decorate_class

GET_LOGIN_TOKEN = "https://{HOST}/api/v1/auth/oauth2/login"
GET_AUTH_CODE = "https://{HOST}/api/v1/auth/oauth2/authorize"
GET_AUTH_TOKENS = "https://{HOST}/api/v2/open/oauth2/token"
GET_INSTALLATIONS_ENDPOINT:str = "https://{HOST}/api/v2/open/installations"
GET_INSTALLATION_DETAIL_ENDPOINT_1:str = "https://{HOST}/api/v2/open/installations/000000000000000000000a01"
GET_INSTALLATION_DETAIL_ENDPOINT_2:str = "https://{HOST}/api/v2/open/installations/000000000000000000000a02"
GET_DEVICE_CONFIG_ENDPOINT = "https://{HOST}/api/v2/open/devices/{device_id}/config"
GET_DEVICE_STATUS_ENDPOINT = "https://{HOST}/api/v2/open/devices/{device_id}/status"
UPDATE_DEVICE_PARAMETER_ENDPOINT = "https://{HOST}/api/v2/open/devices/{device_id}"

LOGIN_TOKEN = {'token': '00000000-0000-0000-0000-000000000000'}
AUTH_CODE = {'redirect_uri': 'https://localhost:3000?code=test_auth_code&state=state'}
TOKENS = {'access_token': 'test_access_token', 'refresh_token': 'test_refresh_token', 'expires_in': 7200, 'token_type': 'bearer'}

INSTALLATIONS = {"total": 2, "installations": [{"installation_id": "000000000000000000000a01", "name": "Test Installation 1", "ws_ids": ["AA:BB:CC:00:00:01"], "access_type": "admin", "location_id": "000000000000000000000c01"}, {"installation_id": "000000000000000000000a02", "name": "Test Installation 2", "ws_ids": ["AA:BB:CC:00:00:02"], "access_type": "admin", "location_id": "000000000000000000000c02"}]}
INSTALLATION_1 = {"_id": "000000000000000000000b01", "installation_id": "000000000000000000000a01", "location_id": "000000000000000000000c01", "name": "Test Installation 1", "groups": [{"name": "", "devices": [{"device_id": "000000000000000000000e04", "type": "aidoo_acs", "ws_id": "AA:BB:CC:00:00:01", "meta": {"units": 0}}], "group_id": "000000000000000000000f08"}, {"name": "", "devices": [{"device_id": "000000000000000000000e03", "type": "aidoo_it", "ws_id": "AA:BB:CC:00:00:01", "meta": {"units": 0}}], "group_id": "000000000000000000000f09"}], "access_type": "admin", "user_id": "000000000000000000000d01"}
INSTALLATION_2 = {"_id": "000000000000000000000b02", "installation_id": "000000000000000000000a02", "location_id": "000000000000000000000c02", "name": "Test Installation 2", "groups": [{"name": "", "devices": [{"device_id": "000000000000000000000e05", "type": "aidoo_it", "ws_id": "AA:BB:CC:00:00:02", "meta": {"units": 0}}], "group_id": "000000000000000000000f02"}], "access_type": "admin", "user_id": "000000000000000000000d01"}

PRE_TO_DICT_RESPONSE = {"supply_temperature": 21, "return_temperature": 22.5, "current_consumption": 0, "mode": "heating", "power": False, "setpoint": 42, "exp_valv_ue": 480, "outdoor_temperature": 15, "disch_comp_temp_ue": 14, "gas_pipe_temp_iu": 14, "power_consumption": None, "total_power_consumption_global": None, "total_power_consumption_hotwater": None, "total_power_consumption_heating": None, "total_power_consumption_cooling": None, "total_energy_produced_hotwater": None, "total_energy_produced_heating": None, "total_energy_produced_cooling": None}
POST_TO_DICT_RESPONSE = {"supply_temperature": 21, "return_temperature": 22.5, "current_consumption": 0, "mode": "heating", "power": True, "setpoint": 35.9, "exp_valv_ue": 480, "outdoor_temperature": 15, "disch_comp_temp_ue": 14, "gas_pipe_temp_iu": 14, "power_consumption": None, "total_power_consumption_global": None, "total_power_consumption_hotwater": None, "total_power_consumption_heating": None, "total_power_consumption_cooling": None, "total_energy_produced_hotwater": None, "total_energy_produced_heating": None, "total_energy_produced_cooling": None}

@responses.activate
def test_aidoo_device_set_heatpump_attributes(airzone_config, airzone_status):

    from siapi.apis.airzone.auth import AirzoneAuth
    from siapi.utils.enums import HeatPumpAttributes
    from siapi.apis.airzone.device import AirzoneApi
    from siapi.devices.heatpump.aidoo import AidooDevice

    mock_1 = MagicMock()
    mock_2 = MagicMock()
    decorate_class(AirzoneAuth, mock_1)
    decorate_class(AirzoneApi, mock_2)
       
    host = os.environ["AIRZONE_HOST"]
    device_id = os.environ["AIRZONE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_LOGIN_TOKEN.format(HOST=host), status=200, json=LOGIN_TOKEN)
    responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE)
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_INSTALLATIONS_ENDPOINT.format(HOST=host), status=200, json=INSTALLATIONS)
    responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_1.format(HOST=host), status=200, json=INSTALLATION_1)
    responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_2.format(HOST=host), status=200, json=INSTALLATION_2)
    responses.add(responses.GET, GET_DEVICE_CONFIG_ENDPOINT.format(HOST=host, device_id=device_id), status=200, json=airzone_config)
    responses.add(responses.GET, GET_DEVICE_STATUS_ENDPOINT.format(HOST=host, device_id=device_id), status=200, json=airzone_status)
    responses.add(responses.PATCH, UPDATE_DEVICE_PARAMETER_ENDPOINT.format(HOST=host, device_id=device_id), status=200)

    device = AidooDevice.from_credentials(
        host=os.environ["AIRZONE_HOST"],
        username=os.environ["AIRZONE_USERNAME"],
        user_password=os.environ["AIRZONE_USER_PASSWORD"],
        device_id=os.environ["AIRZONE_DEVICE_ID"],
        client_id=os.environ["AIRZONE_CLIENT_ID"],
        client_secret=os.environ["AIRZONE_CLIENT_SECRET"]
    )

    device_to_dict_pre = device.to_dict()
    device.setpoint = 35.9
    device.power = True
    device_to_dict_post = device.to_dict()

    assert device_to_dict_pre == PRE_TO_DICT_RESPONSE
    assert device_to_dict_post == POST_TO_DICT_RESPONSE
    assert device.supply_temperature == 21
    assert device.return_temperature == 22.5
    assert device.current_consumption == 0
    assert device.power == True
    assert device.setpoint == 35.9
    assert device.mode == HeatPumpAttributes.HEAT_MODE.value
    assert device.outdoor_temperature == 15
    assert device.disch_comp_temp_ue == 14
    assert device.gas_pipe_temp_iu == 14
    assert device.product_name == "Panasonic Aquarea"
    assert device.firmware_version == None
    assert device.serial_number == None

@responses.activate
def test_aidoo_device_set_refresh_attributes_to_false(airzone_config, airzone_status):

    from siapi.apis.airzone.auth import AirzoneAuth
    from siapi.apis.airzone.device import AirzoneApi
    from siapi.devices.heatpump.aidoo import AidooDevice

    mock_1 = MagicMock()
    mock_2 = MagicMock()
    decorate_class(AirzoneAuth, mock_1)
    decorate_class(AirzoneApi, mock_2)
       
    host = os.environ["AIRZONE_HOST"]
    device_id = os.environ["AIRZONE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_LOGIN_TOKEN.format(HOST=host), status=200, json=LOGIN_TOKEN)
    responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE)
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_installations_endpoint = responses.add(responses.GET, GET_INSTALLATIONS_ENDPOINT.format(HOST=host), status=200, json=INSTALLATIONS)
    get_installation_detail_endpoint_1 = responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_1.format(HOST=host), status=200, json=INSTALLATION_1)
    get_installation_detail_endpoint_2 = responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_2.format(HOST=host), status=200, json=INSTALLATION_2)
    get_device_config_endpoint = responses.add(responses.GET, GET_DEVICE_CONFIG_ENDPOINT.format(HOST=host, device_id=device_id), status=200, json=airzone_config)
    get_device_status_endpoint = responses.add(responses.GET, GET_DEVICE_STATUS_ENDPOINT.format(HOST=host, device_id=device_id), status=200, json=airzone_status)
    update_device_parameter_endpoint = responses.add(responses.PATCH, UPDATE_DEVICE_PARAMETER_ENDPOINT.format(HOST=host, device_id=device_id), status=200)

    device = AidooDevice.from_credentials(
        host=os.environ["AIRZONE_HOST"],
        username=os.environ["AIRZONE_USERNAME"],
        user_password=os.environ["AIRZONE_USER_PASSWORD"],
        device_id=os.environ["AIRZONE_DEVICE_ID"],
        client_id=os.environ["AIRZONE_CLIENT_ID"],
        client_secret=os.environ["AIRZONE_CLIENT_SECRET"],
        refresh_attributes=False
    )

    device.power = True
    
    assert get_installations_endpoint.call_count == 1
    assert get_installation_detail_endpoint_1.call_count == 1
    assert get_installation_detail_endpoint_2.call_count == 1
    assert get_device_config_endpoint.call_count == 1
    assert get_device_status_endpoint.call_count == 1
    assert update_device_parameter_endpoint.call_count == 1

    device.setpoint = 35.9

    assert get_installations_endpoint.call_count == 1
    assert get_installation_detail_endpoint_1.call_count == 1
    assert get_installation_detail_endpoint_2.call_count == 1
    assert get_device_config_endpoint.call_count == 1
    assert get_device_status_endpoint.call_count == 1
    assert update_device_parameter_endpoint.call_count == 2

@responses.activate
def test_aidoo_device_get_attributes_with_get_and_set_item(airzone_config, airzone_status):

    from siapi.apis.airzone.auth import AirzoneAuth
    from siapi.utils.enums import HeatPumpAttributes
    from siapi.apis.airzone.device import AirzoneApi
    from siapi.devices.heatpump.aidoo import AidooDevice

    mock_1 = MagicMock()
    mock_2 = MagicMock()
    decorate_class(AirzoneAuth, mock_1)
    decorate_class(AirzoneApi, mock_2)
       
    host = os.environ["AIRZONE_HOST"]
    device_id = os.environ["AIRZONE_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_LOGIN_TOKEN.format(HOST=host), status=200, json=LOGIN_TOKEN)
    responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE)
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_INSTALLATIONS_ENDPOINT.format(HOST=host), status=200, json=INSTALLATIONS)
    responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_1.format(HOST=host), status=200, json=INSTALLATION_1)
    responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_2.format(HOST=host), status=200, json=INSTALLATION_2)
    responses.add(responses.GET, GET_DEVICE_CONFIG_ENDPOINT.format(HOST=host, device_id=device_id), status=200, json=airzone_config)
    responses.add(responses.GET, GET_DEVICE_STATUS_ENDPOINT.format(HOST=host, device_id=device_id), status=200, json=airzone_status)
    responses.add(responses.PATCH, UPDATE_DEVICE_PARAMETER_ENDPOINT.format(HOST=host, device_id=device_id), status=200)

    device = AidooDevice.from_credentials(
        host=os.environ["AIRZONE_HOST"],
        username=os.environ["AIRZONE_USERNAME"],
        user_password=os.environ["AIRZONE_USER_PASSWORD"],
        device_id=os.environ["AIRZONE_DEVICE_ID"],
        client_id=os.environ["AIRZONE_CLIENT_ID"],
        client_secret=os.environ["AIRZONE_CLIENT_SECRET"],
        refresh_attributes=False
    )

    device["setpoint"] = 35.9
    device["power"] = True

    assert device["setpoint"] == 35.9
    assert device["mode"] == HeatPumpAttributes.HEAT_MODE.value
    assert device[["setpoint", "mode", "supply_temperature"]] == [device.setpoint, device.mode, device.supply_temperature]
    assert device["supply_temperature"] == 21
    assert device["return_temperature"] == 22.5
    assert device["current_consumption"] == 0
    assert device["mode"] == HeatPumpAttributes.HEAT_MODE.value
    assert device["power"] == True
    

@responses.activate
def test_attempt_loop(airzone_config):
    import sys
    from requests import HTTPError
    from siapi.utils.exceptions import AttemptLoopLimit
    from siapi.devices.heatpump.aidoo import AidooDevice
    
    def raise_http_error(*_, **___):
        
        call_count[0] += 1
        mock = MagicMock()
        mock.status_code = 500
        raise HTTPError(response = mock)
    
    call_count = [0]
    mock_1 = MagicMock()
    mock_2 = MagicMock()
    sys.modules["siapi.utils.decorators"].ATTEMPT_SLEEP = 0.1
    mock_1.side_effect = sys.modules["siapi.utils.decorators"].__attempt_loop
    mock_2.side_effect = raise_http_error
    save_value = sys.modules["siapi.devices.heatpump.aidoo"].AirzoneApi.get_device_status
    sys.modules["siapi.utils.decorators"].__attempt_loop = mock_1
    sys.modules["siapi.devices.heatpump.aidoo"].AirzoneApi.get_device_status = mock_2

    host = os.environ["AIRZONE_HOST"]
    device_id = os.environ["AIRZONE_DEVICE_ID"]    

    responses.add(responses.POST, GET_LOGIN_TOKEN.format(HOST=host), status=200, json=LOGIN_TOKEN)
    responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE)
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_INSTALLATIONS_ENDPOINT.format(HOST=host), status=200, json=INSTALLATIONS)
    responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_1.format(HOST=host), status=200, json=INSTALLATION_1)
    responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_2.format(HOST=host), status=200, json=INSTALLATION_2)
    responses.add(responses.GET, GET_DEVICE_CONFIG_ENDPOINT.format(HOST=host, device_id=device_id), status=200, json=airzone_config)
    
    with pytest.raises(AttemptLoopLimit) as e:
    
        AidooDevice.from_credentials(
            host=os.environ["AIRZONE_HOST"],
            username=os.environ["AIRZONE_USERNAME"],
            user_password=os.environ["AIRZONE_USER_PASSWORD"],
            device_id=os.environ["AIRZONE_DEVICE_ID"],
            client_id=os.environ["AIRZONE_CLIENT_ID"],
            client_secret=os.environ["AIRZONE_CLIENT_SECRET"]
        )

    
    assert mock_1.call_count == 1 
    assert mock_1.call_args_list[0][0][0].__name__ == "refresh_attributes"
    assert isinstance(mock_1.call_args_list[0][0][2], requests.HTTPError)
    assert isinstance(e.value.orginal_exception, requests.HTTPError)
    assert mock_1.call_args_list[0][0][2].response.status_code == 500
    assert call_count[0] == 4

    sys.modules["siapi.utils.decorators"].__attempt_loop = mock_1.side_effect
    sys.modules["siapi.devices.heatpump.aidoo"].AirzoneApi.get_device_status = save_value

