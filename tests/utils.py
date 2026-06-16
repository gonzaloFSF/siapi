import json
from typing import Any
from unittest.mock import MagicMock


def get_content_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        event = json.load(f)
    return event


def decorate_class(class_object:Any, mock:MagicMock):

    def decorate_all_methods(name:str, function:Any):
        def proxy_calls(*args, **kargs):

            mock_function = getattr(mock, name)
            mock_function(*args, **kargs)
            ret = function(*args, **kargs)

            if mock_function.call_count > 1:
                 if mock_function.call_count == 2:
                      mock_function.return_value = [mock_function.return_value,ret]
                 else:
                      try:
                        mock_function.return_value.append(ret)
                      except:
                          pass
            else:
                mock_function.return_value = ret

            
            return ret
        return proxy_calls

    def decorate_class_function(value:Any, class_object:Any):
            return lambda *args,**kargs: (
                getattr(value, '__func__')(class_object ,*args,**kargs)
            )


    attributes = class_object.__dict__

    for name, value in attributes.items():
        if name[-2:] != "__" and (hasattr(value, '__func__') or hasattr(value, '__call__')):
            decorate_function =  decorate_class_function(value, class_object) if hasattr(value, '__func__') else value
            setattr(class_object, name, decorate_all_methods(name, decorate_function))
            