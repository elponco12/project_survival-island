"""Logika perpindahan area dan penelusuran BFS."""

from __future__ import annotations

from models.area import Area
from models.player import Player
from structures.graph import IslandGraph


class ExplorationService:
    """Menghubungkan pemain dengan Graph pulau."""

    def __init__(self, graph: IslandGraph, areas: dict[str, Area], player: Player) -> None:
        self.graph = graph
        self.areas = areas
        self.player = player

    def neighbors(self) -> list[Area]:
        """Area yang terhubung langsung dengan lokasi saat ini."""
        return [self.areas[area_id] for area_id in self.graph.neighbors(self.player.current_area)]

    def move(self, target_area_id: str) -> Area:
        """Memindahkan pemain jika area tujuan terhubung langsung."""
        if target_area_id == self.player.current_area:
            raise ValueError("Pemain sudah berada di area tersebut.")
        if not self.graph.has_area(target_area_id):
            raise ValueError(f"Area '{target_area_id}' tidak ditemukan.")
        if not self.graph.is_connected(self.player.current_area, target_area_id):
            current_name = self.areas[self.player.current_area].name
            target_name = self.areas[target_area_id].name
            raise ValueError(
                f"{target_name} tidak terhubung langsung dengan {current_name}. "
                "Pilih area dari daftar jalur yang tersedia."
            )

        self.player.move_to(target_area_id)
        return self.areas[target_area_id]

    def reachable_areas(self) -> list[Area]:
        """Semua area yang dapat dijangkau dari lokasi saat ini (BFS, tanpa area kini)."""
        return [self.areas[area_id] for area_id in self.graph.reachable_from(self.player.current_area)]

    def bfs_order(self) -> list[Area]:
        """Urutan kunjungan BFS lengkap dari lokasi saat ini."""
        return [self.areas[area_id] for area_id in self.graph.bfs(self.player.current_area)]
