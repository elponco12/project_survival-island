"""Pengujian Queue manual untuk antrean crafting dan BFS."""

import unittest

from structures.exceptions import EmptyStructureError
from structures.queue import CraftQueue


class TestCraftQueue(unittest.TestCase):
    def setUp(self) -> None:
        self.queue = CraftQueue()

    def test_fifo_order(self) -> None:
        self.queue.enqueue("permintaan-1")
        self.queue.enqueue("permintaan-2")
        self.queue.enqueue("permintaan-3")
        self.assertEqual(self.queue.size(), 3)
        self.assertEqual(self.queue.front_value(), "permintaan-1")
        self.assertEqual(self.queue.dequeue(), "permintaan-1")
        self.assertEqual(self.queue.dequeue(), "permintaan-2")
        self.assertEqual(self.queue.dequeue(), "permintaan-3")
        self.assertTrue(self.queue.is_empty())

    def test_to_list_preserves_order(self) -> None:
        self.queue.enqueue("a")
        self.queue.enqueue("b")
        self.assertEqual(self.queue.to_list(), ["a", "b"])

    def test_dequeue_empty_raises_controlled_error(self) -> None:
        with self.assertRaises(EmptyStructureError):
            self.queue.dequeue()

    def test_front_empty_raises_controlled_error(self) -> None:
        with self.assertRaises(EmptyStructureError):
            self.queue.front_value()

    def test_rear_resets_after_last_dequeue(self) -> None:
        self.queue.enqueue("a")
        self.queue.dequeue()
        self.assertIsNone(self.queue.front)
        self.assertIsNone(self.queue.rear)
        self.queue.enqueue("b")
        self.assertEqual(self.queue.dequeue(), "b")


if __name__ == "__main__":
    unittest.main()
