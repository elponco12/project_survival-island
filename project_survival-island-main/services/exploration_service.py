"""Logika perpindahan area dan penelusuran BFS."""

from __future__ import annotations

from data import seed_data
from models.area import Area
from models.player import Player
from structures.graph import IslandGraph


class ExplorationService:
    """Menghubungkan pemain dengan Graph pulau."""

    def __init__(self, graph: IslandGraph, areas: dict[str, Area], player: Player) -> None:
        self.graph = graph
        self.areas = areas
        self.player = player

    # ------------------------------------------------------------------
    # Kunci / prasyarat area
    # ------------------------------------------------------------------
    def required_prerequisites(self, area_id: str) -> list[Area]:
        """Area yang harus sudah pernah dikunjungi sebelum area ini terbuka."""
        if area_id not in self.areas:
            raise ValueError(f"Area '{area_id}' tidak ditemukan.")
        prerequisite_ids = seed_data.AREA_PREREQUISITES.get(area_id, ())
        return [self.areas[prereq_id] for prereq_id in prerequisite_ids]

    def unmet_prerequisites(self, area_id: str) -> list[Area]:
        """Prasyarat area yang belum pernah dikunjungi pemain."""
        return [
            area
            for area in self.required_prerequisites(area_id)
            if area.area_id not in self.player.visited_areas
        ]

    def is_unlocked(self, area_id: str) -> bool:
        """True jika seluruh prasyarat area sudah pernah dikunjungi."""
        return not self.unmet_prerequisites(area_id)

    def prerequisite_text(self, area_id: str) -> str:
        """Nama area prasyarat yang belum dikunjungi, dipisahkan koma."""
        return ", ".join(area.name for area in self.unmet_prerequisites(area_id))

    def check_unlocked(self, area_id: str) -> None:
        """Melempar ValueError dengan pesan jelas jika area masih terkunci."""
        missing = self.unmet_prerequisites(area_id)
        if missing:
            names = ", ".join(area.name for area in missing)
            raise ValueError(
                f"{self.areas[area_id].name} masih terkunci. "
                f"Kunjungi {names} terlebih dahulu sebelum ke sana."
            )

    def validate_route(self, route_area_ids: list[str]) -> None:
        """Memastikan seluruh area pada rute sudah terbuka sebelum perjalanan dimulai.

        Prasyarat diperiksa terhadap area yang sudah dikunjungi sebelum rute
        ditempuh, sehingga area tujuan tidak terbuka hanya karena terlewati
        di tengah perjalanan.
        """
        for area_id in route_area_ids:
            if area_id in self.areas:
                self.check_unlocked(area_id)

    # ------------------------------------------------------------------
    # Perpindahan
    # ------------------------------------------------------------------
    def move(self, target_area_id: str) -> Area:
        """Memindahkan pemain jika area tujuan terbuka dan terhubung langsung."""
        if target_area_id == self.player.current_area:
            raise ValueError("Pemain sudah berada di area tersebut.")
        if not self.graph.has_area(target_area_id):
            raise ValueError(f"Area '{target_area_id}' tidak ditemukan.")
        self.check_unlocked(target_area_id)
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
        """Area tetangga langsung yang sudah terbuka dari lokasi saat ini.

        Perjalanan hanya boleh dilakukan ke area yang terhubung langsung oleh
        satu jalur graph. Area yang hanya bisa dicapai dengan melewati area
        lain tidak termasuk, walaupun area perantaranya sudah pernah dikunjungi.
        """
        neighbor_ids = self.graph.neighbors(self.player.current_area)
        return [
            self.areas[area_id]
            for area_id in neighbor_ids
            if self.is_unlocked(area_id)
        ]

    def locked_areas(self) -> list[Area]:
        """Area terjangkau secara graph, tetapi masih terkunci prasyarat."""
        area_ids = self.graph.reachable_from(self.player.current_area)
        return [
            self.areas[area_id]
            for area_id in area_ids
            if not self.is_unlocked(area_id)
        ]

    def bfs_order(self) -> list[Area]:
        """Urutan kunjungan BFS lengkap dari lokasi saat ini."""
        return [self.areas[area_id] for area_id in self.graph.bfs(self.player.current_area)]

    def path_to(self, target_area_id: str) -> list[Area]:
        """Rute terpendek yang hanya melewati area terbuka (termasuk area kini).

        Area tujuan tetap boleh muncul pada rute meskipun belum terbuka agar
        fungsi ini dapat menampilkan rute informasi; validasi kunci dilakukan
        saat perpindahan.
        """
        allowed = {
            area_id for area_id in self.areas if self.is_unlocked(area_id)
        }
        allowed.add(target_area_id)
        area_ids = self.graph.shortest_path(
            self.player.current_area, target_area_id, allowed_areas=allowed
        )
        return [self.areas[area_id] for area_id in area_ids]
