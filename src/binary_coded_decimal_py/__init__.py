"""Packed and unpacked Binary Coded Decimal conversion.

See :mod:`binary_coded_decimal_py.core` for the implementation and the
README for the representation choices this package makes.
"""

from .core import (
    BCDError,
    decode_packed,
    decode_unpacked,
    encode_packed,
    encode_unpacked,
)

__all__ = [
    "BCDError",
    "decode_packed",
    "decode_unpacked",
    "encode_packed",
    "encode_unpacked",
]
