"""Bounded synthetic checks, including the pre-encode strictness regression."""

import contextlib
import io
import unittest
from unittest.mock import patch

import msgspec

import envelope


class EnvelopeTests(unittest.TestCase):
    def assert_invalid(self, result):
        self.assertEqual(result, {"error": "INVALID_PAYLOAD"})

    def test_known_binary_and_repeatability(self):
        # Independent fixed wire fixture: map(2), id='a', count=2.
        expected = bytes.fromhex("82a26964a161a5636f756e7402")
        raw = {"id": "a", "count": 2}
        for _ in range(10):
            self.assertEqual(envelope.encode_event(raw), expected)
            self.assertEqual(envelope.decode_event(expected), raw)
            self.assertEqual(envelope.round_trip(raw), raw)
        self.assertEqual(envelope.encode_event(dict(reversed(list(raw.items())))), expected)

    def test_valid_boundaries(self):
        for identifier in ("a", "x" * 20, "\x00", "\x7f"):
            for count in (0, 1, 999, 1000):
                with self.subTest(identifier=identifier, count=count):
                    raw = {"id": identifier, "count": count}
                    self.assertEqual(envelope.round_trip(raw), raw)

    def test_invalid_raw_shapes(self):
        for raw in (None, [], (), "a", {}, {"id": "a"}, {"count": 2},
                    {"id": "a", "count": 2, "extra": "secret"},
                    {1: "a", "count": 2}):
            with self.subTest(raw=raw):
                self.assert_invalid(envelope.round_trip(raw))

    def test_invalid_raw_values(self):
        for identifier in ("", "x" * 21, "é", "😀", b"a", 1, None, True):
            self.assert_invalid(envelope.round_trip({"id": identifier, "count": 2}))
        for count in (-1, 1001, 2.0, "2", None, [], 2**80):
            self.assert_invalid(envelope.round_trip({"id": "a", "count": count}))

    def test_bool_rejected_before_encode(self):
        # what_bug_this_catches: bool is an int subclass; typed decode alone
        # would hide a missing pre-encode strict integer check.
        for count in (True, False):
            with patch.object(envelope.msgspec.msgpack, "encode") as encoder:
                self.assert_invalid(envelope.encode_event({"id": "a", "count": count}))
                encoder.assert_not_called()

    def test_bad_binary_has_fixed_error_and_no_output(self):
        payload = envelope.encode_event({"id": "private-marker", "count": 2})
        bad = [b"", b"\xc1", payload + b"\x00"]
        bad.extend(payload[:end] for end in range(1, len(payload)))
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            for value in bad:
                self.assert_invalid(envelope.decode_event(value))
        self.assertEqual(output.getvalue(), "")

    def test_typed_decode_and_post_decode_bounds(self):
        for raw in ({"id": "a", "count": "2"}, {"id": 1, "count": 2},
                    {"id": "a", "count": True}, {"id": "a", "count": 2.0},
                    {"id": "a", "count": 2, "extra": "private-marker"},
                    {"id": "a"}, {"count": 2}, {}, [], None,
                    {"id": "", "count": 2}, {"id": "é", "count": 2},
                    {"id": "x" * 21, "count": 2}, {"id": "a", "count": -1},
                    {"id": "a", "count": 1001}):
            with self.subTest(raw=raw):
                self.assert_invalid(envelope.decode_event(msgspec.msgpack.encode(raw)))
        self.assertTrue(envelope.Event.__struct_config__.forbid_unknown_fields)

    def test_nonbytes_payloads(self):
        for value in (None, "", {}, bytearray(), memoryview(b""), 2):
            self.assert_invalid(envelope.decode_event(value))


if __name__ == "__main__":
    unittest.main()
