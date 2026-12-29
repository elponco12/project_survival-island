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
    def prerequisite_options(self, area_id: str) -> list[list[Area]]:
        """Daftar pilihan prasyarat (OR); tiap pilihan berisi area yang harus lengkap."""
        if area_id not in self.areas:
            raise ValueError(f"Area '{area_id}' tidak ditemukan.")
        option_ids = seed_data.AREA_PREREQUISITES.get(area_id, ())
        return [
            [self.areas[prereq_id] for prereq_id in option]
            for option in option_ids
        ]

    def required_prerequisites(self, area_id: str) -> list[Area]:
        """Semua area yang disebut pada pilihan prasyarat, tanpa duplikat."""
        result: list[Area] = []
        seen: set[str] = set()
        for option in self.prerequisite_options(area_id):
            for area in option:
                if area.area_id not in seen:
                    seen.add(area.area_id)
                    result.append(area)
        return result

    def _unmet_options(self, area_id: str) -> list[list[Area]]:
        """Pilihan prasyarat yang belum terpenuhi beserta area yang kurang."""
        options: list[list[Area]] = []
        for option in self.prerequisite_options(area_id):
            missing = [
                area
                for area in option
                if area.area_id not in self.player.visited_areas
            ]
            if missing:
                options.append(missing)
        return options

    def is_unlocked(self, area_id: str) -> bool:
        """True jika minimal satu pilihan prasyarat sudah terpenuhi."""
        options = self.prerequisite_options(area_id)
        if not options:
            return True
        return len(self._unmet_options(area_id)) < len(options)

    def unmet_prerequisites(self, area_id: str) -> list[Area]:
        """Prasyarat yang belum terpenuhi; kosong jika area sudah terbuka."""
        if self.is_unlocked(area_id):
            return []
        result: list[Area] = []
        seen: set[str] = set()
        for missing in self._unmet_options(area_id):
            for area in missing:
                if area.area_id not in seen:
                    seen.add(area.area_id)
                    result.append(area)
        return result

    def prerequisite_text(self, area_id: str) -> str:
        """Teks prasyarat yang masih kurang, misalnya 'River atau Mountain'."""
        if self.is_unlocked(area_id):
            return ""
        missing_options = self._unmet_options(area_id)
        parts: list[str] = []
        for missing in missing_options:
            if len(missing_options) > 1 and len(missing) > 1:
                parts.append(f"({' dan '.join(area.name for area in missing)})")
            else:
                parts.append(", ".join(area.name for area in missing))
        return " atau ".join(parts)

    def check_unlocked(self, area_id: str) -> None:
        """Melempar ValueError dengan pesan jelas jika area masih terkunci."""
        if self.is_unlocked(area_id):
            return
        missing_text = self.prerequisite_text(area_id)
        raise ValueError(
            f"{self.areas[area_id].name} masih terkunci. "
            f"Kunjungi {missing_text} terlebih dahulu sebelum ke sana."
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
