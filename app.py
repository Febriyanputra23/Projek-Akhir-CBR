"""
Aplikasi utama Streamlit - Sistem Pendukung Keputusan CBR Penyakit Jantung.

Menjalankan aplikasi:
    streamlit run app.py

Aplikasi ini mengimplementasikan Case-Based Reasoning (CBR) dengan
Cosine Similarity yang dihitung secara manual (Python dasar).
"""

import streamlit as st

from database.db import init_db
from database.seed import seed_data_awal
from views.dashboard import render_dashboard
from views.data_gejala import render_data_gejala
from views.data_kasus import render_data_kasus
from views.konsultasi import render_konsultasi
from views.riwayat import render_riwayat
from views.tentang import render_tentang
from utils.ui import inject_css, sidebar_brand, sidebar_note


# Konfigurasi halaman Streamlit.
st.set_page_config(
    page_title="SPK CBR Penyakit Jantung",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="expanded",
)


def init_app():
    """
    Inisialisasi aplikasi: buat tabel database dan isi data awal jika kosong.
    Dipanggil sekali saat aplikasi dimuat.
    """
    init_db()
    seed_data_awal()


MENU = [
    ("Dashboard", "🏠"),
    ("Perhitungan", "🧠"),
    ("Metode", "📘"),
    ("Data", "🗂️"),
]
IKON = dict(MENU)


def render_data():
    """
    Menu Data menggabungkan tiga halaman lama ke dalam satu menu:
    gejala, kasus, dan riwayat. Penjelasan metode dipindah ke menu tersendiri.
    """
    tab_gejala, tab_kasus, tab_riwayat = st.tabs(
        ["🩺  Gejala", "🗂️  Kasus", "🕘  Riwayat"]
    )
    with tab_gejala:
        render_data_gejala()
    with tab_kasus:
        render_data_kasus()
    with tab_riwayat:
        render_riwayat()


HALAMAN = {
    "Dashboard": render_dashboard,
    "Perhitungan": render_konsultasi,
    "Metode": render_tentang,
    "Data": render_data,
}


def main():
    """Fungsi utama untuk menjalankan aplikasi Streamlit."""
    init_app()
    inject_css()

    # Sidebar navigasi.
    sidebar_brand()
    menu = st.sidebar.radio(
        "Navigasi",
        [nama for nama, _ in MENU],
        format_func=lambda nama: f"{IKON[nama]}   {nama}",
        key="nav",
        label_visibility="collapsed",
    )
    st.sidebar.divider()
    sidebar_note(
        "Perhitungan Cosine Similarity dibuat manual dengan Python dasar "
        "(tanpa NumPy/Scikit-learn untuk logika inti)."
    )

    # Routing halaman berdasarkan menu.
    HALAMAN[menu]()


# Entry point aplikasi.
if __name__ == "__main__":
    main()
else:
    # Streamlit menjalankan file sebagai script; panggil main() agar tetap jalan.
    main()
