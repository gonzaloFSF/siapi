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
GET_INSTALLATION_DETAIL_ENDPOINT_1:str = "https://{HOST}/api/v2/open/installations/000000000000000000000a02"
GET_INSTALLATION_DETAIL_ENDPOINT_2:str = "https://{HOST}/api/v2/open/installations/000000000000000000000a01"
GET_DEVICE_CONFIG_ENDPOINT = "https://{HOST}/api/v2/open/devices/{device_id}/config"
GET_DEVICE_STATUS_ENDPOINT = "https://{HOST}/api/v2/open/devices/{device_id}/status"

LOGIN_TOKEN = {'token': '00000000-0000-0000-0000-000000000000'}
AUTH_CODE = {'redirect_uri': 'https://localhost:3000?code=test_auth_code&state=state'}
TOKENS = {'access_token': 'test_access_token', 'refresh_token': 'test_refresh_token', 'expires_in': 7200, 'token_type': 'bearer'}

INSTALLATIONS = {"total": 2, "installations": [{"installation_id": "000000000000000000000a01", "name": "Test Installation 1", "ws_ids": ["AA:BB:CC:00:00:01"], "access_type": "admin", "location_id": "000000000000000000000c01"}, {"installation_id": "000000000000000000000a02", "name": "Test Installation 2", "ws_ids": ["AA:BB:CC:00:00:02"], "access_type": "admin", "location_id": "000000000000000000000c02"}]}
INSTALLATION_1 = {"_id": "000000000000000000000b01", "installation_id": "000000000000000000000a01", "location_id": "000000000000000000000c01", "name": "Test Installation 1", "groups": [{"name": "", "devices": [{"device_id": "000000000000000000000e04", "type": "aidoo_acs", "ws_id": "AA:BB:CC:00:00:01", "meta": {"units": 0}}], "group_id": "000000000000000000000f08"}, {"name": "", "devices": [{"device_id": "000000000000000000000e03", "type": "aidoo_it", "ws_id": "AA:BB:CC:00:00:01", "meta": {"units": 0}}], "group_id": "000000000000000000000f09"}], "access_type": "admin", "user_id": "000000000000000000000d01"}
INSTALLATION_2 = {"_id": "000000000000000000000b02", "installation_id": "000000000000000000000a02", "location_id": "000000000000000000000c02", "name": "Test Installation 2", "groups": [{"name": "", "devices": [{"device_id": "000000000000000000000e05", "type": "aidoo_it", "ws_id": "AA:BB:CC:00:00:02", "meta": {"units": 0}}], "group_id": "000000000000000000000f02"}], "access_type": "admin", "user_id": "000000000000000000000d01"}

@responses.activate
def test_airzone_auth_api(airzone_config, airzone_status):
    from siapi.apis.airzone.auth import AirzoneAuth
    from siapi.devices.heatpump.aidoo import AidooDevice

    mock = MagicMock()
    decorate_class(AirzoneAuth, mock)
    
    host = os.environ["AIRZONE_HOST"]
    device_id = os.environ["AIRZONE_DEVICE_ID"]    
    
    get_login_token_resp = responses.add(responses.POST, GET_LOGIN_TOKEN.format(HOST=host), status=200, json=LOGIN_TOKEN)
    get_auth_code_resp = responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE)
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_installations_endpoint = responses.add(responses.GET, GET_INSTALLATIONS_ENDPOINT.format(HOST=host), status=200, json=INSTALLATIONS)
    get_installation_detail_endpoint_1 = responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_1.format(HOST=host), status=200, json=INSTALLATION_1)
    get_installation_detail_endpoint_2 = responses.add(responses.GET, GET_INSTALLATION_DETAIL_ENDPOINT_2.format(HOST=host), status=200, json=INSTALLATION_2)
    get_device_config_endpoint = responses.add(responses.GET, GET_DEVICE_CONFIG_ENDPOINT.format(HOST=host, device_id=device_id), status=200, json=airzone_config)
    get_device_status_endpoint = responses.add(responses.GET, GET_DEVICE_STATUS_ENDPOINT.format(HOST=host, device_id=device_id), status=200, json=airzone_status)
    
    AidooDevice.from_credentials(
        host=os.environ["AIRZONE_HOST"],
        username=os.environ["AIRZONE_USERNAME"],
        user_password=os.environ["AIRZONE_USER_PASSWORD"],
        device_id=os.environ["AIRZONE_DEVICE_ID"],
        client_id=os.environ["AIRZONE_CLIENT_ID"],
        client_secret=os.environ["AIRZONE_CLIENT_SECRET"]
    )

    assert get_login_token_resp.call_count == 1
    assert get_tokens_resp.call_count == 1
    assert get_auth_code_resp.call_count == 1
    assert get_installations_endpoint.call_count == 1
    assert get_installation_detail_endpoint_1.call_count == 1
    assert get_installation_detail_endpoint_2.call_count == 1
    assert get_device_config_endpoint.call_count == 1
    assert get_device_status_endpoint.call_count == 1
    assert mock.mock_calls[0][0] == "login"
    assert mock.mock_calls[1][0] == "get_auth_code_from_login_token"
    assert mock.mock_calls[2][0] == "get_tokens_from_auth_code"
    assert mock.login.return_value == LOGIN_TOKEN["token"]
    assert mock.get_auth_code_from_login_token.return_value == "test_auth_code"
    assert mock.get_tokens_from_auth_code.return_value == TOKENS

