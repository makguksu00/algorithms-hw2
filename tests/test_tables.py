import unittest

from src.hash_table import HashTable, horner
from src.probing_table import ProbingTable


class TableTests(unittest.TestCase):
    tables = (HashTable, ProbingTable)

    def test_horner(self):
        self.assertEqual([horner(key, 97) for key in ("stop", "spot", "post")],
                         [9, 49, 49])

    def test_collision_and_update(self):
        for table_type in self.tables:
            with self.subTest(table=table_type):
                table = table_type(5, max_load=None)
                table.put("c", 10)
                table.put("h", 20)
                table.put("c", 30)
                self.assertEqual(len(table), 2)
                self.assertEqual(table.load_factor, 0.4)
                self.assertEqual(table.get("c"), 30)
                self.assertIn("h", table)
                self.assertNotIn("m", table)
                self.assertIsNone(table.get("m"))

    def test_resize_keeps_all_keys(self):
        for table_type in self.tables:
            with self.subTest(table=table_type):
                table = table_type(2)
                for index in range(30):
                    table.put(str(index), index)
                self.assertGreater(table.capacity, 2)
                self.assertEqual([table.get(str(i)) for i in range(30)], list(range(30)))

    def test_chain_search_counts_nodes(self):
        table = HashTable(5, max_load=None)
        table.put("c", 10)
        table.put("h", 20)
        self.assertEqual(table.find("h"), (20, 1))
        self.assertEqual(table.find("c"), (10, 2))
        self.assertEqual(table.find("m"), (None, 2))
        self.assertEqual(table.find("d"), (None, 0))

    def test_probe_wraparound_and_full_table(self):
        table = ProbingTable(3, max_load=None)
        for key, value in (("b", 11), ("e", 22)):
            table.put(key, value)
        self.assertEqual(table.find("e"), (22, 2))
        self.assertEqual(table.find("h"), (None, 3))
        table.put("h", 33)
        self.assertEqual(list(table.rows()), [(0, "e", 22), (1, "h", 33), (2, "b", 11)])
        self.assertEqual(table.find("k"), (None, 3))
        table.put("e", 44)
        self.assertEqual(table.get("e"), 44)
        with self.assertRaises(OverflowError):
            table.put("k", 55)

    def test_none_is_still_a_present_key(self):
        for table_type in self.tables:
            with self.subTest(table=table_type):
                table = table_type()
                table.put("key", None)
                self.assertIn("key", table)
                self.assertIsNone(table.get("key"))
