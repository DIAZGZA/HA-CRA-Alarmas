"""Experiment to find out what a Fibro (Sur-Gard) sender expects as an answer.

Nobody has published the protocol. What a Bentel ABS-IP sends while nobody answers:

    00 00 ff ff ff   Fibro account (factory value 0000FFFFFF)
    7e               start of the message
    00 36            length, counted from the 7e
    10 30            type?
    00 ... 00 xx     counter (one byte, the last)
    80 xx xx         flag and a second counter
    ...              identification of the sender, in clear

and it repeats it every 1 and 3 seconds. Here every packet is answered with a different
candidate, all of them recorded, and a change in what the sender does is marked: the
candidate sent just before is the one to look at.
"""

from __future__ import annotations

PORT = 3061
_COUNTERS = {16, 17, 19, 20}  # bytes that change from one try to the next


def _frame(f: bytes) -> bool:
    return len(f) >= 21 and f[5] == 0x7E and int.from_bytes(f[6:8], "big") == len(f) - 5


def _short(f: bytes, kind: bytes | None = None, flag: int | None = None) -> bytes:
    """Only the header of what came in, with its counters."""
    head = bytearray(f[5:21])
    if kind:
        head[3:5] = kind
    if flag is not None:
        head[13] = flag
    head[1:3] = len(head).to_bytes(2, "big")
    return f[:5] + bytes(head)


def _echo(f: bytes, kind: bytes) -> bytes:
    return f[:8] + kind + f[10:]


CANDIDATES = [
    ("eco", lambda f: f),
    ("eco tipo 10 31", lambda f: _echo(f, b"\x10\x31")),
    ("eco tipo 11 30", lambda f: _echo(f, b"\x11\x30")),
    ("eco tipo 90 30", lambda f: _echo(f, b"\x90\x30")),
    ("eco tipo 20 30", lambda f: _echo(f, b"\x20\x30")),
    ("cabecera", lambda f: _short(f)),
    ("cabecera sin 80", lambda f: _short(f, flag=0x00)),
    ("cabecera 40", lambda f: _short(f, flag=0x40)),
    ("cabecera tipo 10 31", lambda f: _short(f, kind=b"\x10\x31")),
    ("ACK 06", lambda f: b"\x06"),
    ("abonado + 06", lambda f: f[:5] + b"\x06"),
]


def shape(f: bytes) -> bytes:
    """The packet without its counters: equal shapes mean the sender is repeating itself."""
    return bytes(0 if i in _COUNTERS else b for i, b in enumerate(f))


class Tester:
    """Answers each packet with the next candidate and remembers what it did."""

    def __init__(self) -> None:
        self._turn: dict[str, int] = {}
        self._last: dict[str, tuple[bytes, str]] = {}

    def answer(self, ip: str, data: bytes) -> tuple[bytes | None, str, str | None]:
        """Returns the reply, its name, and, when the sender changed, the candidate sent before."""
        previous = self._last.get(ip)
        changed = previous[1] if previous and previous[0] != shape(data) else None
        if not _frame(data):
            self._last[ip] = (shape(data), "")
            return None, "", changed
        n = self._turn.get(ip, 0)
        self._turn[ip] = n + 1
        name, build = CANDIDATES[n % len(CANDIDATES)]
        self._last[ip] = (shape(data), name)
        return build(data), name, changed
