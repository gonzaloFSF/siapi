import os
from siapi import NibeDevice

nibe = NibeDevice.from_tokens(
    host=os.environ["NIBE_HOST"],
    device_id=os.environ["NIBE_DEVICE_ID"],
    access_token=os.environ["NIBE_ACCESS_TOKEN"],
    client_id=os.environ["NIBE_CLIENT_ID"],
    client_secret=os.environ["NIBE_CLIENT_SECRET"],
    refresh_attributes=True
)


print(f"BEFORE HEAT PUMP VALUE {nibe.setpoint}")
nibe.setpoint = 35
print(f"AFTER HEAT PUMP VALUE {nibe.setpoint}")

print(nibe.to_dict())