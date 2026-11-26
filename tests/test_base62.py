import unittest

from src.base62 import decode, encode


class Base62Tests(unittest.TestCase):
    def test_boundaries_and_round_trip(self):
        self.assertEqual([encode(n) for n in (0, 10, 36, 61, 62)],
                         ["0", "a", "A", "Z", "10"])
        self.assertEqual(decode(encode(62**20 + 7)), 62**20 + 7)

    def test_invalid_inputs(self):
        for value in ("", "한", "A-"):
            with self.assertRaises(ValueError):
                decode(value)
        with self.assertRaises(ValueError):
            encode(-1)
        with self.assertRaises(TypeError):
            encode(True)
