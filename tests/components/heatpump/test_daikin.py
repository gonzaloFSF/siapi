import os
import sys
import pytest
import requests
import responses
from unittest.mock import MagicMock
from tests.utils import decorate_class


AUTH_CODE = "auth_code"
REFRESH_TOKEN = "refresh_token"
ACCESS_TOKEN = "access_token"
GET_AUTH_TOKENS = "https://{HOST}/v1/oidc/token"
GET_DEVICE_BY_ID = "https://{HOST}/v1/gateway-devices/{device_id}"
UPDATE_DEVICE_PARAMETER = "https://{HOST}/v1/gateway-devices/{device_id}/management-points/{management_point}/characteristics/{characteristic}"
UPDATE_DEVICE_SETPOINT_ARGS = ('000000000000000000000e03', 'climateControlMainZone', 'temperatureControl', 35, '/operationModes/heating/setpoints/calculatedLeavingWaterTemperature')
UPDATE_DEVICE_POWER_ARGS = ('000000000000000000000e03', 'climateControlMainZone', 'onOffMode', 'off')
TOKENS = {'access_token': 'access_token', 'expires_in': 3600, 'id_token': 'id_token', 'refresh_token': 'refresh_token', 'token_type': 'Bearer'}

POST_TO_DICT_RESPONSE = {'mode': 'cooling', 'power': True, 'setpoint': 28.0, 'supply_temperature': 12, 'outdoor_temperature':25, 'hourly_power_consumption_heating': 26}
PRE_TO_DICT_RESPONSE = {'mode': 'heating', 'power': True, 'setpoint': 21.0, 'supply_temperature': 12, 'outdoor_temperature':25, 'hourly_power_consumption_heating': 26}

@responses.activate
def test_daikin_device_set_heatpump_setpoint(daikin_device_data):

    from siapi.apis.daikin.device import DaikinApi
    from siapi.utils.enums import HeatPumpAttributes
    from siapi.devices.heatpump.daikin import DaikinDevice
    from siapi.utils.enums import DaikinCharacteristics, DaikinMagnamentPoints

    mock_1 = MagicMock()

    decorate_class(DaikinApi, mock_1)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)    
    responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.TEMPERATURE_CONTROL.value
        ), 
        status=204
    )
    responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.ON_OFF_MODE.value
        ), 
        status=204
    )
    responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.OPERATION_MODE.value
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

    device_to_dict_pre = device.to_dict()
    device.setpoint = 28.0
    device.power = True
    device.mode = HeatPumpAttributes.COOL_MODE.value
    device_to_dict_post = device.to_dict()

    assert device.setpoint == 28.0
    assert device._DaikinDevice__min_setpoint == 20
    assert device._DaikinDevice__max_setpoint == 30
    assert device.power == True
    assert device_to_dict_post == POST_TO_DICT_RESPONSE
    assert device_to_dict_pre == PRE_TO_DICT_RESPONSE
    assert device.supply_temperature == 12
    assert device.mode == HeatPumpAttributes.COOL_MODE.value

    # Check min max limits
    
    device.setpoint = 35
    assert device.setpoint == 30
    device.setpoint = 15
    assert device.setpoint == 20


@responses.activate
def test_daikin_device_set_refresh_attributes_to_false(daikin_device_data):

    from siapi.apis.daikin.device import DaikinApi
    from siapi.devices.heatpump.daikin import DaikinDevice
    from siapi.utils.enums import DaikinCharacteristics, DaikinMagnamentPoints, HeatPumpAttributes

    mock_1 = MagicMock()

    decorate_class(DaikinApi, mock_1)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    get_device_by_id = responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)    
    update_device_parameter_1 = responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.TEMPERATURE_CONTROL.value
        ), 
        status=204
    )
    update_device_parameter_2 = responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.ON_OFF_MODE.value
        ), 
        status=204
    )
    update_device_parameter_3 = responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.OPERATION_MODE.value
        ), 
        status=204
    )

    device = DaikinDevice.from_tokens(
        auth_host=os.environ["DAIKIN_HOST"],
        api_host=os.environ["DAIKIN_HOST"],
        device_id=os.environ["DAIKIN_DEVICE_ID"],
        access_token=ACCESS_TOKEN,
        refresh_token=REFRESH_TOKEN,
        client_id=os.environ["DAIKIN_CLIENT_ID"],
        client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
        refresh_attributes=False
    )

    device.power = True
    device.mode = HeatPumpAttributes.COOL_MODE.value

    assert get_device_by_id.call_count == 0

    device.setpoint = 28.0

    assert get_device_by_id.call_count == 1
    assert update_device_parameter_1.call_count == 1
    assert update_device_parameter_2.call_count == 1
    assert update_device_parameter_3.call_count == 1

