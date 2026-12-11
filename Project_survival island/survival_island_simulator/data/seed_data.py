"""Data awal (seed) pulau, item, resep, dan jalur."""

from __future__ import annotations

from models.area import Area
from models.item import Item
from models.recipe import Recipe

INITIAL_LOCATION = "beach"
PLAYER_NAME = "Pemain"

# Jalur dua arah antararea sesuai PRD.
AREA_CONNECTIONS: list[tuple[str, str]] = [
    ("beach", "forest"),
    ("beach", "cave"),
    ("forest", "river"),
    ("forest", "mountain"),
    ("river", "waterfall"),
    ("cave", "mountain"),
    ("mountain", "waterfall"),
]


def create_items() -> dict[str, Item]:
    """Membuat Dictionary item berdasarkan item_id."""
    item_list = [
        Item("kayu", "Kayu", "Bahan"),
        Item("serat", "Serat", "Bahan"),
        Item("batu", "Batu", "Bahan"),
        Item("air", "Air", "Sumber daya"),
        Item("mineral", "Mineral", "Bahan"),
        Item("tanaman_obat", "Tanaman obat", "Sumber daya"),
        Item("kapak_sederhana", "Kapak sederhana", "Peralatan"),
        Item("obor", "Obor", "Peralatan"),
        Item("palu_batu", "Palu batu", "Peralatan"),
    ]
    return {item.item_id: item for item in item_list}


def create_areas() -> dict[str, Area]:
    """Membuat Dictionary area beserta sumber daya awal."""
    area_list = [
        Area("beach", "Beach", {"kayu": 2, "serat": 2}),
        Area("forest", "Forest", {"kayu": 5, "serat": 3}),
        Area("river", "River", {"air": 4, "serat": 1}),
        Area("cave", "Cave", {"batu": 4}),
        Area("mountain", "Mountain", {"batu": 3, "mineral": 2}),
        Area("waterfall", "Waterfall", {"air": 3, "tanaman_obat": 2}),
    ]
    return {area.area_id: area for area in area_list}


def create_recipes() -> list[Recipe]:
    """Array List resep crafting sesuai PRD."""
    return [
        Recipe("kapak_sederhana", "Kapak sederhana", {"kayu": 2, "batu": 1}, "kapak_sederhana"),
        Recipe("obor", "Obor", {"kayu": 1, "serat": 2}, "obor"),
        Recipe("palu_batu", "Palu batu", {"batu": 2, "kayu": 1}, "palu_batu"),
    ]
