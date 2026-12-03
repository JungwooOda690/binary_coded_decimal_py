# binary_coded_decimal_py

Encode and decode decimal digit strings to and from packed and unpacked
Binary Coded Decimal byte representations.

```python
from binary_coded_decimal_py import (
    decode_packed,
    decode_unpacked,
    encode_packed,
    encode_unpacked,
)

encode_unpacked("42")        # b'\x04\x02'
decode_unpacked(b"\x04\x02")  # '42'

encode_packed("1234")        # b'\x12\x34'
decode_packed(b"\x12\x34")    # '1234'
```

## Why this exists

BCD shows up whenever a wire format or file format stores decimal digits
one nibble or one byte at a time: mainframe records, some smart-card
protocols, and plenty of legacy firmware. Converting between those bytes
and ordinary Python strings is a few lines of bit twiddling, but the
edge cases are easy to get subtly wrong. This package makes the two
representations explicit and raises a single exception type for every
malformed input rather than silently producing garbage.

The trade-off is scope. Only the digits `0`-`9` are supported. Packed BCD
dialects that reserve the nibbles `0xA`-`0xF` for a sign (the common
`0xC`/`0xD` convention, for instance) are rejected with `BCDError`. That
keeps the byte layout unambiguous and the round trip exact; callers who
need sign handling can add it on top without having to guess whether a
stray high nibble means a sign or a corrupt byte.

## The awkward edge

Packed BCD stores two digits per byte, so an odd number of digits needs
a padding nibble. This library pads on the left with a zero, and the
padding is not recoverable: `encode_packed("123")` is `b'\x01\x23'`, and
decoding that returns `"123"`, not `"0123"`. The same is true of any
leading zeroes you supply yourself. If you need to preserve a fixed
width, store the width alongside the value.

A related consequence: `decode_packed(b"\x00")` returns the string
`"0"` rather than the empty string, because the byte still carries one
significant digit. `decode_packed(b"")` also returns `"0"`, since an
empty byte sequence has no digits to report and the empty string is not
a valid decimal value here.

## API

All names below are exported from the package root.

- `encode_unpacked(text: str) -> bytes` — one byte per digit, values 0-9.
- `decode_unpacked(data: bytes) -> str` — inverse of the above.
- `encode_packed(text: str) -> bytes` — two digits per byte, high nibble
  first, left-padded with a zero nibble when the digit count is odd.
- `decode_packed(data: bytes) -> str` — inverse of the above, with
  leading zero digits stripped.
- `BCDError` — subclass of `ValueError`, raised for any input that is not
  a string of decimal digits (on encode) or a byte sequence whose nibbles
  are all in 0-9 (on decode).

All four conversion functions accept `bytes`, `bytearray`, and
`memoryview` on the decode side, and `str` on the encode side.
