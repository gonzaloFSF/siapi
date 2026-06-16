import os
from siapi import ShellyDevice

DEVICE_ID = "aabbccdd0007"

shelly = ShellyDevice.from_credentials(
    host=os.environ["SHELLY_HOST"],
    username=os.environ["SHELLY_USERNAME"],
    sha1_password=os.environ["SHELLY_USER_PASSWORD"],
    client_id=os.environ["SHELLY_CLIENT_ID"],
)

print(f"BEFORE DEVICE STATUS {shelly.to_dict()}")
shelly.set_flow_status(DEVICE_ID, 50)
print(f"AFTER HEAT DEVICE STATUS {shelly.to_dict()}")

print(shelly.to_dict())
