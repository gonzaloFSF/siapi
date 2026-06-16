import os
from siapi import AidooDevice

device = AidooDevice.from_tokens(
    host=os.environ["AIRZONE_HOST"],
    device_id=os.environ["AIRZONE_DEVICE_ID"],
    access_token=os.environ["AIRZONE_ACCESS_TOKEN"]
)


print(f"BEFORE HEAT PUMP VALUE {device.power}")
device.power = True
print(f"AFTER HEAT PUMP VALUE {device.power}")

print(device.to_dict())