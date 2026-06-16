from enum import Enum

class HttpMethods(Enum):
    POST = 'POST'
    GET = 'GET'
    PATCH = 'PATCH'

class HttpContentTypes(Enum):
    URL_ENCODE = "application/x-www-form-urlencoded"
    JSON = "application/json"

class OAuthGrantTypes(Enum):
    AUTHORIZATION_CODE = "authorization_code"
    REFRESH_TOKEN = "refresh_token"
    CODE = "code"   

class HeatPumpAttributes(Enum):
    HEAT_MODE = "heating"
    COOL_MODE = "cooling"
    SUPPLY_TEMPERATURE="supply_temperature"
    RETURN_TEMPERATURE="return_temperature"
    CURRENT_CONSUMPTION="current_consumption"
    POWER_CONSUMPTION="power_consumption"
    HOURLY_POWER_CONSUMPTION_HOTWATER="hourly_power_consumption_hotwater"
    HOURLY_POWER_CONSUMPTION_HEATING="hourly_power_consumption_heating"
    HOURLY_POWER_CONSUMPTION_COOLING="hourly_power_consumption_cooling"
    HOURLY_ENERGY_PRODUCED_HOTWATER="hourly_energy_produced_hotwater"
    HOURLY_ENERGY_PRODUCED_HEATING="hourly_energy_produced_heating"
    HOURLY_ENERGY_PRODUCED_COOLING="hourly_energy_produced_cooling"
    TOTAL_POWER_CONSUMPTION_GLOBAL="total_power_consumption_global"
    TOTAL_POWER_CONSUMPTION_HOTWATER="total_power_consumption_hotwater"
    TOTAL_POWER_CONSUMPTION_HEATING="total_power_consumption_heating"
    TOTAL_POWER_CONSUMPTION_COOLING="total_power_consumption_cooling"
    TOTAL_ENERGY_PRODUCED_HOTWATER="total_energy_produced_hotwater"
    TOTAL_ENERGY_PRODUCED_HEATING="total_energy_produced_heating"
    TOTAL_ENERGY_PRODUCED_COOLING="total_energy_produced_cooling"
    OUTDOOR_TEMPERATURE="outdoor_temperature"
    DISCH_COMP_TEMP_UE="disch_comp_temp_ue"
    GAS_PIPE_TEMP_IU="gas_pipe_temp_iu"
    EXP_VALV_UE="exp_valv_ue"
    MODE="mode"
    POWER="power"
    SETPOINT="setpoint"
    HEAT_CURVE="heat_curve"
    PRODUCT_NAME="product_name"
    FIRMWARE_VERSION="firmware_version"
    SERIAL_NUMBER="serial_number"

class AirzoneAttributes(Enum):
    SETPOINT_AIR_COOL = "setpoint_air_cool"
    SETPOINT_AIR_HEAT = "setpoint_air_heat"
    POWER = "power"

class DaikinAttributes(Enum):
    POWER_ON = "on"
    POWER_OFF = "off"

class DaikinSetAttributtesPaths(Enum):
    SET_SETPOINT = "/operationModes/{OPERATION_MODE}/setpoints/leavingWaterTemperature"

class DaikinSetpointModels(Enum):
    FIXED = "fixed"
class DaikinControlModes(Enum):
    LEAVING_WATER_TEMPERATURE = "leavingWaterTemperature"
    EXTERNAL_ROOM_TEMPERATURE = "externalRoomTemperature"
    ROOM_TEMPERATURE = "roomTemperature"

class DaikinMagnamentPoints(Enum):
    CLIMATE_CONTROL_MAIN_ZONE = "climateControlMainZone"

class DaikinCharacteristics(Enum):
    ON_OFF_MODE = "onOffMode"
    OPERATION_MODE = "operationMode"
    TEMPERATURE_CONTROL = "temperatureControl"
    
class ShellyComponentTypes(Enum):
    SHELLY_ACTUATOR_SNSW = "SNSW-001X16EU"
    SHELLY_ACTUATOR_S3SW = "S3SW-001X16EU"
    SHELLY_ACTUATOR_ANALOGUE_S3DM = "S3DM-0010WW"
    SHELLY_ACTUATOR_ANALOGUE_SNDM = "SNDM-00100WW"
    SHELLY_FLOW_ENERGY = "SPEM-002CEBEU50"
    SHELLY_FLOW_ENERGY_3EM = "SPEM-003CEBEU"

