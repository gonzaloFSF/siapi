import os
from siapi import NibeDevice

nibe = NibeDevice.from_tokens(
    host=os.environ["NIBE_HOST"],
    device_id=os.environ["NIBE_DEVICE_ID"],
    access_token=os.environ["NIBE_ACCESS_TOKEN"],
    refresh_token=os.environ.get("NIBE_REFRESH_TOKEN"),
    client_id=os.environ.get("NIBE_CLIENT_ID"),
    client_secret=os.environ.get("NIBE_CLIENT_SECRET"),
    refresh_attributes=True
)

print(nibe.to_dict())