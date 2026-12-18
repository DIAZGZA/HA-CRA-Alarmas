"""Experiment to find out what a Fibro (Sur-Gard) sender expects as an answer.

Nobody has published the protocol. What a Bentel ABS-IP sends while nobody answers:

    00 00 ff ff ff   Fibro account (factory value 0000FFFFFF)
    7e               start of the message
    00 36            length, counted from the 7e
    10 30            type?
    00 ... xx xx     counter, in seconds
    80               flag?
    xx xx            checksum: sum of all the bytes from the 7e, leaving out these two
    ...              identification of the sender, in clear

and it repeats it every 1 and 3 seconds: bursts of about 30 seconds and a pause of 63, for
ever, with the counter (seconds since it started trying) always going up. Here every packet
is answered with a candidate, all of them recorded, and anything new the sender does is
marked: a different packet, a long silence, or the counter starting again. The candidate
sent just before is the one to look at. One candidate can also be tried alone.
"""

from __future__ import annotations

import time

PORT = 3061
_COUNTERS = {16, 17, 19, 20}  # bytes that change from one try to the next
SILENCE = 120  # seconds: without answers the sender never stops for more than ~65


def _frame(f: bytes) -> bool:
    return len(f) >= 21 and f[5] == 0x7E and int.from_bytes(f[6:8], "big") == len(f) - 5


def checksum(f: bytes) -> int:
    return (sum(f[5:19]) + sum(f[21:])) & 0xFFFF


def _reply(f: bytes, kind: bytes, flag: int, body: bytes) -> bytes:
    """The header of what came in with another type and flag, with its length and checksum right."""
    out = bytearray(f[:21] + body)
    out[6:8] = (len(out) - 5).to_bytes(2, "big")
    out[8:10] = kind
    out[18] = flag
    out[19:21] = checksum(out).to_bytes(2, "big")
    return bytes(out)


def _candidates():
    kinds = [bytes.fromhex(k) for k in ("1030", "1031", "1130", "9030", "2030", "10b0", "1006", "1000", "1020", "1040")]
    for whole, flags in ((False, (0x80, 0x00, 0x40)), (True, (0x80, 0x00))):
        for flag in flags:
            for kind in kinds:
                name = f"{'entero' if whole else 'cabecera'} {kind.hex(' ')} / {flag:02x}"
                yield name, lambda f, k=kind, g=flag, w=whole: _reply(f, k, g, f[21:] if w else b"")


CANDIDATES = list(_candidates())


def shape(f: bytes) -> bytes:
    """The packet without its counters: equal shapes mean the sender is repeating itself."""
    return bytes(0 if i in _COUNTERS else b for i, b in enumerate(f))


NAMES = [name for name, _ in CANDIDATES]


def _clock(f: bytes) -> int | None:
    return int.from_bytes(f[16:18], "big") if _frame(f) else None


class Tester:
    """Answers each packet with a candidate and remembers what it did."""

    def __init__(self, now=time.monotonic) -> None:
        self._now = now
        self._turn: dict[str, int] = {}
        self._last: dict[str, tuple[bytes, str, float, int | None]] = {}

    def answer(self, ip: str, data: bytes, only: str = "") -> tuple[bytes | None, str, str | None]:
        """Returns the reply, its name, and what the sender did that is new, if anything."""
        now = self._now()
        news = None
        if previous := self._last.get(ip):
            old_shape, name, when, clock = previous
            if name:
                if old_shape != shape(data):
                    news = f"cambio tras {name}"
                elif now - when > SILENCE:
                    news = f"silencio de {now - when:.0f} s tras {name}"
                elif clock is not None and (_clock(data) or 0) < clock:
                    news = f"reinicio tras {name}"
        if not _frame(data):
            self._last[ip] = (shape(data), "", now, None)
            return None, "", news
        if only in NAMES:
            name, build = CANDIDATES[NAMES.index(only)]
        else:
            n = self._turn.get(ip, 0)
            self._turn[ip] = n + 1
            name, build = CANDIDATES[n % len(CANDIDATES)]
        self._last[ip] = (shape(data), name, now, _clock(data))
        return build(data), name, news
