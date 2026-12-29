"""Data awal (seed) pulau, item, resep, dan jalur."""

from __future__ import annotations

from models.area import Area
from models.item import Item
from models.recipe import Recipe

INITIAL_LOCATION = "beach"
PLAYER_NAME = "Pemain"

# Persentase sumber daya yang dipulihkan setiap kali pemain berpindah area
# atau beristirahat. Minimal 1 unit per jenis sumber daya yang belum penuh.
RESPAWN_FRACTION = 0.25
RESPAWN_MINIMUM = 1

# Alat yang diperlukan untuk mengambil sumber daya tertentu. Pemain cukup
# memiliki salah satu alat dalam daftar. Sumber daya tanpa entri bebas diambil.
RESOURCE_TOOLS: dict[str, tuple[str, ...]] = {
    "ikan": ("pancing",),
    "daging": ("tombak", "pedang_batu", "pisau"),
    "kulit_hewan": ("tombak", "pedang_batu", "pisau"),
}

# Area yang diizinkan untuk membangun bangunan tertentu. Bangunan akan
# ditempatkan di area tempat pemain berada saat crafting berhasil.
BUILDING_LOCATIONS: dict[str, tuple[str, ...]] = {
    "rumah_sederhana": ("plains", "forest", "beach"),
}

# Jalur dua arah antararea.
AREA_CONNECTIONS: list[tuple[str, str]] = [
    ("beach", "forest"),
    ("beach", "river"),
    ("beach", "cave"),
    ("forest", "plains"),
    ("forest", "mountain"),
    ("river", "waterfall"),
    ("river", "swamp"),
    ("mountain", "waterfall"),
]

# Prasyarat area. Setiap area berisi daftar pilihan (OR); salah satu pilihan
# sudah cukup terbuka bila seluruh area di dalam pilihan itu pernah dikunjungi.
# Contoh: Waterfall terbuka bila River ATAU Mountain sudah dikunjungi, sehingga
# pemain bisa masuk dari River maupun dari Mountain. Sebaliknya, Mountain juga
# terbuka bila Forest ATAU Waterfall sudah dikunjungi.
AREA_PREREQUISITES: dict[str, tuple[tuple[str, ...], ...]] = {
    "beach": (),
    "forest": (("beach",),),
    "river": (("beach",),),
    "cave": (("beach",),),
    "plains": (("forest",),),
    "mountain": (("forest",), ("waterfall",)),
    "waterfall": (("river",), ("mountain",)),
    "swamp": (("river",),),
}


def create_items() -> dict[str, Item]:
    """Membuat dictionary item berdasarkan item_id."""
    item_list = [
        # Bahan dasar
        Item("kayu", "Kayu", "Bahan"),
        Item("serat", "Serat", "Bahan"),
        Item("batu", "Batu", "Bahan"),
        Item("air", "Air", "Sumber daya"),
        Item("mineral", "Mineral", "Bahan"),
        Item("tanaman_obat", "Tanaman obat", "Sumber daya"),
        Item("bambu", "Bambu", "Bahan"),
        Item("daun_pisang", "Daun pisang", "Bahan"),
        Item("kelapa", "Kelapa", "Makanan"),
        Item("buah", "Buah liar", "Makanan"),
        Item("ikan", "Ikan", "Makanan"),
        Item("ikan_bakar", "Ikan bakar", "Makanan"),
        Item("daging", "Daging", "Makanan"),
        Item("daging_bakar", "Daging bakar", "Makanan"),
        Item("tanah_liat", "Tanah liat", "Bahan"),
        Item("pasir", "Pasir", "Bahan"),
        Item("arang", "Arang", "Bahan"),
        Item("bijih_besi", "Bijih besi", "Bahan"),
        Item("emas", "Emas", "Bahan"),
        Item("jamur", "Jamur", "Makanan"),
        Item("kulit_hewan", "Kulit hewan", "Bahan"),
        Item("tali", "Tali", "Bahan"),
        Item("papan", "Papan kayu", "Bahan"),
        Item("bilah_batu", "Bilah batu", "Bahan"),

        # Peralatan
        Item("kapak_sederhana", "Kapak sederhana", "Peralatan"),
        Item("obor", "Obor", "Peralatan"),
        Item("palu_batu", "Palu batu", "Peralatan"),
        Item("pedang_batu", "Pedang batu", "Peralatan"),
        Item("tombak", "Tombak", "Peralatan"),
        Item("pancing", "Pancing", "Peralatan"),
        Item("cangkul", "Cangkul", "Peralatan"),
        Item("pisau", "Pisau", "Peralatan"),
        Item("ember", "Ember", "Peralatan"),
        Item("lentera", "Lentera", "Peralatan"),
        Item("batu_asah", "Batu asah", "Peralatan"),

        # Pakaian
        Item("pakaian_kulit", "Pakaian kulit", "Pakaian"),

        # Bangunan
        Item("pondasi_kayu", "Pondasi kayu", "Bangunan"),
        Item("dinding_kayu", "Dinding kayu", "Bangunan"),
        Item("atap_daun", "Atap daun", "Bangunan"),
        Item("tempat_tidur", "Tempat tidur", "Bangunan"),
        Item("api_unggun", "Api unggun", "Bangunan"),
        Item("peti_penyimpanan", "Peti penyimpanan", "Bangunan"),
        Item("rumah_sederhana", "Rumah sederhana", "Bangunan"),
    ]
    return {item.item_id: item for item in item_list}


