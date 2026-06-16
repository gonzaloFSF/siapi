import os
import pytest
import requests
import responses
from unittest.mock import MagicMock
from tests.utils import decorate_class


AUTH_CODE = "auth_code"
REFRESH_TOKEN = "refresh_token"
ACCESS_TOKEN = "access_token"
GET_AUTH_TOKENS = "https://{HOST}/v1/oidc/token"
GET_DEVICE_BY_ID:str = "https://{HOST}/v1/gateway-devices/{device_id}"
GET_AUTH_TOKENS_ARGS = ('test_daikin_host', 'auth_code', 'test_daikin_client_id', 'test_daikin_client_secret', 'https://redirect.com', None)
REFRESH_TOKENS_ARGS = ('test_daikin_host', 'refresh_token', 'test_daikin_client_id', 'test_daikin_client_secret')
TOKENS = {'access_token': 'access_token', 'expires_in': 3600, 'id_token': 'id_token', 'refresh_token': 'refresh_token', 'token_type': 'Bearer'}
DAIKIN_WRONG_AUTH_CODE_ERROR = {'callId': 'fa8f10a25be040599f8241b5d9010e4a', 'errorCode': 500001, 'errorMessage': 'General Server Error', 'apiVersion': 2, 'statusCode': 500, 'statusReason': 'Internal Server Error', 'time': '2024-12-04T16:33:40.544Z'}

@responses.activate
def test_daikin_auth_api(daikin_device_data):

    from siapi.apis.daikin.auth import DaikinAuth
    from siapi.devices.heatpump.daikin import DaikinDevice

    mock = MagicMock()
    decorate_class(DaikinAuth, mock)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)
    
    DaikinDevice.from_auth_code(
        auth_host=os.environ["DAIKIN_HOST"],
        api_host=os.environ["DAIKIN_HOST"],
        device_id=os.environ["DAIKIN_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["DAIKIN_CLIENT_ID"],
        client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
        redirect_uri=os.environ["DAIKIN_REDIRECT_URI"]
    )

    assert get_tokens_resp.call_count == 1
    assert mock.mock_calls[0][0] == "get_tokens_from_auth_code"
    assert mock.mock_calls[0][1] == GET_AUTH_TOKENS_ARGS
    assert mock.get_tokens_from_auth_code.return_value == TOKENS

@responses.activate
def test_daikin_refresh_auth_api(daikin_device_data):

    from siapi.apis.daikin.auth import DaikinAuth
    from siapi.devices.heatpump.daikin import DaikinDevice

    mock = MagicMock()
    decorate_class(DaikinAuth, mock)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=401, json=daikin_device_data)

    with pytest.raises(requests.HTTPError) as e:
        DaikinDevice.from_auth_code(
            auth_host=os.environ["DAIKIN_HOST"],
            api_host=os.environ["DAIKIN_HOST"],
            device_id=os.environ["DAIKIN_DEVICE_ID"],
            auth_code=AUTH_CODE,
            client_id=os.environ["DAIKIN_CLIENT_ID"],
            client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
            redirect_uri=os.environ["DAIKIN_REDIRECT_URI"]
        )

    assert get_tokens_resp.call_count == 2
    assert mock.mock_calls[0][0] == "get_tokens_from_auth_code"
    assert mock.mock_calls[2][0] == "get_tokens_from_refresh_token"
    assert mock.mock_calls[2][1] == REFRESH_TOKENS_ARGS
    assert mock.get_tokens_from_auth_code.return_value == TOKENS
    assert mock.get_tokens_from_refresh_token.return_value == TOKENS
    assert e.value.response.status_code == 401

@responses.activate
def test_daikin_tokens_api(daikin_device_data):

    from siapi.apis.daikin.auth import DaikinAuth
    from siapi.devices.heatpump.daikin import DaikinDevice

    mock = MagicMock()
    decorate_class(DaikinAuth, mock)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)
    
    device = DaikinDevice.from_tokens(
        auth_host=os.environ["DAIKIN_HOST"],
        api_host=os.environ["DAIKIN_HOST"],
        device_id=os.environ["DAIKIN_DEVICE_ID"],
        refresh_token=REFRESH_TOKEN,
        access_token=ACCESS_TOKEN,
        client_id=os.environ["DAIKIN_CLIENT_ID"],
        client_secret=os.environ["DAIKIN_CLIENT_SECRET"]
    )

    assert get_tokens_resp.call_count == 0
    assert device.access_token == ACCESS_TOKEN
    assert device.refresh_token == REFRESH_TOKEN

@responses.activate
def test_daikin_refresh_tokens_api(daikin_device_data):

    from siapi.apis.daikin.auth import DaikinAuth
    from siapi.devices.heatpump.daikin import DaikinDevice
    from siapi.utils.exceptions import DeviceApiNotAuthorized

    mock = MagicMock()
    decorate_class(DaikinAuth, mock)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=401, json=daikin_device_data)

    with pytest.raises(DeviceApiNotAuthorized) as e:
        DaikinDevice.from_tokens(
            auth_host=os.environ["DAIKIN_HOST"],
            api_host=os.environ["DAIKIN_HOST"],
            device_id=os.environ["DAIKIN_DEVICE_ID"],
            refresh_token=REFRESH_TOKEN,
            access_token=ACCESS_TOKEN,
            client_id=os.environ["DAIKIN_CLIENT_ID"],
            client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
            refresh_token_handler=False
    )

    assert get_tokens_resp.call_count == 1
    assert mock.mock_calls[0][0] == "get_tokens_from_refresh_token"
    assert mock.mock_calls[0][1] == REFRESH_TOKENS_ARGS
    assert mock.get_tokens_from_refresh_token.return_value == TOKENS
    assert e.value.orginal_exception.response.status_code == 401

@responses.activate
def test_daikin_refresh_tokens_api(daikin_device_data):

    from siapi.apis.daikin.auth import DaikinAuth
    from siapi.devices.heatpump.daikin import DaikinDevice
    from siapi.utils.exceptions import DeviceApiNotAuthorized

    
    host = os.environ["DAIKIN_HOST"]
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=DAIKIN_WRONG_AUTH_CODE_ERROR)

    with pytest.raises(requests.exceptions.HTTPError) as e:
        DaikinAuth.get_tokens_from_auth_code(
            host,
            auth_code=AUTH_CODE,
            client_id=os.environ["DAIKIN_CLIENT_ID"],
            client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
            redirect_uri=os.environ["DAIKIN_REDIRECT_URI"]
        )

    assert e.value.response.status_code == 500