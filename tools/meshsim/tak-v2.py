"""TAK over the simulated mesh, v2 packets (Meshtastic firmware 2.8+, port ATAK_PLUGIN_V2 = 78). Measurement only.

Wire format (measured 12-02 against Meshtastic Android 2.8.4 and its TAKPacket-SDK): one flags byte (bits 0-5 =
dictionary id; 0 = non-aircraft) followed by a zstd frame WITHOUT its 4-byte magic, compressed with Meshtastic's own
dictionary. The dictionaries ship inside the Meshtastic APK (dict_non_aircraft.zstd, dict_aircraft.zstd); extract them
from the APK on the test device, never commit them:

    adb shell pm path com.geeksville.mesh        # then adb pull <path> meshtastic.apk
    python -I tak-v2.py dicts meshtastic.apk DICT_DIR

Run with the meshtastic CLI's Python inside WSL (Python 3.14+ for compression.zstd):

    /opt/meshcli/bin/python -I tak-v2.py listen DICT_DIR 4404 out.jsonl     # log TAK packets heard on Sim B
    /opt/meshcli/bin/python -I tak-v2.py send DICT_DIR 4404 alert,marker,route,shape,circle,casevac[,cancel] [LAT,LON]
    /opt/meshcli/bin/python -I tak-v2.py replay 4404 <base64 payload from a listen log>

Every test item is named "SIMB TEST" and placed near LAT, LON below (the emulator's test position). Chat text is never
logged.
"""
import base64
import json
import os
import sys
import time
import zipfile

MAGIC = bytes.fromhex("28b52ffd")
LAT, LON = 39.2372550, -123.1500320
DICTS = ("dict_non_aircraft.zstd", "dict_aircraft.zstd")


def load(dict_dir):
    from compression import zstd
    return [zstd.ZstdDict(open(os.path.join(dict_dir, n), "rb").read()) for n in DICTS]


def decode(raw, dicts):
    from compression import zstd
    from meshtastic.protobuf import atak_pb2
    d = dicts[raw[0] & 0x3F] if (raw[0] & 0x3F) < len(dicts) else dicts[0]
    p = atak_pb2.TAKPacketV2()
    p.ParseFromString(zstd.decompress(MAGIC + raw[1:], zstd_dict=d))
    return p


def encode(p, dicts):
    from compression import zstd
    z = zstd.compress(p.SerializeToString(), zstd_dict=dicts[0])
    assert z[:4] == MAGIC
    out = bytes([0]) + z[4:]
    assert decode(out, dicts) == p
    return out


def items(which):
    from meshtastic.protobuf import atak_pb2 as A

    def base(cot, uid, callsign, dlat=0.0, dlon=0.0, stale=3600):
        p = A.TAKPacketV2()
        p.cot_type_id = getattr(A, "CotType_" + cot)
        p.how = A.CotHow_h_g_i_g_o
        p.uid, p.callsign, p.stale_seconds = uid, callsign, stale
        p.latitude_i, p.longitude_i = round((LAT + dlat) * 1e7), round((LON + dlon) * 1e7)
        return p

    out = []
    if "alert" in which or "cancel" in which:
        p = base("b_a_o_tbl" if "alert" in which else "b_a_o_can", "SIMB-TEST-9-1-1", "SIMB TEST-Alert", 0.010, 0.012, 10)
        p.how = A.CotHow_m_g
        p.emergency.type = A.EmergencyAlert.Type_Alert911 if "alert" in which else A.EmergencyAlert.Type_Cancel
        p.emergency.authoring_uid = "SIMB-TEST"
        if "cancel" in which:
            p.emergency.cancel_reference_uid = "SIMB-TEST-9-1-1"
        out.append(("cancel" if "cancel" in which else "alert", p))
    if "marker" in which:
        p = base("a_h_G", "SIMB-TEST-MARKER-1", "SIMB TEST hostile", 0.006, -0.008)
        p.marker.kind = A.Marker.Kind_Symbol2525
        out.append(("marker", p))
    if "route" in which:
        p = base("b_m_r", "SIMB-TEST-ROUTE-1", "SIMB TEST route", stale=86400)
        p.route.method, p.route.direction, p.route.prefix = A.Route.Method_Walking, A.Route.Direction_Infil, "CP"
        for i, (a, b) in enumerate([(0.0, 0.0), (0.004, 0.003), (0.008, 0.002), (0.012, 0.006)]):
            link = p.route.links.add()  # deltas are from the event point (TakV2Compressor)
            link.point.lat_delta_i, link.point.lon_delta_i = round(a * 1e7), round(b * 1e7)
            link.callsign, link.uid = "CP%d" % (i + 1), "SIMB-TEST-ROUTE-1-%d" % i
        out.append(("route", p))
    if "shape" in which:
        p = base("u_d_f", "SIMB-TEST-SHAPE-1", "SIMB TEST area", -0.006, 0.004, stale=86400)
        p.shape.kind, p.shape.style, p.shape.stroke_color = A.DrawnShape.Kind_Polygon, A.DrawnShape.StyleMode_StrokeOnly, A.Red
        for a, b in [(0.0, 0.0), (0.0, 0.006), (-0.004, 0.006), (-0.004, 0.0), (0.0, 0.0)]:
            p.shape.vertex_lat_deltas.append(round(a * 1e7))
            p.shape.vertex_lon_deltas.append(round(b * 1e7))
        out.append(("shape", p))
    if "circle" in which:
        p = base("u_d_c_c", "SIMB-TEST-CIRCLE-1", "SIMB TEST circle", -0.010, -0.010, stale=86400)
        p.shape.kind, p.shape.style, p.shape.stroke_color = A.DrawnShape.Kind_Circle, A.DrawnShape.StyleMode_StrokeOnly, A.Yellow
        p.shape.major_cm = p.shape.minor_cm = 30000  # 300 m
        out.append(("circle", p))
    if "casevac" in which:
        p = base("b_r_f_h_c", "SIMB-TEST-CASEVAC-1", "SIMB TEST MED", 0.003, 0.009, stale=86400)
        c = p.casevac
        c.title, c.frequency, c.medline_remarks = "SIMB TEST MED", "TEST 146.520", "TEST ONLY - simulated radio"
        c.urgent_count = c.priority_count = c.litter_patients = c.ambulatory_patients = 1
        c.security, c.hlz_marking, c.us_civilian = A.CasevacReport.Security_PossibleEnemy, A.CasevacReport.HlzMarking_Smoke, 2
        out.append(("casevac", p))
    return out


