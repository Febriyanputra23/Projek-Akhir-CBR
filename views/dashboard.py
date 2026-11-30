"""
Halaman Dashboard.

Menampilkan ringkasan sistem: jumlah kasus, gejala, konsultasi,
dan informasi konsultasi terakhir.
"""

import streamlit as st
from database.repository import get_statistik, get_all_kasus, get_all_gejala
from utils.helpers import format_persen
from utils.ui import (
    hero, section, stat_cards, kv_card, badge, kosong, tampil_tabel, esc, tone_similarity,
)


def _ke_konsultasi():
    st.session_state["nav"] = "Perhitungan"


def render_dashboard():
    """Render halaman dashboard."""
    hero(
        "Dashboard Sistem CBR Penyakit Jantung",
        "Rekomendasi diagnosis berbasis Case-Based Reasoning dengan perhitungan "
        "Cosine Similarity secara manual menggunakan Python dasar.",
        eyebrow="Sistem Pendukung Keputusan",
    )

    stats = get_statistik()
    stat_cards([
        ("🗂️", stats["total_kasus"], "Jumlah Kasus", "rose"),
        ("🩺", stats["total_gejala"], "Gejala / Kriteria", "blue"),
        ("🕘", stats["total_konsultasi"], "Riwayat Konsultasi", "green"),
    ])

    # Alur CBR + tombol mulai.
    section("Alur Kerja CBR", "Empat tahap yang dijalankan pada menu Perhitungan.")
    st.markdown(
        '<div class="grid g4">'
        '<div class="card"><h4>1 · Retrieve</h4>Hitung Cosine Similarity kasus baru terhadap seluruh basis kasus.</div>'
        '<div class="card"><h4>2 · Reuse</h4>Gunakan diagnosis &amp; solusi dari kasus paling mirip.</div>'
        '<div class="card"><h4>3 · Revise</h4>Pakar meninjau dan menyesuaikan hasil rekomendasi.</div>'
        '<div class="card"><h4>4 · Retain</h4>Simpan kasus tervalidasi ke basis kasus.</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    st.button("🧠  Mulai Konsultasi Baru", type="primary", on_click=_ke_konsultasi)

    # Informasi konsultasi terakhir.
    section("Konsultasi Terakhir")
    last = stats["konsultasi_terakhir"]
    if last is None:
        kosong("🩺", "Belum ada riwayat konsultasi", "Mulai dari menu Perhitungan.")
    else:
        persen = (last.get("similarity_tertinggi", 0) or 0) * 100
        label, tone, _ = tone_similarity(persen)
        kiri = kv_card("Informasi Konsultasi", [
            ("ID Konsultasi", last.get("id", "-")),
            ("Tanggal", last.get("tanggal", "-")),
            ("Nama Pasien", last.get("nama_pasien", "-") or "-"),
            ("Status Revisi", ("html", badge(last.get("status_revisi", "-"), "info"))),
        ])
        kanan = kv_card("Hasil Diagnosis", [
            ("Diagnosis Rekomendasi", last.get("diagnosis_rekomendasi", "-")),
            ("Diagnosis Akhir", last.get("diagnosis_akhir", "-")),
            ("Similarity Tertinggi",
             ("html", f'{esc(format_persen(persen, 2))} {badge(label, tone)}')),
        ])
        st.markdown(f'<div class="grid g2">{kiri}{kanan}</div>', unsafe_allow_html=True)

    # Ringkasan data kasus.
    section("Ringkasan Basis Kasus")
    kasus_list = get_all_kasus()
    gejala_list = get_all_gejala()
    if len(kasus_list) == 0:
        kosong("🗂️", "Basis kasus masih kosong", "Tambahkan kasus melalui menu Data → tab Kasus.")
    else:
        tabel = []
        for i in range(len(kasus_list)):
            k = kasus_list[i]
            tabel.append({
                "Kode Kasus": k["kode_kasus"],
                "Diagnosis": k["nama_diagnosis"],
                "Solusi": k["solusi"],
            })
        tampil_tabel(tabel)

    st.caption(
        f"Total gejala aktif: {len(gejala_list)}. Urutan gejala digunakan sebagai "
        "urutan vektor dalam perhitungan cosine similarity."
    )
