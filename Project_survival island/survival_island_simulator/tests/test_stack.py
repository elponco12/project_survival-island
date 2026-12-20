"""Pengujian Stack manual untuk undo."""

import unittest

from structures.exceptions import EmptyStructureError
from structures.stack import ActionStack


class TestActionStack(unittest.TestCase):
    def setUp(self) -> None:
        self.stack = ActionStack()

    def test_push_and_lifo_pop(self) -> None:
        self.stack.push("pertama")
        self.stack.push("kedua")
        self.stack.push("ketiga")
        self.assertEqual(self.stack.size(), 3)
        self.assertEqual(self.stack.pop(), "ketiga")
        self.assertEqual(self.stack.pop(), "kedua")
        self.assertEqual(self.stack.pop(), "pertama")
        self.assertTrue(self.stack.is_empty())

    def test_peek_does_not_remove(self) -> None:
        self.stack.push({"item": "kayu", "jumlah": 2})
        self.assertEqual(self.stack.peek()["item"], "kayu")
        self.assertEqual(self.stack.size(), 1)

    def test_pop_empty_raises_controlled_error(self) -> None:
        with self.assertRaises(EmptyStructureError):
            self.stack.pop()

    def test_peek_empty_raises_controlled_error(self) -> None:
        with self.assertRaises(EmptyStructureError):
            self.stack.peek()

    def test_clear(self) -> None:
        self.stack.push("a")
        self.stack.clear()
        self.assertTrue(self.stack.is_empty())
        self.assertEqual(self.stack.size(), 0)


if __name__ == "__main__":
    unittest.main()