class ShellyAttributes(Enum):
    FLOW_ON = "on"
    FLOW_OFF = "off"

class NibeAttributtesParamsIds(Enum):
    """Enumeration of Nibe heat pump parameter IDs for different attributes.
    This class contains parameter IDs for various Nibe heat pump models (F-Serie, S-Serie, and AiT)
    organized by attribute type.
    Attributes:
        HEAT_CURVE: Parameter IDs for heating curve offset
            - 47010: Nibe F-Serie - Heating offset climate system 2
            - 47011: Nibe F-Serie - Heating offset climate system 1
            - 3670: Nibe S-Serie - Heating offset climate system 2
            - 3671: Nibe S-Serie - Heating offset climate system 1
        SUPPLY_TEMPERATURE: Parameter IDs for supply temperature sensors
            - 40071: Nibe F-Serie - External supply line (BT25)
            - 40047: Nibe F-Serie - Supply line (BT61)
            - 7: Nibe S-Serie - Supply line (EP21-BT2) - Second heating circuit
            - 8: Nibe S-Serie - Supply line (BT2) - Primary heating circuit
        CALCULATED_SUPPLY_TEMPERATURE: Parameter IDs for calculated supply temperature
            - 43008: Nibe F-Serie - Calculated supply climate system 2
            - 43009: Nibe F-Serie - Calculated supply climate system 1
            - 1707: Nibe S-Serie - Calculated supply climate system 2
            - 1708: Nibe S-Serie - Calculated supply climate system 1
        RETURN_TEMPERATURE: Parameter IDs for return temperature sensors
            - 40152: Nibe F-Serie - External return line (BT71)
            - 40048: Nibe F-Serie - Return line (BT62)
            - 40011: Nibe F-Serie - Return line (EP15-BT3)
            - 40012: Nibe F-Serie - Return line (EP14-BT3)
            - 98: Nibe S-Serie - Return line (EP21-BT3)
            - 10: Nibe S-Serie - Return line (BT3)
        POWER_CONSUMPTION: Parameter IDs for power consumption
            - 22130: Nibe S-Serie - Instantaneous used power
        OUTDOOR_TEMPERATURE: Parameter IDs for outdoor temperature sensors
            - 40004: Nibe F-Serie - Current outdoor temp (BT1)
            - 40067: Nibe F-Serie - Average outdoor temp (BT1)
            - 4: Nibe S-Serie - Current outdoor temperature (BT1)
            - 54: Nibe S-Serie - Average outdoor temperature (BT1)
    """
    HEAT_CURVE = ["47010","47011","3670", "3671"]
    SUPPLY_TEMPERATURE = ["40071","40047","7","8"]
    CALCULATED_SUPPLY_TEMPERATURE = ["43008", "43009", "1707", "1708"]
    RETURN_TEMPERATURE = ["40152","40048","40011","40012","98","10"]
    HOURLY_POWER_CONSUMPTION_HOTWATER = ["25159"]
    HOURLY_POWER_CONSUMPTION_HEATING = ["25158"]
    HOURLY_POWER_CONSUMPTION_COOLING = ["25161"]
    TOTAL_POWER_CONSUMPTION_HOTWATER = []
    TOTAL_POWER_CONSUMPTION_HEATING = []
    TOTAL_POWER_CONSUMPTION_COOLING = []
    HOURLY_ENERGY_PRODUCED_HOTWATER = ["25155"]
    HOURLY_ENERGY_PRODUCED_HEATING = ["25154"]
    HOURLY_ENERGY_PRODUCED_COOLING = ["25157"]
    TOTAL_POWER_CONSUMPTION_GLOBAL = ["28393"]
    TOTAL_ENERGY_PRODUCED_HOTWATER = ["27379"]
    TOTAL_ENERGY_PRODUCED_HEATING = ["27378"]
    TOTAL_ENERGY_PRODUCED_COOLING = ["15753"]
    POWER_CONSUMPTION = ["22130"]
    OUTDOOR_TEMPERATURE = ["40004","40067","4", "54"]
    CONTROLLER_HEATING_MODE = []

