import os
from siapi import DaikinDevice

daikin = DaikinDevice.from_auth_code(
    auth_host=os.environ["DAIKIN_AUTH_HOST"],
    api_host=os.environ["DAIKIN_API_HOST"],
    device_id=os.environ["DAIKIN_DEVICE_ID"],
    auth_code=os.environ["DAIKIN_AUTH_CODE"],
    client_id=os.environ["DAIKIN_CLIENT_ID"],
    client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
    redirect_uri=os.environ["DAIKIN_REDIRECT_URI"],
)

print(daikin.to_dict())

daikin.setpoint = 29
#daikin.power = False
#daikin.mode = "cooling"

print(daikin.to_dict())
