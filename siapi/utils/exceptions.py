class DeviceApiNotAuthorized(Exception):

    orginal_exception: Exception

    def __init__(self, orginal_exception: Exception) -> None:
        
        self.orginal_exception = orginal_exception
        super().__init__(str(orginal_exception))

class AttemptLoopLimit(Exception):
    orginal_exception: Exception

    def __init__(self, orginal_exception: Exception) -> None:

        self.orginal_exception = orginal_exception
        super().__init__(str(orginal_exception))

class InvalidAttribute(Exception):
    
    name:str

    def __init__(self, name:str):
        self.name = name

class InvalidDeviceConfiguration(Exception):
    
    message:str

    def __init__(self, message:str):
        self.message = message

class DeviceNotFound(Exception):
    pass

class NotImplementedMethod(Exception):
    pass

class DeviceNotAvalable(Exception):
    pass
