"""Dashboard: hero banner, statistik hari ini, kunjungan, peringatan stok, dan layanan unggulan."""
import tkinter as tk
from datetime import datetime

import customtkinter as ctk

from ...config import short_name, rupiah
from ..theme import (
    BORDER, CARD, DANGER, DANGER_BG, MUTED, PRIMARY, PURPLE, PURPLE_BG, SOFT, SOFT_2, SUCCESS,
    SUCCESS_BG, TEAL, TEAL_BG, TEXT, WARNING, WARNING_BG, font, status_badge,
)
from ..widgets import BaseView, Card, DataTable, StatCard, draw_microscope, make_badge, wrapped_label

ATTENTION_STYLE = {
    "expired": (DANGER, DANGER_BG),
    "low": (WARNING, WARNING_BG),
    "soon": (PURPLE, PURPLE_BG),
}

FEATURES = [
    ("🗂️", PRIMARY, SOFT, "Rekam Medis Digital", "Data pasien, riwayat kunjungan, dan SOAP tersimpan rapi."),
    ("⚡", WARNING, WARNING_BG, "Antrean & Pendaftaran Cepat", "Nomor antrean otomatis per poli, dari daftar hingga farmasi."),
    ("📦", TEAL, TEAL_BG, "Stok Obat Terkendali", "Pantau stok menipis dan kedaluwarsa sebelum terlambat."),
    ("📈", PURPLE, PURPLE_BG, "Laporan Real-time", "Statistik kunjungan dan pendapatan siap diekspor CSV."),
]