@responses.activate
def test_airzone_auth_api_refresh():
    from siapi.apis.airzone.auth import AirzoneAuth
    from siapi.devices.heatpump.aidoo import AidooDevice

    mock = MagicMock()
    decorate_class(AirzoneAuth, mock)
    
    host = os.environ["AIRZONE_HOST"]
    
    get_login_token_resp = responses.add(responses.POST, GET_LOGIN_TOKEN.format(HOST=host), status=200, json=LOGIN_TOKEN)
    get_auth_code_resp = responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE)
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_installations_endpoint = responses.add(responses.GET, GET_INSTALLATIONS_ENDPOINT.format(HOST=host), status=401, json=INSTALLATIONS)

    with pytest.raises(requests.HTTPError) as e:
        AidooDevice.from_credentials(
            host=os.environ["AIRZONE_HOST"],
            username=os.environ["AIRZONE_USERNAME"],
            user_password=os.environ["AIRZONE_USER_PASSWORD"],
            device_id=os.environ["AIRZONE_DEVICE_ID"],
            client_id=os.environ["AIRZONE_CLIENT_ID"],
            client_secret=os.environ["AIRZONE_CLIENT_SECRET"]
        )

    assert get_login_token_resp.call_count == 1
    assert get_tokens_resp.call_count == 2
    assert get_auth_code_resp.call_count == 1
    assert get_installations_endpoint.call_count == 2
    assert mock.mock_calls[0][0] == "login"
    assert mock.mock_calls[1][0] == "get_auth_code_from_login_token"
    assert mock.mock_calls[2][0] == "get_tokens_from_auth_code"
    assert mock.mock_calls[3][0] == "get_tokens_from_refresh_token"
    assert mock.login.return_value == LOGIN_TOKEN["token"]
    assert mock.get_auth_code_from_login_token.return_value == "test_auth_code"
    assert mock.get_tokens_from_auth_code.return_value == TOKENS
    assert mock.get_tokens_from_refresh_token.return_value == TOKENS
    assert e.value.response.status_code == 401

@responses.activate
def test_airzone_auth_api_refresh_not_handler():
    from siapi.apis.airzone.auth import AirzoneAuth
    from siapi.devices.heatpump.aidoo import AidooDevice
    from siapi.utils.exceptions import DeviceApiNotAuthorized

    mock = MagicMock()
    decorate_class(AirzoneAuth, mock)
    
    host = os.environ["AIRZONE_HOST"]
    
    get_login_token_resp = responses.add(responses.POST, GET_LOGIN_TOKEN.format(HOST=host), status=200, json=LOGIN_TOKEN)
    get_auth_code_resp = responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE)
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_installations_endpoint = responses.add(responses.GET, GET_INSTALLATIONS_ENDPOINT.format(HOST=host), status=401, json=INSTALLATIONS)
    
    with pytest.raises(DeviceApiNotAuthorized) as e:
        AidooDevice.from_credentials(
            host=os.environ["AIRZONE_HOST"],
            username=os.environ["AIRZONE_USERNAME"],
            user_password=os.environ["AIRZONE_USER_PASSWORD"],
            device_id=os.environ["AIRZONE_DEVICE_ID"],
            client_id=os.environ["AIRZONE_CLIENT_ID"],
            client_secret=os.environ["AIRZONE_CLIENT_SECRET"],
            refresh_token_handler=False
        )

    assert get_login_token_resp.call_count == 1
    assert get_tokens_resp.call_count == 1
    assert get_auth_code_resp.call_count == 1
    assert get_installations_endpoint.call_count == 1
    assert mock.mock_calls[0][0] == "login"
    assert mock.mock_calls[1][0] == "get_auth_code_from_login_token"
    assert mock.mock_calls[2][0] == "get_tokens_from_auth_code"
    assert mock.get_tokens_from_refresh_token.call_count == 0
    assert mock.login.return_value == LOGIN_TOKEN["token"]
    assert mock.get_auth_code_from_login_token.return_value == "test_auth_code"
    assert mock.get_tokens_from_auth_code.return_value == TOKENS
    assert e.value.orginal_exception.response.status_code == 401