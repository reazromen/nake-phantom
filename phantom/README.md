# NAKE PHANTOM private preview

This directory adds an independent, headless-first LAN simulator alongside the MIT-licensed upstream globe renderer. The browser renders 16 radial samples by 256 angular samples; it does not drive a motor or claim physical LED output. Device heartbeats expire after 15 seconds. The preview is read-only with respect to hardware. Keep the gateway private, preferably behind the existing Authelia reverse proxy when exposed as a portal. Device tokens authenticate telemetry only; the LAN HTTP transport is not encrypted. No credentials are in this repository.

Run: PHANTOM_DEVICE_TOKEN=<local-secret> python3 phantom/server.py --bind 127.0.0.1

Firmware: see firmware/README.md. Physical board, signed OTA, rotor, Hall timing, LED driver and end-to-end optical verification are separate release gates.


LAN installation: bind only the trusted Wi-Fi interface address; use a persistent systemd user service and a mode-0600 environment file containing a random PHANTOM_DEVICE_TOKEN. Do not expose this HTTP listener to the Internet. Dashboard has no hardware control. The dashboard itself is read-only for network devices; pattern and brightness changes are browser-local. A separate reverse-proxy/Authelia integration is needed for an authenticated portal.

Verification: python3 phantom/test_gateway.py. This starts an isolated gateway and uses synthetic telemetry, not a real board. Firmware build uses the separate phantom/firmware PlatformIO project; original upstream source and license remain unchanged.
