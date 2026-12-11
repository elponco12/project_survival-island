"""Logika crafting langsung maupun melalui antrean FIFO."""

from __future__ import annotations

from models.item import Item
from models.player import Player
from models.recipe import Recipe
from structures.queue import CraftQueue


class CraftingService:
    """Memvalidasi bahan dan menjalankan crafting."""

    def __init__(self, recipes: dict[str, Recipe], items: dict[str, Item]) -> None:
        self.recipes = recipes
        self.items = items

    def get_recipe(self, recipe_id: str) -> Recipe:
        if recipe_id not in self.recipes:
            raise ValueError(f"Resep '{recipe_id}' tidak ditemukan.")
        return self.recipes[recipe_id]

    def format_requirements(self, recipe: Recipe) -> str:
        parts = [
            f"{recipe.requirements[item_id]} {self.items[item_id].name}"
            for item_id in recipe.requirements
        ]
        return " + ".join(parts)

    def format_missing(self, missing: dict[str, int]) -> str:
        return ", ".join(
            f"{quantity} {self.items[item_id].name}" for item_id, quantity in missing.items()
        )

    def check_recipe(self, player: Player, recipe: Recipe) -> tuple[bool, dict[str, int]]:
        return recipe.check_materials(player.inventory)

    def craft_now(self, player: Player, recipe: Recipe) -> dict:
        """Crafting langsung setelah seluruh bahan divalidasi."""
        is_ready, missing = self.check_recipe(player, recipe)
        if not is_ready:
            raise ValueError(
                f"Bahan tidak cukup untuk membuat {recipe.name}. "
                f"Kekurangan: {self.format_missing(missing)}."
            )

        for item_id, quantity in recipe.requirements.items():
            player.remove_item(item_id, quantity)
        player.add_item(recipe.result_item_id, recipe.result_quantity)

        result_item = self.items[recipe.result_item_id]
        return {
            "type": "craft",
            "recipe_id": recipe.recipe_id,
            "recipe_name": recipe.name,
            "result_item_id": recipe.result_item_id,
            "result_name": result_item.name,
            "result_quantity": recipe.result_quantity,
        }

    def enqueue(self, player: Player, recipe: Recipe, queue: CraftQueue) -> dict:
        """Memasukkan permintaan crafting ke Queue setelah validasi bahan."""
        is_ready, missing = self.check_recipe(player, recipe)
        if not is_ready:
            raise ValueError(
                f"Bahan tidak cukup untuk membuat {recipe.name}. "
                f"Kekurangan: {self.format_missing(missing)}."
            )
        request = {
            "recipe_id": recipe.recipe_id,
            "recipe_name": recipe.name,
        }
        queue.enqueue(request)
        return request

    def process_next(self, player: Player, queue: CraftQueue) -> dict:
        """Memproses permintaan terdepan; bahan dicek ulang saat diproses."""
        request = queue.dequeue()  # EmptyStructureError ditangani pemanggil.
        recipe = self.get_recipe(request["recipe_id"])

        is_ready, missing = self.check_recipe(player, recipe)
        if not is_ready:
            return {
                "type": "craft_failed",
                "recipe_id": recipe.recipe_id,
                "recipe_name": recipe.name,
                "missing": missing,
                "message": (
                    f"Crafting {recipe.name} gagal saat diproses. "
                    f"Kekurangan: {self.format_missing(missing)}."
                ),
            }

        result = self.craft_now(player, recipe)
        result["type"] = "craft_queue"
        return result
