"""Model resep crafting."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .inventory import Inventory


class Recipe:
    """Resep dengan kebutuhan bahan dan item hasil crafting."""

    def __init__(
        self,
        recipe_id: str,
        name: str,
        requirements: dict[str, int],
        result_item_id: str,
        result_quantity: int = 1,
    ) -> None:
        if not recipe_id or not name:
            raise ValueError("ID dan nama resep tidak boleh kosong.")
        if not requirements:
            raise ValueError("Resep harus memiliki minimal satu bahan.")
        if any(quantity <= 0 for quantity in requirements.values()):
            raise ValueError("Jumlah bahan pada resep harus lebih dari 0.")
        if result_quantity <= 0:
            raise ValueError("Jumlah hasil crafting harus lebih dari 0.")
        self.recipe_id = recipe_id
        self.name = name
        self.requirements: dict[str, int] = dict(requirements)
        self.result_item_id = result_item_id
        self.result_quantity = result_quantity

    def check_materials(self, inventory: "Inventory") -> tuple[bool, dict[str, int]]:
        """Mengembalikan status kecukupan bahan dan daftar kekurangan."""
        missing: dict[str, int] = {}
        for item_id, required in self.requirements.items():
            owned = inventory.get_quantity(item_id)
            if owned < required:
                missing[item_id] = required - owned
        return (len(missing) == 0, missing)

    def get_detail(self) -> dict:
        return {
            "recipe_id": self.recipe_id,
            "name": self.name,
            "requirements": dict(self.requirements),
            "result_item_id": self.result_item_id,
            "result_quantity": self.result_quantity,
        }

    def __repr__(self) -> str:
        return f"Recipe({self.recipe_id!r}, {self.name!r})"
