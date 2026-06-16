import os
from siapi import AidooDevice

device = AidooDevice.from_credentials(
    host=os.environ["AIRZONE_HOST"],
    username=os.environ["AIRZONE_USERNAME"],
    user_password=os.environ["AIRZONE_USER_PASSWORD"],
    device_id=os.environ["AIRZONE_DEVICE_ID"],
    client_id=os.environ["AIRZONE_CLIENT_ID"],
    client_secret=os.environ["AIRZONE_CLIENT_SECRET"]
)


print(f"BEFORE HEAT PUMP VALUE {device.power}")
device.power = True
print(f"AFTER HEAT PUMP VALUE {device.power}")

print(device.to_dict())