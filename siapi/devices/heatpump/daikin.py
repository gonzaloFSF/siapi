import jmespath
from siapi.apis.daikin.auth import DaikinAuth
from siapi.apis.daikin.device import DaikinApi
from siapi.devices.interfaces.heatpump import HeatPump
from siapi.utils.exceptions import InvalidAttribute, InvalidDeviceConfiguration
from siapi.utils.decorators import check_device_api_exceptions, must_refresh_attributes
from siapi.utils.enums import DaikinAttributes, DaikinCharacteristics, DaikinControlModes, DaikinMagnamentPoints, DaikinSetAttributtesPaths, DaikinSetpointModels, HeatPumpAttributes

GET_POWER = "managementPoints[?managementPointType=='climateControl'].onOffMode.value"
GET_FIRMWARE_VERSION = "managementPoints[?managementPointType=='gateway'].firmwareVersion.value"
GET_PRODUCT_NAME = "modelName || deviceModel"
GET_SERIAL_NUMBER = "managementPoints[?managementPointType=='gateway'].macAddress.value"
GET_SET_MODE = "managementPoints[?managementPointType=='climateControl'].setpointMode.value"
GET_MODE = "managementPoints[?managementPointType=='climateControl'].operationMode.value"
GET_CONTROL_MODE = "managementPoints[?managementPointType=='climateControl'].controlMode.value"
GET_SETPOINT = "managementPoints[?managementPointType=='climateControl'].temperatureControl.value.operationModes.{OPERATION_MODE}.setpoints.leavingWaterTemperature.value"
GET_MAX_SETPOINT = "managementPoints[?managementPointType=='climateControl'].temperatureControl.value.operationModes.{OPERATION_MODE}.setpoints.leavingWaterTemperature.maxValue"
GET_MIN_SETPOINT = "managementPoints[?managementPointType=='climateControl'].temperatureControl.value.operationModes.{OPERATION_MODE}.setpoints.leavingWaterTemperature.minValue"
GET_SUPPLY_TEMPERATURE = "managementPoints[?managementPointType=='climateControl'].sensoryData.value.leavingWaterTemperature.value"
GET_OUTDOOR_TEMPERATURE = "managementPoints[?managementPointType=='climateControl'].sensoryData.value.outdoorTemperature.value"
GET_HOURLY_POWER_CONSUMPTION_HEATING = "managementPoints[?managementPointType=='climateControl'].consumptionData.value.electrical.heating.d"
VALID_CONTROL_MODES = [DaikinControlModes.LEAVING_WATER_TEMPERATURE.value, DaikinControlModes.EXTERNAL_ROOM_TEMPERATURE.value, DaikinControlModes.ROOM_TEMPERATURE.value]
VALID_MODES = [HeatPumpAttributes.HEAT_MODE.value, HeatPumpAttributes.COOL_MODE.value]
VALID_SETPOINT_MODES = [DaikinSetpointModels.FIXED.value]
INVALID_COTROL_MODE_MESSAGE = "Invalid device control mode"
INVALID_SETPOINT_MODE_MESSAGE = "Invalid device setpoint mode"
INVALID_TEMPERATURE = 0xFFFFFFFFFF
HOURLY_POWER_CONSUMPTION_HEATING_LAST_DAY_HOURS = 12

