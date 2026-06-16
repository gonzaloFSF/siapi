import jmespath
import requests
from siapi.apis.airzone.auth import AirzoneAuth
from siapi.apis.airzone.device import AirzoneApi
from siapi.devices.interfaces.heatpump import HeatPump
from siapi.utils.enums import AirzoneAttributes, HeatPumpAttributes
from siapi.utils.decorators import check_device_api_exceptions, must_refresh_attributes

MAX_SETPOINT_VALUE = 45
DEFAULT_MAX_SETPOINT = 50
DEFAULT_MIN_SETPOINT = 20
GET_MODE = "mode"
GET_POWER = "power"
GET_EXP_VALV_UE = "exp_valv_ue"
GET_PRODUCT_NAME = "manufacturer.text"
INSTALLATIONS_KEY = "installations"
GET_CURRENT_CONSUMPTION = "consumption_ue"
GET_POWER_CONSUMPTION = "actual_consumpt_hp.value"
GET_SUPPLY_TEMPERATURE = "tai_temp.celsius"
GET_OUTDOOR_TEMPERATURE = "ext_temp.celsius"
GET_MIN_SETPOINT = "range_sp_hot_air_min.celsius"
GET_MAX_SETPOINT = "range_sp_hot_air_max.celsius"
GET_GAS_PIPE_TEMP_IU = "gas_pipe_temp_iu.celsius"
GET_RETURN_TEMPERATURE = "return_water_temp.celsius"
GET_DISCH_COMP_TEMP_UE = "disch_comp_temp_ue.celsius"
GET_SETPOINT_MODE_NAME = "{SETPOINT_MODE_NAME}.celsius"
GET_INSTALLATIONS_IDS = "installations[*].installation_id"
GET_TOTAL_POWER_CONSUMPTION_HOTWATER = "consumpt_comp_acs.value"
GET_TOTAL_POWER_CONSUMPTION_HEATING = "consumpt_comp_heat.value"
GET_TOTAL_POWER_CONSUMPTION_COOLING = "consumpt_comp_cool.value"
GET_TOTAL_POWER_CONSUMPTION_GLOBAL = "total_energy_consumpt.value"
GET_TOTAL_ENERGY_PRODUCED_HOTWATER = "total_energy_gen_acs.value"
GET_TOTAL_ENERGY_PRODUCED_HEATING = "total_energy_gen_heat.value"
GET_TOTAL_ENERGY_PRODUCED_COOLING = "total_energy_gen_cool.value"
FILTER_INSTALLATION_BY_DEVICE = "installations[?groups[?devices[?device_id=='{DEVICE_ID}']]].installation_id"


def _raise_device_not_found() -> None:
    http_error = requests.HTTPError(response=requests.Response())
    http_error.response.status_code = 404
    raise http_error


