"""Binary Coded Decimal encoding and decoding.

Two representations are supported:

``unpacked``
    One byte per decimal digit, holding the value 0..9. This is the
    representation used by many mainframe and COBOL systems, and it is
    the easiest to inspect by hand.

``packed``
    Two decimal digits per byte, high nibble first. An odd number of
    digits is padded on the left with a zero nibble so that the byte
    count is always even. This means ``encode_packed("123")`` produces
    ``b"\x01\x23"`` and decoding it returns ``"123"``: leading zeroes
    introduced by padding are not preserved, because they are not part
    of the value.

Only the decimal digits ``0``-``9`` are representable. Every function
raises :class:`BCDError` for anything else, including the sign nibbles
(``0xA``-``0xF``) that some packed BCD dialects use. Sign handling is
deliberately out of scope: keeping the byte layout unambiguous matters
more here than supporting every historical dialect.
"""

__all__ = [
    "BCDError",
    "decode_packed",
    "decode_unpacked",
    "encode_packed",
    "encode_unpacked",
]


class BCDError(ValueError):
    """Raised when a value cannot be represented as BCD.

    Subclasses :class:`ValueError` so callers that only care about bad
    input can catch the built-in exception.
    """


_DIGITS = "0123456789"


def _check_digits(text):
    """Return *text* if every character is a decimal digit.

    The check is done once up front so the encoding loops can assume
    valid input and stay branch-free.
    """
    if not isinstance(text, str):
        raise BCDError("expected a str of decimal digits, got %r" % (type(text).__name__,))
    for ch in text:
        if ch not in _DIGITS:
            raise BCDError("not a decimal digit: %r" % (ch,))
    return text


def encode_unpacked(text):
    """Encode a string of decimal digits as unpacked BCD.

    Each digit becomes one byte whose value is 0..9.

    >>> encode_unpacked("42")
    b'\x04\x02'
    """
    _check_digits(text)
    return bytes(ord(ch) - 48 for ch in text)


def decode_unpacked(data):
    """Decode unpacked BCD bytes back into a string of decimal digits.

    >>> decode_unpacked(b'\x04\x02')
    '42'
    """
    if isinstance(data, (bytearray, memoryview)):
        data = bytes(data)
    if not isinstance(data, bytes):
        raise BCDError("expected bytes, got %r" % (type(data).__name__,))
    out = []
    for byte in data:
        if byte > 9:
            raise BCDError("byte 0x%02x is not an unpacked BCD digit" % byte)
        out.append(_DIGITS[byte])
    return "".join(out)


def encode_packed(text):
    """Encode a string of decimal digits as packed BCD.

    Two digits per byte, high nibble first. An odd-length input is
    padded with a leading zero nibble; the padding is not recoverable
    on decode, so ``decode_packed(encode_packed(s))`` equals *s* only
    when *s* has no leading zeroes.

    >>> encode_packed("1234")
    b'\x12\x34'
    >>> encode_packed("123")
    b'\x01\x23'
    """
    _check_digits(text)
    if len(text) % 2:
        text = "0" + text
    out = bytearray(len(text) // 2)
    for i in range(0, len(text), 2):
        high = ord(text[i]) - 48
        low = ord(text[i + 1]) - 48
        out[i // 2] = (high << 4) | low
    return bytes(out)


def decode_packed(data):
    """Decode packed BCD bytes back into a string of decimal digits.

    Leading zero nibbles are dropped, so a value that was padded on
    encode comes back without the padding. A single zero byte decodes
    to ``"0"`` rather than the empty string, because the byte carries
    one significant digit.

    >>> decode_packed(b'\x12\x34')
    '1234'
    >>> decode_packed(b'\x01\x23')
    '123'
    """
    if isinstance(data, (bytearray, memoryview)):
        data = bytes(data)
    if not isinstance(data, bytes):
        raise BCDError("expected bytes, got %r" % (type(data).__name__,))
    digits = []
    for byte in data:
        high = byte >> 4
        low = byte & 0x0F
        if high > 9:
            raise BCDError("high nibble 0x%x is not a decimal digit in byte 0x%02x" % (high, byte))
        if low > 9:
            raise BCDError("low nibble 0x%x is not a decimal digit in byte 0x%02x" % (low, byte))
        digits.append(_DIGITS[high])
        digits.append(_DIGITS[low])
    # Strip the padding zeroes that an odd-length input would have added.
    # Doing this here rather than in encode_packed keeps the byte layout
    # predictable for callers that inspect the raw bytes.
    trimmed = "".join(digits).lstrip("0")
    return trimmed if trimmed else "0"
