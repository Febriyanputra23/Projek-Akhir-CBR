"""
Halaman Manajemen Data Gejala/Kriteria.

Pengguna dapat menambah, melihat, mengedit, dan menghapus gejala.
Gejala ini menjadi atribut vektor dalam perhitungan CBR.
"""

import streamlit as st
from database.repository import (
    get_all_gejala,
    tambah_gejala,
    update_gejala,
    hapus_gejala,
)
from utils.ui import hero, kosong, tampil_tabel


def render_data_gejala():
    """Render halaman CRUD gejala."""
    hero(
        "Data Gejala / Kriteria",
        "Kelola daftar gejala yang digunakan sebagai atribut vektor. Urutan gejala "
        "(berdasarkan kode) harus konsisten saat membentuk vektor kasus.",
        eyebrow="Master Data",
    )

    gejala_list = get_all_gejala()
    tab_daftar, tab_tambah, tab_edit = st.tabs(
        [f"📋  Daftar ({len(gejala_list)})", "➕  Tambah Gejala", "✏️  Edit / Hapus"]
    )

    # ---------- Daftar ----------
    with tab_daftar:
        if len(gejala_list) == 0:
            kosong("🩺", "Belum ada data gejala", "Tambahkan gejala pada tab Tambah Gejala.")
        else:
            cari = st.text_input("🔍  Cari gejala", placeholder="Ketik kode atau nama gejala...")
            tabel = []
            for i in range(len(gejala_list)):
                g = gejala_list[i]
                teks = f"{g['kode_gejala']} {g['nama_gejala']}".lower()
                if cari.strip() == "" or cari.strip().lower() in teks:
                    tabel.append({
                        "ID": g["id"],
                        "Kode": g["kode_gejala"],
                        "Nama Gejala": g["nama_gejala"],
                        "Keterangan": g["keterangan"],
                    })
            if len(tabel) == 0:
                st.info("Tidak ada gejala yang cocok dengan pencarian.")
            else:
                tampil_tabel(tabel)
                st.caption(f"Menampilkan {len(tabel)} dari {len(gejala_list)} gejala.")

    # ---------- Tambah ----------
    with tab_tambah:
        with st.form("form_tambah_gejala", clear_on_submit=True):
            c1, c2 = st.columns([1, 2])
            kode = c1.text_input("Kode Gejala", placeholder="contoh: G020")
            nama = c2.text_input("Nama Gejala", placeholder="contoh: Nyeri dada")
            ket = st.text_area("Keterangan (opsional)")
            submitted = st.form_submit_button("💾  Simpan Gejala", type="primary")

            if submitted:
                kode_clean = kode.strip().upper()
                nama_clean = nama.strip()
                if kode_clean == "" or nama_clean == "":
                    st.error("Kode gejala dan nama gejala wajib diisi.")
                else:
                    try:
                        tambah_gejala(kode_clean, nama_clean, ket.strip())
                        st.success(f"Gejala {kode_clean} berhasil ditambahkan.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menambah gejala: {e}")

    # ---------- Edit / Hapus ----------
    with tab_edit:
        if len(gejala_list) == 0:
            kosong("🩺", "Belum ada data gejala", "Belum ada yang bisa diedit.")
            return

        peta = {}
        for i in range(len(gejala_list)):
            peta[gejala_list[i]["id"]] = gejala_list[i]

        selected_id = st.selectbox(
            "Pilih gejala",
            list(peta.keys()),
            format_func=lambda gid: f"{peta[gid]['kode_gejala']} — {peta[gid]['nama_gejala']}",
        )
        selected = peta[selected_id]

        with st.form("form_edit_gejala"):
            c1, c2 = st.columns([1, 2])
            kode_edit = c1.text_input("Kode Gejala", value=selected["kode_gejala"])
            nama_edit = c2.text_input("Nama Gejala", value=selected["nama_gejala"])
            ket_edit = st.text_area("Keterangan", value=selected["keterangan"] or "")
            yakin = st.checkbox("Saya yakin ingin menghapus gejala ini (centang hanya untuk Hapus)")
            col1, col2, _ = st.columns([1, 1, 2])
            btn_update = col1.form_submit_button("💾  Update", type="primary")
            btn_delete = col2.form_submit_button("🗑️  Hapus", type="secondary")

            if btn_update:
                kode_clean = kode_edit.strip().upper()
                nama_clean = nama_edit.strip()
                if kode_clean == "" or nama_clean == "":
                    st.error("Kode gejala dan nama gejala wajib diisi.")
                else:
                    try:
                        update_gejala(selected_id, kode_clean, nama_clean, ket_edit.strip())
                        st.success("Gejala berhasil diperbarui.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal memperbarui gejala: {e}")

            if btn_delete:
                if not yakin:
                    st.warning("Centang konfirmasi terlebih dahulu untuk menghapus gejala.")
                else:
                    try:
                        hapus_gejala(selected_id)
                        st.success("Gejala berhasil dihapus.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menghapus gejala: {e}")
