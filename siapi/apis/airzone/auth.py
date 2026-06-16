import re
from siapi.utils.enums import HttpMethods, OAuthGrantTypes
from siapi.utils.helpers import make_request


SCOPES = ["devices"]
STATE = "state"
REDIRECT_URI = "https://localhost:3000"
AUTH_CODE_REGEX = r"code=(.*)?&"

class AirzoneAuth:
    """Class to manage the Airzone Auth Open API"""

    GET_LOGIN_TOKEN:str = "https://{HOST}/api/v1/auth/oauth2/login"
    GET_AUTH_CODE:str = "https://{HOST}/api/v1/auth/oauth2/authorize"
    GET_AUTH_TOKENS:str = "https://{HOST}/api/v2/open/oauth2/token"

    @classmethod
    def login(cls, host: str, username: str, password: str) -> dict:

        url = cls.GET_LOGIN_TOKEN.format(HOST=host)
        payload = {
            "email": username,
            "password": password,
        }

        json_data = make_request(HttpMethods.POST.value, url, json=payload)
        token = json_data["token"]

        return token

    @classmethod
    def get_auth_code_from_login_token(cls, host:str, login_token:str, client_id:str) -> str:
        
        url = cls.GET_AUTH_CODE.format(HOST=host)
        query = {
            "token": login_token
        }
        payload = {
            "client_id": client_id,
            "redirect_uri": REDIRECT_URI,
            "state": STATE,
            "scopes": SCOPES
        }

        response = make_request(HttpMethods.POST.value, url, json=payload, params=query)
        # response example: {"redirect_uri": "https://example.com?code=pWOeRPuFZwPDxIy2Z9L2CDYohAIvzxhT"}
        auth_code = re.findall(AUTH_CODE_REGEX,response["redirect_uri"]).pop()

        return auth_code
    
    @classmethod
    def get_tokens_from_auth_code(cls, host:str, auth_code:str, client_id:str, client_secret:str) -> dict:
        
        url = cls.GET_AUTH_TOKENS.format(HOST=host)
        payload = {
            "grant_type": OAuthGrantTypes.AUTHORIZATION_CODE.value, 
            "code": auth_code,
            "client_id": client_id,
            "client_secret": client_secret
        }
        response = make_request(HttpMethods.POST.value, url, json=payload)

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
        response = make_request(HttpMethods.POST.value, url, json=payload)

        return response
