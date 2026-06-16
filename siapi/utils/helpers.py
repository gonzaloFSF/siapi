import requests
from siapi.utils.logger import logger

__REQUESTS_RESPONSE_LOG_FORMAT = "Response: {response}"
__REQUESTS_ERROR_RESPONSE_FORMAT = "Error: {status_code} {text}"
__REQUESTS_LOG_FORMAT = "Making request to {url} with method {method} and headers {kwargs}"

def convert_celsius_to_fahrenheit_10(celsius: float) -> float:
    """
    This function convert celsius to fahrenheit and multiply the
    value by 10 because is the phyn format to the temperature
    """

    fahrenheit = (((celsius * 9) / 5) + 32) * 10

    return fahrenheit


def convert_fahrenheit_10_to_celsius(fahrenheit: float) -> float:
    """
    This function convert fahrenheit multiply by 10,(phyn temperature format)
    to celsius
    """

    celsius = (((fahrenheit / 10) - 32) * 5) / 9

    return celsius

def get_number_sign(number:float) -> int:

    return 1 if number >= 0 else -1

def extract_json_from_resp(resp: requests.Response) -> dict:
    """
    If the response code is not 200, raises the appropriate error.
    Else returns the content of the resp parsed to json
    :param resp: (requests.Response)
    :return: (object)
    """
    
    if not resp.ok:
        error_response = __REQUESTS_ERROR_RESPONSE_FORMAT.format(status_code=resp.status_code, text=resp.text)
        logger.error(error_response)
        resp.raise_for_status()
    
    response = resp.json() if resp.text else None

    return response

def make_request(method:str, url:str, *args, headers:dict={}, **kwargs) -> dict:
    
    logger.info(__REQUESTS_LOG_FORMAT.format(url=url, method=method, kwargs=str(kwargs)))
    
    response = requests.request(method, url, headers=headers, *args, **kwargs)
    response = extract_json_from_resp(response)

    logger.info(__REQUESTS_RESPONSE_LOG_FORMAT.format(response=response))
    
    return response

def limit_value_min_max(number:float, min_value:float, max_value:float) -> float:

    return max(
        min(
            number,
            max_value
        ),
        min_value
    )