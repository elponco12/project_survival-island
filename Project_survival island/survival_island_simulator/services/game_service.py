"""Integrasi seluruh modul simulasi dan aturan alur permainan."""

from __future__ import annotations

from data import seed_data
from models.area import Area
from models.item import Item
from models.player import Player
from models.recipe import Recipe
from services.crafting_service import CraftingService
from services.exploration_service import ExplorationService
from services.inventory_service import InventoryService
from structures.graph import IslandGraph
from structures.linked_list import ActivityHistory
from structures.queue import CraftQueue
from structures.stack import ActionStack


class GameService:
    """Menyatukan player, graph, item, resep, riwayat, undo, dan antrean."""

    def __init__(self, player_name: str = seed_data.PLAYER_NAME) -> None:
        self.items: dict[str, Item] = seed_data.create_items()
        self.areas: dict[str, Area] = seed_data.create_areas()
        self.recipes: list[Recipe] = seed_data.create_recipes()
        self.recipes_by_id: dict[str, Recipe] = {
            recipe.recipe_id: recipe for recipe in self.recipes
        }

        self.graph = IslandGraph()
        for area_id in self.areas:
            self.graph.add_area(area_id)
        for area_a, area_b in seed_data.AREA_CONNECTIONS:
            self.graph.add_path(area_a, area_b)

        self.player = Player(player_name, seed_data.INITIAL_LOCATION)
        self.history = ActivityHistory()
        self.undo_stack = ActionStack()
        self.craft_queue = CraftQueue()
        self.visited_areas: set[str] = set(self.player.visited_areas)
        self.found_items: set[str] = set()
        self.crafted_items: set[str] = set()

        self.inventory_service = InventoryService()
        self.exploration_service = ExplorationService(self.graph, self.areas, self.player)
        self.crafting_service = CraftingService(self.recipes_by_id, self.items)

    # ------------------------------------------------------------------
    # Helper nama
    # ------------------------------------------------------------------
    def area_name(self, area_id: str) -> str:
        return self.areas[area_id].name

    def item_name(self, item_id: str) -> str:
        return self.items[item_id].name

    def current_area(self) -> Area:
        return self.areas[self.player.current_area]

    def recipe_requirements_text(self, recipe: Recipe) -> str:
        return self.crafting_service.format_requirements(recipe)

    # ------------------------------------------------------------------
    # Eksplorasi
    # ------------------------------------------------------------------
    def neighbors(self) -> list[Area]:
        return self.exploration_service.neighbors()

    def move(self, target_area_id: str) -> Area:
        previous = self.current_area().name
        area = self.exploration_service.move(target_area_id)
        self.visited_areas.add(area.area_id)
        self.history.append_activity(f"Berpindah dari {previous} ke {area.name}.")
        return area

    def reachable_areas(self) -> list[Area]:
        return self.exploration_service.reachable_areas()

    def bfs_order(self) -> list[Area]:
        return self.exploration_service.bfs_order()

    # ------------------------------------------------------------------
    # Pengumpulan & inventaris
    # ------------------------------------------------------------------
    def collect(self, item_id: str, quantity: int) -> dict:
        area = self.current_area()
        record = self.inventory_service.collect(self.player, area, item_id, quantity)
        item_name = self.item_name(item_id)
        self.found_items.add(item_id)
        self.undo_stack.push(
            {
                **record,
                "item_name": item_name,
                "area_name": area.name,
            }
        )
        self.history.append_activity(
            f"Mengumpulkan {quantity} {item_name} di {area.name}."
        )
        return record

    def inventory_display(self) -> list[tuple[str, str, int]]:
        return [
            (item_id, self.item_name(item_id), quantity)
            for item_id, quantity in self.player.inventory.display()
        ]

    # ------------------------------------------------------------------
    # Crafting
    # ------------------------------------------------------------------
    def craft(self, recipe_id: str) -> dict:
        recipe = self.crafting_service.get_recipe(recipe_id)
        result = self.crafting_service.craft_now(self.player, recipe)
        self.crafted_items.add(recipe.result_item_id)
        self.found_items.add(recipe.result_item_id)
        self.history.append_activity(
            f"Membuat {result['result_quantity']} {result['result_name']} "
            f"melalui resep {recipe.name}."
        )
        return result

    def enqueue_craft(self, recipe_id: str) -> dict:
        recipe = self.crafting_service.get_recipe(recipe_id)
        request = self.crafting_service.enqueue(self.player, recipe, self.craft_queue)
        self.history.append_activity(
            f"Menambahkan permintaan {recipe.name} ke antrean crafting "
            f"(posisi {self.craft_queue.size()})."
        )
        return request

    def queue_display(self) -> list[dict]:
        return [
            {"number": index, **request}
            for index, request in enumerate(self.craft_queue.to_list(), start=1)
        ]

    def process_next_craft(self) -> dict:
        result = self.crafting_service.process_next(self.player, self.craft_queue)
        if result["type"] == "craft_failed":
            self.history.append_activity(result["message"])
        else:
            self.crafted_items.add(result["result_item_id"])
            self.found_items.add(result["result_item_id"])
            self.history.append_activity(
                f"Memproses antrean: membuat {result['result_quantity']} "
                f"{result['result_name']} melalui resep {result['recipe_name']}."
            )
        return result

    # ------------------------------------------------------------------
    # Riwayat & undo
    # ------------------------------------------------------------------
    def history_display(self) -> list[dict]:
        return self.history.display_history()

    def undo_preview(self) -> dict | None:
        if self.undo_stack.is_empty():
            return None
        return self.undo_stack.peek()

    def undo(self) -> dict:
        """Membatalkan pengumpulan terakhir jika masih aman."""
        if self.undo_stack.is_empty():
            return {
                "success": False,
                "message": "Tidak ada tindakan yang dapat dibatalkan (Stack undo kosong).",
            }

        action = self.undo_stack.pop()
        area = self.areas[action["area_id"]]
        item_id = action["item_id"]
        quantity = action["quantity"]
        item_name = self.item_name(item_id)

        if self.player.inventory.get_quantity(item_id) < quantity:
            self.history.append_activity(
                f"Undo pengumpulan {quantity} {item_name} di {area.name} ditolak "
                "karena item sudah digunakan untuk crafting."
            )
            return {
                "success": False,
                "message": (
                    f"Undo ditolak: {quantity} {item_name} yang dikumpulkan di "
                    f"{area.name} sudah digunakan atau tidak lagi mencukupi di "
                    "inventaris. Tindakan ini tidak dapat dibatalkan."
                ),
            }

        self.player.remove_item(item_id, quantity)
        area.add_resource(item_id, quantity)
        self.history.append_activity(
            f"Membatalkan pengumpulan {quantity} {item_name} di {area.name}."
        )
        return {
            "success": True,
            "message": (
                f"Undo berhasil: {quantity} {item_name} dikembalikan ke {area.name}."
            ),
        }

    # ------------------------------------------------------------------
    # Status & tujuan
    # ------------------------------------------------------------------
    def visited_display(self) -> list[str]:
        return [self.area_name(area_id) for area_id in self.areas if area_id in self.visited_areas]

    def goal_progress(self) -> dict:
        total_areas = len(self.areas)
        visited = len(self.visited_areas)
        crafted = len(self.crafted_items) > 0
        return {
            "total_areas": total_areas,
            "visited_areas": visited,
            "all_areas_visited": visited >= total_areas,
            "has_crafted": crafted,
            "completed": visited >= total_areas and crafted,
        }

    def goal_completed(self) -> bool:
        return self.goal_progress()["completed"]


def create_game(player_name: str = seed_data.PLAYER_NAME) -> GameService:
    """Factory sederhana agar main.py dan pengujian memakai alur yang sama."""
    return GameService(player_name)
