import os
from siapi import DaikinDevice

daikin = DaikinDevice.from_tokens(
    auth_host=os.environ["DAIKIN_AUTH_HOST"],
    api_host=os.environ["DAIKIN_API_HOST"],
    device_id=os.environ["DAIKIN_DEVICE_ID"],
    access_token=os.environ["DAIKIN_ACCESS_TOKEN"]
)

print(daikin.to_dict())

daikin.setpoint = 29
#daikin.power = False
#daikin.mode = "cooling"

print(daikin.to_dict())
