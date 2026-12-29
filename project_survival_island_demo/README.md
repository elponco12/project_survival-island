# Survival Island Simulator

Simulasi bertahan hidup di pulau berbasis **Python CLI** untuk mini project Praktikum Struktur Data. Pemain menjelajahi delapan area, mengumpulkan sumber daya, mengelola inventaris, membuat peralatan dan bangunan dari resep, melihat riwayat aktivitas, membatalkan tindakan terakhir, serta menelusuri area menggunakan BFS.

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

### Menjalankan Versi GUI (Tkinter)

Tkinter sudah termasuk dalam instalasi Python standar (tanpa library tambahan).

```bash
cd survival_island_simulator
python gui.py
```

Pada Windows, bila perlu gunakan:

```bash
py gui.py
```

GUI menyediakan tab **Status**, **Jelajahi**, **Kumpulkan**, **Inventaris**, **Resep & Crafting**, **Antrean**, **Riwayat**, **Jangkauan (BFS)**, dan **Peta Pulau (Graph)**, serta tombol **Istirahat**, **Undo Pengumpulan Terakhir**, dan **Keluar** pada toolbar. Seluruh aturan permainan (jalur graph, kunci prasyarat area, respawn, crafting, antrean, undo, dan tujuan) memakai `GameService` yang sama dengan versi CLI.

### Menu, Diagram, dan Navigasi GUI

- **Menu Berkas**: *Mulai Ulang Permainan* (`Ctrl+R`) dan *Keluar* (`Ctrl+Q`, disertai dialog konfirmasi).
- **Menu Navigasi**: pindah cepat ke tab mana pun dan *Kembali ke Status* (`Alt+Left`).
- **Menu Bantuan**: *Cara Bermain* dan *Tentang*.
- Tombol **Keluar** di toolbar dan tombol tutup jendela juga meminta konfirmasi sebelum aplikasi ditutup.
- **Tab Peta Pulau (Graph)**: diagram graph pulau yang digambar langsung dari data `GameService` (8 area sebagai node, jalur sebagai edge). Warna node menunjukkan lokasi saat ini, area yang sudah dikunjungi, area terbuka, dan area terkunci beserta prasyaratnya. Klik ganda area terbuka untuk langsung bepergian. Diagram ikut diperbarui setiap kali state permainan berubah.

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
| 2 | Jelajahi area: tampilkan area tetangga langsung yang dapat dituju (tanpa melewati area perantara) |
| 3 | Kumpulkan sumber daya (jumlah tervalidasi) |
| 4 | Lihat inventaris beserta jumlah item |
| 5 | Lihat resep crafting dan bahan yang dibutuhkan |
| 6 | Crafting langsung atau masukkan permintaan ke antrean |
| 7 | Lihat antrean crafting dan proses permintaan terdepan (FIFO) |
| 8 | Riwayat aktivitas dari paling lama ke terbaru (Single Linked List) |
| 9 | Undo pengumpulan terakhir dengan validasi keamanan (Stack) |
| 10 | Urutan penelusuran BFS pada Graph dari lokasi saat ini |
| 11 | Istirahat untuk memulihkan sumber daya secara bertahap (respawn) |
| 0 | Keluar |

## Data Pulau

| Area | Terhubung dengan | Prasyarat (harus dikunjungi dulu) | Sumber daya awal |
|------|------------------|-----------------------------------|------------------|
| Beach | Forest, River, Cave | - (lokasi awal) | Kayu (20), Serat (20), Kelapa (15), Pasir (30), Bambu (10) |
| Forest | Beach, Plains, Mountain | Beach | Kayu (50), Serat (30), Buah liar (20), Bambu (25), Jamur (15), Tanaman obat (20), Daun pisang (30) |
| River | Beach, Waterfall, Swamp | Beach | Air (50), Serat (20), Ikan (30), Pasir (25) |
| Cave | Beach | Beach | Batu (50), Mineral (20), Bijih besi (15) |
| Mountain | Forest, Waterfall | Forest atau Waterfall | Batu (40), Mineral (30), Bijih besi (25), Emas (10) |
| Waterfall | Mountain, River | River atau Mountain | Air (50), Tanaman obat (20), Buah liar (15), Ikan (20) |
| Swamp | River | River | Tanah liat (40), Jamur (25), Serat (20), Air (30) |
| Plains | Forest | Forest | Kayu (20), Buah liar (30), Daging (20), Kulit hewan (15), Serat (25) |

