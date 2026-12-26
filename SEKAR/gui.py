"""Antarmuka desktop SEKAR (Sistem Evaluasi Kelayakan Asistensi Rakyat)."""
import csv
import sqlite3
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from models import Warga
from ahp_logic import MetodeAHP, CRITERIA, AHPError

BG = "#F3F6F8"
WHITE = "#FFFFFF"
BORDER = "#E4EAED"
PRIMARY = "#16A6A3"
PRIMARY_DARK = "#062F32"
SIDEBAR = "#062F32"
TEXT = "#172B2D"
MUTED = "#718487"
CORAL = "#E46D6D"
GOLD = "#E8A23A"
GREEN = "#168A70"


class AplikasiSEKAR:
    def __init__(self, root, database, user):
        self.root, self.db, self.user = root, database, user
        self.root.title("SEKAR | Sistem Evaluasi Kelayakan Asistensi Rakyat")
        self.root.geometry("1440x900")
        self.root.minsize(1180, 760)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass
        self.root.configure(bg=BG)
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.style.configure("Treeview", font=("Segoe UI", 9), rowheight=36,
                             background=WHITE, fieldbackground=WHITE, foreground=TEXT,
                             borderwidth=0)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                             background="#EAF1F2", foreground=PRIMARY_DARK,
                             relief="flat", padding=(10, 11))
        self.style.map("Treeview", background=[("selected", "#DCE8ED")],
                       foreground=[("selected", TEXT)])
        self.style.configure("TButton", font=("Segoe UI", 9), padding=(12, 9),
                             background="#EDF2F5", foreground=PRIMARY_DARK, borderwidth=0)
        self.style.map("TButton", background=[("active", "#DCE8ED")])
        self.style.configure("Primary.TButton", font=("Segoe UI", 9, "bold"),
                             background=PRIMARY, foreground=WHITE, padding=(14, 10))
        self.style.map("Primary.TButton", background=[("active", PRIMARY_DARK)],
                       foreground=[("active", WHITE)])
        self.style.configure("TEntry", padding=(10, 9), fieldbackground=WHITE,
                             foreground=TEXT, bordercolor=BORDER)
        self.style.configure("TCombobox", padding=(8, 7), fieldbackground=WHITE)
        self.current_page = "Dashboard"
        self.current_matrix = self.db.load_matrix()
        self.ahp = MetodeAHP(self.current_matrix)
        self.ahp_result = self.ahp.calculate()
        self.rankings = []
        self._layout()
        self.pending_keyword = ""
        self.calculate_rankings()
        self.navigate("Dashboard")

    def _layout(self):
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=250)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=SIDEBAR)
        brand.pack(fill="x", padx=22, pady=(25, 38))
        logo_path = os.path.join(os.path.dirname(__file__), "assets", "sekar_logo.png")
        try:
            self.logo_image = tk.PhotoImage(file=logo_path)
            logo = tk.Label(brand, image=self.logo_image, bg=SIDEBAR, bd=0)
            logo.pack(anchor="w", pady=(0, 13))
        except tk.TclError:
            tk.Label(brand, text="S", bg="#E7F7F5", fg=PRIMARY_DARK,
                     font=("Segoe UI", 22, "bold"), width=3, height=1).pack(anchor="w", pady=(0, 13))
        tk.Label(brand, text="SEKAR", bg=SIDEBAR, fg=WHITE,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(brand, text="SOCIAL ASSISTANCE\nDECISION SUPPORT", bg=SIDEBAR, fg="#A9C4C2",
                 font=("Segoe UI", 7, "bold"), justify="left").pack(anchor="w", pady=(4, 0))

        tk.Label(self.sidebar, text="WORKSPACE", bg=SIDEBAR, fg="#7FA5A2",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=25, pady=(0, 12))
        self.nav_buttons = {}
        menu_items = [
            ("Dashboard", "▦"), ("Data Warga", "♙"),
            ("Bobot Kriteria AHP", "◈"), ("Hasil Perankingan", "☷")
        ]
        for name, symbol in menu_items:
            button = tk.Button(
                self.sidebar, text=f"  {symbol}    {name}", anchor="w",
                font=("Segoe UI", 9), relief="flat", bd=0,
                bg=SIDEBAR, fg="#B7CECC", padx=18, pady=13,
                activebackground="#16494A", activeforeground=WHITE,
                cursor="hand2", command=lambda page=name: self.navigate(page)
            )
            button.pack(fill="x", padx=13, pady=3)
            self.nav_buttons[name] = button

        tk.Frame(self.sidebar, bg="#1B5555", height=1).pack(fill="x", padx=22, pady=(22, 16))
        tk.Label(self.sidebar, text="SELEKSI BERBASIS AHP", bg=SIDEBAR, fg="#7FA5A2",
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", padx=25)

        bottom = tk.Frame(self.sidebar, bg="#0B3A3D", padx=14, pady=14)
        bottom.pack(side="bottom", fill="x", padx=13, pady=16)
        tk.Button(bottom, text="↪  Keluar", anchor="w", bg="#16494A", fg="#F2B7B4",
                  activebackground="#20595A", activeforeground=WHITE, relief="flat",
                  bd=0, font=("Segoe UI", 9, "bold"), padx=12, pady=10,
                  cursor="hand2", command=self.logout).pack(fill="x", pady=(0, 12))
        user_row = tk.Frame(bottom, bg="#0B3A3D")
        user_row.pack(fill="x")
        tk.Label(user_row, text=(self.user.full_name[:1] or "A").upper(),
                 bg="#D7EFEB", fg=PRIMARY_DARK, font=("Segoe UI", 11, "bold"),
                 width=3, height=1).pack(side="left")
        user_info = tk.Frame(user_row, bg="#0B3A3D")
        user_info.pack(side="left", padx=9, fill="x", expand=True)
        tk.Label(user_info, text=self.user.full_name, bg="#0B3A3D", fg=WHITE,
                 font=("Segoe UI", 8, "bold"), wraplength=145).pack(anchor="w")
        tk.Label(user_info, text=self.user.role, bg="#0B3A3D", fg="#A9C4C2",
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 0))

        self.content_host = tk.Frame(self.root, bg=BG)
        self.content_host.pack(side="left", fill="both", expand=True)
        self.content_canvas = tk.Canvas(self.content_host, bg=BG, highlightthickness=0)
        self.content_scrollbar = ttk.Scrollbar(self.content_host, orient="vertical",
                                                command=self.content_canvas.yview)
        self.content_canvas.configure(yscrollcommand=self.content_scrollbar.set)
        self.content_scrollbar.pack(side="right", fill="y")
        self.content_canvas.pack(side="left", fill="both", expand=True)
        self.content = tk.Frame(self.content_canvas, bg=BG)
        self.content_window = self.content_canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.content.bind("<Configure>", lambda _e: self.content_canvas.configure(
            scrollregion=self.content_canvas.bbox("all")))
        self.content_canvas.bind("<Configure>", lambda e: self.content_canvas.itemconfigure(
            self.content_window, width=e.width))

        def _scroll_content(event):
            if getattr(event, "num", None) == 4:
                self.content_canvas.yview_scroll(-3, "units")
            elif getattr(event, "num", None) == 5:
                self.content_canvas.yview_scroll(3, "units")
            elif getattr(event, "delta", 0):
                self.content_canvas.yview_scroll((-1 if event.delta > 0 else 1) * 3, "units")
        self.content_canvas.bind("<Enter>", lambda _e: (self.root.bind_all("<MouseWheel>", _scroll_content),
                                                          self.root.bind_all("<Button-4>", _scroll_content),
                                                          self.root.bind_all("<Button-5>", _scroll_content)))
        self.content_canvas.bind("<Leave>", lambda _e: (self.root.unbind_all("<MouseWheel>"),
                                                          self.root.unbind_all("<Button-4>"),
                                                          self.root.unbind_all("<Button-5>")))

    def navigate(self, page):
        self.current_page = page
        for name, button in self.nav_buttons.items():
            button.configure(bg="#16494A" if name == page else SIDEBAR,
                             fg="#7DE0D2" if name == page else "#B7CECC",
                             font=("Segoe UI", 9, "bold" if name == page else "normal"),
                             highlightthickness=0)
        if page == "Dashboard":
            self.show_dashboard()
        elif page == "Data Warga":
            self.show_data_warga()
        elif page == "Bobot Kriteria AHP":
            self.show_ahp()
        else:
            self.show_ranking()

    def _clear(self):
        for child in self.content.winfo_children():
            child.destroy()

    def _page_heading(self, title, subtitle):
        head = tk.Frame(self.content, bg=BG)
        head.pack(fill="x", padx=30, pady=(25, 18))
        tk.Label(head, text=title, bg=BG, fg=TEXT,
                 font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(head, text=subtitle, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(5, 0))
        tk.Frame(head, bg="#DCE5EA", height=1).pack(fill="x", pady=(16, 0))

    def _card(self, parent, padx=16, pady=14):
        return tk.Frame(parent, bg=WHITE, highlightbackground=BORDER,
                        highlightthickness=1, padx=padx, pady=pady)

    def calculate_rankings(self):
        self.ahp = MetodeAHP(self.current_matrix)
        self.ahp_result = self.ahp.calculate()
        self.rankings = self.ahp.rank(self.db.get_all_warga(), quota=10)
        self.db.update_ranking_results([item[0] for item in self.rankings])

    def show_dashboard(self):
        self._clear()
        self._page_heading("Dashboard", "Pantau data warga, prioritas bantuan, dan hasil evaluasi dalam satu ruang kerja.")
        body = tk.Frame(self.content, bg=BG)
        body.pack(fill="both", expand=True, padx=30, pady=(0, 28))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=0, minsize=285)
        body.rowconfigure(1, weight=1)

        # Bar pencarian dan identitas petugas
        toolbar = tk.Frame(body, bg=BG)
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        self.search_var = tk.StringVar()
        search = ttk.Entry(toolbar, textvariable=self.search_var, width=36)
        search.pack(side="left", ipady=7)
        search.bind("<Return>", lambda _e: self._search_from_dashboard())
        ttk.Button(toolbar, text="Cari warga", command=self._search_from_dashboard).pack(side="left", padx=8)
        tk.Label(toolbar, text=f"Petugas aktif  ·  {self.user.full_name}", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right", padx=3)

        main = tk.Frame(body, bg=BG)
        main.grid(row=1, column=0, sticky="nsew", padx=(0, 18))
        hero = tk.Frame(main, bg=PRIMARY_DARK, padx=26, pady=23)
        hero.pack(fill="x", pady=(0, 16))
        tk.Label(hero, text="SEKAR", bg=PRIMARY_DARK, fg="#7DE0D2",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(hero, text="Keputusan yang lebih terukur.\nBantuan yang lebih tepat sasaran.",
                 bg=PRIMARY_DARK, fg=WHITE, font=("Segoe UI", 19, "bold"),
                 justify="left").pack(anchor="w", pady=(7, 6))
        tk.Label(hero, text="Sistem pendukung keputusan seleksi calon penerima bantuan sosial menggunakan metode AHP.",
                 bg=PRIMARY_DARK, fg="#B8D1CE", font=("Segoe UI", 9),
                 wraplength=760, justify="left").pack(anchor="w", pady=(0, 14))
        ttk.Button(hero, text="Kelola bobot kriteria  →", style="Primary.TButton",
                   command=lambda: self.navigate("Bobot Kriteria AHP")).pack(anchor="w")

        total = len(self.rankings)
        selected = sum(1 for item in self.rankings if item[0].status == "Masuk Kuota")
        stats = tk.Frame(main, bg=BG)
        stats.pack(fill="x", pady=(0, 16))
        stats.columnconfigure((0, 1, 2, 3), weight=1, uniform="stats")
        stat_values = [
            ("TOTAL WARGA", str(total), "Data terdaftar", "#2C7A7B"),
            ("MASUK KUOTA", str(selected), "Maksimal 10 warga", GREEN),
            ("DI LUAR KUOTA", str(max(0, total-selected)), "Prioritas berikutnya", CORAL),
            ("CONSISTENCY RATIO", f"{self.ahp_result['cr']:.3f}",
             "Konsisten" if self.ahp_result["consistent"] else "Perlu ditinjau",
             GREEN if self.ahp_result["consistent"] else GOLD)
        ]
        for idx, (label, value, note, color) in enumerate(stat_values):
            card = self._card(stats, 15, 15)
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))
            tk.Label(card, text=label, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 7, "bold")).pack(anchor="w")
            tk.Label(card, text=value, bg=WHITE, fg=color,
                     font=("Segoe UI", 21, "bold")).pack(anchor="w", pady=(7, 1))
            tk.Label(card, text=note, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 7)).pack(anchor="w")

        lower = tk.Frame(main, bg=BG)
        lower.pack(fill="both", expand=True)
        weights_card = self._card(lower, 17, 15)
        weights_card.pack(fill="x", pady=(0, 15))
        tk.Label(weights_card, text="Distribusi bobot kriteria", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 11))
        # Ringkas dan mudah dibaca: tampilkan lima bobot terbesar sebagai progress bar.
        top_weights = sorted(self.ahp_result["weights"].items(), key=lambda x: x[1], reverse=True)[:5]
        for name, weight in top_weights:
            line = tk.Frame(weights_card, bg=WHITE)
            line.pack(fill="x", pady=4)
            tk.Label(line, text=name, bg=WHITE, fg=MUTED, width=25, anchor="w",
                     font=("Segoe UI", 8)).pack(side="left")
            bar_bg = tk.Frame(line, bg="#EAF0F1", height=8)
            bar_bg.pack(side="left", fill="x", expand=True, padx=10)
            bar = tk.Frame(bar_bg, bg=PRIMARY, height=8)
            bar.place(relx=0, rely=0, relheight=1, relwidth=max(0.015, min(1, weight * 5)))
            tk.Label(line, text=f"{weight*100:.1f}%", bg=WHITE, fg=TEXT,
                     width=7, anchor="e", font=("Segoe UI", 8, "bold")).pack(side="right")

        table_card = self._card(lower, 16, 15)
        table_card.pack(fill="both", expand=True)
        table_head = tk.Frame(table_card, bg=WHITE)
        table_head.pack(fill="x", pady=(0, 10))
        tk.Label(table_head, text="Kandidat prioritas", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        ttk.Button(table_head, text="Lihat semua  →",
                   command=lambda: self.navigate("Hasil Perankingan")).pack(side="right")
        columns = ("rank", "nama", "score", "status")
        tree = ttk.Treeview(table_card, columns=columns, show="headings", height=5)
        for col, label, width in [("rank", "No.", 55), ("nama", "Nama calon", 220),
                                  ("score", "Skor AHP", 110), ("status", "Status seleksi", 145)]:
            tree.heading(col, text=label)
            tree.column(col, width=width, minwidth=55, stretch=True, anchor="w")
        tree.pack(fill="both", expand=True)
        tree.tag_configure("odd", background="#F5F9F9")
        for index, (warga, score, _scores) in enumerate(self.rankings[:5], 1):
            tree.insert("", "end", iid=warga.nik,
                        values=(f"{index:02d}", warga.nama, f"{score:.4f}", warga.status),
                        tags=("odd",) if index % 2 == 0 else ())

        detail = self._card(body, 18, 17)
        detail.grid(row=1, column=1, sticky="nsew")
        tk.Label(detail, text="Sorotan kandidat", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(detail, text="Kandidat dengan skor tertinggi saat ini.", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8), wraplength=230, justify="left").pack(anchor="w", pady=(5, 12))
        detail_body = tk.Frame(detail, bg=WHITE)
        detail_body.pack(fill="both", expand=True)
        if self.rankings:
            warga, score, scores = self.rankings[0]
            self._detail_content(detail_body, warga, score, scores, 1)
        else:
            tk.Label(detail_body, text="Belum ada data warga. Tambahkan data untuk memulai seleksi.",
                     bg=WHITE, fg=MUTED, wraplength=230, justify="left").pack(anchor="w", pady=10)
        ttk.Button(detail, text="Buka hasil perankingan", style="Primary.TButton",
                   command=lambda: self.navigate("Hasil Perankingan")).pack(fill="x", pady=(14, 0))

    def _search_from_dashboard(self):
        self.pending_keyword = self.search_var.get().strip()
        self.navigate("Data Warga")

    def _show_detail(self, tree, detail_body):
        selection = tree.selection()
        if not selection:
            return
        nik = str(selection[0])  # iid baris = NIK (string), bukan angka hasil konversi Tk
        for index, (warga, score, scores) in enumerate(self.rankings, 1):
            if warga.nik == nik:
                for child in detail_body.winfo_children():
                    child.destroy()
                self._detail_content(detail_body, warga, score, scores, index)
                break

    def _detail_content(self, parent, warga, score, scores, rank):
        tk.Label(parent, text=f"Peringkat #{rank}", bg=WHITE, fg=PRIMARY,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(14, 5))
        tk.Label(parent, text=warga.nama, bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 13, "bold"), wraplength=245).pack(anchor="w")
        tk.Label(parent, text=f"NIK: {warga.nik}", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(3, 12))
        tk.Label(parent, text=f"Skor akhir  {score:.4f}", bg="#EEF4F6", fg=PRIMARY_DARK,
                 font=("Segoe UI", 11, "bold"), padx=10, pady=10).pack(fill="x")
        tk.Label(parent, text=warga.status, bg=WHITE,
                 fg="#27866B" if warga.status == "Masuk Kuota" else CORAL,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=12)
        tk.Label(parent, text="Profil singkat", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        for label, value in [("Umur", f"{warga.umur} tahun"), ("Pekerjaan", warga.pekerjaan),
                             ("Pendapatan", f"Rp{warga.pendapatan:,.0f}"),
                             ("Desil", str(warga.desil)), ("Tanggungan", str(warga.jumlah_tanggungan)),
                             ("Disabilitas", warga.disabilitas)]:
            tk.Label(parent, text=f"{label}: {value}", bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 8), wraplength=245, justify="left").pack(anchor="w", pady=2)
        tk.Label(parent, text="Skor kriteria", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(12, 5))
        for name, value in zip(CRITERIA, scores):
            tk.Label(parent, text=f"{name}: {value:.2f}", bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 8)).pack(anchor="w")

    def show_data_warga(self):
        self._clear()
        self._page_heading("Data Warga", "Kelola data calon penerima bantuan sosial.")
        wrap = tk.Frame(self.content, bg=BG)
        wrap.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        toolbar = tk.Frame(wrap, bg=BG)
        toolbar.pack(fill="x", pady=(0, 12))
        search_var = tk.StringVar(value=self.pending_keyword)
        self.pending_keyword = ""
        search_entry = ttk.Entry(toolbar, textvariable=search_var, width=35)
        search_entry.pack(side="left", ipady=5)
        search_entry.bind("<Return>", lambda _e: refresh())
        ttk.Button(toolbar, text="Cari", command=lambda: refresh()).pack(side="left", padx=6)
        ttk.Button(toolbar, text="Tambah Warga", style="Primary.TButton",
                   command=lambda: self.warga_form(refresh)).pack(side="right")
        card = self._card(wrap)
        card.pack(fill="both", expand=True)
        columns = ("nik","nama","umur","pekerjaan","pendapatan","desil","tanggungan","status")
        tree = ttk.Treeview(card, columns=columns, show="headings")
        headings = [("nik","NIK",150),("nama","Nama",170),("umur","Umur",60),
                    ("pekerjaan","Pekerjaan",130),("pendapatan","Pendapatan",110),
                    ("desil","Desil",55),("tanggungan","Tanggungan",85),("status","Status",120)]
        for col, label, width in headings:
            tree.heading(col, text=label); tree.column(col, width=width, minwidth=65, stretch=True, anchor="w")
        tree_scroll = ttk.Scrollbar(card, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        tree.tag_configure("odd", background="#F8FAFC")
        def refresh():
            tree.delete(*tree.get_children())
            for row_index, warga in enumerate(self.db.get_all_warga(search_var.get())):
                tree.insert("", "end", iid=warga.nik, values=(warga.nik,warga.nama,warga.umur,warga.pekerjaan,
                    f"{warga.pendapatan:,.0f}",warga.desil,warga.jumlah_tanggungan,warga.status),
                    tags=("odd",) if row_index % 2 else ())
        def selected_nik():
            sel = tree.selection()
            return str(sel[0]) if sel else None
        actions = tk.Frame(wrap, bg=BG)
        actions.pack(fill="x", pady=12)
        ttk.Button(actions, text="Edit Data", command=lambda: self._edit_selected(selected_nik(), refresh)).pack(side="left")
        ttk.Button(actions, text="Hapus Data", command=lambda: self._delete_selected(selected_nik(), refresh)).pack(side="left", padx=8)
        ttk.Button(actions, text="Hitung Ulang AHP", command=self._recalculate_and_refresh).pack(side="right")
        refresh()

    def _edit_selected(self, nik, refresh):
        if not nik:
            messagebox.showwarning("Pilih data", "Pilih satu warga terlebih dahulu.")
            return
        warga = self.db.get_warga_by_nik(nik)
        if warga is None:
            messagebox.showerror("Data tidak ditemukan", "Data warga tersebut sudah tidak tersedia.")
            refresh()
            return
        self.warga_form(refresh, warga)

    def _delete_selected(self, nik, refresh):
        if not nik:
            messagebox.showwarning("Pilih data", "Pilih satu warga terlebih dahulu.")
            return
        if messagebox.askyesno("Konfirmasi", "Hapus data warga yang dipilih?"):
            self.db.delete_warga(nik)
            self._recalculate_and_refresh()
            refresh()

    def warga_form(self, on_saved, warga=None):
        dialog = tk.Toplevel(self.root)
        dialog.title("Form Data Warga")
        dialog.geometry("570x700")
        dialog.configure(bg=BG)
        dialog.transient(self.root)
        dialog.wait_visibility()   # grab_set hanya valid setelah jendela tampil
        dialog.grab_set()
        title = "Edit Data Warga" if warga else "Tambah Data Warga"
        tk.Label(dialog, text=title, bg=BG, fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=22, pady=18)
        form = self._card(dialog, 20, 16); form.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        fields = [
            ("NIK","nik","entry"),("Nama lengkap","nama","entry"),("Umur","umur","entry"),
            ("Pekerjaan","pekerjaan",["Tidak bekerja","Buruh harian","Petani","Nelayan","Pedagang kecil","Pekerja informal","Karyawan","Wiraswasta","PNS"]),
            ("Status perkawinan","status_perkawinan",["Belum kawin","Kawin","Cerai hidup","Cerai mati"]),
            ("Pendapatan per bulan (Rp)","pendapatan","entry"),("Desil (1-10)","desil","entry"),
            ("Kondisi rumah","kondisi_rumah",["Tidak layak","Kurang layak","Semi permanen","Layak","Permanen"]),
            ("Jumlah tanggungan","jumlah_tanggungan","entry"),
            ("Pendidikan","pendidikan",["Tidak sekolah","SD","SMP","SMA/SMK","Diploma","Sarjana"]),
            ("Aset","aset",["Tidak ada","Rendah","Sedang","Tinggi"]),
            ("Disabilitas","disabilitas",["Ya","Tidak"])
        ]
        variables = {}
        for label, key, kind in fields:
            row = tk.Frame(form, bg=WHITE); row.pack(fill="x", pady=4)
            tk.Label(row, text=label, bg=WHITE, fg=MUTED, width=23,
                     anchor="w", font=("Segoe UI", 8)).pack(side="left")
            initial = ""
            if warga:
                value = getattr(warga, key)
                # float 450000.0 harus tampil 450000, bukan "450000.0" (penyebab nilai membengkak 10x saat disimpan)
                initial = f"{value:.0f}" if key == "pendapatan" else str(value)
            var = tk.StringVar(value=initial)
            variables[key] = var
            if isinstance(kind, list):
                widget = ttk.Combobox(row, textvariable=var, values=kind, state="readonly", width=27)
            else:
                widget = ttk.Entry(row, textvariable=var, width=30)
                if key == "nik" and warga:
                    widget.configure(state="readonly")
            widget.pack(side="right", fill="x", expand=True, ipady=3)
        def to_int(key, label):
            text = variables[key].get().strip()
            if not text.lstrip("-").isdigit():
                raise ValueError(f"{label} harus berupa angka bulat.")
            return int(text)

        def to_rupiah(key, label):
            # Terima "1.500.000", "1,500,000", "Rp 1500000"; pendapatan dianggap bilangan bulat rupiah.
            text = variables[key].get().lower().replace("rp", "").replace(" ", "")
            digits = text.replace(".", "").replace(",", "")
            if not digits.isdigit():
                raise ValueError(f"{label} harus berupa angka (contoh: 1500000).")
            return float(digits)

        def save():
            try:
                item = Warga(
                    nik=variables["nik"].get().strip(), nama=variables["nama"].get().strip(),
                    umur=to_int("umur", "Umur"), pekerjaan=variables["pekerjaan"].get(),
                    status_perkawinan=variables["status_perkawinan"].get(),
                    pendapatan=to_rupiah("pendapatan", "Pendapatan"),
                    desil=to_int("desil", "Desil"), kondisi_rumah=variables["kondisi_rumah"].get(),
                    jumlah_tanggungan=to_int("jumlah_tanggungan", "Jumlah tanggungan"),
                    pendidikan=variables["pendidikan"].get(), aset=variables["aset"].get(),
                    disabilitas=variables["disabilitas"].get()
                )
                if not item.nik or not item.nama or len(item.nik) != 16 or not item.nik.isdigit():
                    raise ValueError("NIK harus terdiri dari 16 digit dan nama wajib diisi.")
                if not 0 <= item.umur <= 120 or not 1 <= item.desil <= 10 or item.pendapatan < 0 or item.jumlah_tanggungan < 0:
                    raise ValueError("Periksa kembali umur, pendapatan, desil (1-10), dan tanggungan.")
                if any(not str(getattr(item, key)).strip() for key in
                       ("pekerjaan","status_perkawinan","kondisi_rumah","pendidikan","aset","disabilitas")):
                    raise ValueError("Lengkapi seluruh pilihan kriteria.")
                if warga is None and self.db.nik_exists(item.nik):
                    raise ValueError("NIK sudah terdaftar. Gunakan menu Edit Data untuk mengubahnya.")
                if warga is not None:
                    # pertahankan hasil lama; akan dihitung ulang setelah disimpan
                    item.skor_akhir, item.status = warga.skor_akhir, warga.status
                self.db.save_warga(item)
                self._recalculate_and_refresh()
                dialog.destroy()
                on_saved()
            except ValueError as exc:
                messagebox.showerror("Validasi data", str(exc), parent=dialog)
            except sqlite3.Error as exc:
                messagebox.showerror("Kesalahan database", f"Data gagal disimpan:\n{exc}", parent=dialog)
        ttk.Button(form, text="Simpan Data", style="Primary.TButton", command=save).pack(fill="x", pady=(14, 0))

    def show_ahp(self):
        self._clear()
        self._page_heading("Bobot Kriteria AHP", "Isi perbandingan berpasangan menggunakan skala Saaty 1/9 sampai 9.")
        outer = tk.Frame(self.content, bg=BG); outer.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        info = self._card(outer); info.pack(fill="x", pady=(0, 12))
        tk.Label(info, text="Petunjuk: nilai 1 berarti sama penting; 3, 5, 7, 9 menunjukkan tingkat kepentingan yang meningkat. Nilai kebalikannya dapat ditulis sebagai 1/3, 1/5, dan seterusnya.",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 8), wraplength=1000, justify="left").pack(anchor="w")
        panel = self._card(outer, 12, 12); panel.pack(fill="both", expand=True)
        canvas = tk.Canvas(panel, bg=WHITE, highlightthickness=0)
        scrollbar = ttk.Scrollbar(panel, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=WHITE)
        inner.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True); scrollbar.pack(side="right", fill="y")

        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind("<Enter>", lambda _e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda _e: canvas.unbind_all("<MouseWheel>"))
        canvas.bind("<Destroy>", lambda _e: canvas.unbind_all("<MouseWheel>"))
        tk.Label(inner, text="Kriteria pertama", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 8, "bold")).grid(row=0,column=0,sticky="w",padx=5,pady=5)
        tk.Label(inner, text="Kriteria pembanding", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 8, "bold")).grid(row=0,column=1,sticky="w",padx=5,pady=5)
        tk.Label(inner, text="Nilai Saaty", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 8, "bold")).grid(row=0,column=2,sticky="w",padx=5,pady=5)
        self.ahp_entries = {}
        row_index = 1
        for i in range(len(CRITERIA)):
            for j in range(i+1, len(CRITERIA)):
                tk.Label(inner, text=CRITERIA[i], bg=WHITE, fg=MUTED,
                         font=("Segoe UI", 8)).grid(row=row_index,column=0,sticky="w",padx=5,pady=3)
                tk.Label(inner, text=CRITERIA[j], bg=WHITE, fg=MUTED,
                         font=("Segoe UI", 8)).grid(row=row_index,column=1,sticky="w",padx=5,pady=3)
                var = tk.StringVar(value=MetodeAHP.format_saaty(self.current_matrix[i][j]))
                ttk.Entry(inner, textvariable=var, width=14).grid(row=row_index,column=2,padx=5,pady=3)
                self.ahp_entries[(i,j)] = var
                row_index += 1
        bottom = tk.Frame(outer, bg=BG); bottom.pack(fill="x", pady=12)
        self.cr_label = tk.Label(bottom, text=f"CR saat ini: {self.ahp_result['cr']:.4f}",
                                 bg=BG, fg=PRIMARY, font=("Segoe UI", 10, "bold"))
        self.cr_label.pack(side="left")
        ttk.Button(bottom, text="Hitung & Simpan Bobot", style="Primary.TButton",
                   command=self._calculate_ahp_from_form).pack(side="right")

    def _calculate_ahp_from_form(self):
        try:
            values = {}
            for (i, j), variable in self.ahp_entries.items():
                try:
                    values[(i, j)] = MetodeAHP.parse_saaty(variable.get())
                except AHPError as exc:
                    raise AHPError(f"{CRITERIA[i]} vs {CRITERIA[j]}: {exc}")
            matrix = MetodeAHP.matrix_from_upper_values(values)
            candidate = MetodeAHP(matrix)
            result = candidate.calculate()
            if not result["consistent"]:
                if not messagebox.askyesno("Matriks belum konsisten",
                    f"CR = {result['cr']:.4f} (harus < 0,1). Simpan matriks ini untuk diperbaiki nanti?"):
                    return
            self.current_matrix = matrix
            self.db.save_matrix(matrix)
            self.calculate_rankings()
            self.cr_label.configure(text=f"CR: {result['cr']:.4f} — {'Konsisten' if result['consistent'] else 'Tidak konsisten'}")
            messagebox.showinfo("Perhitungan AHP",
                f"Bobot berhasil dihitung.\nLambda maks: {result['lambda_max']:.4f}\nCI: {result['ci']:.4f}\nCR: {result['cr']:.4f}\nStatus: {'Konsisten' if result['consistent'] else 'Tidak konsisten'}")
        except (ValueError, AHPError, sqlite3.Error) as exc:
            messagebox.showerror("Input AHP tidak valid", str(exc))

    def show_ranking(self):
        self._clear()
        self._page_heading("Hasil Perankingan", "Urutan skor tertinggi. Kuota penerima ditetapkan maksimal 10 warga.")
        wrap = tk.Frame(self.content, bg=BG); wrap.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        top = tk.Frame(wrap, bg=BG); top.pack(fill="x", pady=(0, 12))
        tk.Label(top, text=f"CR = {self.ahp_result['cr']:.4f}  |  " +
                 ("Konsisten" if self.ahp_result["consistent"] else "Tidak konsisten"),
                 bg=BG, fg=PRIMARY if self.ahp_result["consistent"] else CORAL,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        ttk.Button(top, text="Ekspor CSV", style="Primary.TButton",
                   command=self.export_csv).pack(side="right")
        card = self._card(wrap); card.pack(fill="both", expand=True)
        columns = ("rank","nik","nama","score","status")
        tree = ttk.Treeview(card, columns=columns, show="headings")
        for col,label,width in [("rank","Peringkat",85),("nik","NIK",170),
                                ("nama","Nama",220),("score","Skor Akhir",130),
                                ("status","Status Seleksi",160)]:
            tree.heading(col,text=label); tree.column(col,width=width,anchor="w")
        tree_scroll = ttk.Scrollbar(card, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        for index,(warga,score,_scores) in enumerate(self.rankings,1):
            tree.insert("", "end", values=(index,warga.nik,warga.nama,f"{score:.6f}",warga.status))
        tk.Label(wrap, text="Catatan: 'Masuk Kuota' menunjukkan 10 peringkat teratas, atau seluruh warga jika jumlah data kurang dari 10. Hasil AHP merupakan alat bantu keputusan dan perlu diverifikasi petugas.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8), wraplength=1000,
                 justify="left").pack(anchor="w", pady=(10,0))

    def export_csv(self):
        if not self.rankings:
            messagebox.showwarning("Data kosong", "Belum ada data untuk diekspor.")
            return
        path = filedialog.asksaveasfilename(
            title="Simpan hasil perankingan", defaultextension=".csv",
            filetypes=[("CSV UTF-8","*.csv")], initialfile="hasil_perankingan_sekar.csv")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file, delimiter=";")
                writer.writerow(["Peringkat","NIK","Nama","Skor AHP","Status Seleksi"])
                for index,(warga,score,_scores) in enumerate(self.rankings,1):
                    writer.writerow([index,warga.nik,warga.nama,f"{score:.6f}",warga.status])
            messagebox.showinfo("Ekspor berhasil", f"Laporan tersimpan di:\n{path}")
        except OSError as exc:
            messagebox.showerror("Gagal ekspor", str(exc))

    def _recalculate_and_refresh(self):
        self.calculate_rankings()
        if self.current_page == "Dashboard":
            self.show_dashboard()
        elif self.current_page == "Hasil Perankingan":
            self.show_ranking()

    def logout(self):
        if messagebox.askyesno("Konfirmasi keluar", "Anda yakin ingin keluar dari SEKAR?"):
            self.root.destroy()


# Alias kompatibilitas untuk proyek lama yang masih mengimpor nama kelas sebelumnya.
AplikasiSIPBANSOS = AplikasiSEKAR
