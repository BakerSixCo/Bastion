---
id: one-message-1
lane: A
status: done  # blessed 12-10 (Claude): merged 0bdd26d6 with gps-off-1 and harden-1; JVM 546/0 failures on PC
order: 1
branch: chatgpt/one-message-1
updated: 2026-12-10 06:10
---

# one-message-1: enforce one whole message per radio answer in code (Claude 11-30)

CLAUDE.md (owner 11-28): one whole message per answer, never truncated, never split; a NAV route is its own standalone
message after the position. `MeshAutoResponder.MAX_PARTS` is still 4 and `cardReply` calls `MeshBridge.split(body,
MAX_PARTS, ::prefix)`, so a card whose radio text does not fit would go out in up to four parts. `build.pl` should stop
such a card at build time, but the phone must also refuse it. Make a card reply exactly one message or the fixed
"Not available by radio: <title>…" notice; check the NAV paths (`routePackets`, `splitForNavigation`) send the position
and the route as one message each; JVM tests for a card radio body one byte over the limit and for a long route. Simulated
radio check as in `mesh-reply-1`.

(Moved from `lane-a-queue.md` on 2026-12-05; this file is the spec now.)
