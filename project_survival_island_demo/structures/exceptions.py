"""Exception khusus untuk operasi struktur data manual."""


class EmptyStructureError(Exception):
    """Dilempar ketika operasi dilakukan pada struktur data yang kosong."""

    def __init__(self, structure_name: str = "Struktur data") -> None:
        self.structure_name = structure_name
        super().__init__(f"{structure_name} sedang kosong.")
