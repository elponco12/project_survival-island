"""Implementasi Graph manual dengan adjacency list dan penelusuran BFS."""

from __future__ import annotations

from .queue import Queue


class IslandGraph:
    """Graph tidak berarah yang memodelkan area pulau dan jalur antararea."""

    def __init__(self) -> None:
        self.adjacency_list: dict[str, list[str]] = {}

    def add_area(self, area_id: str) -> None:
        """Menambahkan vertex area jika belum ada."""
        if not area_id:
            raise ValueError("ID area tidak boleh kosong.")
        self.adjacency_list.setdefault(area_id, [])

    def add_path(self, area_a: str, area_b: str) -> None:
        """Menambahkan edge dua arah antara dua area."""
        if area_a == area_b:
            raise ValueError("Jalur tidak boleh menghubungkan area dengan dirinya sendiri.")
        self.add_area(area_a)
        self.add_area(area_b)
        if area_b not in self.adjacency_list[area_a]:
            self.adjacency_list[area_a].append(area_b)
        if area_a not in self.adjacency_list[area_b]:
            self.adjacency_list[area_b].append(area_a)

    def has_area(self, area_id: str) -> bool:
        return area_id in self.adjacency_list

    def neighbors(self, area_id: str) -> list[str]:
        """Mengembalikan daftar area yang terhubung langsung."""
        if area_id not in self.adjacency_list:
            raise KeyError(f"Area '{area_id}' tidak ditemukan pada graph.")
        return list(self.adjacency_list[area_id])

    def is_connected(self, area_a: str, area_b: str) -> bool:
        return area_b in self.adjacency_list.get(area_a, [])

    def bfs(self, start_area: str) -> list[str]:
        """Menelusuri graph dari start_area menggunakan Queue manual (BFS)."""
        if start_area not in self.adjacency_list:
            raise KeyError(f"Area '{start_area}' tidak ditemukan pada graph.")

        visited: set[str] = {start_area}
        order: list[str] = []
        queue = Queue()
        queue.enqueue(start_area)

        while not queue.is_empty():
            current = queue.dequeue()
            order.append(current)
            for neighbor in self.adjacency_list[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.enqueue(neighbor)

        return order

    def reachable_from(self, start_area: str) -> list[str]:
        """Area yang dapat dijangkau dari start_area, tanpa menyertakan start_area."""
        return [area for area in self.bfs(start_area) if area != start_area]

    def shortest_path(
        self,
        start_area: str,
        target_area: str,
        allowed_areas: set[str] | None = None,
    ) -> list[str]:
        """Jalur terpendek dari start_area ke target_area menggunakan BFS.

        Jika ``allowed_areas`` diberikan, BFS hanya boleh melewati area yang
        termasuk di dalamnya (dipakai untuk menghindari area yang masih terkunci).
        """
        if start_area not in self.adjacency_list:
            raise KeyError(f"Area '{start_area}' tidak ditemukan pada graph.")
        if target_area not in self.adjacency_list:
            raise KeyError(f"Area '{target_area}' tidak ditemukan pada graph.")
        if start_area == target_area:
            return [start_area]

        visited: set[str] = {start_area}
        parent: dict[str, str | None] = {start_area: None}
        queue = Queue()
        queue.enqueue(start_area)

        while not queue.is_empty():
            current = queue.dequeue()
            if current == target_area:
                break
            for neighbor in self.adjacency_list[current]:
                if allowed_areas is not None and neighbor not in allowed_areas:
                    continue
                if neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    queue.enqueue(neighbor)

        if target_area not in parent:
            raise ValueError(f"Area '{target_area}' tidak dapat dijangkau dari '{start_area}'.")

        path: list[str] = []
        node: str | None = target_area
        while node is not None:
            path.append(node)
            node = parent[node]
        path.reverse()
        return path
