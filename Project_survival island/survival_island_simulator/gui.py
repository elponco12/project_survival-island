"""Survival Island Simulator - antarmuka grafis berbasis Tkinter."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from services.game_service import GameService, create_game
from structures.exceptions import EmptyStructureError


class SurvivalIslandGUI:
    """Aplikasi GUI yang membungkus seluruh fitur GameService."""

    def __init__(self, root: tk.Tk, game: GameService | None = None) -> None:
        self.root = root
        self.game = game or create_game()
        self.goal_notified = False
        self._travel_ids: set[str] = set()
        self._recipe_ids: set[str] = set()

        self.root.title("Survival Island Simulator")
        self.root.geometry("1080x720")
        self.root.minsize(920, 620)

        self._configure_style()
        self._build_header()
        self._build_toolbar()
        self._build_notebook()
        self._build_status_bar()

        self.refresh_all()

    # ------------------------------------------------------------------
    # Konstruksi tampilan
    # ------------------------------------------------------------------
    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        style.configure("Header.TLabel", font=("Segoe UI", 10))
        style.configure("Value.TLabel", font=("Segoe UI", 10, "bold"))
        style.configure("Section.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Hint.TLabel", foreground="#555555")
        style.configure("Treeview", rowheight=26)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("Primary.TButton", font=("Segoe UI", 9, "bold"))

    def _build_header(self) -> None:
        header = ttk.Frame(self.root, padding=(16, 10, 16, 8))
        header.pack(fill=tk.X)

        title_row = ttk.Frame(header)
        title_row.pack(fill=tk.X)
        ttk.Label(title_row, text="SURVIVAL ISLAND SIMULATOR", style="Title.TLabel").pack(
            side=tk.LEFT
        )
        self.goal_badge_var = tk.StringVar(value="")
        ttk.Label(title_row, textvariable=self.goal_badge_var, style="Value.TLabel").pack(
            side=tk.RIGHT
        )

        info_row = ttk.Frame(header, padding=(0, 8, 0, 0))
        info_row.pack(fill=tk.X)
        self.location_var = tk.StringVar()
        self.visited_var = tk.StringVar()
        self.goal_var = tk.StringVar()
        ttk.Label(info_row, text="Lokasi: ", style="Header.TLabel").pack(side=tk.LEFT)
        ttk.Label(info_row, textvariable=self.location_var, style="Value.TLabel").pack(
            side=tk.LEFT, padx=(0, 24)
        )
        ttk.Label(info_row, text="Area dikunjungi: ", style="Header.TLabel").pack(
            side=tk.LEFT
        )
        ttk.Label(info_row, textvariable=self.visited_var, style="Value.TLabel").pack(
            side=tk.LEFT, padx=(0, 24)
        )
        ttk.Label(info_row, text="Tujuan: ", style="Header.TLabel").pack(side=tk.LEFT)
        ttk.Label(info_row, textvariable=self.goal_var, style="Value.TLabel").pack(
            side=tk.LEFT
        )

        self.goal_progress = ttk.Progressbar(header, mode="determinate", maximum=100)
        self.goal_progress.pack(fill=tk.X, pady=(8, 0))

    def _build_toolbar(self) -> None:
        toolbar = ttk.Frame(self.root, padding=(16, 0, 16, 8))
        toolbar.pack(fill=tk.X)
        ttk.Button(
            toolbar, text="Muat Ulang", command=self.refresh_all
        ).pack(side=tk.LEFT)
        ttk.Button(
            toolbar, text="Istirahat (Respawn)", command=self.rest_action
        ).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(
            toolbar, text="Undo Pengumpulan Terakhir", command=self.undo_action
        ).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Label(
            toolbar,
            text="Klik ganda area pada tab Jelajahi untuk langsung pergi.",
            style="Hint.TLabel",
        ).pack(side=tk.RIGHT)

    def _build_notebook(self) -> None:
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 8))

        self.tab_status = ttk.Frame(self.notebook, padding=12)
        self.tab_explore = ttk.Frame(self.notebook, padding=12)
        self.tab_collect = ttk.Frame(self.notebook, padding=12)
        self.tab_inventory = ttk.Frame(self.notebook, padding=12)
        self.tab_craft = ttk.Frame(self.notebook, padding=12)
        self.tab_queue = ttk.Frame(self.notebook, padding=12)
        self.tab_history = ttk.Frame(self.notebook, padding=12)
        self.tab_bfs = ttk.Frame(self.notebook, padding=12)

        tabs = [
            (self.tab_status, "Status"),
            (self.tab_explore, "Jelajahi"),
            (self.tab_collect, "Kumpulkan"),
            (self.tab_inventory, "Inventaris"),
            (self.tab_craft, "Resep & Crafting"),
            (self.tab_queue, "Antrean"),
            (self.tab_history, "Riwayat"),
            (self.tab_bfs, "Jangkauan (BFS)"),
        ]
        for frame, label in tabs:
            self.notebook.add(frame, text=f" {label} ")

        self._build_tab_status()
        self._build_tab_explore()
        self._build_tab_collect()
        self._build_tab_inventory()
        self._build_tab_craft()
        self._build_tab_queue()
        self._build_tab_history()
        self._build_tab_bfs()

    def _make_tree(
        self,
        parent: ttk.Frame,
        columns: tuple[str, ...],
        headings: dict[str, str],
        widths: dict[str, int],
        height: int = 12,
    ) -> ttk.Treeview:
        container = ttk.Frame(parent)
        container.pack(fill=tk.BOTH, expand=True)
        tree = ttk.Treeview(
            container,
            columns=columns,
            show="headings",
            height=height,
            selectmode="browse",
        )
        for column in columns:
            tree.heading(column, text=headings[column])
            tree.column(column, width=widths[column], anchor=tk.W, stretch=True)
        scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        return tree

    # ---------------------------------------------------------------- Status
    def _build_tab_status(self) -> None:
        ttk.Label(self.tab_status, text="Status Pemain", style="Section.TLabel").pack(
            anchor=tk.W
        )
        self.status_name_var = tk.StringVar()
        self.status_location_var = tk.StringVar()
        self.status_visited_var = tk.StringVar()
        self.status_items_var = tk.StringVar()
        self.status_areas_var = tk.StringVar()
        self.status_buildings_var = tk.StringVar()
        self.status_goal_var = tk.StringVar()

        info = ttk.Frame(self.tab_status, padding=(0, 10, 0, 0))
        info.pack(fill=tk.X)
        rows = [
            ("Nama", self.status_name_var),
            ("Lokasi saat ini", self.status_location_var),
            ("Area dikunjungi", self.status_visited_var),
            ("Jenis item / total item", self.status_items_var),
            ("Daftar area dikunjungi", self.status_areas_var),
            ("Bangunan", self.status_buildings_var),
        ]
        for index, (label, variable) in enumerate(rows):
            ttk.Label(info, text=f"{label}:").grid(
                row=index, column=0, sticky=tk.W, padx=(0, 12), pady=3
            )
            ttk.Label(info, textvariable=variable, style="Value.TLabel").grid(
                row=index, column=1, sticky=tk.W, pady=3
            )
            info.columnconfigure(1, weight=1)

        goal_box = ttk.LabelFrame(
            self.tab_status,
            text="Tujuan Simulasi",
            padding=10,
        )
        goal_box.pack(fill=tk.X, pady=(16, 0))
        ttk.Label(
            goal_box,
            text=(
                "Kunjungi seluruh 8 area dan buat minimal 1 peralatan. "
                "Area terkunci perlu dikunjungi area prasyaratnya terlebih dahulu."
            ),
            wraplength=900,
        ).pack(anchor=tk.W)
        ttk.Label(
            goal_box, textvariable=self.status_goal_var, style="Value.TLabel"
        ).pack(anchor=tk.W, pady=(6, 0))

    # --------------------------------------------------------------- Jelajahi
    def _build_tab_explore(self) -> None:
        ttk.Label(
            self.tab_explore,
            text="Area Terbuka yang Dapat Dituju",
            style="Section.TLabel",
        ).pack(anchor=tk.W)
        self.explore_tree = self._make_tree(
            self.tab_explore,
            columns=("area", "rute"),
            headings={"area": "Area", "rute": "Rute"},
            widths={"area": 160, "rute": 650},
            height=7,
        )
        self.explore_tree.bind("<Double-1>", lambda _event: self.travel_selected())
        ttk.Button(
            self.tab_explore,
            text="Pergi ke Area Terpilih",
            style="Primary.TButton",
            command=self.travel_selected,
        ).pack(anchor=tk.W, pady=(8, 14))

        ttk.Label(
            self.tab_explore,
            text="Area Masih Terkunci",
            style="Section.TLabel",
        ).pack(anchor=tk.W)
        self.locked_tree = self._make_tree(
            self.tab_explore,
            columns=("area", "prasyarat"),
            headings={"area": "Area", "prasyarat": "Harus Dikunjungi Dulu"},
            widths={"area": 160, "prasyarat": 650},
            height=5,
        )

    # -------------------------------------------------------------- Kumpulkan
    def _build_tab_collect(self) -> None:
        self.collect_header_var = tk.StringVar()
        ttk.Label(
            self.tab_collect, textvariable=self.collect_header_var, style="Section.TLabel"
        ).pack(anchor=tk.W)
        self.collect_tree = self._make_tree(
            self.tab_collect,
            columns=("item", "jumlah", "alat"),
            headings={"item": "Sumber Daya", "jumlah": "Tersedia", "alat": "Alat Diperlukan"},
            widths={"item": 260, "jumlah": 110, "alat": 430},
            height=10,
        )
        controls = ttk.Frame(self.tab_collect, padding=(0, 10, 0, 0))
        controls.pack(fill=tk.X)
        ttk.Label(controls, text="Jumlah:").pack(side=tk.LEFT)
        self.collect_qty_var = tk.StringVar(value="1")
        ttk.Spinbox(
            controls, from_=1, to=9999, width=8, textvariable=self.collect_qty_var
        ).pack(side=tk.LEFT, padx=(8, 12))
        ttk.Button(
            controls,
            text="Kumpulkan",
            style="Primary.TButton",
            command=self.collect_selected,
        ).pack(side=tk.LEFT)
        ttk.Label(
            controls,
            text="Ikan butuh Pancing; Daging/Kulit hewan butuh Tombak, Pedang batu, atau Pisau.",
            style="Hint.TLabel",
        ).pack(side=tk.LEFT, padx=(16, 0))

    # --------------------------------------------------------------- Inventaris
    def _build_tab_inventory(self) -> None:
        ttk.Label(self.tab_inventory, text="Inventaris Pemain", style="Section.TLabel").pack(
            anchor=tk.W
        )
        self.inventory_tree = self._make_tree(
            self.tab_inventory,
            columns=("item", "jumlah"),
            headings={"item": "Item", "jumlah": "Jumlah"},
            widths={"item": 600, "jumlah": 150},
            height=13,
        )
        self.inventory_summary_var = tk.StringVar()
        ttk.Label(
            self.tab_inventory,
            textvariable=self.inventory_summary_var,
            style="Value.TLabel",
        ).pack(anchor=tk.W, pady=(8, 0))

    # ----------------------------------------------------------- Resep/Crafting
    def _build_tab_craft(self) -> None:
        ttk.Label(self.tab_craft, text="Resep Crafting", style="Section.TLabel").pack(
            anchor=tk.W
        )
        self.recipe_tree = self._make_tree(
            self.tab_craft,
            columns=("resep", "bahan", "hasil", "lokasi"),
            headings={
                "resep": "Resep",
                "bahan": "Bahan & Alat",
                "hasil": "Hasil",
                "lokasi": "Lokasi Bangunan",
            },
            widths={"resep": 170, "bahan": 390, "hasil": 170, "lokasi": 170},
            height=11,
        )
        self.recipe_tree.bind("<<TreeviewSelect>>", self._on_recipe_selected)
        self.recipe_detail_var = tk.StringVar(
            value="Pilih resep untuk melihat detail bahan yang dimiliki."
        )
        ttk.Label(
            self.tab_craft,
            textvariable=self.recipe_detail_var,
            style="Hint.TLabel",
            wraplength=950,
        ).pack(anchor=tk.W, pady=(8, 0))
        controls = ttk.Frame(self.tab_craft, padding=(0, 8, 0, 0))
        controls.pack(fill=tk.X)
        ttk.Button(
            controls,
            text="Craft Langsung",
            style="Primary.TButton",
            command=self.craft_selected,
        ).pack(side=tk.LEFT)
        ttk.Button(
            controls,
            text="Masukkan ke Antrean",
            command=self.enqueue_selected,
        ).pack(side=tk.LEFT, padx=(8, 0))

    # ---------------------------------------------------------------- Antrean
    def _build_tab_queue(self) -> None:
        self.queue_header_var = tk.StringVar()
        ttk.Label(
            self.tab_queue, textvariable=self.queue_header_var, style="Section.TLabel"
        ).pack(anchor=tk.W)
        self.queue_tree = self._make_tree(
            self.tab_queue,
            columns=("no", "resep"),
            headings={"no": "No", "resep": "Resep"},
            widths={"no": 80, "resep": 700},
            height=11,
        )
        ttk.Button(
            self.tab_queue,
            text="Proses Permintaan Terdepan (FIFO)",
            style="Primary.TButton",
            command=self.process_queue,
        ).pack(anchor=tk.W, pady=(10, 0))

    # ---------------------------------------------------------------- Riwayat
    def _build_tab_history(self) -> None:
        ttk.Label(self.tab_history, text="Riwayat Aktivitas", style="Section.TLabel").pack(
            anchor=tk.W
        )
        self.history_tree = self._make_tree(
            self.tab_history,
            columns=("no", "waktu", "aktivitas"),
            headings={"no": "No", "waktu": "Waktu", "aktivitas": "Aktivitas"},
            widths={"no": 70, "waktu": 110, "aktivitas": 700},
            height=14,
        )

    # ---------------------------------------------------------------- BFS
    def _build_tab_bfs(self) -> None:
        ttk.Label(
            self.tab_bfs,
            text="Penelusuran Graph dari Lokasi Saat Ini",
            style="Section.TLabel",
        ).pack(anchor=tk.W)
        self.bfs_order_var = tk.StringVar()
        ttk.Label(
            self.tab_bfs,
            textvariable=self.bfs_order_var,
            style="Value.TLabel",
            wraplength=950,
        ).pack(anchor=tk.W, pady=(8, 12))

        body = ttk.Frame(self.tab_bfs)
        body.pack(fill=tk.BOTH, expand=True)
        left = ttk.Frame(body)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        right = ttk.Frame(body)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(8, 0))

        ttk.Label(left, text="Terbuka & Dapat Dijangkau", style="Section.TLabel").pack(
            anchor=tk.W
        )
        self.bfs_open_tree = self._make_tree(
            left,
            columns=("area",),
            headings={"area": "Area"},
            widths={"area": 280},
            height=12,
        )
        ttk.Label(right, text="Masih Terkunci", style="Section.TLabel").pack(
            anchor=tk.W
        )
        self.bfs_locked_tree = self._make_tree(
            right,
            columns=("area", "prasyarat"),
            headings={"area": "Area", "prasyarat": "Prasyarat"},
            widths={"area": 160, "prasyarat": 240},
            height=12,
        )

    # -------------------------------------------------------------- Status bar
    def _build_status_bar(self) -> None:
        bar = ttk.Frame(self.root, padding=(16, 0, 16, 10))
        bar.pack(fill=tk.X)
        self.status_var = tk.StringVar(
            value="Selamat datang! Mulai dari Beach dan jelajahi pulau."
        )
        ttk.Label(
            bar,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(8, 5),
        ).pack(fill=tk.X)

    # ------------------------------------------------------------------
    # Refresh data
    # ------------------------------------------------------------------
    @staticmethod
    def _clear_tree(tree: ttk.Treeview) -> None:
        for item in tree.get_children():
            tree.delete(item)

    def refresh_all(self) -> None:
        self.refresh_header()
        self.refresh_status()
        self.refresh_explore()
        self.refresh_collect()
        self.refresh_inventory()
        self.refresh_recipes()
        self.refresh_queue()
        self.refresh_history()
        self.refresh_bfs()
        self._notify_goal_if_needed()

    def refresh_header(self) -> None:
        progress = self.game.goal_progress()
        self.location_var.set(self.game.current_area().name)
        self.visited_var.set(
            f"{progress['visited_areas']}/{progress['total_areas']}"
        )
        goal_parts = [
            f"Area {'selesai' if progress['all_areas_visited'] else 'belum selesai'}",
            f"Peralatan {'selesai' if progress['has_crafted'] else 'belum selesai'}",
        ]
        self.goal_var.set(" | ".join(goal_parts))
        percent = progress["visited_areas"] / progress["total_areas"] * 100
        self.goal_progress["value"] = percent
        if progress["completed"]:
            self.goal_badge_var.set("TUJUAN SELESAI")
        elif progress["has_crafted"]:
            self.goal_badge_var.set("Sudah membuat peralatan")
        else:
            self.goal_badge_var.set("Tujuan belum selesai")

    def refresh_status(self) -> None:
        progress = self.game.goal_progress()
        player = self.game.player
        self.status_name_var.set(player.name)
        self.status_location_var.set(self.game.current_area().name)
        self.status_visited_var.set(
            f"{progress['visited_areas']}/{progress['total_areas']} area"
        )
        self.status_items_var.set(
            f"{player.inventory.unique_item_count()} jenis / "
            f"{player.inventory.total_quantity()} item"
        )
        self.status_areas_var.set(", ".join(self.game.visited_display()) or "-")
        buildings = self.game.buildings_display()
        self.status_buildings_var.set("; ".join(buildings) if buildings else "-")
        status_area = "selesai" if progress["all_areas_visited"] else "belum selesai"
        status_craft = "selesai" if progress["has_crafted"] else "belum selesai"
        self.status_goal_var.set(
            f"- Menjelajahi seluruh area: {status_area} "
            f"({progress['visited_areas']}/{progress['total_areas']})\n"
            f"- Membuat peralatan: {status_craft}\n"
            f"- Status: {'SELESAI' if progress['completed'] else 'BELUM SELESAI'}"
        )

    def refresh_explore(self) -> None:
        self._clear_tree(self.explore_tree)
        self._clear_tree(self.locked_tree)
        for area in self.game.reachable_areas():
            route = self.game.path_to(area.area_id)
            route_text = " -> ".join(item.name for item in route)
            self.explore_tree.insert(
                "", tk.END, iid=area.area_id, values=(area.name, route_text)
            )
        for area in self.game.locked_areas():
            self.locked_tree.insert(
                "",
                tk.END,
                iid=area.area_id,
                values=(area.name, self.game.prerequisite_text(area.area_id)),
            )

    def refresh_collect(self) -> None:
        area = self.game.current_area()
        self.collect_header_var.set(
            f"Sumber Daya di {area.name} - pilih item lalu tentukan jumlah"
        )
        self._clear_tree(self.collect_tree)
        for item_id, quantity in area.show_resources():
            tool_text = self.game.gather_tool_text(item_id)
            self.collect_tree.insert(
                "",
                tk.END,
                iid=item_id,
                values=(
                    self.game.item_name(item_id),
                    quantity,
                    tool_text or "Tidak ada",
                ),
            )

    def refresh_inventory(self) -> None:
        self._clear_tree(self.inventory_tree)
        items = self.game.inventory_display()
        for item_id, name, quantity in items:
            self.inventory_tree.insert(
                "", tk.END, iid=item_id, values=(name, quantity)
            )
        if not items:
            self.inventory_summary_var.set(
                "Inventaris kosong. Kumpulkan sumber daya terlebih dahulu."
            )
        else:
            total = sum(quantity for _, _, quantity in items)
            self.inventory_summary_var.set(
                f"Total jenis item: {len(items)} | Total seluruh item: {total}"
            )

    def refresh_recipes(self) -> None:
        selected = self.recipe_tree.selection()
        self._clear_tree(self.recipe_tree)
        for recipe in self.game.recipes:
            result_name = self.game.item_name(recipe.result_item_id)
            location = self.game.building_allowed_areas_text(recipe.result_item_id)
            self.recipe_tree.insert(
                "",
                tk.END,
                iid=recipe.recipe_id,
                values=(
                    recipe.name,
                    self.game.recipe_requirements_text(recipe),
                    f"{recipe.result_quantity} {result_name}",
                    location or "-",
                ),
            )
        if selected and self.recipe_tree.exists(selected[0]):
            self.recipe_tree.selection_set(selected[0])
            self._on_recipe_selected()

    def refresh_queue(self) -> None:
        self._clear_tree(self.queue_tree)
        requests = self.game.queue_display()
        for request in requests:
            self.queue_tree.insert(
                "",
                tk.END,
                iid=str(request["number"]),
                values=(request["number"], request["recipe_name"]),
            )
        self.queue_header_var.set(
            f"Antrean Crafting (FIFO) - {len(requests)} permintaan menunggu"
        )

    def refresh_history(self) -> None:
        self._clear_tree(self.history_tree)
        entries = self.game.history_display()
        if not entries:
            self.history_tree.insert(
                "", tk.END, iid="empty", values=("-", "-", "Belum ada aktivitas.")
            )
            return
        for entry in entries:
            self.history_tree.insert(
                "",
                tk.END,
                iid=str(entry["number"]),
                values=(
                    entry["number"],
                    entry["timestamp"],
                    entry["activity"],
                ),
            )

    def refresh_bfs(self) -> None:
        order = self.game.bfs_order()
        self.bfs_order_var.set(
            "Urutan BFS: " + " -> ".join(area.name for area in order)
        )
        self._clear_tree(self.bfs_open_tree)
        self._clear_tree(self.bfs_locked_tree)
        for area in self.game.reachable_areas():
            self.bfs_open_tree.insert("", tk.END, iid=area.area_id, values=(area.name,))
        for area in self.game.locked_areas():
            self.bfs_locked_tree.insert(
                "",
                tk.END,
                iid=area.area_id,
                values=(area.name, self.game.prerequisite_text(area.area_id)),
            )

    def _notify_goal_if_needed(self) -> None:
        if not self.goal_notified and self.game.goal_completed():
            self.goal_notified = True
            messagebox.showinfo(
                "Tujuan Selesai",
                "Selamat! Kamu telah menjelajahi seluruh area dan membuat peralatan.",
                parent=self.root,
            )

    def set_status(self, message: str) -> None:
        self.status_var.set(message)

    # ------------------------------------------------------------------
    # Aksi pengguna
    # ------------------------------------------------------------------
    def travel_selected(self) -> None:
        selection = self.explore_tree.selection()
        if not selection:
            messagebox.showwarning(
                "Pilih Area", "Silakan pilih area tujuan terlebih dahulu.",
                parent=self.root,
            )
            return
        area_id = selection[0]
        route_text = " -> ".join(
            area.name for area in self.game.path_to(area_id)
        )
        try:
            area = self.game.travel(area_id)
        except ValueError as error:
            messagebox.showerror("Gagal Berpindah", str(error), parent=self.root)
            return
        self.refresh_all()
        self.set_status(
            f"Berhasil berpindah ke {area.name} melalui rute: {route_text}."
        )

    def collect_selected(self) -> None:
        selection = self.collect_tree.selection()
        if not selection:
            messagebox.showwarning(
                "Pilih Sumber Daya",
                "Silakan pilih sumber daya yang ingin dikumpulkan.",
                parent=self.root,
            )
            return
        item_id = selection[0]
        try:
            quantity = int(self.collect_qty_var.get().strip())
        except ValueError:
            messagebox.showerror(
                "Jumlah Tidak Valid",
                "Jumlah harus berupa angka bulat.",
                parent=self.root,
            )
            return
        try:
            self.game.collect(item_id, quantity)
        except ValueError as error:
            messagebox.showerror("Gagal Mengumpulkan", str(error), parent=self.root)
            return
        item_name = self.game.item_name(item_id)
        self.refresh_all()
        self.set_status(f"Berhasil mengumpulkan {quantity} {item_name}.")

    def _on_recipe_selected(self, _event: object = None) -> None:
        selection = self.recipe_tree.selection()
        if not selection:
            self.recipe_detail_var.set(
                "Pilih resep untuk melihat detail bahan yang dimiliki."
            )
            return
        recipe = self.game.recipes_by_id[selection[0]]
        parts: list[str] = []
        for item_id, required in recipe.requirements.items():
            owned = self.game.player.inventory.get_quantity(item_id)
            parts.append(
                f"{self.game.item_name(item_id)}: butuh {required}, dimiliki {owned}"
            )
        for tool_id in recipe.required_tools:
            owned = self.game.player.inventory.get_quantity(tool_id)
            parts.append(
                f"Alat {self.game.item_name(tool_id)}: "
                f"{'dimiliki' if owned > 0 else 'belum dimiliki'}"
            )
        self.recipe_detail_var.set(" | ".join(parts))

    def _selected_recipe_id(self) -> str | None:
        selection = self.recipe_tree.selection()
        if not selection:
            messagebox.showwarning(
                "Pilih Resep", "Silakan pilih resep terlebih dahulu.",
                parent=self.root,
            )
            return None
        return selection[0]

    def craft_selected(self) -> None:
        recipe_id = self._selected_recipe_id()
        if recipe_id is None:
            return
        try:
            result = self.game.craft(recipe_id)
        except ValueError as error:
            messagebox.showerror("Crafting Gagal", str(error), parent=self.root)
            return
        self.refresh_all()
        self._on_recipe_selected()
        self.set_status(
            f"Crafting berhasil: {result['result_quantity']} "
            f"{result['result_name']} ditambahkan ke inventaris."
        )

    def enqueue_selected(self) -> None:
        recipe_id = self._selected_recipe_id()
        if recipe_id is None:
            return
        try:
            request = self.game.enqueue_craft(recipe_id)
        except ValueError as error:
            messagebox.showerror("Gagal Masuk Antrean", str(error), parent=self.root)
            return
        self.refresh_all()
        self.set_status(
            f"Permintaan {request['recipe_name']} masuk ke antrean "
            f"(posisi {self.game.craft_queue.size()})."
        )

    def process_queue(self) -> None:
        try:
            result = self.game.process_next_craft()
        except EmptyStructureError:
            messagebox.showinfo(
                "Antrean Kosong", "Antrean crafting masih kosong.", parent=self.root
            )
            return
        if result["type"] == "craft_failed":
            messagebox.showerror(
                "Crafting Antrean Gagal", result["message"], parent=self.root
            )
            self.refresh_all()
            self.set_status(result["message"])
            return
        self.refresh_all()
        self.set_status(
            f"Permintaan {result['recipe_name']} berhasil diproses: "
            f"{result['result_quantity']} {result['result_name']} ditambahkan."
        )

    def undo_action(self) -> None:
        action = self.game.undo_preview()
        if action is None:
            messagebox.showinfo(
                "Undo Kosong",
                "Tidak ada tindakan yang dapat dibatalkan (Stack undo kosong).",
                parent=self.root,
            )
            return
        confirmed = messagebox.askyesno(
            "Konfirmasi Undo",
            f"Batalkan pengumpulan {action['quantity']} {action['item_name']} "
            f"di {action['area_name']}?",
            parent=self.root,
        )
        if not confirmed:
            self.set_status("Undo dibatalkan.")
            return
        result = self.game.undo()
        if result["success"]:
            self.set_status(result["message"])
            self.refresh_all()
        else:
            messagebox.showerror("Undo Ditolak", result["message"], parent=self.root)
            self.refresh_all()
            self.set_status(result["message"])

    def rest_action(self) -> None:
        restored = self.game.rest()
        self.refresh_all()
        if restored:
            summary = self.game.respawn_summary(restored)
            self.set_status(f"Istirahat - sumber daya pulih: {summary}")
            messagebox.showinfo(
                "Istirahat",
                f"Sumber daya pulau pulih kembali:\n\n{summary}",
                parent=self.root,
            )
        else:
            message = "Beristirahat, tetapi seluruh sumber daya pulau masih penuh."
            self.set_status(message)
            messagebox.showinfo("Istirahat", message, parent=self.root)


def main() -> None:
    root = tk.Tk()
    SurvivalIslandGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
