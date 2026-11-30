"""
Halaman Manajemen Data Kasus (Basis Kasus).

Pengguna dapat CRUD kasus beserta bobot gejala untuk setiap kasus.
Data ini menjadi basis kasus yang dibandingkan pada tahap Retrieve.
"""

import streamlit as st
from database.repository import (
    get_all_gejala,
    get_all_kasus,
    get_kasus_by_id,
    get_nilai_kasus,
    tambah_kasus,
    update_kasus,
    hapus_kasus,
)
from utils.helpers import safe_int
from utils.ui import hero, kosong, tampil_tabel, chips_gejala


def _form_bobot_gejala(gejala_list, nilai_default=None, key_prefix="tambah"):
    """
    Menampilkan input bobot untuk setiap gejala.

    nilai_default: dict {gejala_id: bobot} untuk mode edit.
    Return: dict {gejala_id: bobot}.
    """
    st.markdown("**Bobot Gejala** &nbsp;·&nbsp; skala 0–5 (0 = tidak ada)")
    bobot_per_gejala = {}

    col_kiri, col_kanan = st.columns(2)
    for i in range(len(gejala_list)):
        g = gejala_list[i]
        gejala_id = g["id"]
        default_val = 0
        if nilai_default is not None and gejala_id in nilai_default:
            default_val = safe_int(nilai_default[gejala_id], 0)

        label = f"{g['kode_gejala']} - {g['nama_gejala']}"
        kolom = col_kiri if i % 2 == 0 else col_kanan
        with kolom:
            bobot = st.slider(
                label,
                min_value=0,
                max_value=5,
                value=default_val,
                step=1,
                key=f"bobot_{key_prefix}_{gejala_id}",
            )
        bobot_per_gejala[gejala_id] = safe_int(bobot, 0)

    return bobot_per_gejala