def connect(port):
    import meshtastic.tcp_interface
    i = meshtastic.tcp_interface.TCPInterface(hostname="localhost", portNumber=port)
    time.sleep(2)
    return i


def main(a):
    if a[0] == "dicts":
        os.makedirs(a[2], exist_ok=True)
        with zipfile.ZipFile(a[1]) as z:
            for n in DICTS:
                open(os.path.join(a[2], n), "wb").write(z.read(n))
        print("extracted", DICTS)
    elif a[0] == "listen":
        from pubsub import pub
        dicts, out = load(a[1]), open(a[3], "a", buffering=1)

        def on_receive(packet, interface):
            d = packet.get("decoded", {})
            port = d.get("portnum")
            if port not in ("ATAK_PLUGIN", "ATAK_PLUGIN_V2", 72, 78):
                return
            raw = d.get("payload") if isinstance(d.get("payload"), (bytes, bytearray)) else b""
            rec = {"t": time.strftime("%H:%M:%S"), "from": packet.get("fromId"), "port": port, "bytes": len(raw),
                   "b64": base64.b64encode(raw).decode()}
            try:
                if port in ("ATAK_PLUGIN_V2", 78):
                    p = decode(raw, dicts)
                else:
                    from meshtastic.protobuf import atak_pb2
                    p = atak_pb2.TAKPacket(); p.ParseFromString(raw)
                if p.HasField("chat") if hasattr(p, "chat") else False:
                    p.ClearField("chat")  # never log message text
                rec["tak"] = str(p).replace("\n", " | ")[:1200]
            except Exception as e:
                rec["err"] = repr(e)[:200]
            out.write(json.dumps(rec) + "\n")

        pub.subscribe(on_receive, "meshtastic.receive")
        connect(int(a[2]))
        while True:
            time.sleep(1)
    elif a[0] == "send":
        if len(a) > 4:  # optional "lat,lon": put the test items there (e.g. inside a map pack the phone has)
            global LAT, LON
            LAT, LON = (float(x) for x in a[4].split(","))
        dicts, i = load(a[1]), connect(int(a[2]))
        for name, p in items(a[3].split(",")):
            w = encode(p, dicts)
            i.sendData(w, portNum=78, wantAck=False)
            print(name, "sent", len(w), "bytes", flush=True)
            time.sleep(4)
        time.sleep(3)
        i.close()
    elif a[0] == "replay":
        i = connect(int(a[1]))
        i.sendData(base64.b64decode(a[2]), portNum=78, wantAck=False)
        time.sleep(3)
        i.close()
        print("replayed")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:] or ["help"])
