from abc import ABC, abstractmethod
from typing import Any

from siapi.utils.exceptions import InvalidAttribute


class Device(ABC):

    valid_attributes:list[str] = []
    not_authorized_status_codes:list[int] = []

    def __check_attributes(self, attributes:list|str):

        attributes = [attributes] if isinstance(attributes, str) else attributes

        invalid_attributes = list(
            filter(
                lambda attribute: attribute not in self.valid_attributes, 
                attributes
            )
        )

        if invalid_attributes:

            raise InvalidAttribute(name=invalid_attributes.pop())
        

    def __set_attribute_check(self, attribute:str, value:Any):
        
        try:

            self.__setattr__(attribute, value)
        
        except AttributeError:

            raise InvalidAttribute(name=attribute)

    def __getitem__(self, key: list | str):

        self.__check_attributes(key)

        if isinstance(key, str):
            
            return self.__getattribute__(key)
        
        if isinstance(key, list):
            
            return self.get_attributes(key)
        
        raise TypeError()

    def __setitem__(self, key:str, value:Any):

        self.__check_attributes(key)
        
        if isinstance(key, str):

            self.__set_attribute_check(key, value)
        
        else:
        
            raise TypeError()

    @abstractmethod
    def get_attributes(attributes:list[str]): ...

    @abstractmethod
    def to_dict(): ...

    @abstractmethod
    def refresh_attributes(): ...