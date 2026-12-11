"""Model area pulau beserta sumber daya yang tersedia."""

from __future__ import annotations


class Area:
    """Satu area pada pulau dengan persediaan sumber daya."""

    def __init__(self, area_id: str, name: str, resources: dict[str, int] | None = None) -> None:
        if not area_id:
            raise ValueError("ID area tidak boleh kosong.")
        if not name:
            raise ValueError("Nama area tidak boleh kosong.")
        self.area_id = area_id
        self.name = name
        self.resources: dict[str, int] = dict(resources or {})
        for item_id, quantity in self.resources.items():
            if quantity < 0:
                raise ValueError(f"Jumlah sumber daya '{item_id}' tidak boleh negatif.")

    def available(self, item_id: str) -> int:
        """Jumlah sumber daya tertentu yang masih tersedia di area."""
        return self.resources.get(item_id, 0)

    def show_resources(self) -> list[tuple[str, int]]:
        """Daftar (item_id, jumlah) sumber daya yang masih tersedia."""
        return [(item_id, quantity) for item_id, quantity in self.resources.items() if quantity > 0]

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
        """Mengembalikan sumber daya ke area (dipakai saat undo)."""
        if quantity <= 0:
            raise ValueError("Jumlah pengembalian harus lebih dari 0.")
        self.resources[item_id] = self.resources.get(item_id, 0) + quantity

    def __repr__(self) -> str:
        return f"Area({self.area_id!r}, {self.name!r})"
