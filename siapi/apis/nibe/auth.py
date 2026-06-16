from siapi.utils.helpers import make_request
from siapi.utils.enums import HttpMethods, OAuthGrantTypes

class NibeAuth:
    """Class to manage the Nibe Auth Open API"""

    GET_AUTH_TOKENS:str = "https://{HOST}/oauth/token"
    
    @classmethod
    def get_tokens_from_auth_code(cls, host:str, auth_code:str, client_id:str, client_secret:str, redirect_uri:str) -> dict:
        
        url = cls.GET_AUTH_TOKENS.format(HOST=host)
        payload = {
            "grant_type": OAuthGrantTypes.AUTHORIZATION_CODE.value, 
            "code": auth_code,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri":redirect_uri
        }
        response = make_request(HttpMethods.POST.value, url, data=payload)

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
        response = make_request(HttpMethods.POST.value, url, data=payload)

        return response