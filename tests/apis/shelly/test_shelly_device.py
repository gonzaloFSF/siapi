import os
import responses
from unittest.mock import MagicMock
from tests.utils import decorate_class

GET_AUTH_CODE = f"https://api.shelly.cloud/oauth/login"
GET_AUTH_TOKENS = "https://{HOST}/oauth/auth"

GET_ALL_DEVICES_STATUS = "https://{HOST}/device/all_status"
SET_RELAY_STATUS = "https://{HOST}/device/relay/control"

AUTH_CODE = {'isok': True, 'data': {'code': 'test_shelly_auth_code'}}
TOKENS = {'access_token': 'test_shelly_access_token', 'token_type': 'Bearer', 'expires_in': 43200, 'refresh_token': 'test_shelly_auth_code'}

@responses.activate
def test_shelly_auth_api(airzone_all_devices_status):

    from siapi.apis.shelly.auth import ShellyAuth
    from siapi.apis.shelly.device import ShellyApi
    from siapi.devices.flowcontrol.shelly import ShellyDevice

    mock_1 = MagicMock()
    mock_2 = MagicMock()
    decorate_class(ShellyAuth, mock_1)
    decorate_class(ShellyApi, mock_2)
      
    host = os.environ["SHELLY_HOST"]
    
    get_auth_code_resp = responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE, match_querystring=False)
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS, match_querystring=False)  
    get_all_devices_status = responses.add(responses.GET, GET_ALL_DEVICES_STATUS.format(HOST=host), status=200, json=airzone_all_devices_status, match_querystring=False)  
    set_relay_status = responses.add(responses.POST, SET_RELAY_STATUS.format(HOST=host), status=200, json={}, match_querystring=False)  

    device = ShellyDevice.from_credentials(
        host=os.environ["SHELLY_HOST"],
        username=os.environ["SHELLY_USERNAME"],
        sha1_password=os.environ["SHELLY_USER_PASSWORD"],
        client_id=os.environ["SHELLY_CLIENT_ID"],
    )

    device.set_flow_status("aabbccdd0005",True)

    
    assert get_tokens_resp.call_count == 1
    assert get_auth_code_resp.call_count == 1
    assert get_all_devices_status.call_count == 1
    assert set_relay_status.call_count == 1
    assert mock_1.mock_calls[0][0] == "get_auth_code_from_login_token"
    assert mock_1.mock_calls[1][0] == "get_tokens_from_auth_code"
    assert mock_2.mock_calls[0][0] == "set_access_token"
    assert mock_2.mock_calls[1][0] == "get_all_device_status"
    assert mock_2.mock_calls[2][0] == "set_relay_status"
    assert mock_1.get_auth_code_from_login_token.return_value == "test_shelly_auth_code"
    assert mock_1.get_tokens_from_auth_code.return_value == TOKENS
    
