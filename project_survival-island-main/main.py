"""Survival Island Simulator - antarmuka Command Line Interface."""

from __future__ import annotations

from services.game_service import GameService, create_game
from structures.exceptions import EmptyStructureError

LINE = "=" * 40
THIN = "-" * 40


def print_header(game: GameService) -> None:
    area = game.current_area()
    print()
    print(LINE)
    print("SURVIVAL ISLAND SIMULATOR".center(40))
    print(LINE)
    print(f"Lokasi saat ini : {area.name}")
    print(f"Area dikunjungi : {len(game.visited_areas)}/{len(game.areas)}")
    print(THIN)


def print_menu(game: GameService) -> None:
    print_header(game)
    print("1. Lihat status pemain")
    print("2. Jelajahi area")
    print("3. Kumpulkan sumber daya")
    print("4. Lihat inventaris")
    print("5. Lihat resep crafting")
    print("6. Crafting item")
    print("7. Lihat antrean crafting")
    print("8. Lihat riwayat aktivitas")
    print("9. Undo tindakan terakhir")
    print("10. Lihat area yang dapat dijangkau")
    print("11. Istirahat (respawn sumber daya)")
    print("0. Keluar")
    print(THIN)


def read_int(prompt: str, minimum: int, maximum: int) -> int:
    """Membaca angka bulat dengan validasi rentang."""
    while True:
        raw = input(prompt).strip()
        if raw == "":
            print("Input tidak boleh kosong. Silakan coba lagi.")
            continue
        try:
            value = int(raw)
        except ValueError:
            print("Input tidak valid. Masukkan angka.")
            continue
        if value < minimum or value > maximum:
            print(f"Pilihan harus antara {minimum} dan {maximum}.")
            continue
        return value


def read_yes_no(prompt: str) -> bool:
    while True:
        raw = input(prompt).strip().lower()
        if raw in {"y", "ya"}:
            return True
        if raw in {"n", "tidak"}:
            return False
        print("Masukkan 'y' untuk ya atau 'n' untuk tidak.")


def show_status(game: GameService) -> None:
    player = game.player
    progress = game.goal_progress()
    print("\n=== STATUS PEMAIN ===")
    print(f"Nama            : {player.name}")
    print(f"Lokasi saat ini : {game.current_area().name}")
    print(f"Area dikunjungi : {progress['visited_areas']}/{progress['total_areas']}")
    print(f"Jenis item      : {player.inventory.unique_item_count()}")
    print(f"Total item      : {player.inventory.total_quantity()}")
    print(f"Daftar area     : {', '.join(game.visited_display())}")
    buildings = game.buildings_display()
    if buildings:
        print(f"Bangunan        : {'; '.join(buildings)}")
    print(THIN)
    print(
        f"Tujuan simulasi : kunjungi seluruh {progress['total_areas']} area "
        "dan buat minimal 1 peralatan."
    )
    area_status = "selesai" if progress["all_areas_visited"] else "belum selesai"
    craft_status = "selesai" if progress["has_crafted"] else "belum selesai"
    print(f"- Menjelajahi seluruh area : {area_status} "
          f"({progress['visited_areas']}/{progress['total_areas']})")
    print(f"- Membuat peralatan        : {craft_status}")
    if progress["completed"]:
        print("Status tujuan   : SELESAI. Selamat, kamu berhasil bertahan hidup!")


def explore(game: GameService) -> None:
    reachable = game.reachable_areas()
    print(
        f"\nArea tetangga langsung yang dapat dituju dari {game.current_area().name} "
        "(tanpa melewati area perantara):"
    )
    for index, area in enumerate(reachable, start=1):
        print(
            f"{index}. {area.name} "
            f"(rute: {game.current_area().name} -> {area.name})"
        )
    locked = game.locked_areas()
    if locked:
        print("\nArea masih terkunci:")
        for area in locked:
            print(f"- {area.name} (kunjungi {game.prerequisite_text(area.area_id)} dulu)")
    print("0. Kembali")
    choice = read_int("Pilih area: ", 0, len(reachable))
    if choice == 0:
        return
    target = reachable[choice - 1]
    route = game.path_to(target.area_id)
    try:
        area = game.travel(target.area_id)
    except ValueError as error:
        print(f"Gagal berpindah: {error}")
        return
    route_text = " -> ".join(area_item.name for area_item in route)
    print(f"Berhasil berpindah ke {area.name} melalui rute: {route_text}.")
    area_buildings = game.area_buildings_display(area.area_id)
    if area_buildings:
        print(f"Bangunan di area ini: {', '.join(area_buildings)}")
    resources = area.show_resources()
    if resources:
        detail = ", ".join(
            f"{game.item_name(item_id)} ({quantity})" for item_id, quantity in resources
        )
        print(f"Sumber daya tersedia: {detail}")
    else:
        print("Area ini tidak memiliki sumber daya yang tersisa.")