class DaikinDevice(HeatPump):
    
    mode:str = None 
    supply_temperature:float = None
    not_authorized_status_codes:list[int] = [401,403]
    not_attempt_loop_status_code:list[int] = [400,404]

    def __init__(self, auth_host:str, api_host:str, access_token:str, refresh_token:str, device_id:str, client_id:str, client_secret:str, refresh_token_handler:bool, refresh_attributes:bool):
        
        self.auth_host = auth_host
        self.api_host = api_host
        self.device_id = device_id
        self.client_id = client_id 
        self.client_secret = client_secret 
        self.access_token = access_token 
        self.refresh_token = refresh_token 
        self.refresh_token_handler = refresh_token_handler
        self.api = DaikinApi(self.api_host, self.access_token)
        self.is_refresh_attributes = refresh_attributes

        if self.is_refresh_attributes:
            self.refresh_attributes()

    def __check_device_attributes(self):
        
        if self.__control_mode not in VALID_CONTROL_MODES:
            raise InvalidDeviceConfiguration(message=INVALID_COTROL_MODE_MESSAGE)

        if self.__setpoint_mode not in VALID_SETPOINT_MODES:
            raise InvalidDeviceConfiguration(message=INVALID_SETPOINT_MODE_MESSAGE)
    

    def __load_attributtes(self, attributes:dict):
        
        self.__mode = jmespath.search(GET_MODE, attributes).pop()
        self.__control_mode = jmespath.search(GET_CONTROL_MODE, attributes).pop()
        self.__setpoint_mode = jmespath.search(GET_SET_MODE, attributes).pop()
        self.__outdoor_temperature = float(jmespath.search(GET_OUTDOOR_TEMPERATURE, attributes).pop())
        self.__power = True if jmespath.search(GET_POWER, attributes).pop() == DaikinAttributes.POWER_ON.value else False

        self.__check_device_attributes()

        self.__supply_temperature = jmespath.search(GET_SUPPLY_TEMPERATURE.format(CONTROL_MODE=self.__control_mode), attributes).pop()
        self.__setpoint = float(jmespath.search(GET_SETPOINT.format(OPERATION_MODE=self.__mode, CONTROL_MODE=self.__control_mode), attributes).pop())
        self.__min_setpoint = float(jmespath.search(GET_MIN_SETPOINT.format(OPERATION_MODE=self.__mode, CONTROL_MODE=self.__control_mode), attributes).pop())
        self.__max_setpoint = float(jmespath.search(GET_MAX_SETPOINT.format(OPERATION_MODE=self.__mode, CONTROL_MODE=self.__control_mode), attributes).pop())

        self.__firmware_version = jmespath.search(GET_FIRMWARE_VERSION, attributes).pop()
        self.__product_name = jmespath.search(GET_PRODUCT_NAME, attributes)
        self.__serial_number = jmespath.search(GET_SERIAL_NUMBER, attributes).pop()
        self.__hourly_power_consumption_heating = (
            power.pop() 
            if (power := jmespath.search(GET_HOURLY_POWER_CONSUMPTION_HEATING, attributes)) 
            else None
        )

    def __check_mode(self, mode:str):

        if mode not in VALID_MODES:
            raise InvalidAttribute(name=HeatPumpAttributes.MODE.value)
    
    def __apply_min_max_setpoint(self, setpoint:float):

        return max(
            min(
                self.__max_setpoint,
                setpoint
            ),
            self.__min_setpoint
        )
        

    @classmethod
    def from_auth_code(
                cls,
                auth_host:str,
                api_host:str,
                device_id:str,
                auth_code:str,
                client_id:str,
                client_secret:str,
                redirect_uri:str,
                refresh_token_handler:bool = True,
                refresh_attributes:bool = True,
                code_verifier:str = None
    ):
        
        tokens = DaikinAuth.get_tokens_from_auth_code(auth_host, auth_code, client_id, client_secret, redirect_uri, code_verifier)
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]

        return cls(auth_host, api_host, access_token, refresh_token, device_id, client_id, client_secret, refresh_token_handler, refresh_attributes)
    
    @classmethod
    def from_tokens(
                cls,
                auth_host:str,
                api_host:str,
                device_id:str,
                access_token:str,
                refresh_token:str = None,
                client_id:str = None,
                client_secret:str = None,
                refresh_token_handler:bool = True,
                refresh_attributes:bool = True,
    ):
        refresh_token_handler = (refresh_token and client_id and client_secret and refresh_token_handler)
        return cls(auth_host, api_host, access_token, refresh_token, device_id, client_id, client_secret, refresh_token_handler, refresh_attributes)

    def __calculate_hourly_power_consumption_heating(self) -> float:
        """
        Calculate the hourly power consumption heating from last day, 
        each value corresponds two hours of power consumption
        """

        result = [
            (float(value) if value is not None else 0) 
            for value in self.__hourly_power_consumption_heating
        ]

        result = sum(result[-HOURLY_POWER_CONSUMPTION_HEATING_LAST_DAY_HOURS:])

        return result

    @property
    @must_refresh_attributes
    def supply_temperature(self):
        return self.__supply_temperature
    
    @property
    @must_refresh_attributes
    def firmware_version(self):
        return self.__firmware_version
    
    @property
    @must_refresh_attributes
    def product_name(self):
        return self.__product_name
    
    @property
    @must_refresh_attributes
    def serial_number(self):
        return self.__serial_number

    @property
    @must_refresh_attributes
    def outdoor_temperature(self):
        return self.__outdoor_temperature
    
    @property
    @must_refresh_attributes
    def mode(self):
        return self.__mode
    
    @property
    @must_refresh_attributes
    def hourly_power_consumption_heating(self):
        
        hourly_power_consumption_heating = None

        if isinstance(self.__hourly_power_consumption_heating, list):

            hourly_power_consumption_heating = self.__calculate_hourly_power_consumption_heating()
        
        return hourly_power_consumption_heating

    @mode.setter
    @check_device_api_exceptions
    def mode(self, value:str):

        self.__check_mode(value)

        self.api.change_device_parameter(
            self.device_id, 
            DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value, 
            DaikinCharacteristics.OPERATION_MODE.value, 
            value 
        )

        self.__mode = value
    
    @property
    @must_refresh_attributes
    def setpoint(self):
        return self.__setpoint
    
    @setpoint.setter
    @must_refresh_attributes
    @check_device_api_exceptions
    def setpoint(self, value:float):

        value = round(value)
        value = int(value)
        value = self.__apply_min_max_setpoint(value)
        path = DaikinSetAttributtesPaths.SET_SETPOINT.value.format(
            OPERATION_MODE=self.__mode
        )

        self.api.change_device_parameter(
            self.device_id, 
            DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value, 
            DaikinCharacteristics.TEMPERATURE_CONTROL.value, 
            value,
            path
        )
        
        self.__setpoint = value

    @property
    @must_refresh_attributes
    def power(self) -> bool:
        return self.__power
    
    @power.setter
    @check_device_api_exceptions
    def power(self, value:bool):

        daikin_value = DaikinAttributes.POWER_ON.value if value else DaikinAttributes.POWER_OFF.value

        self.api.change_device_parameter(
            self.device_id, 
            DaikinMagnamentPoints.CLIMATE_CONTROL_MAIN_ZONE.value, 
            DaikinCharacteristics.ON_OFF_MODE.value, 
            daikin_value 
        )

        self.__power = value

    def refresh_tokens(self):
        """
        Refresh the token of Daikin api
        """

        tokens = DaikinAuth.get_tokens_from_refresh_token(self.auth_host, self.refresh_token, self.client_id, self.client_secret)
        self.refresh_token = tokens["refresh_token"]
        self.api.set_access_token(tokens["access_token"])

    def get_attributes(self, attributes:list[str]):

        values = [self.__getattribute__(attribute) for attribute in attributes]

        return values
        
    @check_device_api_exceptions
    def refresh_attributes(self):

        attributes = self.api.get_device_by_id(self.device_id)
        self.__load_attributtes(attributes)
        self.is_refresh_attributes = True

    def to_dict(self):
        return {
            HeatPumpAttributes.MODE.value: self.mode,
            HeatPumpAttributes.POWER.value: self.power,
            HeatPumpAttributes.SETPOINT.value: self.setpoint,
            HeatPumpAttributes.SUPPLY_TEMPERATURE.value: self.supply_temperature,
            HeatPumpAttributes.OUTDOOR_TEMPERATURE.value: self.outdoor_temperature,
            HeatPumpAttributes.HOURLY_POWER_CONSUMPTION_HEATING.value: self.hourly_power_consumption_heating
        }