@responses.activate
def test_daikin_device_get_attributes_with_get_and_set_item(daikin_device_data):

    from siapi.apis.daikin.device import DaikinApi
    from siapi.utils.enums import HeatPumpAttributes
    from siapi.devices.heatpump.daikin import DaikinDevice
    from siapi.utils.enums import DaikinCharacteristics, DaikinMagnamentPoints

    mock_1 = MagicMock()

    decorate_class(DaikinApi, mock_1)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)    
    responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.TEMPERATURE_CONTROL.value
        ), 
        status=204
    )
    responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.ON_OFF_MODE.value
        ), 
        status=204
    )
    responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.OPERATION_MODE.value
        ), 
        status=204
    )


    device = DaikinDevice.from_tokens(
        auth_host=os.environ["DAIKIN_HOST"],
        api_host=os.environ["DAIKIN_HOST"],
        device_id=os.environ["DAIKIN_DEVICE_ID"],
        access_token=ACCESS_TOKEN,
        refresh_token=REFRESH_TOKEN,
        client_id=os.environ["DAIKIN_CLIENT_ID"],
        client_secret=os.environ["DAIKIN_CLIENT_SECRET"]
    )

    device["setpoint"] = 28.0
    device["power"] = True
    device["mode"] = HeatPumpAttributes.COOL_MODE.value

    assert device["setpoint"] == 28.0
    assert device["power"] == True
    assert device["supply_temperature"] == 12
    assert device["mode"] == HeatPumpAttributes.COOL_MODE.value
    assert device[["setpoint", "mode", "supply_temperature"]] == [device.setpoint, device.mode, device.supply_temperature]
    assert device[["product_name", "firmware_version", "serial_number"]] == ['Altherma', '436CC038000', '00:23:7e:f8:26:4e']


@responses.activate
def test_device_attempt_loop(daikin_device_data):

    from requests import HTTPError
    from siapi.utils.exceptions import AttemptLoopLimit
    from siapi.devices.heatpump.daikin import DaikinDevice
    from siapi.utils.enums import DaikinCharacteristics, DaikinMagnamentPoints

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
    save_value = sys.modules["siapi.devices.heatpump.daikin"].DaikinApi.get_device_by_id
    sys.modules["siapi.utils.decorators"].__attempt_loop = mock_1
    sys.modules["siapi.devices.heatpump.daikin"].DaikinApi.get_device_by_id = mock_2

    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]  

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)    
    responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.TEMPERATURE_CONTROL.value
        ), 
        status=204
    )
    responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.ON_OFF_MODE.value
        ), 
        status=204
    )

    with pytest.raises(AttemptLoopLimit) as e:  
        DaikinDevice.from_auth_code(
            auth_host=os.environ["DAIKIN_HOST"],
            api_host=os.environ["DAIKIN_HOST"],
            device_id=os.environ["DAIKIN_DEVICE_ID"],
            auth_code=AUTH_CODE,
            client_id=os.environ["DAIKIN_CLIENT_ID"],
            client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
            redirect_uri=os.environ["DAIKIN_REDIRECT_URI"]
        )

    assert mock_1.call_count == 1 
    assert mock_1.call_args_list[0][0][0].__name__ == "refresh_attributes"
    assert isinstance(mock_1.call_args_list[0][0][2], requests.HTTPError)
    assert isinstance(e.value.orginal_exception, requests.HTTPError)
    assert mock_1.call_args_list[0][0][2].response.status_code == 500
    assert call_count[0] == 4

    sys.modules["siapi.utils.decorators"].__attempt_loop = mock_1.side_effect
    sys.modules["siapi.devices.heatpump.daikin"].DaikinApi.get_device_by_id = save_value

@responses.activate
def test_daikin_invalid_control_mode(daikin_device_data):

    from siapi.utils.exceptions import InvalidDeviceConfiguration
    from siapi.devices.heatpump.daikin import DaikinDevice, INVALID_COTROL_MODE_MESSAGE

    mock = MagicMock()
    decorate_class(DaikinDevice, mock)

    daikin_device_data['managementPoints'][1]['controlMode']['value'] = "Invalid"
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)

    with pytest.raises(InvalidDeviceConfiguration) as e:
        DaikinDevice.from_auth_code(
            auth_host=os.environ["DAIKIN_HOST"],
            api_host=os.environ["DAIKIN_HOST"],
            device_id=os.environ["DAIKIN_DEVICE_ID"],
            auth_code=AUTH_CODE,
            client_id=os.environ["DAIKIN_CLIENT_ID"],
            client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
            redirect_uri=os.environ["DAIKIN_REDIRECT_URI"]
        )

    assert e.value.message == INVALID_COTROL_MODE_MESSAGE

