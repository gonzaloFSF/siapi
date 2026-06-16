import requests
from siapi.utils.helpers import make_request
from siapi.utils.enums import HttpMethods, OAuthGrantTypes

class DaikinAuth:
    """Class to manage the Daikin Auth Open API"""

    GET_AUTH_TOKENS:str = "https://{HOST}/v1/oidc/token"

    @classmethod
    def __check_server_error_reponse(cls, response:dict):
        
        status_code = response.get("statusCode", 0)

        if status_code > 400:

            http_error = requests.exceptions.HTTPError(response = requests.Response())
            http_error.response.status_code = status_code
            raise http_error
    
    @classmethod
    def get_tokens_from_auth_code(cls, host:str, auth_code:str, client_id:str, client_secret:str, redirect_uri:str, code_verifier:str=None) -> dict:
        
        url = cls.GET_AUTH_TOKENS.format(HOST=host)
        payload = {
            "grant_type": OAuthGrantTypes.AUTHORIZATION_CODE.value, 
            "code": auth_code,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri":redirect_uri
        }

        if code_verifier:
            payload["code_verifier"] = code_verifier

        response = make_request(HttpMethods.POST.value, url, params=payload)
        cls.__check_server_error_reponse(response)

        return response

    @classmethod
    def get_tokens_from_refresh_token(cls, host:str, refresh_token:str, client_id:str, client_secret:str) -> dict:
        
        url = cls.GET_AUTH_TOKENS.format(HOST=host)
        payload = {
            "grant_type": OAuthGrantTypes.REFRESH_TOKEN.value, 
            "refresh_token": refresh_token,
            "client_id": client_id,
            "client_secret": client_secret
        }
        response = make_request(HttpMethods.POST.value, url, params=payload)
        cls.__check_server_error_reponse(response)

        return response