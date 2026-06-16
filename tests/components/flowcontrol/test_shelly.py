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

TO_DICT_RESPONSE = [{'flow_status': False, 'id': 'aabbccdd0001'}, {'flow_status': False, 'id': 'aabbccdd0002'}, {'flow_status': False, 'id': 'aabbccdd0003'}, {'flow_status': False, 'id': 'aabbccdd0004'}, {'flow_status': False, 'id': 'aabbccdd0005'}, {'id': 'aabbccdd0006', 'act_power': -1.9, 'aprt_power': 111.8, 'current': 0.456, 'freq': 49.9, 'pf': 0, 'voltage': 243.7, 'calibration': 'factory'}]

@responses.activate
def test_aidoo_device(airzone_all_devices_status):
    from siapi.apis.shelly.auth import ShellyAuth
    from siapi.apis.shelly.device import ShellyApi
    from siapi.devices.flowcontrol.shelly import ShellyDevice

    mock_1 = MagicMock()
    mock_2 = MagicMock()
    decorate_class(ShellyAuth, mock_1)
    decorate_class(ShellyApi, mock_2)

    host = os.environ["SHELLY_HOST"]
    
    responses.add(responses.POST, GET_AUTH_CODE.format(HOST=host), status=200, json=AUTH_CODE, match_querystring=False)
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS, match_querystring=False)  
    responses.add(responses.GET, GET_ALL_DEVICES_STATUS.format(HOST=host), status=200, json=airzone_all_devices_status, match_querystring=False)  
    responses.add(responses.POST, SET_RELAY_STATUS.format(HOST=host), status=200, json={}, match_querystring=False)  

    device = ShellyDevice.from_credentials(
        host=os.environ["SHELLY_HOST"],
        username=os.environ["SHELLY_USERNAME"],
        sha1_password=os.environ["SHELLY_USER_PASSWORD"],
        client_id=os.environ["SHELLY_CLIENT_ID"],
    )

    device.set_flow_status("aabbccdd0005", False)
    device_to_dict = device.to_dict()
    assert device_to_dict == TO_DICT_RESPONSE
    