@responses.activate
def test_daikin_invalid_setpoint_mode(daikin_device_data):

    from siapi.utils.exceptions import InvalidDeviceConfiguration
    from siapi.devices.heatpump.daikin import DaikinDevice, INVALID_SETPOINT_MODE_MESSAGE

    mock = MagicMock()
    decorate_class(DaikinDevice, mock)

    daikin_device_data['managementPoints'][1]['setpointMode']['value'] = "Invalid"
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    
    
    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)

    with pytest.raises(InvalidDeviceConfiguration) as e:
        DaikinDevice.from_auth_code(
            auth_host=os.environ["DAIKIN_HOST"],
            api_host=os.environ["DAIKIN_HOST"],
            device_id=os.environ["DAIKIN_DEVICE_ID"],
            auth_code=AUTH_CODE,
            client_id=os.environ["DAIKIN_CLIENT_ID"],
            client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
            redirect_uri=os.environ["DAIKIN_REDIRECT_URI"]
        )

    assert e.value.message == INVALID_SETPOINT_MODE_MESSAGE


@responses.activate
def test_daikin_device_set_invalid_mode(daikin_device_data):

    from siapi.apis.daikin.device import DaikinApi
    from siapi.utils.exceptions import InvalidAttribute
    from siapi.devices.heatpump.daikin import DaikinDevice
    from siapi.utils.enums import DaikinCharacteristics, DaikinMagnamentPoints, HeatPumpAttributes

    mock_1 = MagicMock()

    decorate_class(DaikinApi, mock_1)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)
    responses.add(
        responses.PATCH, 
        UPDATE_DEVICE_PARAMETER.format(
            HOST=host, 
            device_id=device_id, 
            management_point=DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value,
            characteristic=DaikinCharacteristics.OPERATION_MODE.value
        ), 
        status=204
    )

    with pytest.raises(InvalidAttribute) as e:
        device = DaikinDevice.from_tokens(
            auth_host=os.environ["DAIKIN_HOST"],
            api_host=os.environ["DAIKIN_HOST"],
            device_id=os.environ["DAIKIN_DEVICE_ID"],
            access_token=ACCESS_TOKEN,
            refresh_token=REFRESH_TOKEN,
            client_id=os.environ["DAIKIN_CLIENT_ID"],
            client_secret=os.environ["DAIKIN_CLIENT_SECRET"]
        )

        device.mode = "Invalid"

    assert e.value.name == HeatPumpAttributes.MODE.value


@responses.activate
def test_daikin_device_hourly_power_consumption_heating(daikin_device_data):

    from siapi.apis.daikin.device import DaikinApi
    from siapi.devices.heatpump.daikin import DaikinDevice

    mock_1 = MagicMock()

    decorate_class(DaikinApi, mock_1)
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)

    device = DaikinDevice.from_tokens(
        auth_host=os.environ["DAIKIN_HOST"],
        api_host=os.environ["DAIKIN_HOST"],
        device_id=os.environ["DAIKIN_DEVICE_ID"],
        access_token=ACCESS_TOKEN,
        refresh_token=REFRESH_TOKEN,
        client_id=os.environ["DAIKIN_CLIENT_ID"],
        client_secret=os.environ["DAIKIN_CLIENT_SECRET"]
    )

    # The last 12 values from heating.d are: [1, 2, 1, 1, 2, 3, 1, 5, 7, 1, 2, null]
    # Converting null to 0: [1, 2, 1, 1, 2, 3, 1, 5, 7, 1, 2, 0] = 26
    assert device.hourly_power_consumption_heating == 26
    assert device["hourly_power_consumption_heating"] == 26


@responses.activate
def test_daikin_device_hourly_power_consumption_heating_not_available(daikin_device_data):

    from siapi.apis.daikin.device import DaikinApi
    from siapi.devices.heatpump.daikin import DaikinDevice

    mock_1 = MagicMock()

    decorate_class(DaikinApi, mock_1)

    # Remove consumptionData to simulate device without consumption data
    del daikin_device_data['managementPoints'][1]['consumptionData']
    
    host = os.environ["DAIKIN_HOST"]
    device_id = os.environ["DAIKIN_DEVICE_ID"]    

    responses.add(responses.POST, GET_AUTH_TOKENS.format(HOST=host), status=200, json=TOKENS)
    responses.add(responses.GET, GET_DEVICE_BY_ID.format(HOST=host, device_id=device_id), status=200, json=daikin_device_data)

    device = DaikinDevice.from_tokens(
        auth_host=os.environ["DAIKIN_HOST"],
        api_host=os.environ["DAIKIN_HOST"],
        device_id=os.environ["DAIKIN_DEVICE_ID"],
        access_token=ACCESS_TOKEN,
        refresh_token=REFRESH_TOKEN,
        client_id=os.environ["DAIKIN_CLIENT_ID"],
        client_secret=os.environ["DAIKIN_CLIENT_SECRET"]
    )

    assert device.hourly_power_consumption_heating is None
    assert device["hourly_power_consumption_heating"] is None
    assert device.to_dict()["hourly_power_consumption_heating"] is None
