import unittest

from binary_coded_decimal_py import (
    BCDError,
    decode_packed,
    decode_unpacked,
    encode_packed,
    encode_unpacked,
)


class UnpackedTests(unittest.TestCase):
    def test_round_trip(self):
        for text in ("0", "9", "42", "0000", "1234567890"):
            self.assertEqual(decode_unpacked(encode_unpacked(text)), text)

    def test_byte_layout(self):
        self.assertEqual(encode_unpacked("42"), b"\x04\x02")
        self.assertEqual(encode_unpacked("0"), b"\x00")

    def test_empty(self):
        self.assertEqual(encode_unpacked(""), b"")
        self.assertEqual(decode_unpacked(b""), "")

    def test_non_digit_rejected_on_encode(self):
        for bad in ("12a3", "1 2", "-1", "1.0"):
            with self.assertRaises(BCDError):
                encode_unpacked(bad)

    def test_wrong_type_rejected_on_encode(self):
        with self.assertRaises(BCDError):
            encode_unpacked(123)

    def test_high_byte_rejected_on_decode(self):
        with self.assertRaises(BCDError):
            decode_unpacked(b"\x0a")
        with self.assertRaises(BCDError):
            decode_unpacked(b"\x00\xff")

    def test_wrong_type_rejected_on_decode(self):
        with self.assertRaises(BCDError):
            decode_unpacked("42")

    def test_bytearray_and_memoryview_accepted(self):
        self.assertEqual(decode_unpacked(bytearray(b"\x04\x02")), "42")
        self.assertEqual(decode_unpacked(memoryview(b"\x04\x02")), "42")


class PackedTests(unittest.TestCase):
    def test_even_length_round_trip(self):
        for text in ("12", "1234", "1234567890"):
            self.assertEqual(decode_packed(encode_packed(text)), text)

    def test_byte_layout(self):
        self.assertEqual(encode_packed("1234"), b"\x12\x34")
        self.assertEqual(encode_packed("90"), b"\x90")

    def test_odd_length_is_left_padded(self):
        self.assertEqual(encode_packed("123"), b"\x01\x23")
        self.assertEqual(encode_packed("7"), b"\x07")

    def test_odd_length_round_trip_drops_padding(self):
        # The left padding nibble is not part of the value, so it does not
        # come back. This is the documented behaviour, not a bug.
        self.assertEqual(decode_packed(encode_packed("123")), "123")
        self.assertEqual(decode_packed(encode_packed("7")), "7")

    def test_leading_zeroes_are_not_preserved(self):
        self.assertEqual(decode_packed(encode_packed("0012")), "12")
        self.assertEqual(decode_packed(encode_packed("0")), "0")

    def test_single_zero_byte_decodes_to_zero(self):
        self.assertEqual(decode_packed(b"\x00"), "0")

    def test_empty(self):
        self.assertEqual(encode_packed(""), b"")
        self.assertEqual(decode_packed(b""), "0")

    def test_non_digit_rejected_on_encode(self):
        for bad in ("12a3", "1 2", "-1"):
            with self.assertRaises(BCDError):
                encode_packed(bad)

    def test_wrong_type_rejected_on_encode(self):
        with self.assertRaises(BCDError):
            encode_packed(42)

    def test_bad_nibbles_rejected_on_decode(self):
        with self.assertRaises(BCDError):
            decode_packed(b"\x0a\x12")
        with self.assertRaises(BCDError):
            decode_packed(b"\x1f")

    def test_wrong_type_rejected_on_decode(self):
        with self.assertRaises(BCDError):
            decode_packed("1234")

    def test_bytearray_and_memoryview_accepted(self):
        self.assertEqual(decode_packed(bytearray(b"\x12\x34")), "1234")
        self.assertEqual(decode_packed(memoryview(b"\x12\x34")), "1234")

    def test_bcd_error_is_value_error(self):
        self.assertTrue(issubclass(BCDError, ValueError))


if __name__ == "__main__":
    unittest.main()
