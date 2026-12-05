# Mesh simulator (PC development, no radio hardware)

Two simulated Meshtastic nodes (`meshtasticd --sim`, Meshtastic's official
Linux build) running in WSL Ubuntu, meshed with each other. Simulated — no RF.

- Install once (WSL, as root): `wsl -d Ubuntu -u root -- bash tools/meshsim/install.sh`
- Sim A: `localhost:4403` — the Meshtastic app on the emulator connects here
  (Connection → Network → Add device manually → `10.0.2.2`).
- Sim B: `localhost:4404` — the "other person". Send from it:
  `tools\meshsim\send.cmd "Radio check"`.
- Everything at once: double-click `tools\bastion-pc.cmd`.

Firmware: 2.8.x from Meshtastic's alpha channel (TAK alerts, markers, shapes, routes and CASEVAC need 2.8; the
beta channel has 2.7.26). To upgrade an existing install (WSL, as root): `add-apt-repository -y ppa:meshtastic/alpha
&& apt-get install -y meshtasticd && systemctl restart meshsim-a meshsim-b`. Node IDs change on the upgrade; names
stay.

TAK v2 test traffic: `tak-v2.py` (usage in its header) sends test alerts, markers, routes, shapes and CASEVAC from Sim
B, logs what a node hears, and replays a captured packet. It needs Meshtastic's compression dictionaries, extracted
from the Meshtastic APK on the test device (never committed).

What ATAK itself sends: `cot-sink.py` (usage in its header) is a plain-TCP CoT endpoint that ATAK on the emulator
reaches through `adb reverse` (ATAK's UDP outputs and 10.0.2.2 do not work there). It logs each event's type, keeps
the full XML of the types you name, and can hand ATAK one CoT file. Remove the server from ATAK afterwards.

Each node runs in its own network namespace on a bridge: the nodes mesh over
Meshtastic's UDP multicast, which only one process per network stack can bind.
