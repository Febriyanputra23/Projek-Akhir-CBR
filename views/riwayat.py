"""
Halaman Riwayat Konsultasi.

Menampilkan daftar konsultasi yang pernah dilakukan, detail perhitungan,
dan opsi hapus riwayat.
"""

import streamlit as st
from database.repository import get_all_konsultasi, get_konsultasi_by_id, hapus_konsultasi
from utils.helpers import format_angka, format_persen, vektor_ke_string
from utils.ui import (
    hero, section, kv_card, badge, kosong, tampil_tabel, tone_similarity, esc,
)


def render_riwayat():
    """Render halaman riwayat konsultasi."""
    hero(
        "Riwayat Konsultasi",
        "Lihat kembali hasil konsultasi CBR yang telah dilakukan beserta detail perbandingannya.",
        eyebrow="Arsip",
    )

    riwayat_list = get_all_konsultasi()
    if len(riwayat_list) == 0:
        kosong("🕘", "Belum ada riwayat konsultasi", "Hasil konsultasi yang disimpan akan muncul di sini.")
        return

    # ---------- Tabel ringkasan ----------
    tabel = []
    for i in range(len(riwayat_list)):
        r = riwayat_list[i]
        tabel.append({
            "ID": r["id"],
            "Tanggal": r["tanggal"],
            "Pasien": r.get("nama_pasien", "") or "-",
            "Diagnosis Rekomendasi": r.get("diagnosis_rekomendasi", ""),
            "Diagnosis Akhir": r.get("diagnosis_akhir", ""),
            "Similarity (%)": float((r.get("similarity_tertinggi", 0) or 0) * 100),
            "Status": r.get("status_revisi", ""),
        })
    tampil_tabel(
        tabel,
        column_config={
            "Similarity (%)": st.column_config.ProgressColumn(
                "Similarity", format="%.2f%%", min_value=0, max_value=100
            ),
        },
    )

    # ---------- Detail ----------
    section("Detail Riwayat", "Pilih satu konsultasi untuk melihat rinciannya.")

    peta = {}
    for i in range(len(riwayat_list)):
        peta[riwayat_list[i]["id"]] = riwayat_list[i]

    selected_id = st.selectbox(
        "Pilih riwayat",
        list(peta.keys()),
        format_func=lambda rid: f"#{rid} · {peta[rid]['tanggal']} · {peta[rid].get('nama_pasien', '') or 'Tanpa Nama'}",
    )

    konsultasi, detail = get_konsultasi_by_id(selected_id)
    if konsultasi is None:
        st.error("Data riwayat tidak ditemukan.")
        return

    persen = (konsultasi.get("similarity_tertinggi", 0) or 0) * 100
    label, tone, _ = tone_similarity(persen)
    kiri = kv_card("Informasi Konsultasi", [
        ("ID Konsultasi", konsultasi["id"]),
        ("Tanggal", konsultasi["tanggal"]),
        ("Nama Pasien", konsultasi.get("nama_pasien", "") or "-"),
        ("Status", ("html", badge(konsultasi.get("status_revisi", "") or "-", "info"))),
    ])
    kanan = kv_card("Hasil Diagnosis", [
        ("Diagnosis Rekomendasi", konsultasi.get("diagnosis_rekomendasi", "")),
        ("Diagnosis Akhir", konsultasi.get("diagnosis_akhir", "")),
        ("Similarity Tertinggi", ("html", f"{esc(format_persen(persen, 2))} {badge(label, tone)}")),
    ])
    st.markdown(f'<div class="grid g2">{kiri}{kanan}</div>', unsafe_allow_html=True)

    st.write("")
    tab_solusi, tab_banding, tab_vektor = st.tabs(
        ["💊  Solusi & Catatan", "⚖️  Perbandingan Kasus", "🔢  Vektor"]
    )

    with tab_solusi:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Solusi Rekomendasi** (hasil Reuse)")
            st.info(konsultasi.get("solusi_rekomendasi", "-") or "-")
        with c2:
            st.markdown("**Solusi Akhir** (hasil Revise)")
            st.success(konsultasi.get("solusi_akhir", "-") or "-")
        if (konsultasi.get("catatan", "") or "").strip() != "":
            st.markdown("**Catatan**")
            st.write(konsultasi.get("catatan", ""))

    with tab_banding:
        if len(detail) == 0:
            st.info("Tidak ada detail perbandingan tersimpan.")
        else:
            tabel_detail = []
            for i in range(len(detail)):
                d = detail[i]
                tabel_detail.append({
                    "Peringkat": d["peringkat"],
                    "Kode Kasus": d["kode_kasus"],
                    "Diagnosis": d["nama_diagnosis"],
                    "Kemiripan (%)": float(d["persentase"]),
                    "Dot Product": format_angka(d["dot_product"], 4),
                    "|A|": format_angka(d["panjang_vektor_baru"], 4),
                    "|B|": format_angka(d["panjang_vektor_lama"], 4),
                    "Similarity": format_angka(d["similarity"], 6),
                })
            tampil_tabel(
                tabel_detail,
                column_config={
                    "Kemiripan (%)": st.column_config.ProgressColumn(
                        "Kemiripan", format="%.2f%%", min_value=0, max_value=100
                    ),
                },
            )

    with tab_vektor:
        st.markdown("**Vektor Kasus Baru**")
        st.code(vektor_ke_string(konsultasi.get("vektor_kasus_baru", [])), language=None)

    # ---------- Hapus ----------
    with st.expander("🗑️  Zona hapus"):
        st.caption("Menghapus riwayat bersifat permanen.")
        yakin = st.checkbox("Saya yakin ingin menghapus riwayat ini", key=f"yakin_hapus_{selected_id}")
        if st.button("Hapus Riwayat Ini", type="secondary", disabled=not yakin):
            hapus_konsultasi(selected_id)
            st.success("Riwayat berhasil dihapus.")
            st.rerun()