class AiTAttributtesParamsIds(Enum):
    """Enumeration of AiT heat pump parameter IDs for different attributes.
    This class contains parameter IDs for various Nibe heat pump models (F-Serie, S-Serie, and AiT)
    organized by attribute type.
    Attributes:
        HEAT_CURVE: Parameter IDs for heating curve offset
            - 30000: AiT - Offset Overall heating (applied to all mixing circuits)
            - 5001: AiT - Temperature offset value (Firmware V3.89.0)
        SUPPLY_TEMPERATURE: Parameter IDs for supply temperature sensors
            - 0: AiT - Flow (Supply line)
        CALCULATED_SUPPLY_TEMPERATURE: Parameter IDs for calculated supply temperature
            - 25009: AiT - Heating Setpoint for Mixing circuit 1
            - 103: AiT - TVL cal max (Maximum supply water temperature of all circuits)
            - 2: AiT - Return target (Firmware V3.89.0)
        RETURN_TEMPERATURE: Parameter IDs for return temperature sensors
            - 3: AiT - Return external
            - 1: AiT - Return
        POWER_CONSUMPTION: Parameter IDs for power consumption
            - 91: AiT - Power Consumption
        OUTDOOR_TEMPERATURE: Parameter IDs for outdoor temperature sensors
            - 5: AiT - Outdoor temperature
            - 39: AiT - Average outdoor temperature
        CONTROLLER HEATING MODE
            - 25008: AiT: It must be set to value 1 if CALCULATED_SUPPLY_TEMPERATURE (25009) exits
    """
    HEAT_CURVE = ["30000", "5001"]
    SUPPLY_TEMPERATURE = ["0"]
    CALCULATED_SUPPLY_TEMPERATURE = ["25009", "103", "2"]
    RETURN_TEMPERATURE = ["3", "1"]
    HOURLY_POWER_CONSUMPTION_HOTWATER = []
    HOURLY_POWER_CONSUMPTION_HEATING = []
    HOURLY_POWER_CONSUMPTION_COOLING = []
    TOTAL_POWER_CONSUMPTION_HOTWATER = ["94"]
    TOTAL_POWER_CONSUMPTION_HEATING = ["93"]
    TOTAL_POWER_CONSUMPTION_COOLING = ["96"]
    HOURLY_ENERGY_PRODUCED_HOTWATER = []
    HOURLY_ENERGY_PRODUCED_HEATING = []
    HOURLY_ENERGY_PRODUCED_COOLING = []
    TOTAL_POWER_CONSUMPTION_GLOBAL = ["98"]
    TOTAL_ENERGY_PRODUCED_HOTWATER = ["106"]
    TOTAL_ENERGY_PRODUCED_HEATING = ["105"]
    TOTAL_ENERGY_PRODUCED_COOLING = ["107"]
    POWER_CONSUMPTION = ["91"]
    OUTDOOR_TEMPERATURE = ["5", "39"]
    CONTROLLER_HEATING_MODE = ["25008"]

