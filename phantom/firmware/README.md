# Headless firmware, 0.1.0

ESP32-C3 and ESP32-S3 build targets. No GPIO output, motor control, LED output, insecure OTA or automatic flash. Generic devkit compile targets are not verified board revisions.

Use an approved serial provisioning tool: send SET<TAB>SSID<TAB>password<TAB>http://gateway:18935<TAB>device-token followed by newline. The device stores settings locally in NVS. STATUS reports connection and IP without secrets. RESET clears configuration. Do not put credentials in source, shell history or public issues. NVS is not encrypted on this development build; physical access is a risk. The authenticated LAN heartbeat uses HTTP, not TLS. Production signed OTA, secure provisioning and transport encryption are release blockers. Do not flash onto existing production/BYON devices or connect a rotor until board identification and safety checks are complete.

Build from this directory: pio run.

On the trusted development host, use python3 provision.py /dev/serial/by-id/<identified-board> --ssid <network-name> --gateway http://<private-gateway-ip>:18935. Install pyserial in an isolated environment. The tool prompts for the Wi-Fi password without echo, reads the device token from the local private file, and requires the PHANTOM startup banner before transmitting any credentials. Reset the identified board when prompted. Physical verification remains pending.
