from siapi.utils.helpers import make_request
from siapi.utils.constants import BEARE_TOKEN_HEADER_FORMAT
from siapi.utils.enums import HttpContentTypes, HttpMethods

DEFAULT_CHANNEL = 0

class ShellyApiUrlFactory:
    """
    Definition of Shelly api endpoints
    """
    
    GET_DEVICE_STATUS = "/device/status"
    SET_RELAY_STATUS = "/device/relay/control"
    SET_LIGHT_BRIGHTNESS = "/device/light/control"
    GET_ALL_DEVICES_STATUS = "/device/all_status"

    def __init__(self, host:str):
        self.base_url = f"https://{host}"

    def __getattribute__(self, name):
        """
        Prepends the base url to all uppercase attributes without a leading underscore.
        """
        if name.upper() == name and not name[0] == '_':
            return object.__getattribute__(self, 'base_url') + object.__getattribute__(self, name)
        return object.__getattribute__(self, name)


class ShellyApi:
    """
    Class to interact with the Shelly Api
    """

    def __init__(
        self,
        host:str,
        access_token:str
    ):
        self.host = host
        self.access_token = access_token
        self.url_factory = ShellyApiUrlFactory(host=self.host)
        self.headers = {
            'Content-Type': HttpContentTypes.URL_ENCODE.value,
            'Accept': HttpContentTypes.JSON.value
        }
        self.set_access_token(access_token)
    
    def set_access_token(self, access_token:str):
        self.headers['Authorization'] = BEARE_TOKEN_HEADER_FORMAT.format(access_token=access_token)


    def get_all_device_status(self) -> dict:

        url = self.url_factory.GET_ALL_DEVICES_STATUS
        data = {
            "show_info": True,
            "no_shared": True
        }

        json_data = make_request(HttpMethods.GET.value, url, headers=self.headers, data=data)

        return json_data


    def get_device_status(self, device_id:str) -> dict:

        url = self.url_factory.GET_DEVICE_STATUS
        data = {
            "id": device_id,
        }

        json_data = make_request(HttpMethods.POST.value, url, headers=self.headers, data=data)

        return json_data
    

    def set_relay_status(self, device_id:str, value:str) -> dict:

        url = self.url_factory.SET_RELAY_STATUS
        data = {
            "id": device_id,
            "turn": value,
            "channel": DEFAULT_CHANNEL,
        }

        json_data = make_request(HttpMethods.POST.value, url, headers=self.headers, data=data)
        
        return json_data

    def set_light_brightness(self, device_id:str, value:int) -> dict:
        url = self.url_factory.SET_LIGHT_BRIGHTNESS
        data = {
            "id": device_id,
            "brightness": value,
            "channel": DEFAULT_CHANNEL,
        }

        json_data = make_request(HttpMethods.POST.value, url, headers=self.headers, data=data)
        return json_data
    