class DashboardView(BaseView):
    page_key = "dashboard"

    def build(self, **kwargs):
        user = self.app.user
        stats = self.svc.visits.stats_today()
        total_patients = self.svc.patients.count()
        clinic = self.svc.settings.get_all().get("clinic_name") or "Klinika"
        hour = datetime.now().hour
        greeting = "Selamat pagi" if hour < 11 else ("Selamat siang" if hour < 15 else ("Selamat sore" if hour < 18 else "Selamat malam"))

        # ------------------------------------------------------------ hero banner
        hero = ctk.CTkFrame(self.body, fg_color=PRIMARY, corner_radius=20)
        hero.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        hero.grid_columnconfigure(0, weight=1)

        left = ctk.CTkFrame(hero, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w", padx=(26, 8), pady=22)
        ctk.CTkLabel(left, text=f"👋  {greeting}, {short_name(user.full_name, 28)}", font=font(13),
                     text_color="#CFE0FF", anchor="w").pack(fill="x")
        ctk.CTkLabel(left, text=f"Selamat datang di {clinic}", font=font(25, "bold"), text_color="#FFFFFF",
                     anchor="w").pack(fill="x", pady=(2, 4))
        tk.Label(left, text="Kelola pendaftaran pasien, antrean poli, rekam medis SOAP, farmasi, hingga kasir "
                            "dalam satu dasbor yang cerah dan mudah digunakan.",
                 font=font(12), fg="#DCE9FF", bg=PRIMARY, justify="left", anchor="w", wraplength=520,
                 bd=0, highlightthickness=0).pack(fill="x", pady=(0, 14))

        quick = ctk.CTkFrame(left, fg_color="transparent")
        quick.pack(anchor="w")
        candidates = [("📝  Daftarkan Pasien", "pendaftaran"), ("🩺  Mulai Pemeriksaan", "pemeriksaan"),
                      ("💳  Proses Pembayaran", "kasir"), ("💊  Kelola Stok Obat", "farmasi")]
        chosen = [(text, target) for text, target in candidates if self.app.can_access(target)][:2]
        for index, (text, target) in enumerate(chosen):
            if index == 0:
                btn = ctk.CTkButton(quick, text=text, command=lambda t=target: self.app.navigate(t), height=40,
                                    corner_radius=11, width=180, font=font(12, "bold"), fg_color="#FFFFFF",
                                    hover_color=SOFT, text_color=PRIMARY)
            else:
                btn = ctk.CTkButton(quick, text=text, command=lambda t=target: self.app.navigate(t), height=40,
                                    corner_radius=11, width=180, font=font(12, "bold"), fg_color="#3B76E0",
                                    hover_color="#4A85EC", text_color="#FFFFFF")
            btn.pack(side="left", padx=(0, 10) if index == 0 else (0, 0))

        art = tk.Canvas(hero, width=216, height=146, bg=PRIMARY, highlightthickness=0, bd=0)
        art.grid(row=0, column=1, sticky="e", padx=(0, 26), pady=12)
        art.create_oval(32, 3, 184, 143, fill="#2B6AE0", outline="")
        art.create_oval(14, -2, 200, 140, outline="#4C86E8", width=2)
        art.create_oval(70, 48, 88, 66, fill="#6FA2F5", outline="")
        art.create_oval(152, 30, 164, 42, fill="#6FA2F5", outline="")
        art.create_oval(160, 112, 172, 124, fill="#6FA2F5", outline="")
        draw_microscope(art, 108, 73, 112, "#FFFFFF", "#BFDCFF", PRIMARY)

        # ------------------------------------------------------------ kartu statistik
        stats_row = ctk.CTkFrame(self.body, fg_color="transparent")
        stats_row.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        cards = [
            dict(icon="👥", icon_fg=PRIMARY, icon_bg=SOFT, title="Total Pasien", value=str(total_patients),
                 caption="Terdaftar di klinik"),
            dict(icon="🩺", icon_fg=TEAL, icon_bg=TEAL_BG, title="Kunjungan Hari Ini", value=str(stats["total"]),
                 caption=f"{stats['done']} selesai dilayani"),
            dict(icon="⏳", icon_fg=WARNING, icon_bg=WARNING_BG, title="Menunggu Dilayani", value=str(stats["waiting"]),
                 caption="Dalam antrean poli"),
            dict(icon="💰", icon_fg=SUCCESS, icon_bg=SUCCESS_BG, title="Pendapatan Hari Ini",
                 value=rupiah(stats["revenue"]), caption=f"{stats['payments']} transaksi lunas"),
        ]
        for i, opts in enumerate(cards):
            stats_row.grid_columnconfigure(i, weight=1, uniform="stat")
            StatCard(stats_row, **opts).grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 12, 0))

        # ------------------------------------------------------------ kunjungan & perhatian
        mid = ctk.CTkFrame(self.body, fg_color="transparent")
        mid.grid(row=2, column=0, sticky="ew", pady=(0, 16))
        mid.grid_columnconfigure(0, weight=3, uniform="mid")
        mid.grid_columnconfigure(1, weight=2, uniform="mid")

        visits_card = Card(mid)
        visits_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        self._build_visits(visits_card)

        attn_card = Card(mid)
        attn_card.grid(row=0, column=1, sticky="nsew")
        self._build_attention(attn_card)

        # ------------------------------------------------------------ layanan unggulan
        ctk.CTkLabel(self.body, text="Layanan Unggulan", font=font(15, "bold"), text_color=TEXT,
                     anchor="w").grid(row=3, column=0, sticky="ew")
        ctk.CTkLabel(self.body, text="Dirancang untuk mempercepat pekerjaan staf klinik setiap hari",
                     font=font(11), text_color=MUTED, anchor="w").grid(row=4, column=0, sticky="ew", pady=(2, 10))
        feat_row = ctk.CTkFrame(self.body, fg_color="transparent")
        feat_row.grid(row=5, column=0, sticky="ew")
        for i, (icon, icon_fg, icon_bg, title, desc) in enumerate(FEATURES):
            feat_row.grid_columnconfigure(i, weight=1, uniform="feat")
            card = Card(feat_row, padding=16)
            card.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 12, 0))
            box = ctk.CTkFrame(card.body, width=40, height=40, corner_radius=12, fg_color=icon_bg)
            box.pack(anchor="w")
            box.grid_propagate(False)
            box.pack_propagate(False)
            ctk.CTkLabel(box, text=icon, font=font(18)).place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(card.body, text=title, font=font(13, "bold"), text_color=TEXT, anchor="w").pack(
                fill="x", pady=(10, 3))
            wrapped_label(card.body, desc, width=168, size=11, color=MUTED, bg=CARD).pack(fill="x")

    # ---------------------------------------------------------------- kunjungan hari ini
    def _build_visits(self, card):
        header = ctk.CTkFrame(card.body, fg_color="transparent")
        header.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(header, text="Kunjungan Hari Ini", font=font(15, "bold"), text_color=TEXT).pack(side="left")
        visits = self.svc.visits.list_today()
        make_badge(header, str(len(visits)), PRIMARY, SOFT).pack(side="right")
        if self.app.can_access("pendaftaran"):
            ctk.CTkButton(header, text="Lihat semua →", command=lambda: self.app.navigate("pendaftaran"),
                          height=28, corner_radius=8, width=104, font=font(11, "bold"), fg_color=SOFT,
                          hover_color="#D6E5FF", text_color=PRIMARY).pack(side="right", padx=(0, 8))

        table = DataTable(
            card.body,
            [("Antrean", 0, "w"), ("Pasien", 3, "w"), ("Poli", 2, "w"), ("Dokter", 2, "w"), ("Status", 0, "e")],
            empty_text="Belum ada kunjungan hari ini.",
        )
        table.pack(fill="x")
        for visit in visits[:6]:
            table.add_row([
                ("badge", visit.queue_number, PRIMARY, SOFT),
                short_name(visit.patient_name, 24),
                ("muted", visit.poli),
                short_name(visit.doctor_name, 18),
                status_badge(visit.status),
            ])
        if len(visits) > 6:
            ctk.CTkLabel(card.body, text=f"+{len(visits) - 6} kunjungan lainnya", font=font(11),
                         text_color=MUTED, anchor="w").pack(fill="x", pady=(6, 0))

    # ---------------------------------------------------------------- peringatan farmasi
    def _build_attention(self, card):
        header = ctk.CTkFrame(card.body, fg_color="transparent")
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Perlu Perhatian", font=font(15, "bold"), text_color=TEXT).pack(side="left")
        if self.app.can_access("farmasi"):
            ctk.CTkButton(header, text="Kelola →", command=lambda: self.app.navigate("farmasi"),
                          height=28, corner_radius=8, width=76, font=font(11, "bold"), fg_color=SOFT,
                          hover_color="#D6E5FF", text_color=PRIMARY).pack(side="right")
        ctk.CTkLabel(card.body, text="Peringatan stok dan kedaluwarsa obat", font=font(11), text_color=MUTED,
                     anchor="w").pack(fill="x", pady=(2, 10))

        items = self.svc.pharmacy.attention()
        if not items:
            ctk.CTkLabel(card.body, text="✅ Semua stok aman dan tidak ada obat yang mendekati kedaluwarsa.",
                         font=font(12), text_color=SUCCESS, anchor="w").pack(fill="x", pady=10)
            return
        for item in items[:5]:
            fg, bg = ATTENTION_STYLE.get(item["kind"], (WARNING, WARNING_BG))
            row = ctk.CTkFrame(card.body, fg_color=SOFT_2, corner_radius=10)
            row.pack(fill="x", pady=4)
            make_badge(row, item["label"], fg, bg).pack(side="left", padx=(8, 8), pady=8)
            col = ctk.CTkFrame(row, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=6)
            ctk.CTkLabel(col, text=short_name(item["medicine"].name, 24), font=font(12, "bold"), text_color=TEXT,
                         anchor="w").pack(fill="x")
            ctk.CTkLabel(col, text=item["note"], font=font(11), text_color=MUTED, anchor="w").pack(fill="x")
        if len(items) > 5:
            ctk.CTkLabel(card.body, text=f"+{len(items) - 5} peringatan lainnya", font=font(11),
                         text_color=MUTED, anchor="w").pack(fill="x", pady=(6, 0))