def collect(game: GameService) -> None:
    area = game.current_area()
    resources = area.show_resources()
    if not resources:
        print(f"\nTidak ada sumber daya yang dapat dikumpulkan di {area.name}.")
        return

    print(f"\nSumber daya {area.name}:")
    for index, (item_id, quantity) in enumerate(resources, start=1):
        tool_text = game.gather_tool_text(item_id)
        suffix = f" [butuh: {tool_text}]" if tool_text else ""
        print(f"{index}. {game.item_name(item_id)} ({quantity}){suffix}")
    print("0. Kembali")
    choice = read_int("Pilih item: ", 0, len(resources))
    if choice == 0:
        return

    item_id, available = resources[choice - 1]
    tool_text = game.gather_tool_text(item_id)
    if tool_text and not game.can_gather(item_id):
        print(
            f"Gagal mengumpulkan: kamu memerlukan alat {tool_text} "
            f"untuk mengambil {game.item_name(item_id)}."
        )
        return
    quantity = read_int(
        f"Jumlah yang dikumpulkan (1-{available}): ", 1, available
    )
    try:
        game.collect(item_id, quantity)
    except ValueError as error:
        print(f"Gagal mengumpulkan: {error}")
        return
    print(f"Berhasil mengumpulkan {quantity} {game.item_name(item_id)}.")


def show_inventory(game: GameService) -> None:
    items = game.inventory_display()
    print("\n=== INVENTARIS ===")
    if not items:
        print("Inventaris kosong. Kumpulkan sumber daya terlebih dahulu.")
        return
    for index, (_, name, quantity) in enumerate(items, start=1):
        print(f"{index}. {name}: {quantity}")
    print(THIN)
    print(f"Total jenis item: {len(items)}")
    print(f"Total seluruh item: {sum(quantity for _, _, quantity in items)}")


def show_recipes(game: GameService) -> None:
    print("\n=== RESEP CRAFTING ===")
    for index, recipe in enumerate(game.recipes, start=1):
        result_name = game.item_name(recipe.result_item_id)
        print(f"{index}. {recipe.name}")
        print(f"   Bahan & alat : {game.recipe_requirements_text(recipe)}")
        print(f"   Hasil        : {recipe.result_quantity} {result_name}")
        location_text = game.building_allowed_areas_text(recipe.result_item_id)
        if location_text:
            print(f"   Lokasi       : {location_text}")


def crafting(game: GameService) -> None:
    print("\n=== CRAFTING ITEM ===")
    for index, recipe in enumerate(game.recipes, start=1):
        print(f"{index}. {recipe.name} ({game.recipe_requirements_text(recipe)})")
    print("0. Kembali")
    choice = read_int("Pilih resep: ", 0, len(game.recipes))
    if choice == 0:
        return

    recipe = game.recipes[choice - 1]
    print(f"\nResep: {recipe.name}")
    for item_id, required in recipe.requirements.items():
        owned = game.player.inventory.get_quantity(item_id)
        print(f"- {game.item_name(item_id)}: butuh {required}, dimiliki {owned}")
    for tool_id in recipe.required_tools:
        owned = game.player.inventory.get_quantity(tool_id)
        status = "dimiliki" if owned > 0 else "belum dimiliki"
        print(f"- Alat {game.item_name(tool_id)}: {status} (tidak dikonsumsi)")
    location_text = game.building_allowed_areas_text(recipe.result_item_id)
    if location_text:
        print(f"- Lokasi pembangunan: {location_text} (saat ini: {game.current_area().name})")

    print("1. Proses langsung")
    print("2. Masukkan ke antrean crafting")
    print("0. Batal")
    mode = read_int("Pilih cara crafting: ", 0, 2)
    if mode == 0:
        return

    try:
        if mode == 1:
            result = game.craft(recipe.recipe_id)
            print(
                f"Crafting berhasil: {result['result_quantity']} "
                f"{result['result_name']} ditambahkan ke inventaris."
            )
        else:
            game.enqueue_craft(recipe.recipe_id)
            print(
                f"Permintaan {recipe.name} masuk ke antrean "
                f"(posisi {game.craft_queue.size()})."
            )
    except ValueError as error:
        print(f"Crafting gagal: {error}")