class AidooDevice(HeatPump):

    supply_temperature:float = None
    return_temperature:float = None
    current_consumption:float = None
    not_authorized_status_codes:list[int] = [401,403]
    not_attempt_loop_status_code:list[int] = [400,404]
    
    def __init__(self, host:str, access_token:str, refresh_token:str, device_id:str, client_id:str, client_secret:str, refresh_token_handler:bool, refresh_attributes:bool):
        
        self.host = host
        self.device_id = device_id
        self.client_id = client_id 
        self.client_secret = client_secret 
        self.access_token = access_token 
        self.refresh_token = refresh_token 
        self.refresh_token_handler = refresh_token_handler
        self.api = AirzoneApi(self.host, self.access_token)
        self.is_refresh_attributes = refresh_attributes
        self.installation_id = None
        
        if self.is_refresh_attributes:
            self.refresh_attributes()

    def __load_config(self):

        self.config = self.api.get_device_config(self.device_id, self.installation_id)    
        self.status = self.api.get_device_status(self.device_id, self.installation_id)

    def __apply_min_max_setpoint(self, setpoint:float):

        return max(
            min(
                self.__max_setpoint,
                setpoint
            ),
            self.__min_setpoint
        )

    def __get_installation_id_by_device_id(self, installations_ids: list) -> str:

        if not installations_ids:
            _raise_device_not_found()

        installations_info = [
            self.api.get_installation_by_id(installation_id=installations_id)
            for installations_id in installations_ids
        ]
        installation_ids: list = jmespath.search(
            FILTER_INSTALLATION_BY_DEVICE.format(DEVICE_ID=self.device_id),
            {INSTALLATIONS_KEY: installations_info}
        )

        if len(installation_ids) == 0:
            _raise_device_not_found()

        return installation_ids.pop()
    
    def __get_installation_id(self) -> str:

        installations = self.api.get_installations()
        installations_ids = jmespath.search(GET_INSTALLATIONS_IDS, installations)
        installation_id = self.__get_installation_id_by_device_id(installations_ids)

        return installation_id


    def __load_attributes(self, device_data:dict):
        
        self.__mode = jmespath.search(GET_MODE, device_data)
        self.__power = jmespath.search(GET_POWER, device_data)
        self.__exp_valv_ue = jmespath.search(GET_EXP_VALV_UE, device_data)
        self.__supply_temperature = jmespath.search(GET_SUPPLY_TEMPERATURE, device_data)
        self.__return_temperature = jmespath.search(GET_RETURN_TEMPERATURE, device_data)
        self.__current_consumption = jmespath.search(GET_CURRENT_CONSUMPTION, device_data)
        self.__outdoor_temperature = jmespath.search(GET_OUTDOOR_TEMPERATURE, device_data)
        self.__disch_comp_temp_ue = jmespath.search(GET_DISCH_COMP_TEMP_UE, device_data)
        self.__gas_pipe_temp_iu = jmespath.search(GET_GAS_PIPE_TEMP_IU, device_data)
        self.__power_consumption = jmespath.search(GET_POWER_CONSUMPTION, device_data)
        self.__total_power_consumption_global = jmespath.search(GET_TOTAL_POWER_CONSUMPTION_GLOBAL, device_data)
        self.__total_power_consumption_hotwater = jmespath.search(GET_TOTAL_POWER_CONSUMPTION_HOTWATER, device_data)
        self.__total_power_consumption_heating = jmespath.search(GET_TOTAL_POWER_CONSUMPTION_HEATING, device_data)
        self.__total_power_consumption_cooling = jmespath.search(GET_TOTAL_POWER_CONSUMPTION_COOLING, device_data)
        self.__total_energy_produced_hotwater = jmespath.search(GET_TOTAL_ENERGY_PRODUCED_HOTWATER, device_data)
        self.__total_energy_produced_heating = jmespath.search(GET_TOTAL_ENERGY_PRODUCED_HEATING, device_data)
        self.__total_energy_produced_cooling = jmespath.search(GET_TOTAL_ENERGY_PRODUCED_COOLING, device_data)
        self.__setpoint_mode_name = self.__get_setpoint_mode_name()
        self.__setpoint = jmespath.search(GET_SETPOINT_MODE_NAME.format(SETPOINT_MODE_NAME=self.__setpoint_mode_name), device_data)
        self.__max_setpoint = jmespath.search(GET_MAX_SETPOINT, device_data) or DEFAULT_MAX_SETPOINT
        self.__min_setpoint = jmespath.search(GET_MIN_SETPOINT, device_data) or DEFAULT_MIN_SETPOINT
        self.__product_name = jmespath.search(GET_PRODUCT_NAME, device_data)

    def __get_setpoint_mode_name(self):
        return AirzoneAttributes.SETPOINT_AIR_HEAT.value if self.__mode == 3 else AirzoneAttributes.SETPOINT_AIR_COOL.value
    
    @classmethod
    def from_credentials(
                cls,
                host:str,
                username:str,
                user_password:str,
                device_id:str,
                client_id:str,
                client_secret:str,
                refresh_token_handler:bool = True,
                refresh_attributes:bool = True
    ):
        
        login_token = AirzoneAuth.login(host, username, user_password)
        auth_code = AirzoneAuth.get_auth_code_from_login_token(host, login_token, client_id)
        tokens = AirzoneAuth.get_tokens_from_auth_code(host, auth_code, client_id, client_secret)
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]

        return cls(host, access_token, refresh_token, device_id, client_id, client_secret, refresh_token_handler, refresh_attributes)

    @classmethod
    def from_auth_code(
                cls,
                host:str,
                device_id:str,
                auth_code:str,
                client_id:str,
                client_secret:str,
                refresh_token_handler:bool = True,
                refresh_attributes:bool = True
    ):
        
        tokens = AirzoneAuth.get_tokens_from_auth_code(host, auth_code, client_id, client_secret)
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]

        return cls(host, access_token, refresh_token, device_id, client_id, client_secret, refresh_token_handler, refresh_attributes)
    
    @classmethod
    def from_tokens(
                cls,
                host:str,
                device_id:str,
                access_token:str,
                refresh_token:str = None,
                client_id:str = None,
                client_secret:str = None,
                refresh_token_handler:bool = True,
                refresh_attributes:bool = True
    ):
        refresh_token_handler = (refresh_token and client_id and client_secret and refresh_token_handler)
        return cls(host, access_token, refresh_token, device_id, client_id, client_secret, refresh_token_handler, refresh_attributes)

    @property
    @must_refresh_attributes
    def product_name(self):
        return self.__product_name

    @property
    def serial_number(self):
        return None
    
    @property
    def firmware_version(self):
        return None

    @property
    @must_refresh_attributes
    def setpoint_mode_name(self):
        return self.__setpoint_mode_name
    
    @property
    @must_refresh_attributes
    def supply_temperature(self):
        return self.__supply_temperature

    @property
    @must_refresh_attributes
    def return_temperature(self):
        return self.__return_temperature

    @property
    @must_refresh_attributes
    def current_consumption(self):
        return self.__current_consumption

    @property
    @must_refresh_attributes
    def outdoor_temperature(self):
        return self.__outdoor_temperature

    @property
    @must_refresh_attributes
    def disch_comp_temp_ue(self):
        return self.__disch_comp_temp_ue

    @property
    @must_refresh_attributes
    def gas_pipe_temp_iu(self):
        return self.__gas_pipe_temp_iu

    @property
    @must_refresh_attributes
    def mode(self):
        return HeatPumpAttributes.HEAT_MODE.value if self.__mode == 3 else HeatPumpAttributes.COOL_MODE.value
    
    @property
    @must_refresh_attributes
    def exp_valv_ue(self):
        return self.__exp_valv_ue
    
    @property
    @must_refresh_attributes
    def setpoint(self):
        return self.__setpoint
    
    @setpoint.setter
    @check_device_api_exceptions
    def setpoint(self, value:float):
        param = self.setpoint_mode_name
        value = self.__apply_min_max_setpoint(value)
        self.api.change_device_parameter(self.device_id, self.installation_id, param, value)
        self.__setpoint = value

    @property
    @must_refresh_attributes
    def power(self):
        return self.__power
    
    @power.setter
    @check_device_api_exceptions
    @must_refresh_attributes
    def power(self, value:bool):
        param = AirzoneAttributes.POWER.value
        self.api.change_device_parameter(self.device_id, self.installation_id, param, value)
        self.__power = value

    @property
    @must_refresh_attributes
    def power_consumption(self):
        return self.__power_consumption
    
    @property
    @must_refresh_attributes
    def total_power_consumption_global(self):
        return self.__total_power_consumption_global
    
    @property
    @must_refresh_attributes
    def total_power_consumption_hotwater(self):
        return self.__total_power_consumption_hotwater
    
    @property
    @must_refresh_attributes
    def total_power_consumption_heating(self):
        return self.__total_power_consumption_heating
    
    @property
    @must_refresh_attributes
    def total_power_consumption_cooling(self):
        return self.__total_power_consumption_cooling
    
    @property
    @must_refresh_attributes
    def total_energy_produced_hotwater(self):
        return self.__total_energy_produced_hotwater
    
    @property
    @must_refresh_attributes
    def total_energy_produced_heating(self):
        return self.__total_energy_produced_heating
    
    @property
    @must_refresh_attributes
    def total_energy_produced_cooling(self):
        return self.__total_energy_produced_cooling

    def refresh_tokens(self):
        """
        Refresh the token of airzone api
        """

        tokens = AirzoneAuth.get_tokens_from_refresh_token(self.host, self.refresh_token, self.client_id, self.client_secret)
        self.refresh_token = tokens["refresh_token"]
        self.api.set_access_token(tokens["access_token"])

    def get_attributes(self, attributes:list[str]):

        values = [self.__getattribute__(attribute) for attribute in attributes]

        return values

    @check_device_api_exceptions
    def refresh_attributes(self):

        self.installation_id = self.__get_installation_id() if not self.installation_id else self.installation_id
        self.__load_config()
        self.__load_attributes({**self.config, **self.status})
        self.is_refresh_attributes = True

    def to_dict(self):
        return {
            HeatPumpAttributes.SUPPLY_TEMPERATURE.value:self.supply_temperature,
            HeatPumpAttributes.RETURN_TEMPERATURE.value:self.return_temperature,
            HeatPumpAttributes.CURRENT_CONSUMPTION.value:self.current_consumption,
            HeatPumpAttributes.MODE.value:self.mode,
            HeatPumpAttributes.POWER.value:self.power,
            HeatPumpAttributes.SETPOINT.value: self.setpoint,
            HeatPumpAttributes.EXP_VALV_UE.value: self.exp_valv_ue,
            HeatPumpAttributes.OUTDOOR_TEMPERATURE.value:self.outdoor_temperature,
            HeatPumpAttributes.DISCH_COMP_TEMP_UE.value:self.disch_comp_temp_ue,
            HeatPumpAttributes.GAS_PIPE_TEMP_IU.value:self.gas_pipe_temp_iu,
            HeatPumpAttributes.POWER_CONSUMPTION.value:self.power_consumption,
            HeatPumpAttributes.TOTAL_POWER_CONSUMPTION_GLOBAL.value:self.total_power_consumption_global,
            HeatPumpAttributes.TOTAL_POWER_CONSUMPTION_HOTWATER.value:self.total_power_consumption_hotwater,
            HeatPumpAttributes.TOTAL_POWER_CONSUMPTION_HEATING.value:self.total_power_consumption_heating,
            HeatPumpAttributes.TOTAL_POWER_CONSUMPTION_COOLING.value:self.total_power_consumption_cooling,
            HeatPumpAttributes.TOTAL_ENERGY_PRODUCED_HOTWATER.value:self.total_energy_produced_hotwater,
            HeatPumpAttributes.TOTAL_ENERGY_PRODUCED_HEATING.value:self.total_energy_produced_heating,
            HeatPumpAttributes.TOTAL_ENERGY_PRODUCED_COOLING.value:self.total_energy_produced_cooling
        }
   