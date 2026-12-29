# Rancangan Struktur Data

Dokumen ini menjelaskan rancangan dan penerapan struktur data manual pada Survival Island Simulator.

## 1. Single Linked List - Riwayat Aktivitas

**File:** `structures/linked_list.py`

```text
ActivityHistory
  head -> [Aktivitas 1] -> [Aktivitas 2] -> ... -> [Aktivitas N] <- tail
  length
```

- `ActivityNode` menyimpan `activity`, `timestamp`, dan `next`.
- `append_activity()` menambahkan node di akhir dengan bantuan pointer `tail`, sehingga O(1).
- `traverse()` menelusuri dari `head` sampai `next` bernilai `None`.
- `display_history()` menghasilkan Array List berisi nomor, teks aktivitas, dan waktu.

Aktivitas yang dicatat: perpindahan area, pengumpulan, crafting langsung, permintaan antrean, pemrosesan antrean, dan undo (berhasil/ditolak).

## 2. Stack - Undo

**File:** `structures/stack.py`

```text
top -> [Aksi terbaru] -> [Aksi sebelumnya] -> ... -> None
```

- `ActionStack` memakai linked node dengan operasi `push`, `pop`, `peek`, `is_empty`, `size`.
- Setiap pengumpulan yang berhasil disimpan sebagai Dictionary: `area_id`, `item_id`, `quantity`, `item_name`, `area_name`.
- Saat undo: `peek()` menampilkan aksi teratas, lalu `pop()` mengambilnya.
- Validasi: jumlah item di inventaris harus masih mencukupi. Jika item sudah dipakai crafting, undo ditolak dan aksi tersebut dibuang dari Stack.
- Jika undo berhasil, inventaris dikurangi dan sumber daya area ditambah kembali.
- Operasi pada Stack kosong melempar `EmptyStructureError`, bukan crash.

## 3. Queue - Antrean Crafting dan BFS

**File:** `structures/queue.py`

```text
front -> [Permintaan 1] -> [Permintaan 2] -> ... -> [Permintaan N] <- rear
```

- `Queue` berbasis linked node dengan `enqueue`, `dequeue`, `front_value`, `is_empty`, `size`, `to_list`.
- `CraftQueue` adalah Queue khusus permintaan crafting.
- Alur: bahan dan alat diperiksa saat enqueue; bahan, alat, serta lokasi bangunan (jika ada) diperiksa ulang saat dequeue. Jika tidak memenuhi syarat, permintaan gagal dengan penjelasan dan bahan tidak berubah.
- Queue yang sama dipakai oleh `IslandGraph.bfs()` agar penerapan Queue terlihat pada penelusuran graph.

## 4. Graph - Peta Pulau dan BFS

**File:** `structures/graph.py`

Adjacency list (Dictionary dengan key `area_id` dan value Array List tetangga):

```text
beach    : [forest, river, cave]
forest   : [beach, plains, mountain]
river    : [beach, waterfall, swamp]
cave     : [beach]
mountain : [forest, waterfall]
waterfall: [river, mountain]
swamp    : [river]
plains   : [forest]
```

- `add_area()` menambah vertex.
- `add_path(a, b)` menambah edge dua arah dan mencegah duplikasi.
- `neighbors()` mengembalikan tetangga langsung untuk validasi perpindahan.
- `bfs(start)` menggunakan Queue manual, `visited` Set, dan menghasilkan urutan kunjungan level per level.
- `reachable_from(start)` mengembalikan seluruh area terjangkau selain area awal.
- `shortest_path(start, target)` mencari rute terpendek dengan BFS untuk keperluan penelusuran graph dan informasi rute.
- `ExplorationService` memeriksa prasyarat area (`AREA_PREREQUISITES` pada `data/seed_data.py`) sebelum perjalanan dimulai. Setiap area menyimpan daftar pilihan prasyarat (OR); salah satu pilihan sudah cukup selama seluruh area di dalam pilihan itu pernah dikunjungi. Perjalanan hanya boleh ke area tetangga langsung yang terbuka; area perantara tidak boleh dilewati walaupun sudah pernah dikunjungi. Contoh: dari Mountain pemain tidak dapat langsung ke Beach, tetapi Mountain -> Waterfall maupun River -> Waterfall dapat dilakukan langsung karena keduanya bertetangga dan Waterfall terbuka setelah River atau Mountain dikunjungi. Sebaliknya, Waterfall -> Mountain juga dapat dilakukan langsung karena Mountain terbuka setelah Forest atau Waterfall dikunjungi.

Contoh BFS dari Beach:

```text
Beach -> Forest -> River -> Cave -> Plains -> Mountain -> Waterfall -> Swamp
```

Grafik graph yang sama juga ditampilkan secara langsung pada tab **Peta Pulau (Graph)** di `gui.py`. Node diwarnai sesuai status (lokasi saat ini, sudah dikunjungi, terbuka dan dapat dituju langsung, terbuka tetapi bukan tetangga langsung, terkunci), edge putus-putus menandai jalur menuju area terkunci, dan klik ganda node tetangga langsung yang terbuka akan memanggil `GameService.travel()`.

## 5. Array List, Dictionary, dan Set

| Struktur | Lokasi | Penggunaan |
|----------|--------|------------|
| Array List (`list`) | `Inventory.order`, `seed_data.create_recipes()` | Urutan tampilan item dan daftar resep |
| Dictionary (`dict`) | `Inventory.items`, `GameService.areas/items/recipes_by_id` | Pencarian jumlah item dan data berdasarkan ID |
| Set (`set`) | `Player.visited_areas`, `GameService.visited_areas` | Mencegah duplikasi area yang sudah dikunjungi |

## 6. Hubungan Antar Modul

```text
main.py (CLI)
   |
   v
GameService
   |-- InventoryService ---- Player ---- Inventory (Dictionary + Array List)
   |-- ExplorationService -- IslandGraph (Graph + Queue untuk BFS)
   |-- CraftingService ----- Recipe, Item, CraftQueue (Queue)
   |-- ActivityHistory (Single Linked List)
   |-- ActionStack (Stack)
   `-- seed_data (Dictionary area/item, Array List resep)
```

Prinsip pemisahan:

- `models/` = representasi objek dan data.
- `structures/` = implementasi struktur data manual.
- `services/` = aturan bisnis dan integrasi alur.
- `data/` = data awal simulasi.
- `main.py` = antarmuka CLI dan validasi input pengguna.
