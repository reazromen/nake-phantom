#!/usr/bin/env python3
"""Provision an identified PHANTOM development board without printing secrets."""
import argparse, getpass, time
from pathlib import Path
import serial

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("port",help="Exact serial port of a PHANTOM board, not an existing production device")
    ap.add_argument("--ssid",required=True)
    ap.add_argument("--gateway",required=True)
    ap.add_argument("--token-file",type=Path,default=Path.home()/".config/nake-phantom/gateway.env")
    a=ap.parse_args()
    token=next((line.partition("=")[2].strip() for line in a.token_file.read_text().splitlines() if line.startswith("PHANTOM_DEVICE_TOKEN=")),"")
    if len(token)<32:raise SystemExit("Missing local gateway token")
    password=getpass.getpass("Wi-Fi password: ")
    fields=[a.ssid,password,a.gateway,token]
    if any(any(c in v for c in "\t\r\n") for v in fields):raise SystemExit("Invalid provisioning field")
    with serial.Serial(a.port,115200,timeout=1) as dev:
        print("Reset the identified PHANTOM board now; waiting for its startup banner.")
        deadline=time.monotonic()+20
        while time.monotonic()<deadline:
            line=dev.readline()
            if b"NAKE PHANTOM headless" in line:break
        else:raise SystemExit("PHANTOM startup banner not received; no credentials sent")
        dev.write(("SET\t"+"\t".join(fields)+"\n").encode())
        dev.flush()
        deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            line=dev.readline().decode(errors="replace").strip()
            if line.startswith(("Configuration saved","WiFi connected:","Gateway heartbeat:")):print(line)
            if line=="Gateway heartbeat: 200":return
        raise SystemExit("Successful gateway heartbeat not observed")
if __name__=="__main__":main()
