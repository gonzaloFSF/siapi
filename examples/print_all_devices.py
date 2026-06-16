import os
from pprint import pprint
from siapi import AidooDevice, ShellyDevice, DaikinDevice, NibeDevice

aidoo = AidooDevice.from_credentials(
    host=os.environ["AIRZONE_HOST"],
    username=os.environ["AIRZONE_USERNAME"],
    user_password=os.environ["AIRZONE_USER_PASSWORD"],
    device_id=os.environ["AIRZONE_DEVICE_ID"],
    client_id=os.environ["AIRZONE_CLIENT_ID"],
    client_secret=os.environ["AIRZONE_CLIENT_SECRET"]
)

shelly = ShellyDevice.from_credentials(
    host=os.environ["SHELLY_HOST"],
    username=os.environ["SHELLY_USERNAME"],
    sha1_password=os.environ["SHELLY_USER_PASSWORD"],
    client_id=os.environ["SHELLY_CLIENT_ID"],
)

daikin = DaikinDevice.from_auth_code(
    auth_host=os.environ["DAIKIN_AUTH_HOST"],
    api_host=os.environ["DAIKIN_API_HOST"],
    device_id=os.environ["DAIKIN_DEVICE_ID"],
    auth_code=os.environ["DAIKIN_AUTH_CODE"],
    client_id=os.environ["DAIKIN_CLIENT_ID"],
    client_secret=os.environ["DAIKIN_CLIENT_SECRET"],
    redirect_uri=os.environ["DAIKIN_REDIRECT_URI"]
)

nibe = NibeDevice.from_auth_code(
    auth=os.environ["NIBE_HOST"],
    device_id=os.environ["NIBE_DEVICE_ID"],
    auth_code=os.environ["NIBE_AUTH_CODE"],
    client_id=os.environ["NIBE_CLIENT_ID"],
    client_secret=os.environ["NIBE_CLIENT_SECRET"],
    redirect_uri=os.environ["NIBE_REDIRECT_URI"]
)

pprint(nibe.to_dict())
pprint(aidoo.to_dict())
pprint(shelly.to_dict())
pprint(daikin.to_dict())