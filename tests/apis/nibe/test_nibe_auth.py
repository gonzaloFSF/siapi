import os
import pytest
import requests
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

@responses.activate
def test_nibe_auth_api(nibe_device_data, nibe_device_metadata):

    from siapi.apis.nibe.auth import NibeAuth
    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeAuth, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    
    NibeDevice.from_auth_code(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"],
        redirect_uri=os.environ["NIBE_REDIRECT_URI"]
    )

    assert get_tokens_resp.call_count == 1
    assert mock.mock_calls[0][0] == "get_tokens_from_auth_code"
    assert mock.mock_calls[0][1] == GET_AUTH_TOKENS_ARGS
    assert mock.get_tokens_from_auth_code.return_value == TOKENS

@responses.activate
def test_nibe_refresh_auth_api(nibe_device_data, nibe_device_metadata):

    from siapi.apis.nibe.auth import NibeAuth
    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeAuth, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=401, json=nibe_device_data)
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)
    with pytest.raises(requests.HTTPError) as e:
        NibeDevice.from_auth_code(
            host=os.environ["NIBE_HOST"],
            device_id=os.environ["NIBE_DEVICE_ID"],
            auth_code=AUTH_CODE,
            client_id=os.environ["NIBE_CLIENT_ID"],
            client_secret=os.environ["NIBE_CLIENT_SECRET"],
            redirect_uri=os.environ["NIBE_REDIRECT_URI"]
        )

    assert get_tokens_resp.call_count == 2
    assert mock.mock_calls[0][0] == "get_tokens_from_auth_code"
    assert mock.mock_calls[1][0] == "get_tokens_from_refresh_token"
    assert mock.mock_calls[1][1] == REFRESH_TOKENS_ARGS
    assert mock.get_tokens_from_auth_code.return_value == TOKENS
    assert mock.get_tokens_from_refresh_token.return_value == TOKENS
    assert e.value.response.status_code == 401

@responses.activate
def test_nibe_not_refresh_auth_api(nibe_device_data, nibe_device_metadata):

    from siapi.apis.nibe.auth import NibeAuth
    from siapi.devices.heatpump.nibe import NibeDevice
    from siapi.utils.exceptions import DeviceApiNotAuthorized

    mock = MagicMock()
    decorate_class(NibeAuth, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=401, json=nibe_device_data)
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)

    with pytest.raises(DeviceApiNotAuthorized) as e:
        NibeDevice.from_auth_code(
            host=os.environ["NIBE_HOST"],
            device_id=os.environ["NIBE_DEVICE_ID"],
            auth_code=AUTH_CODE,
            client_id=os.environ["NIBE_CLIENT_ID"],
            client_secret=os.environ["NIBE_CLIENT_SECRET"],
            redirect_uri=os.environ["NIBE_REDIRECT_URI"],
            refresh_token_handler=False
        )

    assert get_tokens_resp.call_count == 1
    assert mock.mock_calls[0][0] == "get_tokens_from_auth_code"
    assert mock.get_tokens_from_auth_code.return_value == TOKENS
    assert e.value.orginal_exception.response.status_code == 401

@responses.activate
def test_nibe_tokens_api(nibe_device_data, nibe_device_metadata):

    from siapi.apis.nibe.auth import NibeAuth
    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeAuth, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=nibe_device_data)
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)

    device = NibeDevice.from_tokens(
        host=os.environ["NIBE_HOST"],
        device_id=os.environ["NIBE_DEVICE_ID"],
        refresh_token=REFRESH_TOKEN,
        access_token=ACCESS_TOKEN,
        client_id=os.environ["NIBE_CLIENT_ID"],
        client_secret=os.environ["NIBE_CLIENT_SECRET"]
    )

    assert get_tokens_resp.call_count == 0
    assert device.access_token == ACCESS_TOKEN
    assert device.refresh_token == REFRESH_TOKEN

@responses.activate
def test_nibe_refresh_tokens_api(nibe_device_data, nibe_device_metadata):

    from siapi.apis.nibe.auth import NibeAuth
    from siapi.devices.heatpump.nibe import NibeDevice

    mock = MagicMock()
    decorate_class(NibeAuth, mock)
    
    host = os.environ["NIBE_HOST"]
    device_id = os.environ["NIBE_DEVICE_ID"]    
    
    get_tokens_resp = responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=401, json=nibe_device_data)
    responses.add(responses.GET, GET_DEVICE_METADATA.format(HOST=host, device_id=device_id), status=200, json=nibe_device_metadata)

    with pytest.raises(requests.HTTPError) as e:
        NibeDevice.from_tokens(
            host=os.environ["NIBE_HOST"],
            device_id=os.environ["NIBE_DEVICE_ID"],
            refresh_token=REFRESH_TOKEN,
            access_token=ACCESS_TOKEN,
            client_id=os.environ["NIBE_CLIENT_ID"],
            client_secret=os.environ["NIBE_CLIENT_SECRET"]
    )

    assert get_tokens_resp.call_count == 1
    assert mock.mock_calls[0][0] == "get_tokens_from_refresh_token"
    assert mock.mock_calls[0][1] == REFRESH_TOKENS_ARGS
    assert mock.get_tokens_from_refresh_token.return_value == TOKENS
    assert e.value.response.status_code == 401