def render_data_kasus():
    """Render halaman CRUD kasus."""
    hero(
        "Data Kasus (Basis Kasus)",
        "Kelola kasus lama yang digunakan sebagai pembanding dalam CBR. "
        "Setiap kasus memiliki vektor bobot gejala dan solusi/diagnosis.",
        eyebrow="Master Data",
    )

    gejala_list = get_all_gejala()
    if len(gejala_list) == 0:
        st.warning("Belum ada data gejala. Tambahkan gejala terlebih dahulu di menu Data → tab Gejala.")
        return

    kasus_list = get_all_kasus()
    tab_daftar, tab_tambah, tab_edit = st.tabs(
        [f"📋  Daftar & Detail ({len(kasus_list)})", "➕  Tambah Kasus", "✏️  Edit / Hapus"]
    )

    peta = {}
    for i in range(len(kasus_list)):
        peta[kasus_list[i]["id"]] = kasus_list[i]

    def _label(kid):
        return f"{peta[kid]['kode_kasus']} — {peta[kid]['nama_diagnosis']}"

    # ---------- Daftar & detail ----------
    with tab_daftar:
        if len(kasus_list) == 0:
            kosong("🗂️", "Belum ada data kasus", "Tambahkan kasus pada tab Tambah Kasus.")
        else:
            tabel = []
            for i in range(len(kasus_list)):
                k = kasus_list[i]
                tabel.append({
                    "ID": k["id"],
                    "Kode": k["kode_kasus"],
                    "Diagnosis": k["nama_diagnosis"],
                    "Solusi": k["solusi"],
                })
            tampil_tabel(tabel)

            st.markdown("##### 🔎 Detail Bobot Gejala per Kasus")
            detail_id = st.selectbox("Pilih kasus", list(peta.keys()), format_func=_label, key="detail_kasus")
            nilai_list = get_nilai_kasus(detail_id)
            if len(nilai_list) > 0:
                chips_gejala([(n["kode_gejala"], n["nama_gejala"], safe_int(n["bobot"], 0)) for n in nilai_list])
                with st.expander("Lihat semua gejala (termasuk bobot 0)"):
                    detail_tabel = []
                    for i in range(len(nilai_list)):
                        n = nilai_list[i]
                        detail_tabel.append({
                            "Kode Gejala": n["kode_gejala"],
                            "Nama Gejala": n["nama_gejala"],
                            "Bobot": n["bobot"],
                        })
                    tampil_tabel(detail_tabel)

    # ---------- Tambah ----------
    with tab_tambah:
        with st.form("form_tambah_kasus", clear_on_submit=True):
            c1, c2 = st.columns([1, 2])
            kode_kasus = c1.text_input("Kode Kasus", placeholder="contoh: P006")
            nama_diagnosis = c2.text_input("Nama Diagnosis/Penyakit")
            solusi = st.text_area("Solusi / Rekomendasi Penanganan")
            st.divider()
            bobot_per_gejala = _form_bobot_gejala(gejala_list, nilai_default=None)
            submitted = st.form_submit_button("💾  Simpan Kasus", type="primary")

            if submitted:
                kode_clean = kode_kasus.strip().upper()
                nama_clean = nama_diagnosis.strip()
                solusi_clean = solusi.strip()
                if kode_clean == "" or nama_clean == "" or solusi_clean == "":
                    st.error("Kode kasus, nama diagnosis, dan solusi wajib diisi.")
                else:
                    try:
                        tambah_kasus(kode_clean, nama_clean, solusi_clean, bobot_per_gejala)
                        st.success(f"Kasus {kode_clean} berhasil ditambahkan.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menambah kasus: {e}")

    # ---------- Edit / Hapus ----------
    with tab_edit:
        if len(kasus_list) == 0:
            kosong("🗂️", "Belum ada data kasus", "Belum ada yang bisa diedit.")
            return

        edit_id = st.selectbox("Pilih kasus untuk diedit/hapus", list(peta.keys()), format_func=_label, key="edit_kasus")
        kasus_data = get_kasus_by_id(edit_id)
        nilai_existing = get_nilai_kasus(edit_id)

        default_bobot = {}
        for i in range(len(nilai_existing)):
            default_bobot[nilai_existing[i]["gejala_id"]] = nilai_existing[i]["bobot"]

        if kasus_data is not None:
            with st.form("form_edit_kasus"):
                c1, c2 = st.columns([1, 2])
                kode_edit = c1.text_input("Kode Kasus", value=kasus_data["kode_kasus"])
                nama_edit = c2.text_input("Nama Diagnosis", value=kasus_data["nama_diagnosis"])
                solusi_edit = st.text_area("Solusi", value=kasus_data["solusi"])
                st.divider()
                bobot_edit = _form_bobot_gejala(gejala_list, nilai_default=default_bobot, key_prefix=f"edit{edit_id}")
                yakin = st.checkbox("Saya yakin ingin menghapus kasus ini (centang hanya untuk Hapus)")
                col1, col2, _ = st.columns([1, 1, 2])
                btn_update = col1.form_submit_button("💾  Update", type="primary")
                btn_delete = col2.form_submit_button("🗑️  Hapus", type="secondary")

                if btn_update:
                    kode_clean = kode_edit.strip().upper()
                    nama_clean = nama_edit.strip()
                    solusi_clean = solusi_edit.strip()
                    if kode_clean == "" or nama_clean == "" or solusi_clean == "":
                        st.error("Kode kasus, nama diagnosis, dan solusi wajib diisi.")
                    else:
                        try:
                            update_kasus(edit_id, kode_clean, nama_clean, solusi_clean, bobot_edit)
                            st.success("Kasus berhasil diperbarui.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Gagal memperbarui kasus: {e}")

                if btn_delete:
                    if not yakin:
                        st.warning("Centang konfirmasi terlebih dahulu untuk menghapus kasus.")
                    else:
                        try:
                            hapus_kasus(edit_id)
                            st.success("Kasus berhasil dihapus.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Gagal menghapus kasus: {e}")
