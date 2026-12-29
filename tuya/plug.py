#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["tinytuya==1.22.0"]
# ///
"""Control a paired Tuya plug on the LAN. Run uv run --env-file plug.env plug.py status."""
import argparse
import os
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["find", "on", "off", "status"])
    command = parser.parse_args().command

    device_id = os.getenv("TUYA_DEVICE_ID")
    key = os.getenv("TUYA_LOCAL_KEY")
    dp = os.getenv("TUYA_DP", "1")
    if not device_id or not key:
        sys.exit("Set TUYA_DEVICE_ID and TUYA_LOCAL_KEY or use uv run --env-file plug.env plug.py " + command)

    import tinytuya
    found = tinytuya.find_device(dev_id=device_id)
    if not found.get("ip") or not found.get("version"):
        sys.exit("Plug not found. Check Wi-Fi, LAN access and the device ID.")
    ip, version = found["ip"], float(found["version"])
    if command == "find":
        print(f"{ip}  Tuya {version}")
        return

    plug = tinytuya.OutletDevice(device_id, ip, key, version=version,
                                 connection_timeout=3, connection_retry_limit=2,
                                 connection_retry_delay=0.5, send_retry_limit=0)

    def state():
        data = plug.status() or {}
        value = data.get("dps", {}).get(dp)
        if not isinstance(value, bool):
            sys.exit(f"Cannot read switch {dp}. Check the local key and TUYA_DP.")
        return value

    current = state()
    desired = command == "on"
    if command != "status" and current != desired:
        plug.set_status(desired, switch=dp)
        time.sleep(1)
        current = state()
        if current != desired:
            sys.exit("Could not confirm the requested state.")
    print("ON" if current else "OFF")


if __name__ == "__main__":
    try:
        main()
    except ModuleNotFoundError as exc:
        sys.exit(f"Missing {exc.name}. Use uv run plug.py to load the script dependencies.")
    except KeyboardInterrupt:
        sys.exit("Cancelled.")
