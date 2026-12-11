"""Aturan bisnis pengumpulan sumber daya dan inventaris."""

from __future__ import annotations

from models.area import Area
from models.player import Player


class InventoryService:
    """Menangani pengumpulan sumber daya serta validasi jumlah."""

    def collect(self, player: Player, area: Area, item_id: str, quantity: int) -> dict:
        """Memindahkan sumber daya dari area ke inventaris pemain.

        Mengembalikan data tindakan untuk kebutuhan undo dan riwayat.
        Melempar ValueError jika input atau ketersediaan tidak valid.
        """
        if quantity <= 0:
            raise ValueError("Jumlah pengumpulan harus lebih dari 0.")
        if item_id not in area.resources:
            raise ValueError(f"Item '{item_id}' tidak tersedia di {area.name}.")
        if area.available(item_id) == 0:
            raise ValueError(f"Sumber daya '{item_id}' di {area.name} sudah habis.")
        if quantity > area.available(item_id):
            raise ValueError(
                f"Jumlah melebihi ketersediaan. {area.name} hanya memiliki "
                f"{area.available(item_id)} unit."
            )

        area.collect_resource(item_id, quantity)
        player.add_item(item_id, quantity)
        return {
            "type": "collect",
            "area_id": area.area_id,
            "item_id": item_id,
            "quantity": quantity,
        }

    def add_item(self, player: Player, item_id: str, quantity: int = 1) -> None:
        player.add_item(item_id, quantity)

    def remove_item(self, player: Player, item_id: str, quantity: int = 1) -> None:
        player.remove_item(item_id, quantity)
