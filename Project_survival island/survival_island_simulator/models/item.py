"""Model item yang dapat dikumpulkan atau dihasilkan dari crafting."""

from __future__ import annotations


class Item:
    """Representasi satu jenis item pada simulasi."""

    VALID_TYPES = {"Bahan", "Sumber daya", "Peralatan", "Makanan", "Bangunan", "Pakaian"}

    def __init__(self, item_id: str, name: str, item_type: str) -> None:
        if not item_id:
            raise ValueError("ID item tidak boleh kosong.")
        if not name:
            raise ValueError("Nama item tidak boleh kosong.")
        if item_type not in self.VALID_TYPES:
            raise ValueError(f"Jenis item '{item_type}' tidak valid.")
        self.item_id = item_id
        self.name = name
        self.item_type = item_type

    def __repr__(self) -> str:
        return f"Item({self.item_id!r}, {self.name!r}, {self.item_type!r})"
