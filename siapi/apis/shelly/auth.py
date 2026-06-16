import jmespath
from siapi.utils.helpers import make_request
from siapi.utils.enums import HttpContentTypes, HttpMethods, OAuthGrantTypes


GET_AUTH_CODE = "data.code"
LOGIN_HOST = "api.shelly.cloud"

class ShellyAuth:
    """Class to manage the Shelly Auth Open API"""

    
    GET_AUTH_CODE:str = f"https://{LOGIN_HOST}/oauth/login"
    GET_AUTH_TOKENS:str = "https://{HOST}/oauth/auth"


    @classmethod
    def get_auth_code_from_login_token(cls, host:str, client_id:str, username:str, sha1_password:str) -> str:
        
        url = cls.GET_AUTH_CODE

        payload = {
            "email": username,
            "password": sha1_password,
            "client_id": client_id,
            "response_type": OAuthGrantTypes.CODE.value 
        }
        headers = {
            "Content-Type": HttpContentTypes.URL_ENCODE.value
        }

        json_data = make_request(HttpMethods.POST.value, url, headers=headers, data=payload)
        auth_code = jmespath.search(GET_AUTH_CODE,json_data)

        return auth_code
    
    @classmethod
    def get_tokens_from_auth_code(cls, host:str, auth_code:str, client_id:str) -> dict:
        
        url = cls.GET_AUTH_TOKENS.format(HOST=host)
        payload = {
            "grant_type": OAuthGrantTypes.CODE.value, 
            "code": auth_code,
            "client_id": client_id,
        }
        response = make_request(HttpMethods.POST.value, url, params=payload)

        return response

    @classmethod
    def get_tokens_from_refresh_token(cls, host:str, refresh_token:str, client_id:str) -> dict:
        
        url = cls.GET_AUTH_TOKENS.format(HOST=host)
        payload = {
            "grant_type": OAuthGrantTypes.REFRESH_TOKEN.value, 
            "refresh_token": refresh_token,
            "client_id": client_id,
        }
        response = make_request(HttpMethods.POST.value, url, params=payload)

        return response
