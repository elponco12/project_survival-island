# Survival Island Simulator

Simulasi bertahan hidup di pulau berbasis **Python CLI** untuk mini project Praktikum Struktur Data. Pemain menjelajahi enam area, mengumpulkan sumber daya, mengelola inventaris, membuat peralatan dari resep, melihat riwayat aktivitas, membatalkan tindakan terakhir, dan menelusuri area menggunakan BFS.

## Kebutuhan

- Python 3.10 atau lebih baru
- Terminal / Command Prompt
- Tidak membutuhkan database, server, internet, atau library eksternal

## Cara Menjalankan

```bash
cd survival_island_simulator
python main.py
```

Pada Windows, bila perintah `python` tidak dikenali, gunakan `py main.py`.

## Cara Menjalankan Pengujian

```bash
cd survival_island_simulator
python -m unittest discover -v
```

Seluruh pengujian menggunakan `unittest` bawaan Python sehingga tidak perlu instalasi tambahan.

## Fitur

| Menu | Fitur |
|------|-------|
| 1 | Status pemain, lokasi, area yang dikunjungi, progres tujuan |
| 2 | Jelajahi area yang terhubung langsung dengan Graph |
| 3 | Kumpulkan sumber daya (jumlah tervalidasi) |
| 4 | Lihat inventaris beserta jumlah item |
| 5 | Lihat resep crafting dan bahan yang dibutuhkan |
| 6 | Crafting langsung atau masukkan permintaan ke antrean |
| 7 | Lihat antrean crafting dan proses permintaan terdepan (FIFO) |
| 8 | Riwayat aktivitas dari paling lama ke terbaru (Single Linked List) |
| 9 | Undo pengumpulan terakhir dengan validasi keamanan (Stack) |
| 10 | Area yang dapat dijangkau dari lokasi saat ini (BFS pada Graph) |
| 0 | Keluar |

## Data Pulau

| Area | Terhubung dengan | Sumber daya awal |
|------|------------------|------------------|
| Beach | Forest, Cave | Kayu (2), Serat (2) |
| Forest | Beach, River, Mountain | Kayu (5), Serat (3) |
| River | Forest, Waterfall | Air (4), Serat (1) |
| Cave | Beach, Mountain | Batu (4) |
| Mountain | Forest, Cave, Waterfall | Batu (3), Mineral (2) |
| Waterfall | River, Mountain | Air (3), Tanaman obat (2) |

Catatan: PRD menulis item "Kayu apung" untuk Beach. Implementasi memakai item yang sama dengan lokasi lain, yaitu **Kayu**, agar konsisten dengan daftar item dan resep.

## Resep Crafting

| Resep | Bahan | Hasil |
|-------|-------|-------|
| Kapak sederhana | 2 Kayu + 1 Batu | 1 Kapak sederhana |
| Obor | 1 Kayu + 2 Serat | 1 Obor |
| Palu batu | 2 Batu + 1 Kayu | 1 Palu batu |

## Tujuan Simulasi

Pemain menyelesaikan simulasi dengan:

1. Mengunjungi keenam area pulau, dan
2. Membuat minimal satu peralatan (Kapak sederhana, Obor, atau Palu batu).

Progres tujuan ditampilkan pada menu **Status pemain**.

## Struktur Folder

```
survival_island_simulator/
├── README.md
├── main.py
├── models/
│   ├── player.py
│   ├── area.py
│   ├── item.py
│   ├── recipe.py
│   └── inventory.py
├── structures/
│   ├── linked_list.py
│   ├── stack.py
│   ├── queue.py
│   ├── graph.py
│   └── exceptions.py
├── services/
│   ├── inventory_service.py
│   ├── crafting_service.py
│   ├── exploration_service.py
│   └── game_service.py
├── data/
│   └── seed_data.py
├── docs/
│   ├── rancangan_struktur_data.md
│   └── bukti_pengujian.md
└── tests/
    ├── test_inventory.py
    ├── test_linked_list.py
    ├── test_stack.py
    ├── test_queue.py
    ├── test_graph.py
    ├── test_game_flow.py
    └── test_cli_input.py
```

## Penerapan Struktur Data

| Struktur data | File | Penerapan |
|---------------|------|-----------|
| Array List | `models/inventory.py`, `data/seed_data.py` | Urutan item inventaris, daftar area, daftar resep |
| Dictionary | `models/inventory.py`, `data/seed_data.py` | Jumlah item per `item_id`, data area per `area_id`, resep per `recipe_id` |
| Set | `models/player.py`, `services/game_service.py` | Area yang pernah dikunjungi, item unik yang ditemukan |
| Single Linked List | `structures/linked_list.py` | Riwayat aktivitas (`ActivityHistory`) |
| Stack | `structures/stack.py` | Tindakan yang dapat di-undo (`ActionStack`) |
| Queue | `structures/queue.py` | Antrean crafting (`CraftQueue`) dan BFS |
| Graph | `structures/graph.py` | Peta area dengan adjacency list dan BFS |

Linked List, Stack, Queue, dan Graph diimplementasikan manual memakai class dan node; List, Dictionary, dan Set bawaan Python dipakai untuk representasi data dasar sesuai panduan.

## Aturan Bisnis yang Diterapkan

- Pemain mulai di Beach dengan inventaris kosong.
- Perpindahan hanya ke area yang terhubung langsung.
- Pengumpulan divalidasi terhadap ketersediaan area dan jumlah harus > 0.
- Jumlah inventaris tidak pernah negatif; crafting hanya mengurangi bahan setelah validasi berhasil.
- Crafting dapat langsung atau melalui antrean; bahan diperiksa kembali saat antrean diproses.
- Riwayat aktivitas dicatat berurutan pada Single Linked List.
- Undo hanya untuk pengumpulan terakhir dan ditolak bila item sudah dipakai crafting.
- Area yang dikunjungi disimpan unik pada Set.

## Catatan

- Penyimpanan JSON (FR-17, prioritas *Could*) tidak diimplementasikan. Data dimuat dari `data/seed_data.py` setiap program dijalankan.
- Nama kelompok dan anggota pada dokumen PRD masih berupa placeholder dan dapat diisi sesuai kebutuhan presentasi.
