"""Model inventaris pemain menggunakan Dictionary dan Array List."""

from __future__ import annotations


class Inventory:
    """Menyimpan jumlah setiap item berdasarkan item_id (Dictionary)."""

    def __init__(self) -> None:
        self.items: dict[str, int] = {}
        # Array List urutan item agar tampilan inventaris konsisten.
        self.order: list[str] = []

    def add_item(self, item_id: str, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("Jumlah item yang ditambahkan harus lebih dari 0.")
        if item_id not in self.items:
            self.items[item_id] = 0
            self.order.append(item_id)
        self.items[item_id] += quantity

    def remove_item(self, item_id: str, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("Jumlah item yang dikurangi harus lebih dari 0.")
        if self.get_quantity(item_id) < quantity:
            owned = self.get_quantity(item_id)
            raise ValueError(
                f"Item '{item_id}' tidak cukup. Dimiliki {owned}, diminta {quantity}."
            )
        self.items[item_id] -= quantity
        if self.items[item_id] == 0:
            del self.items[item_id]
            self.order.remove(item_id)

    def get_quantity(self, item_id: str) -> int:
        return self.items.get(item_id, 0)

    def has_item(self, item_id: str) -> bool:
        return self.get_quantity(item_id) > 0

    def has_materials(self, requirements: dict[str, int]) -> bool:
        return all(
            self.get_quantity(item_id) >= quantity
            for item_id, quantity in requirements.items()
        )

    def display(self) -> list[tuple[str, int]]:
        """Array List isi inventaris sesuai urutan penambahan."""
        return [
            (item_id, self.items[item_id])
            for item_id in self.order
            if self.items[item_id] > 0
        ]

    def total_quantity(self) -> int:
        return sum(self.items.values())

    def unique_item_count(self) -> int:
        return len(self.items)

    def is_empty(self) -> bool:
        return len(self.items) == 0

    def clear(self) -> None:
        self.items.clear()
        self.order.clear()

    def __repr__(self) -> str:
        return f"Inventory({self.items!r})"
