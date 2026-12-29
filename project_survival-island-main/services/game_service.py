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
        self.crafted_items: set[str] = set()
        # Daftar bangunan yang sudah ditempatkan pada setiap area.
        self.buildings: dict[str, list[str]] = {area_id: [] for area_id in self.areas}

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
    def move(self, target_area_id: str) -> Area:
        previous = self.current_area().name
        area = self.exploration_service.move(target_area_id)
        self.visited_areas.add(area.area_id)
        self.history.append_activity(f"Berpindah dari {previous} ke {area.name}.")
        # Setiap perjalanan memberi waktu bagi alam pulau untuk memulihkan sumber daya.
        self._respawn_resources()
        return area

    # ------------------------------------------------------------------
    # Respawn sumber daya
    # ------------------------------------------------------------------
    def _respawn_resources(self) -> dict[str, dict[str, int]]:
        restored: dict[str, dict[str, int]] = {}
        for area_id, area in self.areas.items():
            gained = area.respawn(
                seed_data.RESPAWN_FRACTION, seed_data.RESPAWN_MINIMUM
            )
            if gained:
                restored[area_id] = gained
        return restored

    def rest(self) -> dict[str, dict[str, int]]:
        """Beristirahat sejenak agar sumber daya pulau respawn kembali."""
        restored = self._respawn_resources()
        if restored:
            self.history.append_activity(
                "Beristirahat dan membiarkan sumber daya pulau pulih kembali."
            )
        else:
            self.history.append_activity(
                "Beristirahat, tetapi seluruh sumber daya pulau masih penuh."
            )
        return restored

    def respawn_summary(self, restored: dict[str, dict[str, int]]) -> str:
        """Ringkasan hasil respawn beserta jumlah terkini dan kapasitas maksimum."""
        parts: list[str] = []
        for area_id, items in restored.items():
            area = self.areas[area_id]
            detail = ", ".join(
                f"{self.item_name(item_id)} +{quantity} "
                f"({area.available(item_id)}/{area.max_available(item_id)})"
                for item_id, quantity in items.items()
            )
            parts.append(f"{self.area_name(area_id)}: {detail}")
        return "; ".join(parts)

    def reachable_areas(self) -> list[Area]:
        return self.exploration_service.reachable_areas()

    def locked_areas(self) -> list[Area]:
        return self.exploration_service.locked_areas()

    def prerequisite_text(self, area_id: str) -> str:
        return self.exploration_service.prerequisite_text(area_id)

    def bfs_order(self) -> list[Area]:
        return self.exploration_service.bfs_order()

    def path_to(self, target_area_id: str) -> list[Area]:
        return self.exploration_service.path_to(target_area_id)

    def travel(self, target_area_id: str) -> Area:
        """Bepergian langsung ke area tujuan.

        Area tujuan harus terbuka dan terhubung langsung dengan lokasi saat
        ini. Perjalanan tidak boleh melewati area perantara, meskipun area
        tersebut sudah pernah dikunjungi; pemain harus berpindah tahap demi
        tahap mengikuti jalur graph.
        """
        if target_area_id == self.player.current_area:
            raise ValueError("Pemain sudah berada di area tersebut.")
        if target_area_id not in self.areas:
            raise ValueError(f"Area '{target_area_id}' tidak ditemukan.")
        self.exploration_service.check_unlocked(target_area_id)
        current_id = self.player.current_area
        if not self.graph.is_connected(current_id, target_area_id):
            current_name = self.area_name(current_id)
            target_name = self.area_name(target_area_id)
            raise ValueError(
                f"{target_name} tidak terhubung langsung dengan {current_name}. "
                "Kamu tidak dapat melewati area perantara; pindah ke area "
                "tetangga yang tersedia terlebih dahulu."
            )
        return self.move(target_area_id)

    # ------------------------------------------------------------------
    # Pengumpulan & inventaris
    # ------------------------------------------------------------------
    def collect(self, item_id: str, quantity: int) -> dict:
        area = self.current_area()
        self._check_gather_tool(item_id, area)
        record = self.inventory_service.collect(self.player, area, item_id, quantity)
        item_name = self.item_name(item_id)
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

    def gather_tool_text(self, item_id: str) -> str:
        """Nama alat yang diperlukan untuk mengambil sumber daya (kosong jika bebas)."""
        required_tools = seed_data.RESOURCE_TOOLS.get(item_id)
        if not required_tools:
            return ""
        return " atau ".join(self.item_name(tool_id) for tool_id in required_tools)

    def can_gather(self, item_id: str) -> bool:
        required_tools = seed_data.RESOURCE_TOOLS.get(item_id)
        if not required_tools:
            return True
        return any(self.player.inventory.has_item(tool_id) for tool_id in required_tools)

    def _check_gather_tool(self, item_id: str, area: Area) -> None:
        """Memastikan pemain memiliki alat yang diperlukan untuk mengambil sumber daya."""
        tool_names = self.gather_tool_text(item_id)
        if not tool_names or self.can_gather(item_id):
            return
        raise ValueError(
            f"Untuk mengambil {self.item_name(item_id)} di {area.name}, "
            f"kamu memerlukan alat: {tool_names}."
        )

    def inventory_display(self) -> list[tuple[str, str, int]]:
        return [
            (item_id, self.item_name(item_id), quantity)
            for item_id, quantity in self.player.inventory.display()
        ]

    # ------------------------------------------------------------------
    # Crafting
    # ------------------------------------------------------------------
    def _building_location_error(self, recipe: Recipe) -> str | None:
        """Mengembalikan pesan error jika bangunan tidak boleh dibangun di area ini."""
        allowed = seed_data.BUILDING_LOCATIONS.get(recipe.result_item_id)
        if not allowed:
            return None
        if self.player.current_area in allowed:
            return None
        area_names = ", ".join(self.area_name(area_id) for area_id in allowed)
        return (
            f"{self.item_name(recipe.result_item_id)} hanya dapat dibangun di area: "
            f"{area_names}. Area saat ini: {self.current_area().name}."
        )

    def _register_building(self, item_id: str) -> None:
        if item_id in seed_data.BUILDING_LOCATIONS:
            area = self.current_area()
            self.buildings[area.area_id].append(item_id)
            self.history.append_activity(
                f"Membangun {self.item_name(item_id)} di {area.name}."
            )

    def craft(self, recipe_id: str) -> dict:
        recipe = self.crafting_service.get_recipe(recipe_id)
        location_error = self._building_location_error(recipe)
        if location_error:
            raise ValueError(location_error)
        result = self.crafting_service.craft_now(self.player, recipe)
        self.crafted_items.add(recipe.result_item_id)
        self.history.append_activity(
            f"Membuat {result['result_quantity']} {result['result_name']} "
            f"melalui resep {recipe.name}."
        )
        self._register_building(recipe.result_item_id)
        return result

    def enqueue_craft(self, recipe_id: str) -> dict:
        recipe = self.crafting_service.get_recipe(recipe_id)
        location_error = self._building_location_error(recipe)
        if location_error:
            raise ValueError(location_error)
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
        result = self.crafting_service.process_next(
            self.player, self.craft_queue, self._building_location_error
        )
        if result["type"] == "craft_failed":
            self.history.append_activity(result["message"])
        else:
            self.crafted_items.add(result["result_item_id"])
            self.history.append_activity(
                f"Memproses antrean: membuat {result['result_quantity']} "
                f"{result['result_name']} melalui resep {result['recipe_name']}."
            )
            self._register_building(result["result_item_id"])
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

    def building_allowed_areas_text(self, item_id: str) -> str:
        allowed = seed_data.BUILDING_LOCATIONS.get(item_id)
        if not allowed:
            return ""
        return ", ".join(self.area_name(area_id) for area_id in allowed)

    def area_buildings_display(self, area_id: str) -> list[str]:
        return [self.item_name(item_id) for item_id in self.buildings.get(area_id, [])]

    def buildings_display(self) -> list[str]:
        result: list[str] = []
        for area_id, item_ids in self.buildings.items():
            if item_ids:
                names = ", ".join(self.item_name(item_id) for item_id in item_ids)
                result.append(f"{self.area_name(area_id)}: {names}")
        return result

    def goal_progress(self) -> dict:
        total_areas = len(self.areas)
        visited = len(self.visited_areas)
        # Tujuan mensyaratkan peralatan, bukan sekadar material/bangunan.
        crafted = any(
            self.items[item_id].item_type == "Peralatan"
            for item_id in self.crafted_items
            if item_id in self.items
        )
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