### Aturan Perjalanan dan Kunci Area (Tidak Boleh Melompat)

- Pemain hanya dapat berpindah ke **area tetangga langsung** yang terhubung oleh satu jalur graph dan sudah terbuka. Perjalanan tidak boleh melewati area perantara, walaupun area perantara tersebut sudah pernah dikunjungi.
- Contoh: dari Mountain pemain **tidak bisa langsung ke Beach**. Pemain harus menempuh Mountain -> Forest terlebih dahulu, lalu Forest -> Beach. Sebaliknya, Mountain -> Waterfall boleh langsung karena keduanya bertetangga dan Waterfall sudah terbuka setelah Mountain dikunjungi.
- Area tujuan baru terbuka setelah **salah satu pilihan** prasyaratnya pernah dikunjungi. Bila sebuah pilihan berisi lebih dari satu area, seluruh area pada pilihan itu harus dikunjungi.
- Contoh: Plains baru bisa dituju setelah Forest pernah dikunjungi; Swamp baru terbuka setelah River pernah dikunjungi; Waterfall baru terbuka setelah **River atau Mountain** pernah dikunjungi, sehingga pemain bisa masuk dari River maupun dari Mountain. Sebaliknya, Mountain terbuka setelah **Forest atau Waterfall** pernah dikunjungi, sehingga dari Waterfall pemain juga bisa langsung menuju Mountain.
- Menu **Jelajahi area** hanya menampilkan area tetangga langsung yang dapat dituju. Daftar area terkunci beserta prasyaratnya tetap ditampilkan sebagai informasi.
- Menu **Jangkauan (BFS)** dan **Peta Pulau (Graph)** tetap menampilkan seluruh area dan urutan penelusuran BFS sebagai informasi struktur data, bukan izin untuk melompati area perantara.
- Prasyarat diatur pada `data/seed_data.py` melalui `AREA_PREREQUISITES`, sedangkan jalur graph diatur melalui `AREA_CONNECTIONS`.

## Respawn Sumber Daya

- Sumber daya pulau dipulihkan **bertahap** setiap kali pemain berpindah area atau memilih menu **Istirahat**.
- Setiap pemulihan menambah **25% dari kapasitas maksimum** (minimal 1 unit) per jenis sumber daya, dan tidak pernah melebihi kapasitas awal.
- Menu Istirahat menampilkan jumlah yang bertambah beserta posisi terkini, misalnya `Kayu +5 (20/50)`.
- Nilai ini dapat diubah pada `data/seed_data.py` melalui `RESPAWN_FRACTION` dan `RESPAWN_MINIMUM`.

## Resep Crafting

Terdapat 25 resep di `data/seed_data.py`:

- **Peralatan dasar**: Kapak sederhana, Obor, Palu batu.
- **Peralatan baru**: Pedang batu, Tombak, Pancing, Cangkul, Pisau, Ember, Lentera, Batu asah.
- **Material crafting**: Tali, Papan kayu, Arang (dibuat dari 3 Kayu), Bilah batu.

### Alur Pembuatan Senjata Batu

1. Buat **Palu batu** (2 Batu + 1 Kayu) dan **Batu asah** (2 Batu).
2. Buat **Bilah batu** (2 Batu) dengan syarat memiliki **Palu batu** dan **Batu asah** (alat tidak dikonsumsi).
3. Rakit senjata:
   - **Kapak sederhana**: 1 Bilah batu + 1 Kayu + 1 Serat
   - **Pedang batu**: 1 Bilah batu + 1 Kayu + 2 Serat
   - **Tombak**: 1 Bilah batu + 2 Kayu + 2 Serat
   - **Pisau**: 1 Bilah batu + 1 Kayu + 1 Serat
   - **Cangkul**: 1 Bilah batu + 2 Kayu + 1 Serat