def show_queue(game: GameService) -> None:
    queue_items = game.queue_display()
    print("\n=== ANTREAN CRAFTING (FIFO) ===")
    if not queue_items:
        print("Antrean crafting kosong.")
        return
    for request in queue_items:
        print(f"{request['number']}. {request['recipe_name']}")
    print(THIN)
    if not read_yes_no("Proses permintaan terdepan? (y/n): "):
        return
    try:
        result = game.process_next_craft()
    except EmptyStructureError:
        print("Antrean crafting kosong.")
        return
    if result["type"] == "craft_failed":
        print(result["message"])
    else:
        print(
            f"Permintaan {result['recipe_name']} berhasil diproses: "
            f"{result['result_quantity']} {result['result_name']} ditambahkan."
        )


def show_history(game: GameService) -> None:
    entries = game.history_display()
    print("\n=== RIWAYAT AKTIVITAS ===")
    if not entries:
        print("Belum ada aktivitas yang tercatat.")
        return
    for entry in entries:
        print(f"{entry['number']}. [{entry['timestamp']}] {entry['activity']}")


def undo(game: GameService) -> None:
    action = game.undo_preview()
    print("\n=== UNDO TINDAKAN TERAKHIR ===")
    if action is None:
        print("Tidak ada tindakan yang dapat dibatalkan (Stack undo kosong).")
        return

    print(
        f"Tindakan teratas: mengumpulkan {action['quantity']} "
        f"{action['item_name']} di {action['area_name']}."
    )
    if not read_yes_no("Batalkan tindakan ini? (y/n): "):
        print("Undo dibatalkan.")
        return

    result = game.undo()
    print(result["message"])


def show_bfs(game: GameService) -> None:
    order = game.bfs_order()
    reachable = game.reachable_areas()
    print(f"\n=== PENELUSURAN BFS DARI {game.current_area().name.upper()} ===")
    print("Urutan BFS : " + " -> ".join(area.name for area in order))
    if reachable:
        print(
            f"Area tetangga langsung yang dapat dituju sekarang ({len(reachable)}):"
        )
        for index, area in enumerate(reachable, start=1):
            print(f"{index}. {area.name}")
    else:
        print("Tidak ada area tetangga langsung yang dapat dituju saat ini.")
    print(
        "Catatan: perjalanan hanya ke area tetangga langsung; area lain "
        "dicapai bertahap melalui jalur graph."
    )
    locked = game.locked_areas()
    if locked:
        print(f"Area masih terkunci ({len(locked)}):")
        for area in locked:
            print(f"- {area.name} (kunjungi {game.prerequisite_text(area.area_id)} dulu)")


def rest(game: GameService) -> None:
    restored = game.rest()
    print("\n=== ISTIRAHAT ===")
    print("Sumber daya pulih bertahap (+25% kapasitas, minimal 1 unit) hingga penuh.")
    if restored:
        print("Sumber daya yang bertambah:")
        print(game.respawn_summary(restored))
    else:
        print("Seluruh sumber daya pulau masih penuh.")


def dispatch(game: GameService, choice: int) -> bool:
    """Menjalankan menu terpilih. Mengembalikan False jika pemain keluar."""
    if choice == 0:
        return False
    if choice == 1:
        show_status(game)
    elif choice == 2:
        explore(game)
    elif choice == 3:
        collect(game)
    elif choice == 4:
        show_inventory(game)
    elif choice == 5:
        show_recipes(game)
    elif choice == 6:
        crafting(game)
    elif choice == 7:
        show_queue(game)
    elif choice == 8:
        show_history(game)
    elif choice == 9:
        undo(game)
    elif choice == 10:
        show_bfs(game)
    elif choice == 11:
        rest(game)
    return True


def main() -> None:
    game = create_game()
    goal_notified = False

    print(LINE)
    print("SURVIVAL ISLAND SIMULATOR".center(40))
    print("Simulasi bertahan hidup di pulau".center(40))
    print(LINE)
    print(f"Lokasi awal: {game.current_area().name}")
    print("Inventaris: Kosong")

    try:
        while True:
            print_menu(game)
            choice = read_int("Pilih menu: ", 0, 11)
            if not dispatch(game, choice):
                break
            if not goal_notified and game.goal_completed():
                print("\n*** TUJUAN SIMULASI SELESAI! ***")
                print("Kamu telah menjelajahi seluruh area dan membuat peralatan.")
                goal_notified = True
    except (EOFError, KeyboardInterrupt):
        print("\n\nSimulasi dihentikan oleh pengguna.")

    print("\nSimulasi selesai. Terima kasih.")


if __name__ == "__main__":
    main()
