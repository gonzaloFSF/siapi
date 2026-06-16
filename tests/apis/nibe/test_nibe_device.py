import os
import responses
from unittest.mock import MagicMock
from tests.utils import decorate_class


AUTH_CODE = "auth_code"
REFRESH_TOKEN = "test_refresh_token"
ACCESS_TOKEN = "test_access_token"
GET_AUTH_TOKENS = "https://{HOST}/oauth/token"
GET_DEVICE_METADATA = "https://{HOST}/v2/devices/{device_id}"
GET_DEVICE_BY_ID:str = "https://{HOST}/v2/devices/{device_id}/points"
GET_AUTH_TOKENS_ARGS = ('test_nibe_host', 'auth_code', 'test_nibe_client_id', 'test_nibe_client_secret', 'https://redirect.com')
REFRESH_TOKENS_ARGS = ('test_nibe_host', 'test_refresh_token', 'test_nibe_client_id', 'test_nibe_client_secret')
TOKENS = {"access_token": "test_access_token", "expires_in": 3600, "token_type": "Bearer", "refresh_token": "test_refresh_token", "scope": "READSYSTEM WRITESYSTEM offline_access"}


SET_SETPOINT_ARGS = ('000000000000000000000e03', {"variables":{'3671':  6}})
SET_HEAT_CURVE_ARGS = ('000000000000000000000e03', {"variables":{'3671': 5}})

@responses.activate
def test_device_auth_api(nibe_device_data, nibe_device_metadata):

    from siapi.apis.nibe.device import NibeApi
    from siapi.devices.heatpump.nibe import NibeDevice

    mock_1 = MagicMock()

    decorate_class(NibeApi, mock_1)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_data = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)    
    get_device_metadata = responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    set_device_data = responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=204)

    device = NibeDevice.from_tokens(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        refresh_token=REFRESH_TOKEN,
        access_token=ACCESS_TOKEN,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"]
    )

    device.setpoint = 35
    device.heat_curve = 5

    assert get_device_data.call_count == 1
    assert set_device_data.call_count == 2
    assert get_device_metadata.call_count == 1
    assert mock_1.mock_calls[0][0] == "set_access_token"
    assert mock_1.mock_calls[1][0] == "get_device_data_points"
    assert mock_1.mock_calls[2][0] == "get_device_metadata"
    assert mock_1.mock_calls[3][0] == "set_device_data_points"
    assert mock_1.mock_calls[4][0] == "set_device_data_points"
    assert (*mock_1.mock_calls[3][1], mock_1.mock_calls[3][2]) == (device.api,  *SET_SETPOINT_ARGS)
    assert (*mock_1.mock_calls[4][1], mock_1.mock_calls[4][2]) == (device.api,  *SET_HEAT_CURVE_ARGS)

@responses.activate
def test_device_tokens_api(nibe_device_data, nibe_device_metadata):

    from siapi.apis.nibe.device import NibeApi
    from siapi.devices.heatpump.nibe import NibeDevice

    mock_1 = MagicMock()

    decorate_class(NibeApi, mock_1)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_data = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)    
    get_device_metadata = responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    set_device_data = responses.add(responses.PATCH, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=204)

    device = NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"]
    )

    device.setpoint = 35
    device.heat_curve = 5

    assert get_device_data.call_count == 1  
    assert get_device_metadata.call_count == 1
    assert set_device_data.call_count == 2
    assert mock_1.mock_calls[0][0] == "set_access_token"
    assert mock_1.mock_calls[1][0] == "get_device_data_points"
    assert mock_1.mock_calls[2][0] == "get_device_metadata"
    assert mock_1.mock_calls[3][0] == "set_device_data_points"
    assert mock_1.mock_calls[4][0] == "set_device_data_points"
    assert (*mock_1.mock_calls[3][1], mock_1.mock_calls[3][2]) == (device.api,  *SET_SETPOINT_ARGS)
    assert (*mock_1.mock_calls[4][1], mock_1.mock_calls[4][2]) == (device.api,  *SET_HEAT_CURVE_ARGS)


    
