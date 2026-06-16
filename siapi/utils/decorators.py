import os
import time
from requests import HTTPError
from typing import Any, Callable
from siapi.utils.exceptions import (
    AttemptLoopLimit, 
    DeviceApiNotAuthorized, 
    InvalidAttribute, 
    InvalidDeviceConfiguration, 
    NotImplementedMethod
)

DEFAULT_ATTEMPT_SLEEP = 120
DEFAULT_NUMBER_OF_ATTEMPTS = 3
NOT_AUTHORIZED_STATUS_CODES = [401, 403]
ATTEMPT_SLEEP = int(os.environ.get("SIAPI_ATTEMPT_SLEEP", DEFAULT_ATTEMPT_SLEEP))
NUMBER_OF_ATTEMPTS = int(os.environ.get("SIAPI_NUMBER_OF_ATTEMPTS", DEFAULT_NUMBER_OF_ATTEMPTS))
IGNORED_EXCEPTIONS = (
    AttemptLoopLimit, 
    DeviceApiNotAuthorized, 
    InvalidAttribute, 
    InvalidDeviceConfiguration, 
    NotImplementedMethod
)

def __check_attemt_loop(e:Exception) -> bool:

    return isinstance(e, IGNORED_EXCEPTIONS) or not NUMBER_OF_ATTEMPTS

def __attempt_loop(func:Callable, cls:Any, e:Exception, *args, **kwargs) -> Any:

    return_value = None
    counter = NUMBER_OF_ATTEMPTS

    if __check_attemt_loop(e):
        raise e

    while True:

        try:
            
            return_value = func(cls, *args, **kwargs)
            break

        except Exception as e:
           
           counter -= 1

           if not counter:
               raise AttemptLoopLimit(orginal_exception=e) from e
           
           time.sleep(ATTEMPT_SLEEP)
           
    return return_value

def __check_refresh_token(self, exception:Exception):

    if self.refresh_token_handler:
        self.refresh_tokens()
    else:
        raise DeviceApiNotAuthorized(orginal_exception=exception)

def must_refresh_attributes(func: Callable) -> Callable:
    """
    This decorator check if the attributes are loaded and if not,
    then load all attributes. Must be used in the case that access
    to a method that need the attributes loaded to can work. 
    """

    def decorated(self, *args, **kwargs) -> Any:
        
        response = None
        
        if not self.is_refresh_attributes:

            self.refresh_attributes()

        response = func(self, *args, **kwargs)
            
        return response

    return decorated

def check_device_api_exceptions(func: Callable) -> Callable:
    """
    This decorator is is handler the device api erros
    """

    def decorated(self, *args, **kwargs) -> Any:

        response = None

        try:
        
            response = func(self, *args, **kwargs)
        
        except HTTPError as e:
            
            if e.response.status_code in self.not_authorized_status_codes:

                __check_refresh_token(self, e)
                response = func(self, *args, **kwargs)

            elif e.response.status_code in self.not_attempt_loop_status_code:
                
                raise e

            else:

                response = __attempt_loop(func, self, e, *args, **kwargs)

        except Exception as e:

            response = __attempt_loop(func, self, e, *args, **kwargs)
        
        return response

    return decorated




