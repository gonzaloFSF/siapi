import os
from siapi import NibeDevice

nibe = NibeDevice.from_tokens(
    host=os.environ["NIBE_HOST"],
    device_id=os.environ["NIBE_DEVICE_ID"],
    access_token=os.environ["NIBE_ACCESS_TOKEN"],
    refresh_token=os.environ.get("NIBE_REFRESH_TOKEN"),
    client_id=os.environ["NIBE_CLIENT_ID"],
    client_secret=os.environ["NIBE_CLIENT_SECRET"]
)


print(f"BEFORE HEAT PUMP VALUE {nibe.heat_curve}")
print(nibe.to_dict())
nibe.setpoint = 32
print(nibe.to_dict())
print(f"AFTER HEAT PUMP VALUE {nibe.heat_curve}")
