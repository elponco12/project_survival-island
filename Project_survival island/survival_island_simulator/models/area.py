"""Model area pulau beserta sumber daya yang tersedia."""

from __future__ import annotations

import math


class Area:
    """Satu area pada pulau dengan persediaan sumber daya."""

    def __init__(
        self,
        area_id: str,
        name: str,
        resources: dict[str, int] | None = None,
    ) -> None:
        if not area_id:
            raise ValueError("ID area tidak boleh kosong.")
        if not name:
            raise ValueError("Nama area tidak boleh kosong.")
        self.area_id = area_id
        self.name = name
        initial = dict(resources or {})
        for item_id, quantity in initial.items():
            if quantity < 0:
                raise ValueError(f"Jumlah sumber daya '{item_id}' tidak boleh negatif.")
        self.resources: dict[str, int] = dict(initial)
        # Kapasitas maksimum menjadi batas atas saat sumber daya respawn/undo.
        self.max_resources: dict[str, int] = dict(initial)

    def available(self, item_id: str) -> int:
        """Jumlah sumber daya tertentu yang masih tersedia di area."""
        return self.resources.get(item_id, 0)

    def max_available(self, item_id: str) -> int:
        """Kapasitas maksimum sumber daya tertentu di area."""
        return self.max_resources.get(item_id, 0)

    def show_resources(self) -> list[tuple[str, int]]:
        """Daftar (item_id, jumlah) sumber daya yang masih tersedia."""
        return [
            (item_id, quantity)
            for item_id, quantity in self.resources.items()
            if quantity > 0
        ]

    def collect_resource(self, item_id: str, quantity: int) -> None:
        """Mengurangi sumber daya area setelah validasi."""
        if quantity <= 0:
            raise ValueError("Jumlah pengambilan harus lebih dari 0.")
        if self.available(item_id) < quantity:
            raise ValueError(
                f"Sumber daya tidak cukup. Tersedia {self.available(item_id)}, diminta {quantity}."
            )
        self.resources[item_id] -= quantity

    def add_resource(self, item_id: str, quantity: int) -> None:
        """Mengembalikan sumber daya ke area (dipakai saat undo), dibatasi kapasitas maksimum."""
        if quantity <= 0:
            raise ValueError("Jumlah pengembalian harus lebih dari 0.")
        current = self.available(item_id)
        maximum = self.max_resources.get(item_id)
        new_quantity = current + quantity
        if maximum is not None:
            new_quantity = min(maximum, new_quantity)
        self.resources[item_id] = new_quantity

    def respawn(self, fraction: float = 0.25, minimum: int = 1) -> dict[str, int]:
        """Memulihkan sebagian sumber daya yang belum penuh hingga kapasitas maksimum.

        Mengembalikan dictionary ``{item_id: jumlah_yang_pulih}`` untuk item yang
        benar-benar bertambah.
        """
        if fraction <= 0:
            raise ValueError("Fraksi respawn harus lebih dari 0.")
        if minimum < 1:
            raise ValueError("Jumlah minimum respawn minimal 1.")

        restored: dict[str, int] = {}
        for item_id, maximum in self.max_resources.items():
            current = self.available(item_id)
            if current >= maximum:
                continue
            amount = max(minimum, math.ceil(maximum * fraction))
            new_quantity = min(maximum, current + amount)
            gained = new_quantity - current
            if gained > 0:
                self.resources[item_id] = new_quantity
                restored[item_id] = gained
        return restored

    def __repr__(self) -> str:
        return f"Area({self.area_id!r}, {self.name!r})"
