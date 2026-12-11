"""Pengujian model inventaris dan aturan jumlah item."""

import unittest

from models.inventory import Inventory


class TestInventory(unittest.TestCase):
    def setUp(self) -> None:
        self.inventory = Inventory()

    def test_inventory_starts_empty(self) -> None:
        self.assertTrue(self.inventory.is_empty())
        self.assertEqual(self.inventory.total_quantity(), 0)
        self.assertEqual(self.inventory.display(), [])

    def test_add_item_accumulates_and_keeps_order(self) -> None:
        self.inventory.add_item("kayu", 2)
        self.inventory.add_item("batu", 1)
        self.inventory.add_item("kayu", 3)
        self.assertEqual(self.inventory.get_quantity("kayu"), 5)
        self.assertEqual(self.inventory.get_quantity("batu"), 1)
        self.assertEqual(self.inventory.display(), [("kayu", 5), ("batu", 1)])
        self.assertEqual(self.inventory.total_quantity(), 6)

    def test_remove_item_partial_and_full(self) -> None:
        self.inventory.add_item("kayu", 5)
        self.inventory.remove_item("kayu", 2)
        self.assertEqual(self.inventory.get_quantity("kayu"), 3)
        self.inventory.remove_item("kayu", 3)
        self.assertEqual(self.inventory.get_quantity("kayu"), 0)
        self.assertFalse(self.inventory.has_item("kayu"))
        self.assertTrue(self.inventory.is_empty())

    def test_remove_more_than_owned_raises(self) -> None:
        self.inventory.add_item("batu", 1)
        with self.assertRaises(ValueError):
            self.inventory.remove_item("batu", 2)
        self.assertEqual(self.inventory.get_quantity("batu"), 1)

    def test_invalid_quantities_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.inventory.add_item("kayu", 0)
        with self.assertRaises(ValueError):
            self.inventory.add_item("kayu", -1)
        self.inventory.add_item("kayu", 1)
        with self.assertRaises(ValueError):
            self.inventory.remove_item("kayu", 0)
        with self.assertRaises(ValueError):
            self.inventory.remove_item("kayu", -2)

    def test_has_materials(self) -> None:
        self.inventory.add_item("kayu", 2)
        self.inventory.add_item("batu", 1)
        self.assertTrue(self.inventory.has_materials({"kayu": 2, "batu": 1}))
        self.assertFalse(self.inventory.has_materials({"kayu": 3}))
        self.assertFalse(self.inventory.has_materials({"serat": 1}))


if __name__ == "__main__":
    unittest.main()