class TotalAttributesParamsIds(Enum):
    """Enumeration combining all parameter IDs from both Nibe and AiT heat pumps.
    This class merges NibeAttributtesParamsIds and AiTAttributtesParamsIds for use
    when the sub_client type is unknown or when querying all possible parameters.
    """
    HEAT_CURVE = [*AiTAttributtesParamsIds.HEAT_CURVE.value,*NibeAttributtesParamsIds.HEAT_CURVE.value]
    SUPPLY_TEMPERATURE = [*AiTAttributtesParamsIds.SUPPLY_TEMPERATURE.value,*NibeAttributtesParamsIds.SUPPLY_TEMPERATURE.value]
    CALCULATED_SUPPLY_TEMPERATURE = [*AiTAttributtesParamsIds.CALCULATED_SUPPLY_TEMPERATURE.value,*NibeAttributtesParamsIds.CALCULATED_SUPPLY_TEMPERATURE.value]
    RETURN_TEMPERATURE = [*AiTAttributtesParamsIds.RETURN_TEMPERATURE.value,*NibeAttributtesParamsIds.RETURN_TEMPERATURE.value]
    HOURLY_POWER_CONSUMPTION_HOTWATER = [*AiTAttributtesParamsIds.HOURLY_POWER_CONSUMPTION_HOTWATER.value,*NibeAttributtesParamsIds.HOURLY_POWER_CONSUMPTION_HOTWATER.value]
    HOURLY_POWER_CONSUMPTION_HEATING = [*AiTAttributtesParamsIds.HOURLY_POWER_CONSUMPTION_HEATING.value,*NibeAttributtesParamsIds.HOURLY_POWER_CONSUMPTION_HEATING.value]
    HOURLY_POWER_CONSUMPTION_COOLING = [*AiTAttributtesParamsIds.HOURLY_POWER_CONSUMPTION_COOLING.value,*NibeAttributtesParamsIds.HOURLY_POWER_CONSUMPTION_COOLING.value]
    TOTAL_POWER_CONSUMPTION_HOTWATER = [*AiTAttributtesParamsIds.TOTAL_POWER_CONSUMPTION_HOTWATER.value,*NibeAttributtesParamsIds.TOTAL_POWER_CONSUMPTION_HOTWATER.value]
    TOTAL_POWER_CONSUMPTION_HEATING = [*AiTAttributtesParamsIds.TOTAL_POWER_CONSUMPTION_HEATING.value,*NibeAttributtesParamsIds.TOTAL_POWER_CONSUMPTION_HEATING.value]
    TOTAL_POWER_CONSUMPTION_COOLING = [*AiTAttributtesParamsIds.TOTAL_POWER_CONSUMPTION_COOLING.value,*NibeAttributtesParamsIds.TOTAL_POWER_CONSUMPTION_COOLING.value]
    HOURLY_ENERGY_PRODUCED_HOTWATER = [*AiTAttributtesParamsIds.HOURLY_ENERGY_PRODUCED_HOTWATER.value,*NibeAttributtesParamsIds.HOURLY_ENERGY_PRODUCED_HOTWATER.value]
    HOURLY_ENERGY_PRODUCED_HEATING = [*AiTAttributtesParamsIds.HOURLY_ENERGY_PRODUCED_HEATING.value,*NibeAttributtesParamsIds.HOURLY_ENERGY_PRODUCED_HEATING.value]
    HOURLY_ENERGY_PRODUCED_COOLING = [*AiTAttributtesParamsIds.HOURLY_ENERGY_PRODUCED_COOLING.value,*NibeAttributtesParamsIds.HOURLY_ENERGY_PRODUCED_COOLING.value]
    TOTAL_POWER_CONSUMPTION_GLOBAL = [*AiTAttributtesParamsIds.TOTAL_POWER_CONSUMPTION_GLOBAL.value,*NibeAttributtesParamsIds.TOTAL_POWER_CONSUMPTION_GLOBAL.value]
    TOTAL_ENERGY_PRODUCED_HOTWATER = [*AiTAttributtesParamsIds.TOTAL_ENERGY_PRODUCED_HOTWATER.value,*NibeAttributtesParamsIds.TOTAL_ENERGY_PRODUCED_HOTWATER.value]
    TOTAL_ENERGY_PRODUCED_HEATING = [*AiTAttributtesParamsIds.TOTAL_ENERGY_PRODUCED_HEATING.value,*NibeAttributtesParamsIds.TOTAL_ENERGY_PRODUCED_HEATING.value]
    TOTAL_ENERGY_PRODUCED_COOLING = [*AiTAttributtesParamsIds.TOTAL_ENERGY_PRODUCED_COOLING.value,*NibeAttributtesParamsIds.TOTAL_ENERGY_PRODUCED_COOLING.value]
    POWER_CONSUMPTION = [*AiTAttributtesParamsIds.POWER_CONSUMPTION.value,*NibeAttributtesParamsIds.POWER_CONSUMPTION.value]
    OUTDOOR_TEMPERATURE = [*AiTAttributtesParamsIds.OUTDOOR_TEMPERATURE.value,*NibeAttributtesParamsIds.OUTDOOR_TEMPERATURE.value]
    CONTROLLER_HEATING_MODE = [*AiTAttributtesParamsIds.CONTROLLER_HEATING_MODE.value,*NibeAttributtesParamsIds.CONTROLLER_HEATING_MODE.value]

class NibeEntryParameters(Enum):
    PARAM_ID = "parameterId"
    VALUE = "value"
    MIN_VALUE = "minValue"
    MAX_VALUE = "maxValue"
    SCALE_VALUE = "scaleValue"

class NibeSubClientAttributes(Enum):
    NIBE = "Nibe"
    ALPHA = "Alpha Innotec"
    NOVELAN = "Novelan"