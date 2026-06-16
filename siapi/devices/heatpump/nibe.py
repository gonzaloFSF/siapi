import random
import jmespath
from typing import Any
from siapi.apis.nibe.auth import NibeAuth
from siapi.apis.nibe.device import NibeApi
from siapi.utils.helpers import limit_value_min_max
from siapi.utils.exceptions import InvalidAttribute
from siapi.devices.interfaces.heatpump import HeatPump
from siapi.utils.decorators import check_device_api_exceptions, must_refresh_attributes
from siapi.utils.enums import NibeAttributtesParamsIds, NibeEntryParameters, HeatPumpAttributes, NibeSubClientAttributes, AiTAttributtesParamsIds, TotalAttributesParamsIds

FIELD_START_VALUE = "init_value"
DIRECT_SETPOINT_PARAMETER_ID = "25009"
ALPHA_CALCULATED_SUPPLY_TEMPERATURE = "2"
CONTROLLER_HEATING_MODE_ENABLE_SETPOINT_VALUE = 1
ALPHA_CALCULATED_SUPPLY_TEMPERATURE_MULTIPLIER = 5
FIRMWARE_VERSION_PATH = "firmware.currentFwVersion"
SERIAL_NUMBER_PATH = "product.serialNumber"
PRODUCT_NAME_PATH = "product.name"
PARAMETER_ID_KEY = "parameterId"
INCREMENT_DIVIDER = 2
MIN_DIFFERENCE_TO_DIVIDE = 0.1

PARAM_ID_VALUE_PARAMETERS = [NibeEntryParameters.VALUE.value, NibeEntryParameters.PARAM_ID.value]
HEAT_CURVE_PARAMETERS = [NibeEntryParameters.MIN_VALUE.value, NibeEntryParameters.MAX_VALUE.value, NibeEntryParameters.SCALE_VALUE.value]
CALCULATED_SUPPLY_TEMPERATURE_PARAMETERS = [NibeEntryParameters.MIN_VALUE.value, NibeEntryParameters.MAX_VALUE.value, NibeEntryParameters.SCALE_VALUE.value]

