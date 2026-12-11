"""Pengujian Single Linked List riwayat aktivitas."""

import unittest

from structures.linked_list import ActivityHistory


class TestActivityHistory(unittest.TestCase):
    def setUp(self) -> None:
        self.history = ActivityHistory()

    def test_empty_history(self) -> None:
        self.assertTrue(self.history.is_empty())
        self.assertEqual(self.history.size(), 0)
        self.assertEqual(self.history.display_history(), [])

    def test_append_keeps_order_and_size(self) -> None:
        self.history.append_activity("Aktivitas pertama", "10:00:00")
        self.history.append_activity("Aktivitas kedua", "10:00:01")
        self.history.append_activity("Aktivitas ketiga", "10:00:02")

        self.assertEqual(self.history.size(), 3)
        self.assertFalse(self.history.is_empty())
        entries = self.history.display_history()
        self.assertEqual(entries[0]["number"], 1)
        self.assertEqual(entries[0]["activity"], "Aktivitas pertama")
        self.assertEqual(entries[2]["number"], 3)
        self.assertEqual(entries[2]["activity"], "Aktivitas ketiga")

    def test_traverse_follows_next_pointers(self) -> None:
        self.history.append_activity("Satu", "10:00:00")
        self.history.append_activity("Dua", "10:00:01")
        activities = [node.activity for node in self.history.traverse()]
        self.assertEqual(activities, ["Satu", "Dua"])
        self.assertIsNone(self.history.tail.next)

    def test_blank_activity_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.history.append_activity("   ")

    def test_clear_resets_list(self) -> None:
        self.history.append_activity("Satu", "10:00:00")
        self.history.clear()
        self.assertTrue(self.history.is_empty())
        self.assertIsNone(self.history.head)
        self.assertIsNone(self.history.tail)


if __name__ == "__main__":
    unittest.main()
