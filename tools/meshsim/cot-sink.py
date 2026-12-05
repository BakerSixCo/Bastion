"""Plain-TCP CoT endpoint for the TEST emulator's ATAK: shows exactly what ATAK sends, and can hand ATAK one CoT file
the way a TAK server would. Measurement only; never logs chat text, and keeps full XML only for the types you name.

Why: on the emulator ATAK's UDP outputs fail and ATAK cannot reach 10.0.2.2, but it does reach its own loopback.

    adb reverse tcp:18087 tcp:18087
    ATAK > Settings > Network Preferences > TAK Servers > Add: address 127.0.0.1, Advanced > TCP, port 18087
    python -I cot-sink.py 18087 sink.log b-r-f-h-c            # log every event's type; full XML for b-r-f-h-c
    python -I cot-sink.py 18087 sink.log b-r-f-h-c item.xml   # also send item.xml to ATAK when it connects

Remove the server in ATAK and run `adb reverse --remove tcp:18087` afterwards.
"""
import re
import socket
import sys
import threading
import time

port, log, keep = int(sys.argv[1]), sys.argv[2], set(sys.argv[3].split(","))
push = open(sys.argv[4], encoding="utf-8").read() if len(sys.argv) > 4 else None
if push:
    push = re.sub(r"^<\?xml[^>]*\?>", "", push.replace("\n", "")).strip()
out = open(log, "a", encoding="utf-8", buffering=1)


def serve(conn):
    if push:
        time.sleep(3)
        conn.sendall(push.encode("utf-8"))
        out.write("%s sent %d bytes\n" % (time.strftime("%H:%M:%S"), len(push)))
    buf = ""
    while True:
        data = conn.recv(65536)
        if not data:
            return
        buf += data.decode("utf-8", "replace")
        while "</event>" in buf:
            ev, buf = buf.split("</event>", 1)
            ev = ev[ev.find("<event"):] + "</event>"
            m = re.search(r"type=['\"]([^'\"]+)", ev)
            t = m.group(1) if m else "?"
            out.write("%s %s %d bytes\n" % (time.strftime("%H:%M:%S"), t, len(ev)))
            if t in keep and t != "b-t-f":
                out.write(ev + "\n")


s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", port))
s.listen(4)
out.write("listening %d\n" % port)
while True:
    c, _ = s.accept()
    out.write("connected\n")
    threading.Thread(target=serve, args=(c,), daemon=True).start()
