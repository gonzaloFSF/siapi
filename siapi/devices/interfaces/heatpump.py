from siapi.utils.enums import HeatPumpAttributes
from siapi.devices.interfaces.device import Device
from siapi.utils.exceptions import NotImplementedMethod

class HeatPump(Device):

    valid_attributes = [attribute.value for attribute in HeatPumpAttributes]

    @property
    def setpoint(self) -> float:
        raise NotImplementedMethod()
    
    @setpoint.setter
    def setpoint(self, value:float):
        raise NotImplementedMethod()

    @property
    def power(self):
        raise NotImplementedMethod()
    
    @power.setter
    def power(self, value:bool) -> bool:
        raise NotImplementedMethod()

    @property
    def supply_temperature(self):
        raise NotImplementedMethod()
    
    @power.setter
    def supply_temperature(self, value:float) -> float:
        raise NotImplementedMethod()
    
    @property
    def return_temperature(self):
        raise NotImplementedMethod()
    
    @power.setter
    def return_temperature(self, value:float) -> float:
        raise NotImplementedMethod()
    
    @property
    def power_consumption(self):
        raise NotImplementedMethod()
    
    @power.setter
    def power_consumption(self, value:float) -> float:
        raise NotImplementedMethod()
    
    @property
    def current_consumption(self):
        raise NotImplementedMethod()
    
    @power.setter
    def current_consumption(self, value:float) -> float:
        raise NotImplementedMethod()

    @property
    def mode(self):
        raise NotImplementedMethod()
    
    @power.setter
    def mode(self, value:str) -> str:
        raise NotImplementedMethod()

    @property
    def heat_curve(self):
        raise NotImplementedMethod()
    
    @power.setter
    def heat_curve(self, value:float) -> str:
        raise NotImplementedMethod()

    @property
    def hourly_power_consumption_hotwater(self):
        raise NotImplementedMethod()

    @property
    def hourly_power_consumption_heating(self):
        raise NotImplementedMethod()

    @property
    def hourly_power_consumption_cooling(self):
        raise NotImplementedMethod()

    @property
    def hourly_energy_produced_hotwater(self):
        raise NotImplementedMethod()

    @property
    def hourly_energy_produced_heating(self):
        raise NotImplementedMethod()

    @property
    def hourly_energy_produced_cooling(self):
        raise NotImplementedMethod()

    @property
    def total_power_consumption_hotwater(self):
        raise NotImplementedMethod()

    @property
    def total_power_consumption_heating(self):
        raise NotImplementedMethod()

    @property
    def total_power_consumption_cooling(self):
        raise NotImplementedMethod()

    @property
    def total_power_consumption_global(self):
        raise NotImplementedMethod()

    @property
    def total_energy_produced_hotwater(self):
        raise NotImplementedMethod()

    @property
    def total_energy_produced_heating(self):
        raise NotImplementedMethod()

    @property
    def total_energy_produced_cooling(self):
        raise NotImplementedMethod()
    
    @property
    def firmware_version(self):
        raise NotImplementedMethod()
    
    @property
    def product_name(self):
        raise NotImplementedMethod()
    
    @property
    def serial_number(self):
        raise NotImplementedMethod()