def create_areas() -> dict[str, Area]:
    """Membuat dictionary area beserta sumber daya."""
    area_list = [
        Area("beach", "Beach", {
            "kayu": 20,
            "serat": 20,
            "kelapa": 15,
            "pasir": 30,
            "bambu": 10,
        }),
        Area("forest", "Forest", {
            "kayu": 50,
            "serat": 30,
            "buah": 20,
            "bambu": 25,
            "jamur": 15,
            "tanaman_obat": 20,
            "daun_pisang": 30,
        }),
        Area("river", "River", {
            "air": 50,
            "serat": 20,
            "ikan": 30,
            "pasir": 25,
        }),
        Area("cave", "Cave", {
            "batu": 50,
            "mineral": 20,
            "bijih_besi": 15,
        }),
        Area("mountain", "Mountain", {
            "batu": 40,
            "mineral": 30,
            "bijih_besi": 25,
            "emas": 10,
        }),
        Area("waterfall", "Waterfall", {
            "air": 50,
            "tanaman_obat": 20,
            "buah": 15,
            "ikan": 20,
        }),
        Area("swamp", "Swamp", {
            "tanah_liat": 40,
            "jamur": 25,
            "serat": 20,
            "air": 30,
        }),
        Area("plains", "Plains", {
            "kayu": 20,
            "buah": 30,
            "daging": 20,
            "kulit_hewan": 15,
            "serat": 25,
        }),
    ]
    return {area.area_id: area for area in area_list}


def create_recipes() -> list[Recipe]:
    """Membuat daftar resep crafting."""
    return [
        # Peralatan dasar
        Recipe(
            "kapak_sederhana",
            "Kapak sederhana",
            {"bilah_batu": 1, "kayu": 1, "serat": 1},
            "kapak_sederhana",
        ),
        Recipe("obor", "Obor", {"kayu": 1, "serat": 2, "arang": 1}, "obor"),
        Recipe("palu_batu", "Palu batu", {"batu": 2, "kayu": 1}, "palu_batu"),

        # Peralatan baru
        Recipe(
            "pedang_batu",
            "Pedang batu",
            {"bilah_batu": 1, "kayu": 1, "serat": 2},
            "pedang_batu",
        ),
        Recipe(
            "tombak",
            "Tombak",
            {"bilah_batu": 1, "kayu": 2, "serat": 2},
            "tombak",
        ),
        Recipe("pancing", "Pancing", {"bambu": 2, "serat": 3}, "pancing"),
        Recipe(
            "cangkul",
            "Cangkul",
            {"bilah_batu": 1, "kayu": 2, "serat": 1},
            "cangkul",
        ),
        Recipe("pisau", "Pisau", {"bilah_batu": 1, "kayu": 1, "serat": 1}, "pisau"),
        Recipe("ember", "Ember", {"papan": 3, "tali": 1}, "ember"),
        Recipe("lentera", "Lentera", {"bijih_besi": 2, "kayu": 1, "arang": 1}, "lentera"),
        Recipe("batu_asah", "Batu asah", {"batu": 2}, "batu_asah"),

        # Material crafting
        Recipe("tali", "Tali", {"serat": 3}, "tali"),
        Recipe("papan", "Papan kayu", {"kayu": 2}, "papan"),
        Recipe("arang", "Arang", {"kayu": 3}, "arang"),
        # Bilah batu dibentuk dengan palu batu lalu diasah dengan batu asah.
        Recipe(
            "bilah_batu",
            "Bilah batu",
            {"batu": 2},
            "bilah_batu",
            required_tools=("palu_batu", "batu_asah"),
        ),

        # Memasak
        Recipe("ikan_bakar", "Ikan bakar", {"ikan": 1, "arang": 1}, "ikan_bakar"),
        Recipe("daging_bakar", "Daging bakar", {"daging": 1, "arang": 1}, "daging_bakar"),

        # Pakaian
        Recipe(
            "pakaian_kulit",
            "Pakaian kulit",
            {"kulit_hewan": 3, "tali": 2},
            "pakaian_kulit",
        ),

        # Bangunan
        Recipe("pondasi_kayu", "Pondasi kayu", {"papan": 4, "batu": 2}, "pondasi_kayu"),
        Recipe("dinding_kayu", "Dinding kayu", {"papan": 5, "tali": 2}, "dinding_kayu"),
        Recipe("atap_daun", "Atap daun", {"daun_pisang": 5, "bambu": 2, "tali": 1}, "atap_daun"),
        Recipe(
            "tempat_tidur",
            "Tempat tidur",
            {"kayu": 3, "serat": 5, "daun_pisang": 3},
            "tempat_tidur",
        ),
        Recipe(
            "api_unggun",
            "Api unggun",
            {"kayu": 4, "batu": 4, "arang": 2},
            "api_unggun",
        ),
        Recipe(
            "peti_penyimpanan",
            "Peti penyimpanan",
            {"papan": 6, "tali": 2},
            "peti_penyimpanan",
        ),
        # Rumah sederhana dirakit dari komponen bangunan yang sudah jadi.
        Recipe(
            "rumah_sederhana",
            "Rumah sederhana",
            {"pondasi_kayu": 1, "dinding_kayu": 1, "atap_daun": 1},
            "rumah_sederhana",
        ),
    ]
