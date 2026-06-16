from abc import abstractmethod
from typing import Any
from siapi.devices.interfaces.device import Device

class FlowControl(Device):
    
    @abstractmethod
    def set_flow_status(self, device_id:str, value:bool):
        pass

    def __getitem__(self, key: list | str):

        raise NotImplementedError()

    def __setitem__(self, key:str, value:Any):
        
        raise NotImplementedError()
