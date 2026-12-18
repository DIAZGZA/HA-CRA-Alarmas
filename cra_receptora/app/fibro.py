"""Fibro (Sur-Gard), as far as it has been worked out from two real Bentel ABS-IP.

Nobody has published the protocol. A message:

     0- 4   Fibro account (factory value 0000FFFFFF)
     5      7e
     6- 7   length, counted from the 7e
     8- 9   type
    10-13   number of the message: goes up by one only when our answer is accepted
    16-17   counter, in seconds
    18      flags: copied in the answer. In an event, 20 changes from one try to the next
    19-20   checksum: sum of all the bytes from the 7e, leaving out these two
    21-58   MAC, version and MAC again as text
    59-74   only in events: Contact ID, 16 digits, with its own check digit

    10 30   greeting, repeated for ever until it gets 10 31
    10 40   seen after some greetings, gets 10 41
    10 32   supervision, gets 10 33
    11 18   event. The answer is NOT known: the panel sends it four times and gives up

The answers known are the header alone with the type plus one. For the events, Tester looks
for the right one: it sends a few forms each time and sees whether the number goes up.
"""

from __future__ import annotations

PORT = 3061
GREETING, EVENT = b"\x10\x30", b"\x11\x18"
KNOWN = (GREETING, b"\x10\x40", b"\x10\x32")
BATCH = 4  # forms tried for each copy of an event
GAP = 0.8  # seconds between them: the panel repeats the event every five
_HEADER = 21
_SENDER = 59
_GIVE_UP = 3  # copies of an event after which a form that used to work is no longer trusted


def checksum(f: bytes) -> int:
    return (sum(f[5:19]) + sum(f[_HEADER:])) & 0xFFFF


def valid(f: bytes) -> bool:
    return (len(f) >= _HEADER and f[5] == 0x7E and int.from_bytes(f[6:8], "big") == len(f) - 5
            and int.from_bytes(f[19:21], "big") == checksum(f))


def account(f: bytes) -> str:
    return f[:5].hex().upper().lstrip("0")


def contact_id(f: bytes) -> tuple[str, str] | None:
    """Event -> (account, "1131 01 015"). None if it is not one, or it arrived damaged."""
    if f[8:10] != EVENT or len(f) != _SENDER + 16:
        return None
    text = f[_SENDER:].decode("ascii", "replace").upper()
    if any(c not in "0123456789ABCDEF" for c in text) or text[4:6] not in ("18", "98"):
        return None
    if sum(int(c, 16) or 10 for c in text) % 15:
        return None
    return text[:4], f"{text[6:10]} {text[10:12]} {text[12:15]}"


def build(f: bytes, kind: bytes, flag: int | None = None, body: bytes = b"") -> bytes:
    """The header of what came in with another type, with its length and checksum right."""
    out = bytearray(f[:_HEADER] + body)
    out[6:8] = (len(out) - 5).to_bytes(2, "big")
    out[8:10] = kind
    if flag is not None:
        out[18] = flag
    out[19:21] = checksum(out).to_bytes(2, "big")
    return bytes(out)


def _forms() -> dict:
    def form(kind: str, flag=None, start=_HEADER, end=_HEADER):
        return lambda f: build(f, bytes.fromhex(kind), flag, f[start:end])

    # 11 19 alone, the obvious one, was tried with a real panel and does not work.
    forms = {
        "11 19 entero": form("1119", end=None), "11 19 con equipo": form("1119", end=_SENDER),
        "11 18": form("1118"), "10 19": form("1019"),
        "10 31": form("1031"), "10 33": form("1033"), "10 41": form("1041"),
        "11 19 con evento": form("1119", start=_SENDER, end=None),
    }
    forms |= {f"11 19 / {flag:02x}": form("1119", flag) for flag in (0x80, 0x00, 0x05, 0x04)}
    forms["11 19 / cambiado"] = lambda f: build(f, b"\x11\x19", f[18] ^ 0x20)
    forms["11 18 entero"] = form("1118", end=None)
    forms |= {f"{k[:2]} {k[2:]}": form(k) for k in (
        "1018", "1218", "1219", "1198", "1199", "9118", "9119", "1106", "1121", "1158", "111a", "1130", "1131", "1100")}
    return forms


FORMS = _forms()


class _Search:
    """What is known about the answer to the events of one panel."""

    def __init__(self) -> None:
        self.pool = list(FORMS)
        self.batch: list[str] = []
        self.number = 0
        self.found = ""
        self.misses = 0
        self.narrow = False

    def judge(self, number: int, kind: bytes) -> str | None:
        """Any later message tells whether the last answers were right. Returns news."""
        batch, self.batch = self.batch, []
        if not batch or kind == GREETING:
            return None
        if number == self.number + 1:
            self.misses = 0
            if self.found:
                return None
            self.pool, self.narrow = batch, True
            if len(batch) == 1:
                self.found = batch[0]
                return f"evento confirmado con «{self.found}»"
            return "evento confirmado con una de estas: " + ", ".join(batch)
        # A supervision may arrive before the whole batch has gone out: it rules nothing out.
        if number == self.number and kind == EVENT:
            if self.found:
                self.misses += 1
                if self.misses < _GIVE_UP:
                    return None
                self.found, self.misses = "", 0
                self.pool = []
            self.pool = [name for name in self.pool if name not in batch]
            if not self.pool:
                self.pool, self.narrow = list(FORMS), False
                return "ninguna respuesta ha servido: se empieza otra vez"
        return None

    def next(self, number: int) -> list[str]:
        self.number = number
        self.batch = [self.found] if self.found else self.pool[:1 if self.narrow else BATCH]
        return self.batch


class Tester:
    def __init__(self) -> None:
        self._kinds: dict[str, set[str]] = {}
        self._search: dict[str, _Search] = {}

    def answer(self, ip: str, f: bytes, stored: bool) -> tuple[list[tuple[str, bytes]], list[str]]:
        """Returns the replies, with their names, and what is new. An event that was not
        stored gets no answer: the panel must know that nobody has seen it."""
        kind = f[8:10] if valid(f) else b""
        news = []
        name = kind.hex(" ") or "desconocido"
        kinds = self._kinds.setdefault(ip, set())
        if name not in kinds:
            kinds.add(name)
            news.append(f"tipo nuevo {name}")
        if not kind:
            return [], news
        if len(self._search) > 50:
            self._search.clear()
        search = self._search.setdefault(ip, _Search())
        number = int.from_bytes(f[10:14], "big")
        if found := search.judge(number, kind):
            news.append(found)
        if kind in KNOWN:
            reply = bytes((kind[0], kind[1] + 1))
            return [(reply.hex(" "), build(f, reply))], news
        if kind == EVENT and stored:
            return [(form, FORMS[form](f)) for form in search.next(number)], news
        return [], news
