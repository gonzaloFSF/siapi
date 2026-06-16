from typing import Any
from siapi.utils.constants import BEARE_TOKEN_HEADER_FORMAT
from siapi.utils.enums import HttpContentTypes, HttpMethods
from siapi.utils.helpers import make_request

CONFIGURATION_TYPE = "all"

class AirzoneApiUrlFactory:
    """
    Definition of Device api endpoints
    """
    
    GET_DEVICE_CONFIG_ENDPOINT:str = "/api/v2/open/devices/{device_id}/config"
    GET_DEVICE_STATUS_ENDPOINT:str = "/api/v2/open/devices/{device_id}/status"
    GET_INSTALLATIONS_ENDPOINT:str = "/api/v2/open/installations"
    GET_INSTALLATION_DETAIL_ENDPOINT:str = "/api/v2/open/installations/{installation_id}"
    UPDATE_DEVICE_PARAMETER_ENDPOINT:str = "/api/v2/open/devices/{device_id}"

    def __init__(self, host:str):
        self.base_url = f"https://{host}"

    def __getattribute__(self, name):
        """
        Prepends the base url to all uppercase attributes without a leading underscore.
        """
        if name.upper() == name and not name[0] == '_':
            return object.__getattribute__(self, 'base_url') + object.__getattribute__(self, name)
        return object.__getattribute__(self, name)

class AirzoneApi:
    """Class to manage the Airzone Open API"""


    def __init__(
        self,
        host:str,
        access_token:str
    ):
        self.host = host
        self.url_factory = AirzoneApiUrlFactory(host=self.host)
        self.headers = {
            'Content-Type': HttpContentTypes.JSON.value,
            'Accept': HttpContentTypes.JSON.value
        }
        self.set_access_token(access_token)

    def set_access_token(self, access_token:str):
        self.headers['Authorization'] = BEARE_TOKEN_HEADER_FORMAT.format(access_token=access_token)
    
    def get_device_config(self, device_id:str, installation_id:str) -> dict:

        url = self.url_factory.GET_DEVICE_CONFIG_ENDPOINT.format(device_id=device_id)
        params = {"installation_id": installation_id,"type": CONFIGURATION_TYPE}
        response = make_request(HttpMethods.GET.value, url, params=params, headers=self.headers)

        return response
    
    def get_device_status(self, device_id:str, installation_id:str) -> dict:

        url = self.url_factory.GET_DEVICE_STATUS_ENDPOINT.format(device_id=device_id)
        params = {"installation_id": installation_id}
        response = make_request(HttpMethods.GET.value, url, params=params, headers=self.headers)

        return response
    
    def get_installations(self, query_params:dict=dict()) -> dict:
        
        url = self.url_factory.GET_INSTALLATIONS_ENDPOINT
        response = make_request(HttpMethods.GET.value, url, params=query_params, headers=self.headers)
        
        return response
    
    def get_installation_by_id(self, installation_id:str) -> dict:
        
        url = self.url_factory.GET_INSTALLATION_DETAIL_ENDPOINT.format(installation_id=installation_id)
        response = make_request(HttpMethods.GET.value, url, headers=self.headers)

        return response
    
    def change_device_parameter(self, device_id:str, installation_id:str, param:str, value:Any) -> None:

        url = self.url_factory.UPDATE_DEVICE_PARAMETER_ENDPOINT.format(device_id=device_id)
        body = {
            "param": param,
            "value": value,
            "installation_id": installation_id,
            "opts": {
                "units": 0
            }
        }
        make_request(HttpMethods.PATCH.value, url, json=body, headers=self.headers)