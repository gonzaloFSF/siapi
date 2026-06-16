from typing import Any
from siapi.utils.constants import BEARE_TOKEN_HEADER_FORMAT
from siapi.utils.enums import HttpContentTypes, HttpMethods
from siapi.utils.helpers import make_request

class DaikinApiUrlFactory:
    """
    Definition of Device api endpoints
    """
    
    GET_DEVICES:str = "/v1/gateway-devices"
    GET_DEVICE_BY_ID:str = "/v1/gateway-devices/{device_id}"
    UPDATE_DEVICE_PARAMETER:str = "/v1/gateway-devices/{device_id}/management-points/{management_point}/characteristics/{characteristic}"

    def __init__(self, host:str):
        self.base_url = f"https://{host}"

    def __getattribute__(self, name):
        """
        Prepends the base url to all uppercase attributes without a leading underscore.
        """
        if name.upper() == name and not name[0] == '_':
            return object.__getattribute__(self, 'base_url') + object.__getattribute__(self, name)
        return object.__getattribute__(self, name)

class DaikinApi:
    """Class to manage the Daikin Open API"""


    def __init__(
        self,
        host:str,
        access_token:str
    ):
        self.host = host
        self.url_factory = DaikinApiUrlFactory(host=self.host)
        self.headers = {
            'Content-Type': HttpContentTypes.JSON.value,
            'Accept': HttpContentTypes.JSON.value
        }
        self.set_access_token(access_token)

    def set_access_token(self, access_token:str):
        self.headers['Authorization'] = BEARE_TOKEN_HEADER_FORMAT.format(access_token=access_token)
    
    def get_devices(self) -> dict:

        url = self.url_factory.GET_DEVICES
        response = make_request(HttpMethods.GET.value, url, headers=self.headers)

        return response
    
    def get_device_by_id(self, device_id:str) -> dict:

        url = self.url_factory.GET_DEVICE_BY_ID.format(device_id=device_id)
        response = make_request(HttpMethods.GET.value, url, headers=self.headers)

        return response

    def change_device_parameter(self, device_id:str, management_point:str, characteristic:str, value:Any, path:str=None) -> dict:

        url = self.url_factory.UPDATE_DEVICE_PARAMETER.format(
            device_id = device_id, 
            management_point = management_point,
            characteristic = characteristic
        )
        body = {"value": value}
        
        if path:
            body.update({"path":path})

        response = make_request(HttpMethods.PATCH.value, url, headers=self.headers, json=body)

        return response
