import os
import pytest
import requests
import responses
from unittest.mock import MagicMock
from tests.utils import decorate_class


GET_AUTH_CODE = f"https://api.shelly.cloud/oauth/login"
GET_AUTH_TOKENS = "https://{HOST}/oauth/auth"

GET_ALL_DEVICES_STATUS = "https://{HOST}/device/all_status"

AUTH_CODE = {'isok': True, 'data': {'code': 'test_shelly_auth_code'}}
TOKENS = {'access_token': 'test_shelly_access_token', 'token_type': 'Bearer', 'expires_in': 43200, 'refresh_token': 'test_shelly_auth_code'}


@responses.activate
def test_airzone_auth_api(airzone_all_devices_status):
    from siapi.apis.shelly.auth import ShellyAuth
    from siapi.devices.flowcontrol.shelly import ShellyDevice

    mock = MagicMock()
    decorate_class(ShellyAuth, mock)
    
    host = os.environ["SHELLY_HOST"] 
    
    get_auth_code_resp = responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE, match_querystring=False)
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS, match_querystring=False)  
    get_all_devices_status = responses.add(responses.GET, GET_ALL_DEVICES_STATUS.format(HOST=host), status=200, json=airzone_all_devices_status, match_querystring=False)  
    
    ShellyDevice.from_credentials(
        host=os.environ["SHELLY_HOST"],
        username=os.environ["SHELLY_USERNAME"],
        sha1_password=os.environ["SHELLY_USER_PASSWORD"],
        client_id=os.environ["SHELLY_CLIENT_ID"],
    )

    assert get_tokens_resp.call_count == 1
    assert get_auth_code_resp.call_count == 1
    assert get_all_devices_status.call_count == 1
    assert mock.mock_calls[0][0] == "get_auth_code_from_login_token"
    assert mock.mock_calls[1][0] == "get_tokens_from_auth_code"
    assert mock.get_auth_code_from_login_token.return_value == "test_shelly_auth_code"
    assert mock.get_tokens_from_auth_code.return_value == TOKENS

@responses.activate
def test_airzone_auth_api_refresh(airzone_all_devices_status):
    from siapi.apis.shelly.auth import ShellyAuth
    from siapi.devices.flowcontrol.shelly import ShellyDevice

    mock = MagicMock()
    decorate_class(ShellyAuth, mock)
    
    host = os.environ["SHELLY_HOST"] 
    
    get_auth_code_resp = responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE, match_querystring=False)
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS, match_querystring=False)  
    get_all_devices_status = responses.add(responses.GET, GET_ALL_DEVICES_STATUS.format(HOST=host), status=401, json=airzone_all_devices_status, match_querystring=False)  
    
    with pytest.raises(requests.HTTPError) as e:
        ShellyDevice.from_credentials(
            host=os.environ["SHELLY_HOST"],
            username=os.environ["SHELLY_USERNAME"],
            sha1_password=os.environ["SHELLY_USER_PASSWORD"],
            client_id=os.environ["SHELLY_CLIENT_ID"],
        )

    assert get_tokens_resp.call_count == 2
    assert get_auth_code_resp.call_count == 1
    assert get_all_devices_status.call_count == 2
    assert mock.mock_calls[0][0] == "get_auth_code_from_login_token"
    assert mock.mock_calls[1][0] == "get_tokens_from_auth_code"
    assert mock.mock_calls[2][0] == "get_tokens_from_refresh_token"
    assert mock.get_auth_code_from_login_token.return_value == "test_shelly_auth_code"
    assert mock.get_tokens_from_auth_code.return_value == TOKENS
    assert mock.get_tokens_from_refresh_token.return_value == TOKENS
    assert e.value.response.status_code == 401

@responses.activate
def test_airzone_auth_api_refresh_not_handler(airzone_all_devices_status):
    from siapi.apis.shelly.auth import ShellyAuth
    from siapi.devices.flowcontrol.shelly import ShellyDevice
    from siapi.utils.exceptions import DeviceApiNotAuthorized
    

    mock = MagicMock()
    decorate_class(ShellyAuth, mock)
    
    host = os.environ["SHELLY_HOST"] 
    
    get_auth_code_resp = responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE, match_querystring=False)
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS, match_querystring=False)  
    get_all_devices_status = responses.add(responses.GET, GET_ALL_DEVICES_STATUS.format(HOST=host), status=401, json=airzone_all_devices_status, match_querystring=False)  
    
    with pytest.raises(DeviceApiNotAuthorized) as e:
        ShellyDevice.from_credentials(
            host=os.environ["SHELLY_HOST"],
            username=os.environ["SHELLY_USERNAME"],
            sha1_password=os.environ["SHELLY_USER_PASSWORD"],
            client_id=os.environ["SHELLY_CLIENT_ID"],
            refresh_token_handler=False
        )

    assert get_tokens_resp.call_count == 1
    assert get_auth_code_resp.call_count == 1
    assert get_all_devices_status.call_count == 1
    assert mock.mock_calls[0][0] == "get_auth_code_from_login_token"
    assert mock.mock_calls[1][0] == "get_tokens_from_auth_code"
    assert mock.get_auth_code_from_login_token.return_value == "test_shelly_auth_code"
    assert mock.get_tokens_from_auth_code.return_value == TOKENS
    assert e.value.orginal_exception.response.status_code == 401