- **Memasak**: Ikan bakar (Ikan + Arang), Daging bakar (Daging + Arang).
- **Pakaian**: Pakaian kulit (`3 Kulit hewan + 2 Tali`).
- **Bangunan**: Pondasi kayu, Dinding kayu, Atap daun, Tempat tidur, Api unggun, Peti penyimpanan, Rumah sederhana.
  - **Rumah sederhana**: `1 Pondasi kayu + 1 Dinding kayu + 1 Atap daun`. Hanya dapat dibangun di **Plains, Forest, atau Beach** dan otomatis ditempatkan di area tempat pemain berada saat crafting berhasil.

## Aturan Pengambilan Sumber Daya

| Sumber daya | Alat yang diperlukan |
|-------------|----------------------|
| Ikan (River, Waterfall) | Pancing |
| Daging, Kulit hewan (Plains) | Tombak, Pedang batu, atau Pisau (salah satu) |
| Sumber daya lain | Tidak ada |

Arang tidak lagi ditambang di Cave, melainkan dibuat melalui resep crafting.

## Tujuan Simulasi

Pemain menyelesaikan simulasi dengan:

1. Mengunjungi seluruh delapan area pulau, dan
2. Membuat minimal satu **peralatan** (bukan sekadar material atau bangunan).

Progres tujuan ditampilkan pada menu **Status pemain**.

## Struktur Folder

```
survival_island_simulator/
├── README.md
├── main.py          # CLI
├── gui.py           # GUI Tkinter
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
| Set | `models/player.py`, `services/game_service.py` | Area yang pernah dikunjungi tanpa duplikasi |
| Single Linked List | `structures/linked_list.py` | Riwayat aktivitas (`ActivityHistory`) |
| Stack | `structures/stack.py` | Tindakan yang dapat di-undo (`ActionStack`) |
| Queue | `structures/queue.py` | Antrean crafting (`CraftQueue`) dan BFS |
| Graph | `structures/graph.py` | Peta area dengan adjacency list, BFS, dan rute terpendek |

Linked List, Stack, Queue, dan Graph diimplementasikan manual memakai class dan node; List, Dictionary, dan Set bawaan Python dipakai untuk representasi data dasar sesuai panduan.

## Aturan Bisnis yang Diterapkan

- Pemain mulai di Beach dengan inventaris kosong.
- Perpindahan hanya dilakukan ke area tetangga langsung yang terbuka; pemain tidak dapat melompati area perantara meskipun area tersebut sudah pernah dikunjungi.
- Area tujuan harus sudah terbuka: minimal satu pilihan prasyaratnya harus sudah terpenuhi sebelum perjalanan dimulai (misalnya Waterfall terbuka setelah River atau Mountain pernah dikunjungi).
- Pengumpulan divalidasi terhadap ketersediaan area dan jumlah harus > 0.
- Jumlah inventaris tidak pernah negatif; crafting hanya mengurangi bahan setelah validasi berhasil.
- Crafting dapat langsung atau melalui antrean; bahan diperiksa kembali saat antrean diproses.
- Riwayat aktivitas dicatat berurutan pada Single Linked List.
- Undo hanya untuk pengumpulan terakhir dan ditolak bila item sudah dipakai crafting.
- Area yang dikunjungi disimpan unik pada Set.
- Sumber daya respawn bertahap setiap perpindahan area atau istirahat, dibatasi kapasitas maksimum.

## Catatan

- Penyimpanan JSON (FR-17, prioritas *Could*) tidak diimplementasikan. Data dimuat dari `data/seed_data.py` setiap program dijalankan.
- Nama kelompok dan anggota pada dokumen PRD masih berupa placeholder dan dapat diisi sesuai kebutuhan presentasi.
