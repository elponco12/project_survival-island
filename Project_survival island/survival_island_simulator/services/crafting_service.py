"""Logika crafting langsung maupun melalui antrean FIFO."""

from __future__ import annotations

from collections.abc import Callable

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
        text = " + ".join(parts)
        if recipe.required_tools:
            tools = ", ".join(self.items[tool_id].name for tool_id in recipe.required_tools)
            text += f" [alat: {tools}]"
        return text

    def format_missing(self, missing: dict[str, int]) -> str:
        return ", ".join(
            f"{quantity} {self.items[item_id].name}" for item_id, quantity in missing.items()
        )

    def format_missing_tools(self, missing_tools: list[str]) -> str:
        return ", ".join(self.items[tool_id].name for tool_id in missing_tools)

    def check_recipe(self, player: Player, recipe: Recipe) -> tuple[bool, dict[str, int]]:
        return recipe.check_materials(player.inventory)

    def _validate_recipe(self, player: Player, recipe: Recipe) -> None:
        is_ready, missing = self.check_recipe(player, recipe)
        if not is_ready:
            raise ValueError(
                f"Bahan tidak cukup untuk membuat {recipe.name}. "
                f"Kekurangan: {self.format_missing(missing)}."
            )
        missing_tools = recipe.missing_tools(player.inventory)
        if missing_tools:
            raise ValueError(
                f"Alat tidak lengkap untuk membuat {recipe.name}. "
                f"Diperlukan: {self.format_missing_tools(missing_tools)}."
            )

    def craft_now(self, player: Player, recipe: Recipe) -> dict:
        """Crafting langsung setelah seluruh bahan dan alat divalidasi."""
        self._validate_recipe(player, recipe)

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
        """Memasukkan permintaan crafting ke Queue setelah validasi bahan dan alat."""
        self._validate_recipe(player, recipe)
        request = {
            "recipe_id": recipe.recipe_id,
            "recipe_name": recipe.name,
        }
        queue.enqueue(request)
        return request

    def process_next(
        self,
        player: Player,
        queue: CraftQueue,
        location_check: Callable[[Recipe], str | None] | None = None,
    ) -> dict:
        """Memproses permintaan terdepan; bahan, alat, dan lokasi dicek ulang."""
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
        missing_tools = recipe.missing_tools(player.inventory)
        if missing_tools:
            return {
                "type": "craft_failed",
                "recipe_id": recipe.recipe_id,
                "recipe_name": recipe.name,
                "missing": {},
                "missing_tools": missing_tools,
                "message": (
                    f"Crafting {recipe.name} gagal saat diproses. "
                    f"Alat yang diperlukan tidak tersedia: "
                    f"{self.format_missing_tools(missing_tools)}."
                ),
            }
        if location_check is not None:
            location_error = location_check(recipe)
            if location_error:
                return {
                    "type": "craft_failed",
                    "recipe_id": recipe.recipe_id,
                    "recipe_name": recipe.name,
                    "missing": {},
                    "message": (
                        f"Crafting {recipe.name} gagal saat diproses. {location_error}"
                    ),
                }

        result = self.craft_now(player, recipe)
        result["type"] = "craft_queue"
        return result
