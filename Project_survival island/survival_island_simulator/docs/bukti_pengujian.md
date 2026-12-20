# Bukti Pengujian

Pengujian otomatis dijalankan dengan `unittest` bawaan Python.

```bash
cd survival_island_simulator
python -m unittest discover -v
```

Hasil terakhir:

```text
Ran 70 tests in 0.006s

OK
```

Log lengkap tersimpan pada `docs/bukti_pengujian.log`.

## Pemetaan Skenario PRD ke Pengujian

| ID | Skenario | Pengujian | Status |
|----|----------|-----------|--------|
| T-01 | Program dijalankan pertama kali | `test_initial_state` | Lulus |
| T-02 | Pindah Beach -> Forest | `test_move_to_connected_area` | Lulus |
| T-03 | Pindah langsung Beach -> Waterfall ditolak | `test_move_to_unconnected_area_rejected` | Lulus |
| T-04 | Kumpulkan 2 kayu di Forest | `test_collect_updates_area_and_inventory` | Lulus |
| T-05 | Kumpulkan melebihi ketersediaan | `test_collect_more_than_available_rejected` | Lulus |
| T-06 | Kumpulkan jumlah 0/negatif | `test_collect_zero_or_negative_rejected` | Lulus |
| T-07 | Lihat inventaris kosong | `test_inventory_starts_empty`, `test_initial_state` | Lulus |
| T-08 | Crafting kapak dengan bahan cukup | `test_craft_success_consumes_materials` | Lulus |
| T-09 | Crafting kapak tanpa batu cukup | `test_craft_without_materials_does_not_change_inventory` | Lulus |
| T-10 | Dua permintaan antrean diproses FIFO | `test_queue_fifo_processing` | Lulus |
| T-11 | Proses antrean kosong | `test_queue_empty_processing_raises_controlled_error` | Lulus |
| T-12 | Riwayat aktivitas berurutan | `test_history_records_activity_in_order`, `test_append_keeps_order_and_size` | Lulus |
| T-13 | Undo pengumpulan terakhir | `test_undo_collect_returns_resource_to_area`, `test_undo_only_reverts_latest_collect` | Lulus |
| T-14 | Undo saat Stack kosong | `test_undo_empty_stack` | Lulus |
| T-15 | Undo setelah bahan dipakai crafting | `test_undo_rejected_after_materials_used_for_crafting` | Lulus |
| T-16 | BFS dari Beach | `test_bfs_and_reachable_areas`, `test_bfs_order` | Lulus |
| T-17 | Kunjungan area tidak duplikat | `test_visited_set_has_no_duplicates` | Lulus |
| T-18 | Input huruf/angka di luar pilihan | `test_read_int_retries_invalid_text`, `test_read_int_retries_out_of_range` | Lulus |
| T-19 | Menu keluar berhenti normal | `test_menu_exit_returns_false` | Lulus |
| T-20 | Pop/dequeue struktur kosong | `test_pop_empty_raises_controlled_error`, `test_dequeue_empty_raises_controlled_error` | Lulus |

## Cakupan Pengujian per Modul

| Modul | File pengujian | Jumlah tes |
|-------|----------------|-----------|
| Inventaris | `tests/test_inventory.py` | 6 |
| Single Linked List | `tests/test_linked_list.py` | 5 |
| Stack | `tests/test_stack.py` | 5 |
| Queue | `tests/test_queue.py` | 5 |
| Graph dan BFS | `tests/test_graph.py` | 9 |
| Alur simulasi terintegrasi | `tests/test_game_flow.py` | 36 |
| Validasi input CLI | `tests/test_cli_input.py` | 4 |
| **Total** | | **70** |

## Pengujian Manual CLI

Skenario berikut juga sudah dijalankan langsung melalui `python main.py`:

1. Eksplorasi Beach -> Forest, pengumpulan 2 Kayu, pembukaan inventaris, resep, riwayat, BFS, dan undo.
2. Pengumpulan Kayu dan Serat di Beach, memasukkan Obor ke antrean, lalu memproses antrean dan melihat riwayat.
3. Memasukkan teks dan angka di luar rentang pada prompt; program menampilkan pesan validasi dan meminta input ulang tanpa crash.
4. Memilih menu `0`; program menampilkan "Simulasi selesai. Terima kasih." dan berhenti normal.

## Catatan

- Pengujian antrean juga memverifikasi kasus bahan berkurang saat menunggu: permintaan gagal dengan pesan kekurangan, bahan tidak menjadi negatif, dan antrean tetap maju.
- Pengujian undo memverifikasi bahwa item yang sudah dikonsumsi crafting tidak dapat dikembalikan.
- Pengujian tambahan mencakup respawn sumber daya bertahap, syarat alat untuk memancing/berburu, crafting arang, memasak, pembuatan senjata batu bertahap (bilah batu + alat), pakaian kulit, serta penempatan rumah di area yang diizinkan.
- Pengujian antrean juga memverifikasi kegagalan ketika alat wajib hilang atau bangunan diproses di area yang salah.
