import os
from siapi import AidooDevice

attribute_to_set = "setpoint"
attributes_to_read = ["mode","setpoint","power"]

aidoo = AidooDevice.from_credentials(
    host=os.environ["AIRZONE_HOST"],
    username=os.environ["AIRZONE_USERNAME"],
    user_password=os.environ["AIRZONE_USER_PASSWORD"],
    device_id=os.environ["AIRZONE_DEVICE_ID"],
    client_id=os.environ["AIRZONE_CLIENT_ID"],
    client_secret=os.environ["AIRZONE_CLIENT_SECRET"]
)


print(f"ATTRIBUTES: {aidoo[attributes_to_read]}")

print(f"BEFORE HEAT PUMP VALUE {aidoo.setpoint}")
aidoo[attribute_to_set] = 35.5
print(f"AFTER HEAT PUMP VALUE {aidoo.setpoint}")

print(aidoo.to_dict())