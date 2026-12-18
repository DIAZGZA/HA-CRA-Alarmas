"""Experiment to find out what a Fibro (Sur-Gard) sender expects as an answer.

Nobody has published the protocol. What is known, from two real Bentel ABS-IP:

    00 00 ff ff ff   Fibro account (factory value 0000FFFFFF)
    7e               start of the message
    00 36            length, counted from the 7e
    10 30            type
    00 00 00 nn 00 00  nn: 0 in the greeting, 1 in the next message
    xx xx            counter, in seconds
    80               80 in the greeting, 05 in the next message
    xx xx            checksum: sum of all the bytes from the 7e, leaving out these two
    ...              MAC, version and MAC again as text

The greeting (10 30) is repeated for ever until it gets 10 31: the same header, without the
rest. Then the sender goes on with 10 40. So the rule tried here is "type plus one". When a
message other than the greeting is repeated, other forms of the same answer are tried.
Everything is recorded. This does not understand events: nothing here protects anybody.
"""

from __future__ import annotations

import time

PORT = 3061
_COUNTERS = {16, 17, 19, 20}  # bytes that change from one try to the next
GREETING = b"\x10\x30"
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


# Answers to a message whose answer is not known yet, in this order.
VARIANTS = [("cabecera", False, None), ("cabecera 80", False, 0x80), ("entero", True, None)]


def _next(f: bytes, variant: int) -> tuple[bytes, str]:
    """Type plus one. The variant only matters after the greeting."""
    name, whole, flag = VARIANTS[variant % len(VARIANTS)]
    kind = bytes((f[8], f[9] | 1))
    return _reply(f, kind, f[18] if flag is None else flag, f[21:] if whole else b""), f"auto {kind.hex(' ')} {name}"


class Tester:
    """Answers each packet and remembers what it did."""

    def __init__(self, now=time.monotonic) -> None:
        self._now = now
        self._last: dict[str, tuple[str, float, int | None]] = {}
        self._kinds: dict[str, set[str]] = {}
        self._tries: dict[str, tuple[bytes, int]] = {}

    def answer(self, ip: str, data: bytes, only: str = "") -> tuple[bytes | None, str, str | None]:
        """Returns the reply, its name, and what the sender did that is new, if anything."""
        now, good = self._now(), _frame(data)
        kind = data[8:10].hex(" ") if good else "desconocido"
        news = None
        kinds = self._kinds.setdefault(ip, set())
        if previous := self._last.get(ip):
            name, when, clock = previous
            after = f" tras {name}" if name else ""
            if kind not in kinds:
                news = f"tipo nuevo {kind}{after}"
            elif now - when > SILENCE:
                news = f"silencio de {now - when:.0f} s{after}"
            elif good and clock is not None and _clock(data) < clock:
                news = f"reinicio{after}"
        kinds.add(kind)
        if not good or data[9] & 1:  # not a question: an answer to it could start a loop
            self._last[ip] = ("", now, _clock(data))
            return None, "", news
        if only in NAMES:
            reply, name = CANDIDATES[NAMES.index(only)][1](data), only
        else:
            seen, n = self._tries.get(ip, (b"", -1))
            n = n + 1 if seen == shape(data) and data[8:10] != GREETING else 0
            self._tries[ip] = (shape(data), n)
            reply, name = _next(data, n)
        self._last[ip] = (name, now, _clock(data))
        return reply, name, news
