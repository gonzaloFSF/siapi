import jmespath
from abc import ABC, abstractmethod
from siapi.apis.shelly.auth import ShellyAuth
from siapi.apis.shelly.device import ShellyApi
from siapi.utils.enums import ShellyAttributes
from siapi.utils.enums import ShellyComponentTypes
from siapi.devices.interfaces.flowcontrol import FlowControl
from siapi.utils.decorators import check_device_api_exceptions

GET_ON_OFF_STATUS = '"switch:0".output'
GET_DEVICE_ATTRIBUTES = 'data.devices_status.*'
GET_LIGHT_BRIGHTNESS = '"light:0".brightness'
SHELL_MAP_COMPONENTS = {
    ShellyComponentTypes.SHELLY_ACTUATOR_SNSW.value: lambda *args, **kwargs: ShellyActuator(*args, **kwargs),
    ShellyComponentTypes.SHELLY_ACTUATOR_S3SW.value: lambda *args, **kwargs: ShellyActuator(*args, **kwargs),
    ShellyComponentTypes.SHELLY_ACTUATOR_ANALOGUE_S3DM.value: lambda *args, **kwargs: ShellyActuatorAnalogue(*args, **kwargs),
    ShellyComponentTypes.SHELLY_ACTUATOR_ANALOGUE_SNDM.value: lambda *args, **kwargs: ShellyActuatorAnalogue(*args, **kwargs),
    ShellyComponentTypes.SHELLY_FLOW_ENERGY.value: lambda *args, **kwargs: ShellyFlowEnergy(*args, **kwargs),
    ShellyComponentTypes.SHELLY_FLOW_ENERGY_3EM.value: lambda *args, **kwargs: ShellyFlowEnergy(*args, **kwargs)
}
GET_FLOW_ENERGY_ATTRIBUTES_KEY = '"em1:1" || "em:0"'

class ShellyComponent(ABC):

    def __init__(self, host:str, api:ShellyApi, attributes:str):
        
        self.api = api
        self.host = host
        self.device_id = attributes["id"]
        self._load_attributtes(attributes)

    @abstractmethod
    def _load_attributtes(self, attributes:dict):    
        pass

class ShellyActuatorAnalogue(ShellyComponent):

    def _load_attributtes(self, attributes:dict):    
        self.__flow = jmespath.search(GET_LIGHT_BRIGHTNESS, attributes)

    @property
    def flow(self):
        return self.__flow
    
    @flow.setter
    def flow(self, value:int):
        api_value = value
        self.api.set_light_brightness(self.device_id, api_value)
        self.__flow = value

    def to_dict(self):
        
        return {
            "flow_status": self.__flow
        }

class ShellyActuator(ShellyComponent):

    def _load_attributtes(self, attributes:dict):    
        self.__flow = jmespath.search(GET_ON_OFF_STATUS, attributes)

    @property
    def flow(self):
        return self.__flow
    
    @flow.setter
    def flow(self, value:bool):
        api_value = ShellyAttributes.FLOW_ON.value if value else ShellyAttributes.FLOW_OFF.value
        self.api.set_relay_status(self.device_id, api_value)
        self.__flow = value

    def to_dict(self):
        
        return {
            "flow_status": self.__flow
        }

class ShellyFlowEnergy(ShellyComponent):

    def _load_attributtes(self, attributes:dict):    
        self.__attributes = jmespath.search(GET_FLOW_ENERGY_ATTRIBUTES_KEY, attributes)

    def to_dict(self):
        
        return self.__attributes

class ShellyDevice(FlowControl):

    not_authorized_status_codes:list[int] = [401,403]
    not_attempt_loop_status_code:list[int] = [400,404]
    
    
    def __init__(self, host:str, access_token:str, refresh_token:str, client_id:str, refresh_token_handler:bool):
        
        self.host = host
        self.client_id = client_id 
        self.access_token = access_token 
        self.refresh_token = refresh_token 
        self.refresh_token_handler = refresh_token_handler
        self.api = ShellyApi(self.host, self.access_token)
        self.refresh_attributes()

    def __get_shelly_component(self, host:str, api:ShellyApi, attributes:str) -> ShellyComponent:

        code = attributes["code"]
        shelly_component = SHELL_MAP_COMPONENTS[code](host, api, attributes) if code in SHELL_MAP_COMPONENTS else None

        return shelly_component


    def __load_actuators(self):

        devices = self.api.get_all_device_status()
        self.actuators = {
            devices_attributes["id"]: self.__get_shelly_component(self.host, self.api, devices_attributes)
            for devices_attributes in jmespath.search(GET_DEVICE_ATTRIBUTES, devices)
        }
    
    @classmethod
    def from_credentials(
                cls,
                host:str,
                username:str,
                sha1_password:str,
                client_id:str,
                refresh_token_handler:bool = True
    ):
        auth_code = ShellyAuth.get_auth_code_from_login_token(host, client_id, username, sha1_password)
        tokens = ShellyAuth.get_tokens_from_auth_code(host, auth_code, client_id)
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]

        return cls(host, access_token, refresh_token, client_id, refresh_token_handler)

    @classmethod
    def from_tokens(
                cls,
                host:str,
                access_token:str,
                refresh_token:str = None,
                client_id:str = None,
                client_secret:str = None,
                refresh_token_handler:bool = True
    ):
        refresh_token_handler = (refresh_token and client_id and client_secret and refresh_token_handler)
        return cls(host, access_token, refresh_token, client_id, refresh_token_handler)
    

    def refresh_tokens(self):
        """
        Refresh the token of shelly api
        """

        tokens = ShellyAuth.get_tokens_from_refresh_token(self.host, self.refresh_token, self.client_id)
        self.refresh_token = tokens["refresh_token"]
        self.api.set_access_token(tokens["access_token"])

    def get_attributes(self):
        
        raise NotImplementedError()

    @check_device_api_exceptions
    def set_flow_status(self, device_id:str, value:bool):
        self.actuators[device_id].flow = value


    @check_device_api_exceptions
    def refresh_attributes(self):

        self.__load_actuators()

    def to_dict(self):

        return [
            {
                **actuator.to_dict(),
                "id": actuator_id
            }
            for actuator_id, actuator in self.actuators.items()
        ]
    