class NibeDevice(HeatPump):
    
    not_attempt_loop_status_code:list[int] = [400, 404]
    not_authorized_status_codes:list[int] = [401, 403, 409]

    def __init__(self, host:str, access_token:str, refresh_token:str, device_id:str, client_id:str, client_secret:str, refresh_token_handler:bool, refresh_attributes:bool, preload_attributes:dict=None):
        
        self.host = host
        self.device_id = device_id
        self.client_id = client_id 
        self.client_secret = client_secret 
        self.access_token = access_token 
        self.refresh_token = refresh_token 
        self.refresh_token_handler = refresh_token_handler
        self.api = NibeApi(self.host, self.access_token)
        self.is_refresh_attributes = refresh_attributes
        self.__preload_attributes = preload_attributes
        self.__setpoint = FIELD_START_VALUE
        self.__heat_curve = FIELD_START_VALUE
        self.__heat_curve_min = FIELD_START_VALUE
        self.__heat_curve_max = FIELD_START_VALUE
        self.__power_consumption = FIELD_START_VALUE
        self.__supply_temperature = FIELD_START_VALUE
        self.__return_temperature = FIELD_START_VALUE
        self.__product_name = FIELD_START_VALUE
        self.__serial_number = FIELD_START_VALUE
        self.__firmware_version = FIELD_START_VALUE
        self.__outdoor_temperature = FIELD_START_VALUE
        self.__controller_heating_mode = FIELD_START_VALUE
        self.__heat_curve_scaled_value = FIELD_START_VALUE
        self.__heat_curve_parameter_id = FIELD_START_VALUE
        self.__calculated_supply_temperature = FIELD_START_VALUE
        self.__sub_client = FIELD_START_VALUE
        self.__power_consumption_parameter_id = FIELD_START_VALUE
        self.__hourly_power_consumption_hotwater = FIELD_START_VALUE
        self.__hourly_power_consumption_heating = FIELD_START_VALUE
        self.__hourly_power_consumption_cooling = FIELD_START_VALUE
        self.__hourly_energy_produced_hotwater = FIELD_START_VALUE
        self.__hourly_energy_produced_heating = FIELD_START_VALUE
        self.__hourly_energy_produced_cooling = FIELD_START_VALUE
        self.__total_power_consumption_hotwater = FIELD_START_VALUE
        self.__total_power_consumption_heating = FIELD_START_VALUE
        self.__total_power_consumption_cooling = FIELD_START_VALUE
        self.__total_power_consumption_global = FIELD_START_VALUE
        self.__total_energy_produced_hotwater = FIELD_START_VALUE
        self.__total_energy_produced_heating = FIELD_START_VALUE
        self.__total_energy_produced_cooling = FIELD_START_VALUE
        self.__hourly_power_consumption_hotwater_parameter_id = FIELD_START_VALUE
        self.__hourly_power_consumption_heating_parameter_id = FIELD_START_VALUE
        self.__hourly_power_consumption_cooling_parameter_id = FIELD_START_VALUE
        self.__hourly_energy_produced_hotwater_parameter_id = FIELD_START_VALUE
        self.__hourly_energy_produced_heating_parameter_id = FIELD_START_VALUE
        self.__hourly_energy_produced_cooling_parameter_id = FIELD_START_VALUE
        self.__total_power_consumption_hotwater_parameter_id = FIELD_START_VALUE
        self.__total_power_consumption_heating_parameter_id = FIELD_START_VALUE
        self.__total_power_consumption_cooling_parameter_id = FIELD_START_VALUE
        self.__total_power_consumption_global_parameter_id = FIELD_START_VALUE
        self.__total_energy_produced_hotwater_parameter_id = FIELD_START_VALUE
        self.__total_energy_produced_heating_parameter_id = FIELD_START_VALUE
        self.__total_energy_produced_cooling_parameter_id = FIELD_START_VALUE
        self.__supply_temperature_parameter_id = FIELD_START_VALUE
        self.__return_temperature_parameter_id = FIELD_START_VALUE
        self.__outdoor_temperature_parameter_id = FIELD_START_VALUE
        self.__calculated_supply_temperature_max = FIELD_START_VALUE
        self.__calculated_supply_temperature_min = FIELD_START_VALUE
        self.__controller_heating_mode_parameter_id = FIELD_START_VALUE
        self.__calculated_supply_temperature_scaled_value = FIELD_START_VALUE
        self.__calculated_supply_temperature_parameter_id = FIELD_START_VALUE
        self.__client_parameter_ids = TotalAttributesParamsIds

        if self.__preload_attributes:
            self.__load_preload_attributes(**self.__preload_attributes)

        if self.is_refresh_attributes:
            self.refresh_attributes()

    def __load_device_metadata(self):
        """
        Loads the device metadata
        """

        if FIELD_START_VALUE in (self.__firmware_version, self.__serial_number, self.__product_name):

            metadata = self.api.get_device_metadata(self.device_id)
            self.__firmware_version = jmespath.search(FIRMWARE_VERSION_PATH, metadata)
            self.__serial_number = jmespath.search(SERIAL_NUMBER_PATH, metadata)
            self.__product_name = jmespath.search(PRODUCT_NAME_PATH, metadata)

    def __set_client_parameter_ids(self, sub_client:str):

        if sub_client == NibeSubClientAttributes.NIBE.value:

            self.__client_parameter_ids = NibeAttributtesParamsIds

        elif sub_client in [NibeSubClientAttributes.ALPHA.value, NibeSubClientAttributes.NOVELAN.value]:

            self.__client_parameter_ids = AiTAttributtesParamsIds

    def __load_preload_attributes(
        self, 
        heat_curve_parameter_id:str = FIELD_START_VALUE, 
        heat_curve_min:int = FIELD_START_VALUE, 
        heat_curve_max:int = FIELD_START_VALUE,
        sub_client:str = FIELD_START_VALUE,
        **_
    ):
        
        self.__heat_curve_parameter_id = heat_curve_parameter_id
        self.__heat_curve_min = heat_curve_min
        self.__heat_curve_max = heat_curve_max
        self.__sub_client = sub_client
        self.__set_client_parameter_ids(sub_client)

    def __search_parameter_by_parameter_id(self, parameter_id:str, attributes:dict) -> dict:
        
        return next(
            filter(
                lambda n: n[PARAMETER_ID_KEY] == parameter_id, attributes
            ),
            None
        )
    
    def __get_entry_by_parameter_id(self, parameter_ids:list[str], attributes:dict) -> dict:
        
        entrie = None

        for parameter_id in parameter_ids:

            entrie = self.__search_parameter_by_parameter_id(parameter_id, attributes)

            if entrie:

                break
            
        return entrie

    def __load_attribute(self, attributes:dict, parameter_ids:str, parameters:list[str]=PARAM_ID_VALUE_PARAMETERS, nullable:bool=False) -> list[Any]:

        entrie = self.__get_entry_by_parameter_id(parameter_ids, attributes)

        if entrie:
            
            return [entrie[parameter] for parameter in parameters]

        if not nullable:

            raise InvalidAttribute(name=parameter_ids[0])

        return [None for _ in parameters]


    def __load_attributtes(self, attributes:dict):
        
        self.__heat_curve, self.__heat_curve_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.HEAT_CURVE.value)
        self.__heat_curve_min, self.__heat_curve_max, self.__heat_curve_scaled_value = self.__load_attribute(attributes, self.__client_parameter_ids.HEAT_CURVE.value, HEAT_CURVE_PARAMETERS)
        self.__power_consumption, self.__power_consumption_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.POWER_CONSUMPTION.value, nullable=True)
        self.__supply_temperature, self.__supply_temperature_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.SUPPLY_TEMPERATURE.value, nullable=True)
        self.__return_temperature, self.__return_temperature_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.RETURN_TEMPERATURE.value, nullable=True)
        self.__calculated_supply_temperature, self.__calculated_supply_temperature_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.CALCULATED_SUPPLY_TEMPERATURE.value)
        self.__hourly_power_consumption_hotwater, self.__hourly_power_consumption_hotwater_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.HOURLY_POWER_CONSUMPTION_HOTWATER.value, nullable=True)
        self.__hourly_power_consumption_heating, self.__hourly_power_consumption_heating_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.HOURLY_POWER_CONSUMPTION_HEATING.value, nullable=True)
        self.__hourly_power_consumption_cooling, self.__hourly_power_consumption_cooling_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.HOURLY_POWER_CONSUMPTION_COOLING.value, nullable=True)
        self.__hourly_energy_produced_hotwater, self.__hourly_energy_produced_hotwater_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.HOURLY_ENERGY_PRODUCED_HOTWATER.value, nullable=True)
        self.__hourly_energy_produced_heating, self.__hourly_energy_produced_heating_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.HOURLY_ENERGY_PRODUCED_HEATING.value, nullable=True)
        self.__hourly_energy_produced_cooling, self.__hourly_energy_produced_cooling_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.HOURLY_ENERGY_PRODUCED_COOLING.value, nullable=True)
        self.__total_power_consumption_hotwater, self.__total_power_consumption_hotwater_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.TOTAL_POWER_CONSUMPTION_HOTWATER.value, nullable=True)
        self.__total_power_consumption_heating, self.__total_power_consumption_heating_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.TOTAL_POWER_CONSUMPTION_HEATING.value, nullable=True)
        self.__total_power_consumption_cooling, self.__total_power_consumption_cooling_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.TOTAL_POWER_CONSUMPTION_COOLING.value, nullable=True)
        self.__total_power_consumption_global, self.__total_power_consumption_global_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.TOTAL_POWER_CONSUMPTION_GLOBAL.value, nullable=True)
        self.__total_energy_produced_hotwater, self.__total_energy_produced_hotwater_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.TOTAL_ENERGY_PRODUCED_HOTWATER.value, nullable=True)
        self.__total_energy_produced_heating, self.__total_energy_produced_heating_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.TOTAL_ENERGY_PRODUCED_HEATING.value, nullable=True)
        self.__total_energy_produced_cooling, self.__total_energy_produced_cooling_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.TOTAL_ENERGY_PRODUCED_COOLING.value, nullable=True)
        self.__calculated_supply_temperature_min, self.__calculated_supply_temperature_max, self.__calculated_supply_temperature_scaled_value = (
            self.__load_attribute(attributes, self.__client_parameter_ids.CALCULATED_SUPPLY_TEMPERATURE.value, CALCULATED_SUPPLY_TEMPERATURE_PARAMETERS)
        )
        self.__controller_heating_mode, self.__controller_heating_mode_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.CONTROLLER_HEATING_MODE.value, nullable=True)
        self.__outdoor_temperature, self.__outdoor_temperature_parameter_id = self.__load_attribute(attributes, self.__client_parameter_ids.OUTDOOR_TEMPERATURE.value, nullable=True)
        self.__calculated_supply_temperature = self.__calculate_supply_temperature()
        self.__setpoint = self.__calculated_supply_temperature
        self.__load_device_metadata()

    def __calculate_supply_temperature(self) -> float:

        if self.__calculated_supply_temperature_parameter_id is ALPHA_CALCULATED_SUPPLY_TEMPERATURE:

            return (
                self.__calculated_supply_temperature
                +
                ALPHA_CALCULATED_SUPPLY_TEMPERATURE_MULTIPLIER
            )

        return self.__calculated_supply_temperature

    def __calculate_offset_by_setpoint(self, value:float) -> float:

        divider = 1 if abs(value - self.calculated_supply_temperature) < MIN_DIFFERENCE_TO_DIVIDE else INCREMENT_DIVIDER
        increment = (value - self.calculated_supply_temperature) / divider
        offset = round(self.heat_curve + increment)
        
        return offset
    
    def __get_attribute(self, all_param_ids:str, parameter_id:str, parameters:list[str]=PARAM_ID_VALUE_PARAMETERS, nullable:bool=False) -> Any:

        parameter_ids = [parameter_id] if parameter_id is not FIELD_START_VALUE else  all_param_ids
        attributes = self.api.get_device_data_points(self.device_id, variables=parameter_ids)
        parameters = self.__load_attribute(attributes, parameter_ids, parameters, nullable)

        return parameters

    def __set_attribute(self, parameter_id:str, value:float):

        payload = {parameter_id: value}
        self.api.set_device_data_points(self.device_id, variables=payload)

    def __get_all_parameter_ids(self) -> list[str]:

        return sum([
            param_ids.value for param_ids in self.__client_parameter_ids
        ], [])

    def __set_heat_curve_offset(self, value:float) -> float:

        heat_curve_min = self.__heat_curve_min * float(self.__heat_curve_scaled_value)
        heat_curve_max = self.__heat_curve_max * float(self.__heat_curve_scaled_value)
        value = limit_value_min_max(value, heat_curve_min, heat_curve_max)
        self.__set_attribute(self.__heat_curve_parameter_id, value)
        self.__heat_curve = value

    def __set_offset_by_setpoint(self, value:float) -> float:

        offset = self.__calculate_offset_by_setpoint(value)
        self.__set_heat_curve_offset(offset)

    def __set_setpoint_directly(self, value:float) -> float:

        if self.__calculated_supply_temperature_min is not None:

            calculated_supply_temperature_min = self.__calculated_supply_temperature_min * float(self.__calculated_supply_temperature_scaled_value)
            calculated_supply_temperature_max = self.__calculated_supply_temperature_max * float(self.__calculated_supply_temperature_scaled_value)
            value = limit_value_min_max(value, calculated_supply_temperature_min, calculated_supply_temperature_max)
         
        self.__set_attribute(self.__calculated_supply_temperature_parameter_id, value)
        self.__set_attribute(self.__controller_heating_mode_parameter_id, CONTROLLER_HEATING_MODE_ENABLE_SETPOINT_VALUE)
        self.__controller_heating_mode = CONTROLLER_HEATING_MODE_ENABLE_SETPOINT_VALUE

    @classmethod
    def from_auth_code(
                cls,
                host:str,
                device_id:str,
                auth_code:str,
                client_id:str,
                client_secret:str,
                redirect_uri:str,
                refresh_token_handler:bool = True,
                refresh_attributes:bool = True,
                preload_attributes:dict=None
    ):
        
        tokens = NibeAuth.get_tokens_from_auth_code(host, auth_code, client_id, client_secret, redirect_uri)
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]

        return cls(host, access_token, refresh_token, device_id, client_id, client_secret, refresh_token_handler, refresh_attributes, preload_attributes)
    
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
                refresh_attributes:bool = True,
                preload_attributes:dict=None
    ):
        refresh_token_handler = (refresh_token and client_id and client_secret and refresh_token_handler)
        return cls(host, access_token, refresh_token, device_id, client_id, client_secret, refresh_token_handler, refresh_attributes, preload_attributes)
    

    @property
    @check_device_api_exceptions
    def controller_heating_mode(self):

        if self.__controller_heating_mode == FIELD_START_VALUE:

            (
                self.__controller_heating_mode, 
                self.__controller_heating_mode_parameter_id
            ) = self.__get_attribute(
                self.__client_parameter_ids.CONTROLLER_HEATING_MODE.value, 
                self.__controller_heating_mode_parameter_id,
                nullable=True
            )

        return self.__controller_heating_mode

    @property
    @check_device_api_exceptions
    def supply_temperature(self):

        if self.__supply_temperature == FIELD_START_VALUE:

            (
                self.__supply_temperature, 
                self.__supply_temperature_parameter_id
            ) = self.__get_attribute(
                self.__client_parameter_ids.SUPPLY_TEMPERATURE.value,
                self.__supply_temperature_parameter_id,
                nullable=True
            )

        return self.__supply_temperature
    
    @property
    @check_device_api_exceptions
    def return_temperature(self):

        if self.__return_temperature == FIELD_START_VALUE:

            (
                self.__return_temperature, 
                self.__return_temperature_parameter_id
            ) = self.__get_attribute(
                self.__client_parameter_ids.RETURN_TEMPERATURE.value,
                self.__return_temperature_parameter_id,
                nullable=True
            )

        return self.__return_temperature

    @property
    @check_device_api_exceptions
    def calculated_supply_temperature(self):

        if self.__calculated_supply_temperature == FIELD_START_VALUE:

            (
                self.__calculated_supply_temperature, 
                self.__calculated_supply_temperature_parameter_id
            ) = self.__get_attribute(
                self.__client_parameter_ids.CALCULATED_SUPPLY_TEMPERATURE.value,
                self.__calculated_supply_temperature_parameter_id
            )

            self.__calculated_supply_temperature = self.__calculate_supply_temperature()

        return self.__calculated_supply_temperature

    @property
    @check_device_api_exceptions
    def outdoor_temperature(self):

        if self.__outdoor_temperature == FIELD_START_VALUE:

            (
                self.__outdoor_temperature, 
                self.__outdoor_temperature_parameter_id
            ) = self.__get_attribute(
                self.__client_parameter_ids.OUTDOOR_TEMPERATURE.value, 
                self.__outdoor_temperature_parameter_id,
                nullable=True
            )

        return self.__outdoor_temperature
    
    @property
    @check_device_api_exceptions
    def power_consumption(self):

        if self.__power_consumption == FIELD_START_VALUE:

            (
                self.__power_consumption, 
                self.__power_consumption_parameter_id
            ) = self.__get_attribute(
                self.__client_parameter_ids.POWER_CONSUMPTION.value, 
                self.__power_consumption_parameter_id,
                nullable=True
            )

        return self.__power_consumption
    
    @property
    @check_device_api_exceptions
    def hourly_power_consumption_hotwater(self):

        if self.__hourly_power_consumption_hotwater == FIELD_START_VALUE:

            self.__hourly_power_consumption_hotwater, self.__hourly_power_consumption_hotwater_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.HOURLY_POWER_CONSUMPTION_HOTWATER.value,
                self.__hourly_power_consumption_hotwater_parameter_id,
                nullable=True
            )

        return self.__hourly_power_consumption_hotwater

    @property
    @check_device_api_exceptions
    def hourly_power_consumption_heating(self):

        if self.__hourly_power_consumption_heating == FIELD_START_VALUE:

            self.__hourly_power_consumption_heating, self.__hourly_power_consumption_heating_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.HOURLY_POWER_CONSUMPTION_HEATING.value,
                self.__hourly_power_consumption_heating_parameter_id,
                nullable=True
            )

        return self.__hourly_power_consumption_heating

    @property
    @check_device_api_exceptions
    def hourly_power_consumption_cooling(self):

        if self.__hourly_power_consumption_cooling == FIELD_START_VALUE:

            self.__hourly_power_consumption_cooling, self.__hourly_power_consumption_cooling_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.HOURLY_POWER_CONSUMPTION_COOLING.value,
                self.__hourly_power_consumption_cooling_parameter_id,
                nullable=True
            )

        return self.__hourly_power_consumption_cooling

    @property
    @check_device_api_exceptions
    def hourly_energy_produced_hotwater(self):

        if self.__hourly_energy_produced_hotwater == FIELD_START_VALUE:

            self.__hourly_energy_produced_hotwater, self.__hourly_energy_produced_hotwater_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.HOURLY_ENERGY_PRODUCED_HOTWATER.value,
                self.__hourly_energy_produced_hotwater_parameter_id,
                nullable=True
            )

        return self.__hourly_energy_produced_hotwater

    @property
    @check_device_api_exceptions
    def hourly_energy_produced_heating(self):

        if self.__hourly_energy_produced_heating == FIELD_START_VALUE:

            self.__hourly_energy_produced_heating, self.__hourly_energy_produced_heating_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.HOURLY_ENERGY_PRODUCED_HEATING.value,
                self.__hourly_energy_produced_heating_parameter_id,
                nullable=True
            )

        return self.__hourly_energy_produced_heating

    @property
    @check_device_api_exceptions
    def hourly_energy_produced_cooling(self):

        if self.__hourly_energy_produced_cooling == FIELD_START_VALUE:

            self.__hourly_energy_produced_cooling, self.__hourly_energy_produced_cooling_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.HOURLY_ENERGY_PRODUCED_COOLING.value,
                self.__hourly_energy_produced_cooling_parameter_id,
                nullable=True
            )

        return self.__hourly_energy_produced_cooling

    @property
    @check_device_api_exceptions
    def total_power_consumption_hotwater(self):

        if self.__total_power_consumption_hotwater == FIELD_START_VALUE:

            self.__total_power_consumption_hotwater, self.__total_power_consumption_hotwater_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.TOTAL_POWER_CONSUMPTION_HOTWATER.value,
                self.__total_power_consumption_hotwater_parameter_id,
                nullable=True
            )

        return self.__total_power_consumption_hotwater

    @property
    @check_device_api_exceptions
    def total_power_consumption_heating(self):

        if self.__total_power_consumption_heating == FIELD_START_VALUE:

            self.__total_power_consumption_heating, self.__total_power_consumption_heating_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.TOTAL_POWER_CONSUMPTION_HEATING.value,
                self.__total_power_consumption_heating_parameter_id,
                nullable=True
            )

        return self.__total_power_consumption_heating

    @property
    @check_device_api_exceptions
    def total_power_consumption_cooling(self):

        if self.__total_power_consumption_cooling == FIELD_START_VALUE:

            self.__total_power_consumption_cooling, self.__total_power_consumption_cooling_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.TOTAL_POWER_CONSUMPTION_COOLING.value,
                self.__total_power_consumption_cooling_parameter_id,
                nullable=True
            )

        return self.__total_power_consumption_cooling

    @property
    @check_device_api_exceptions
    def total_power_consumption_global(self):

        if self.__total_power_consumption_global == FIELD_START_VALUE:

            self.__total_power_consumption_global, self.__total_power_consumption_global_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.TOTAL_POWER_CONSUMPTION_GLOBAL.value,
                self.__total_power_consumption_global_parameter_id,
                nullable=True
            )

        return self.__total_power_consumption_global
    
    @property
    @check_device_api_exceptions
    def total_energy_produced_hotwater(self):
    
        if self.__total_energy_produced_hotwater == FIELD_START_VALUE:

            self.__total_energy_produced_hotwater, self.__total_energy_produced_hotwater_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.TOTAL_ENERGY_PRODUCED_HOTWATER.value,
                self.__total_energy_produced_hotwater_parameter_id,
                nullable=True
            )

        return self.__total_energy_produced_hotwater

    @property
    @check_device_api_exceptions
    def total_energy_produced_heating(self):
    
        if self.__total_energy_produced_heating == FIELD_START_VALUE:

            self.__total_energy_produced_heating, self.__total_energy_produced_heating_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.TOTAL_ENERGY_PRODUCED_HEATING.value,
                self.__total_energy_produced_heating_parameter_id,
                nullable=True
            )

        return self.__total_energy_produced_heating

    @property
    @check_device_api_exceptions
    def total_energy_produced_cooling(self):
    
        if self.__total_energy_produced_cooling == FIELD_START_VALUE:

            self.__total_energy_produced_cooling, self.__total_energy_produced_cooling_parameter_id = self.__get_attribute(
                self.__client_parameter_ids.TOTAL_ENERGY_PRODUCED_COOLING.value,
                self.__total_energy_produced_cooling_parameter_id,
                nullable=True
            )

        return self.__total_energy_produced_cooling


    @property
    def heat_curve_min(self):

        if self.__heat_curve_min == FIELD_START_VALUE:

            self.heat_curve

        return self.__heat_curve_min

    @property
    def heat_curve_max(self):

        if self.__heat_curve_max == FIELD_START_VALUE:

            self.heat_curve

        return self.__heat_curve_max

    @property
    def heat_curve_scaled_value(self):

        if self.__heat_curve_scaled_value == FIELD_START_VALUE:

            self.heat_curve

        return float(self.__heat_curve_scaled_value)

    @property
    @check_device_api_exceptions
    def heat_curve(self):

        if FIELD_START_VALUE in (self.__heat_curve, self.__heat_curve_min, self.__heat_curve_min):

            (
                self.__heat_curve, 
                self.__heat_curve_parameter_id,
                self.__heat_curve_min, 
                self.__heat_curve_max,
                self.__heat_curve_scaled_value
            ) = self.__get_attribute(
                self.__client_parameter_ids.HEAT_CURVE.value, 
                self.__heat_curve_parameter_id,
                [
                    *PARAM_ID_VALUE_PARAMETERS,
                    *HEAT_CURVE_PARAMETERS
                ]
            )

        return self.__heat_curve

    @heat_curve.setter
    @check_device_api_exceptions
    def heat_curve(self, value:float):

        if (
            self.__heat_curve_parameter_id == FIELD_START_VALUE
            or self.__heat_curve_min == FIELD_START_VALUE
            or self.__heat_curve_max == FIELD_START_VALUE
            or self.__heat_curve_scaled_value == FIELD_START_VALUE
        ):
            # To load self.__heat_curve_parameter_id
            self.heat_curve

        self.__set_heat_curve_offset(value)
        self.__heat_curve = value
    
    @property
    def setpoint(self):

        if self.__setpoint == FIELD_START_VALUE:
            
            self.__setpoint = self.calculated_supply_temperature
            
        return self.__setpoint
            

    @setpoint.setter
    @must_refresh_attributes
    @check_device_api_exceptions
    def setpoint(self, value:float):

        if self.__calculated_supply_temperature_parameter_id == DIRECT_SETPOINT_PARAMETER_ID:

            self.__set_setpoint_directly(value)

        else:

            self.__set_offset_by_setpoint(value)
        
        self.__setpoint = value

    @property
    def supply_temperature_parameter_id(self):

        if self.__supply_temperature_parameter_id == FIELD_START_VALUE:

            self.supply_temperature

        return self.__supply_temperature_parameter_id

    @property
    def return_temperature_parameter_id(self):

        if self.__return_temperature_parameter_id == FIELD_START_VALUE:

            self.return_temperature

        return self.__return_temperature_parameter_id

    @property
    def power_consumption_parameter_id(self):

        if self.__power_consumption_parameter_id == FIELD_START_VALUE:

            self.power_consumption

        return self.__power_consumption_parameter_id

    @property
    def heat_curve_parameter_id(self):

        if self.__heat_curve_parameter_id == FIELD_START_VALUE:

            self.heat_curve

        return self.__heat_curve_parameter_id

    @property
    def firmware_version(self):

        if self.__firmware_version == FIELD_START_VALUE:

            self.__load_device_metadata()

        return self.__firmware_version

    @property
    def serial_number(self):

        if self.__serial_number == FIELD_START_VALUE:

            self.__load_device_metadata()

        return self.__serial_number

    @property
    def product_name(self): 

        if self.__product_name == FIELD_START_VALUE:

            self.__load_device_metadata()

        return self.__product_name

    def refresh_tokens(self):

        tokens = NibeAuth.get_tokens_from_refresh_token(self.host, self.refresh_token, self.client_id, self.client_secret)
        self.refresh_token = tokens["refresh_token"]
        self.access_token = tokens["access_token"]
        self.api.set_access_token(tokens["access_token"])

    def get_attributes(self, attributes:list[str]):

        if len(attributes) > 2 and not self.is_refresh_attributes:
            
            self.refresh_attributes()

        values = [self.__getattribute__(attribute) for attribute in attributes]

        return values
        
    @check_device_api_exceptions
    def refresh_attributes(self):

        parameter_ids = self.__get_all_parameter_ids()
        attributes = self.api.get_device_data_points(self.device_id, parameter_ids)
        self.__load_attributtes(attributes)
        self.is_refresh_attributes = True

    @must_refresh_attributes
    def to_dict(self):

        return {
            HeatPumpAttributes.SETPOINT.value: self.setpoint,
            HeatPumpAttributes.SUPPLY_TEMPERATURE.value: self.supply_temperature,
            HeatPumpAttributes.RETURN_TEMPERATURE.value: self.return_temperature,
            HeatPumpAttributes.POWER_CONSUMPTION.value: self.power_consumption,
            HeatPumpAttributes.OUTDOOR_TEMPERATURE.value: self.outdoor_temperature,
            HeatPumpAttributes.HEAT_CURVE.value: self.heat_curve,
            HeatPumpAttributes.HOURLY_POWER_CONSUMPTION_HOTWATER.value: self.hourly_power_consumption_hotwater,
            HeatPumpAttributes.HOURLY_POWER_CONSUMPTION_HEATING.value: self.hourly_power_consumption_heating,
            HeatPumpAttributes.HOURLY_POWER_CONSUMPTION_COOLING.value: self.hourly_power_consumption_cooling,
            HeatPumpAttributes.HOURLY_ENERGY_PRODUCED_HOTWATER.value: self.hourly_energy_produced_hotwater,
            HeatPumpAttributes.HOURLY_ENERGY_PRODUCED_HEATING.value: self.hourly_energy_produced_heating,
            HeatPumpAttributes.HOURLY_ENERGY_PRODUCED_COOLING.value: self.hourly_energy_produced_cooling,
            HeatPumpAttributes.TOTAL_POWER_CONSUMPTION_GLOBAL.value: self.total_power_consumption_global,
            HeatPumpAttributes.TOTAL_POWER_CONSUMPTION_HOTWATER.value: self.total_power_consumption_hotwater,
            HeatPumpAttributes.TOTAL_POWER_CONSUMPTION_HEATING.value: self.total_power_consumption_heating,
            HeatPumpAttributes.TOTAL_POWER_CONSUMPTION_COOLING.value: self.total_power_consumption_cooling,
            HeatPumpAttributes.TOTAL_ENERGY_PRODUCED_HOTWATER.value: self.total_energy_produced_hotwater,
            HeatPumpAttributes.TOTAL_ENERGY_PRODUCED_HEATING.value: self.total_energy_produced_heating,
            HeatPumpAttributes.TOTAL_ENERGY_PRODUCED_COOLING.value: self.total_energy_produced_cooling
        }
    