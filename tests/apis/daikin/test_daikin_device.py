import os
import responses
from unittest.mock import MagicMock
from tests.utils import decorate_class


AUTH_CODE = "auth_code"
REFRESH_TOKEN = "refresh_token"
ACCESS_TOKEN = "access_token"
GET_AUTH_TOKENS = "https://{HOST}/v1/oidc/token"
GET_DEVICE_BY_ID = "https://{HOST}/v1/gateway-devices/{device_id}"
UPDATE_DEVICE_PARAMETER = "https://{HOST}/v1/gateway-devices/{device_id}/management-points/{management_point}/characteristics/{characteristic}"
UPDATE_DEVICE_SETPOINT_ARGS = ('000000000000000000000e03', 'climateControlMainZone', 'temperatureControl', 28, '/operationModes/heating/setpoints/leavingWaterTemperature')
UPDATE_DEVICE_POWER_ARGS = ('000000000000000000000e03', 'climateControlMainZone', 'onOffMode', 'off')
TOKENS = {'access_token': 'access_token', 'expires_in': 3600, 'id_token': 'id_token', 'refresh_token': 'refresh_token', 'token_type': 'Bearer'}

POWER_PAYLOAD = {}
SETPOINT_PAYLOAD = {}

@responses.activate
def test_device_auth_api(daikin_device_data):

    from siapi.apis.daikin.device import DaikinApi
    from siapi.devices.heatpump.daikin import DaikinDevice
    from siapi.utils.enums import DaikinCharacteristics, DaikinMagnamentPoints

    mock_1 = MagicMock()

    decorate_class(DaikinApi, mock_1)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_data = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)    
    update_device_setpoint = responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.TEMPERATURE_CONTROL.value
        ), 
        status=204
    )
    update_device_power = responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.ON_OFF_MODE.value
        ), 
        status=204
    )

    device = DaikinDevice.from_tokens(
        auth_host=os.environ["DAIKIN_HOST"],
        api_host=os.environ["DAIKIN_HOST"],
        device_id=os.environ["DAIKIN_DEVICE_ID"],
        refresh_token=REFRESH_TOKEN,
        access_token=ACCESS_TOKEN,
        client_id=os.environ["DAIKIN_CLIENT_ID"],
        client_secret=os.environ["DAIKIN_CLIENT_SECRET"]
    )

    device.setpoint = 28
    device.power = False

    assert get_device_data.call_count == 1
    assert update_device_setpoint.call_count == 1
    assert update_device_power.call_count == 1
    assert mock_1.mock_calls[0][0] == "set_access_token"
    assert mock_1.mock_calls[1][0] == "get_device_by_id"
    assert mock_1.mock_calls[2][0] == "change_device_parameter"
    assert mock_1.mock_calls[3][0] == "change_device_parameter"
    assert mock_1.mock_calls[2][1] == (device.api, *UPDATE_DEVICE_SETPOINT_ARGS)
    assert mock_1.mock_calls[3][1] == (device.api, *UPDATE_DEVICE_POWER_ARGS)

@responses.activate
def test_device_tokens_api(daikin_device_data):

    from siapi.apis.daikin.device import DaikinApi
    from siapi.devices.heatpump.daikin import DaikinDevice
    from siapi.utils.enums import DaikinCharacteristics, DaikinMagnamentPoints

    mock_1 = MagicMock()

    decorate_class(DaikinApi, mock_1)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_data = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)    
    update_device_setpoint = responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.TEMPERATURE_CONTROL.value
        ), 
        status=204
    )
    update_device_power = responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.ON_OFF_MODE.value
        ), 
        status=204
    )

    device = DaikinDevice.from_auth_code(
        auth_host=os.environ["DAIKIN_HOST"],
        api_host=os.environ["DAIKIN_HOST"],
        device_id=os.environ["DAIKIN_DEVICE_ID"],
        auth_code=AUTH_CODE,
        client_id=os.environ["DAIKIN_CLIENT_ID"],
        client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
        redirect_uri=os.environ["DAIKIN_REDIRECT_URI"]
    )

    device.setpoint = 28
    device.power = False

    assert get_device_data.call_count == 1
    assert update_device_setpoint.call_count == 1
    assert update_device_power.call_count == 1
    assert mock_1.mock_calls[0][0] == "set_access_token"
    assert mock_1.mock_calls[1][0] == "get_device_by_id"
    assert mock_1.mock_calls[2][0] == "change_device_parameter"
    assert mock_1.mock_calls[3][0] == "change_device_parameter"
    assert mock_1.mock_calls[2][1] == (device.api, *UPDATE_DEVICE_SETPOINT_ARGS)
    assert mock_1.mock_calls[3][1] == (device.api, *UPDATE_DEVICE_POWER_ARGS)


    
