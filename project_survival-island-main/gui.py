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

        self._configure_window()
        self._configure_style()
        self._build_header()
        self._build_toolbar()
        self._build_status_bar()
        self._build_notebook()
        self._build_menu()

        self.root.protocol("WM_DELETE_WINDOW", self.confirm_exit)
        self.root.bind("<Control-q>", lambda _event: self.confirm_exit())
        self.root.bind("<Control-r>", lambda _event: self.reset_game())
        self.root.bind("<Alt-Left>", lambda _event: self.back_to_status())

        self.refresh_all()

    # ------------------------------------------------------------------
    # Konstruksi tampilan
    # ------------------------------------------------------------------
    def _configure_window(self) -> None:
        """Atur ukuran jendela agar selalu muat di layar (termasuk taskbar)."""
        self.root.title("Survival Island Simulator")
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        width = min(1120, max(860, screen_w - 80))
        # Sisakan ruang untuk judul jendela, menu, dan taskbar Windows.
        height = min(760, max(600, screen_h - 130))
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height - 80) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(min(880, width), min(600, height))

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
        style.configure("Danger.TButton", font=("Segoe UI", 9, "bold"), foreground="#b91c1c")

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
        ttk.Button(
            toolbar,
            text="Keluar",
            style="Danger.TButton",
            command=self.confirm_exit,
        ).pack(side=tk.RIGHT)
        ttk.Label(
            toolbar,
            text="Klik ganda area pada tab Jelajahi / Peta Pulau untuk langsung pergi.",
            style="Hint.TLabel",
        ).pack(side=tk.RIGHT, padx=(0, 12))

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
        self.tab_diagram = ttk.Frame(self.notebook, padding=12)

        self._tabs = [
            (self.tab_status, "Status"),
            (self.tab_explore, "Jelajahi"),
            (self.tab_collect, "Kumpulkan"),
            (self.tab_inventory, "Inventaris"),
            (self.tab_craft, "Resep & Crafting"),
            (self.tab_queue, "Antrean"),
            (self.tab_history, "Riwayat"),
            (self.tab_bfs, "Jangkauan (BFS)"),
            (self.tab_diagram, "Peta Pulau (Graph)"),
        ]
        for frame, label in self._tabs:
            self.notebook.add(frame, text=f" {label} ")

        self._build_tab_status()
        self._build_tab_explore()
        self._build_tab_collect()
        self._build_tab_inventory()
        self._build_tab_craft()
        self._build_tab_queue()
        self._build_tab_history()
        self._build_tab_bfs()
        self._build_tab_diagram()

    def _build_menu(self) -> None:
        """Menu bar: Berkas (reset/keluar), Navigasi (pindah/kembali), Bantuan."""
        self.menubar = tk.Menu(self.root)

        berkas = tk.Menu(self.menubar, tearoff=0)
        berkas.add_command(
            label="Mulai Ulang Permainan", accelerator="Ctrl+R", command=self.reset_game
        )
        berkas.add_separator()
        berkas.add_command(
            label="Keluar", accelerator="Ctrl+Q", command=self.confirm_exit
        )
        self.menubar.add_cascade(label="Berkas", menu=berkas)

        navigasi = tk.Menu(self.menubar, tearoff=0)
        navigasi.add_command(
            label="Kembali ke Status", accelerator="Alt+Left", command=self.back_to_status
        )
        navigasi.add_separator()
        for frame, label in self._tabs:
            navigasi.add_command(
                label=label, command=lambda f=frame: self.notebook.select(f)
            )
        self.menubar.add_cascade(label="Navigasi", menu=navigasi)

        bantuan = tk.Menu(self.menubar, tearoff=0)
        bantuan.add_command(label="Cara Bermain", command=self.show_help)
        bantuan.add_command(label="Tentang", command=self.show_about)
        self.menubar.add_cascade(label="Bantuan", menu=bantuan)

        self.root.configure(menu=self.menubar)

    # ---------------------------------------------------------------- Diagram
    # Koordinat logis peta pulau (akan diskalakan mengikuti ukuran kanvas).
    _DIAGRAM_SIZE = (900, 500)
    _AREA_POSITIONS: dict[str, tuple[float, float]] = {
        "beach": (120, 230),
        "cave": (120, 70),
        "forest": (340, 110),
        "plains": (360, 290),
        "mountain": (570, 70),
        "waterfall": (600, 250),
        "swamp": (570, 420),
        "river": (330, 440),
    }

    def _build_tab_diagram(self) -> None:
        ttk.Label(
            self.tab_diagram,
            text="Peta Pulau - Graph Area dan Jalur (klik ganda area terbuka untuk pergi)",
            style="Section.TLabel",
        ).pack(anchor=tk.W)
        self.diagram_hint_var = tk.StringVar()
        ttk.Label(
            self.tab_diagram,
            textvariable=self.diagram_hint_var,
            style="Hint.TLabel",
        ).pack(anchor=tk.W, pady=(4, 8))

        # Legenda diletakkan di bawah dengan dua baris agar tetap terlihat
        # pada jendela yang sempit/pendek.
        legend = ttk.Frame(self.tab_diagram, padding=(0, 8, 0, 0))
        legend.pack(side=tk.BOTTOM, fill=tk.X)
        legend_row_1 = ttk.Frame(legend)
        legend_row_1.pack(fill=tk.X)
        legend_row_2 = ttk.Frame(legend, padding=(0, 4, 0, 0))
        legend_row_2.pack(fill=tk.X)
        for row, color, outline, text in (
            (legend_row_1, "#ffd166", "#d97706", "Lokasi saat ini"),
            (legend_row_1, "#d1fae5", "#059669", "Sudah dikunjungi"),
            (legend_row_1, "#dbeafe", "#2563eb", "Terbuka, belum dikunjungi"),
            (legend_row_2, "#e5e7eb", "#9ca3af", "Terkunci (prasyarat belum lengkap)"),
            (legend_row_2, "#e0e7ff", "#6366f1", "Terbuka, belum bisa dituju langsung"),
        ):
            swatch = tk.Canvas(
                row, width=18, height=18, highlightthickness=0, background="#f8fafc"
            )
            swatch.create_rectangle(2, 2, 16, 16, fill=color, outline=outline, width=2)
            swatch.pack(side=tk.LEFT, padx=(0, 4))
            ttk.Label(row, text=text, style="Hint.TLabel").pack(
                side=tk.LEFT, padx=(0, 16)
            )
        line = tk.Canvas(
            legend_row_2, width=34, height=18, highlightthickness=0, background="#f8fafc"
        )
        line.create_line(2, 9, 32, 9, fill="#64748b", width=3)
        line.pack(side=tk.LEFT, padx=(0, 4))
        ttk.Label(legend_row_2, text="Jalur terbuka", style="Hint.TLabel").pack(
            side=tk.LEFT, padx=(0, 16)
        )
        dashed = tk.Canvas(
            legend_row_2, width=34, height=18, highlightthickness=0, background="#f8fafc"
        )
        dashed.create_line(2, 9, 32, 9, fill="#9ca3af", width=2, dash=(4, 3))
        dashed.pack(side=tk.LEFT, padx=(0, 4))
        ttk.Label(legend_row_2, text="Jalur ke area terkunci", style="Hint.TLabel").pack(
            side=tk.LEFT
        )

        # Kanvas dibuat terakhir agar mengisi sisa ruang dan tidak menggeser
        # legenda keluar dari jendela.
        self.diagram_canvas = tk.Canvas(
            self.tab_diagram,
            background="#f8fafc",
            highlightthickness=1,
            highlightbackground="#cbd5e1",
            height=260,
        )
        self.diagram_canvas.pack(fill=tk.BOTH, expand=True)
        self.diagram_canvas.bind("<Configure>", lambda _e: self._draw_diagram())
        self.diagram_canvas.bind("<Double-1>", self._on_diagram_double_click)

    def _diagram_transform(self, canvas: tk.Canvas) -> tuple[float, float, float]:
        width = max(canvas.winfo_width(), 50)
        height = max(canvas.winfo_height(), 50)
        logical_w, logical_h = self._DIAGRAM_SIZE
        scale = min(width / logical_w, height / logical_h)
        offset_x = (width - logical_w * scale) / 2
        offset_y = (height - logical_h * scale) / 2
        return scale, offset_x, offset_y

    def _is_area_unlocked(self, area_id: str) -> bool:
        return self.game.exploration_service.is_unlocked(area_id)

    def _draw_diagram(self) -> None:
        canvas = self.diagram_canvas
        canvas.delete("all")
        scale, offset_x, offset_y = self._diagram_transform(canvas)

        def point(x: float, y: float) -> tuple[float, float]:
            return offset_x + x * scale, offset_y + y * scale

        unlocked = {
            area_id for area_id in self.game.areas if self._is_area_unlocked(area_id)
        }
        current_id = self.game.player.current_area
        direct_neighbors = set(self.game.graph.neighbors(current_id))
        visited = self.game.visited_areas

        # 1) Gambar jalur (edge) lebih dulu agar berada di belakang node.
        drawn: set[frozenset[str]] = set()
        for area_id, neighbors in self.game.graph.adjacency_list.items():
            for neighbor in neighbors:
                key = frozenset((area_id, neighbor))
                if key in drawn:
                    continue
                drawn.add(key)
                x1, y1 = point(*self._AREA_POSITIONS[area_id])
                x2, y2 = point(*self._AREA_POSITIONS[neighbor])
                connected = area_id in unlocked and neighbor in unlocked
                canvas.create_line(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill="#64748b" if connected else "#9ca3af",
                    width=max(2, int(3 * scale)) if connected else 2,
                    dash=() if connected else (5, 4),
                )

        # 2) Gambar node area.
        box_w, box_h = 112 * scale, 46 * scale
        for area_id, area in self.game.areas.items():
            cx, cy = point(*self._AREA_POSITIONS[area_id])
            if area_id == current_id:
                fill, outline, text_color = "#ffd166", "#d97706", "#78350f"
                state_text = "Lokasi saat ini"
            elif area_id not in unlocked:
                fill, outline, text_color = "#e5e7eb", "#9ca3af", "#6b7280"
                state_text = f"Terkunci - butuh {self.game.prerequisite_text(area_id)}"
            elif area_id not in direct_neighbors:
                fill, outline, text_color = "#e0e7ff", "#6366f1", "#3730a3"
                state_text = "Terbuka - lewat area tetangga"
            elif area_id in visited:
                fill, outline, text_color = "#d1fae5", "#059669", "#065f46"
                state_text = "Sudah dikunjungi - bisa dituju"
            else:
                fill, outline, text_color = "#dbeafe", "#2563eb", "#1e3a8a"
                state_text = "Terbuka - bisa dituju"

            x1, y1 = cx - box_w / 2, cy - box_h / 2
            x2, y2 = cx + box_w / 2, cy + box_h / 2
            canvas.create_polygon(
                x1 + 12 * scale,
                y1,
                x2 - 12 * scale,
                y1,
                x2,
                y1 + 12 * scale,
                x2,
                y2 - 12 * scale,
                x2 - 12 * scale,
                y2,
                x1 + 12 * scale,
                y2,
                x1,
                y2 - 12 * scale,
                x1,
                y1 + 12 * scale,
                smooth=True,
                fill=fill,
                outline=outline,
                width=max(2, int(2 * scale)),
                tags=("area_node", f"area:{area_id}"),
            )
            canvas.create_text(
                cx,
                cy,
                text=area.name,
                font=("Segoe UI", max(8, int(11 * scale)), "bold"),
                fill=text_color,
                tags=("area_node", f"area:{area_id}"),
            )
            canvas.create_text(
                cx,
                y2 + 12 * scale,
                text=state_text,
                font=("Segoe UI", max(7, int(8 * scale))),
                fill=text_color if area_id in unlocked else "#6b7280",
                width=box_w + 70 * scale,
                justify=tk.CENTER,
                tags=("area_node", f"area:{area_id}"),
            )

        order = " -> ".join(area.name for area in self.game.bfs_order())
        self.diagram_hint_var.set(f"Urutan BFS dari lokasi saat ini: {order}")

    def _on_diagram_double_click(self, event: tk.Event) -> None:
        item = self.diagram_canvas.find_withtag("current")
        if not item:
            return
        for tag in self.diagram_canvas.gettags(item[0]):
            if tag.startswith("area:"):
                self._travel_to(tag.split(":", 1)[1])
                return

    # -------------------------------------------------------------- Menu bar
    def back_to_status(self) -> None:
        self.notebook.select(self.tab_status)

    def show_help(self) -> None:
        messagebox.showinfo(
            "Cara Bermain",
            "1. Mulai dari Beach, jelajahi area lewat tab Jelajahi atau klik ganda "
            "area tetangga langsung pada tab Peta Pulau (Graph).\n"
            "2. Perjalanan hanya ke area tetangga langsung; area perantara tidak "
            "boleh dilewati walaupun sudah pernah dikunjungi (misalnya dari "
            "Mountain tidak bisa langsung ke Beach).\n"
            "3. Kumpulkan sumber daya, lalu crafting peralatan di tab Resep & Crafting.\n"
            "4. Area terkunci terbuka setelah area prasyaratnya pernah dikunjungi.\n"
            "5. Selesaikan tujuan: kunjungi seluruh 8 area dan buat minimal 1 peralatan.\n\n"
            "Shortcut: Ctrl+Q keluar, Ctrl+R mulai ulang, Alt+Left kembali ke Status.",
            parent=self.root,
        )

    def show_about(self) -> None:
        messagebox.showinfo(
            "Tentang",
            "Survival Island Simulator\n"
            "Mini project Praktikum Struktur Data.\n"
            "Menerapkan Graph + BFS, Queue, Stack, Single Linked List, "
            "Array List, Dictionary, dan Set.",
            parent=self.root,
        )

    def reset_game(self) -> None:
        confirmed = messagebox.askyesno(
            "Mulai Ulang Permainan",
            "Yakin ingin mengulang permainan dari awal? Seluruh progres akan hilang.",
            parent=self.root,
        )
        if not confirmed:
            return
        self.game = create_game()
        self.goal_notified = False
        self.refresh_all()
        self.back_to_status()
        self.set_status("Permainan dimulai ulang. Selamat datang kembali di Beach!")

    def confirm_exit(self) -> None:
        confirmed = messagebox.askyesno(
            "Keluar",
            "Yakin ingin keluar dari Survival Island Simulator?",
            parent=self.root,
        )
        if confirmed:
            self.root.destroy()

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
            text="Area Tetangga Langsung yang Dapat Dituju (tanpa area perantara)",
            style="Section.TLabel",
        ).pack(anchor=tk.W)
        self.explore_tree = self._make_tree(
            self.tab_explore,
            columns=("area", "rute"),
            headings={"area": "Area", "rute": "Rute"},
            widths={"area": 160, "rute": 650},
            height=6,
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
            height=4,
        )

    # -------------------------------------------------------------- Kumpulkan
    def _build_tab_collect(self) -> None:
        self.collect_header_var = tk.StringVar()
        ttk.Label(
            self.tab_collect, textvariable=self.collect_header_var, style="Section.TLabel"
        ).pack(anchor=tk.W)
        # Kontrol dipasang dari bawah agar tombol tidak pernah terpotong
        # ketika jendela diperkecil.
        controls = ttk.Frame(self.tab_collect, padding=(0, 10, 0, 0))
        controls.pack(side=tk.BOTTOM, fill=tk.X)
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
        self.collect_tree = self._make_tree(
            self.tab_collect,
            columns=("item", "jumlah", "alat"),
            headings={"item": "Sumber Daya", "jumlah": "Tersedia", "alat": "Alat Diperlukan"},
            widths={"item": 260, "jumlah": 110, "alat": 430},
            height=8,
        )

    # --------------------------------------------------------------- Inventaris
    def _build_tab_inventory(self) -> None:
        ttk.Label(self.tab_inventory, text="Inventaris Pemain", style="Section.TLabel").pack(
            anchor=tk.W
        )
        self.inventory_summary_var = tk.StringVar()
        ttk.Label(
            self.tab_inventory,
            textvariable=self.inventory_summary_var,
            style="Value.TLabel",
        ).pack(side=tk.BOTTOM, anchor=tk.W, pady=(8, 0))
        self.inventory_tree = self._make_tree(
            self.tab_inventory,
            columns=("item", "jumlah"),
            headings={"item": "Item", "jumlah": "Jumlah"},
            widths={"item": 600, "jumlah": 150},
            height=12,
        )

    # ----------------------------------------------------------- Resep/Crafting
    def _build_tab_craft(self) -> None:
        ttk.Label(self.tab_craft, text="Resep Crafting", style="Section.TLabel").pack(
            anchor=tk.W
        )
        self.recipe_detail_var = tk.StringVar(
            value="Pilih resep untuk melihat detail bahan yang dimiliki."
        )
        # Tombol dan detail dipasang dari bawah agar selalu terlihat.
        controls = ttk.Frame(self.tab_craft, padding=(0, 8, 0, 0))
        controls.pack(side=tk.BOTTOM, fill=tk.X)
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
        ttk.Label(
            self.tab_craft,
            textvariable=self.recipe_detail_var,
            style="Hint.TLabel",
            wraplength=950,
        ).pack(side=tk.BOTTOM, anchor=tk.W, pady=(8, 0))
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
            height=9,
        )
        self.recipe_tree.bind("<<TreeviewSelect>>", self._on_recipe_selected)

    # ---------------------------------------------------------------- Antrean
    def _build_tab_queue(self) -> None:
        self.queue_header_var = tk.StringVar()
        ttk.Label(
            self.tab_queue, textvariable=self.queue_header_var, style="Section.TLabel"
        ).pack(anchor=tk.W)
        # Tombol dipasang dari bawah agar tetap terlihat saat jendela kecil.
        ttk.Button(
            self.tab_queue,
            text="Proses Permintaan Terdepan (FIFO)",
            style="Primary.TButton",
            command=self.process_queue,
        ).pack(side=tk.BOTTOM, anchor=tk.W, pady=(10, 0))
        self.queue_tree = self._make_tree(
            self.tab_queue,
            columns=("no", "resep"),
            headings={"no": "No", "resep": "Resep"},
            widths={"no": 80, "resep": 700},
            height=10,
        )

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
        self.refresh_diagram()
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

    def refresh_diagram(self) -> None:
        self._draw_diagram()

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
        self._travel_to(selection[0])

    def _travel_to(self, area_id: str) -> None:
        if area_id == self.game.player.current_area:
            messagebox.showinfo(
                "Sudah di Lokasi",
                f"Pemain sudah berada di {self.game.current_area().name}.",
                parent=self.root,
            )
            return
        try:
            route_text = " -> ".join(
                area.name for area in self.game.path_to(area_id)
            )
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
    try:
        root = tk.Tk()
    except tk.TclError as error:
        print(f"Gagal membuka jendela GUI: {error}")
        print("Pastikan Tkinter terpasang dan aplikasi dijalankan di desktop Windows.")
        raise SystemExit(1) from error
    SurvivalIslandGUI(root)
    # Pastikan jendela muncul di depan, tidak tersembunyi di balik terminal.
    root.deiconify()
    root.lift()
    root.attributes("-topmost", True)
    root.after(300, lambda: root.attributes("-topmost", False))
    root.focus_force()
    root.mainloop()


if __name__ == "__main__":
    main()
