"""Model pemain."""

from __future__ import annotations

from .inventory import Inventory


class Player:
    """Pemain dengan lokasi saat ini, inventaris, dan Set area yang dikunjungi."""

    def __init__(self, name: str, current_area: str) -> None:
        if not name:
            raise ValueError("Nama pemain tidak boleh kosong.")
        if not current_area:
            raise ValueError("Lokasi awal pemain tidak boleh kosong.")
        self.name = name
        self.current_area = current_area
        self.inventory = Inventory()
        self.visited_areas: set[str] = {current_area}

    def move_to(self, area_id: str) -> None:
        self.current_area = area_id
        self.visited_areas.add(area_id)

    def add_item(self, item_id: str, quantity: int = 1) -> None:
        self.inventory.add_item(item_id, quantity)

    def remove_item(self, item_id: str, quantity: int = 1) -> None:
        self.inventory.remove_item(item_id, quantity)

    def show_status(self) -> dict:
        return {
            "name": self.name,
            "current_area": self.current_area,
            "visited_count": len(self.visited_areas),
            "item_types": self.inventory.unique_item_count(),
            "total_items": self.inventory.total_quantity(),
        }

    def __repr__(self) -> str:
        return f"Player({self.name!r}, {self.current_area!r})"
