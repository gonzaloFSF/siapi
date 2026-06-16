from typing import Any
from siapi.utils.constants import BEARE_TOKEN_HEADER_FORMAT
from siapi.utils.enums import HttpContentTypes, HttpMethods
from siapi.utils.helpers import make_request


class NibeApiUrlFactory:
    """
    Definition of Device api endpoints
    """
    
    GET_DEVICE_DATA_POINTS:str = "/v2/devices/{device_id}/points"
    SET_DEVICE_DATA_POINTS:str = "/v2/devices/{device_id}/points"
    GET_DEVICE_METADATA:str = "/v2/devices/{device_id}"

    def __init__(self, host:str):
        self.base_url = f"https://{host}"

    def __getattribute__(self, name):
        """
        Prepends the base url to all uppercase attributes without a leading underscore.
        """
        if name.upper() == name and not name[0] == '_':
            return object.__getattribute__(self, 'base_url') + object.__getattribute__(self, name)
        return object.__getattribute__(self, name)

class NibeApi:
    """Class to manage the Nibe Open API"""


    def __init__(
        self,
        host:str,
        access_token:str
    ):
        self.host = host
        self.url_factory = NibeApiUrlFactory(host=self.host)
        self.headers = {
            'Content-Type': HttpContentTypes.JSON.value,
            'Accept': HttpContentTypes.JSON.value
        }
        self.set_access_token(access_token)

    def set_access_token(self, access_token:str):

        """
        Sets the access token in the headers

        Parameters:
        access_token (str): The access token to be set in the headers.
        """
        self.headers['Authorization'] = BEARE_TOKEN_HEADER_FORMAT.format(access_token=access_token)
    
    def get_device_data_points(self, device_id:str, variables: list[str] = []) -> dict:

        """
        Gets the device data points

        Parameters:
        device_id (str): The device id to get the data points for.
        variables (list[str]): The variables to get the data points for.

        Returns:
        dict: The device data points.
        """
        join_variables = ','.join(variables)
        payload = {'parameters': join_variables} 
        url = self.url_factory.GET_DEVICE_DATA_POINTS.format(device_id=device_id)
        response = make_request(HttpMethods.GET.value, url, headers=self.headers, params=payload)

        return response

    def set_device_data_points(self, device_id:str, variables: dict[str, float]) -> dict:
        """
        Sets the device data points

        Parameters:
        device_id (str): The device id to set the data points for.
        variables (dict[str, float]): The variables to set the data points for. 

        Returns:
        dict: The device data points.
        """
        url = self.url_factory.SET_DEVICE_DATA_POINTS.format(device_id=device_id)
        response = make_request(HttpMethods.PATCH.value, url, headers=self.headers, json=variables)

        return response

    def get_device_metadata(self, device_id:str) -> dict:
        """
        Gets the device metadata

        Parameters:
        device_id (str): The device id to get the metadata for.

        Returns:
        dict: The device metadata.
        """
        url = self.url_factory.GET_DEVICE_METADATA.format(device_id=device_id)
        response = make_request(HttpMethods.GET.value, url, headers=self.headers)

        return response