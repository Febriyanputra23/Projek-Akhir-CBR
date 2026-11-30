"""
Halaman Konsultasi CBR.

Di sini pengguna memasukkan kasus baru, sistem melakukan:
- Retrieve: hitung cosine similarity ke semua kasus lama.
- Reuse: ambil rekomendasi dari kasus paling mirip.
- Revise: pengguna dapat meninjau/mengubah diagnosis dan solusi akhir.
- Retain: simpan kasus baru tervalidasi ke basis kasus.

Semua perhitungan kemiripan dipanggil dari modul cbr/ (manual Python dasar).
"""

import streamlit as st
from database.repository import (
    get_all_gejala,
    get_all_kasus_dengan_vektor,
    simpan_konsultasi,
    tambah_kasus,
    get_all_kasus,
)
from cbr.cbr_engine import retrieve, reuse, revise, retain_valid
from utils.helpers import format_angka, format_persen, vektor_ke_string, safe_int
from utils.ui import (
    hero, section, stepper, chips_gejala, kartu_rekomendasi, tampil_tabel,
    tone_similarity, mono, esc,
)


def _generate_kode_kasus_baru():
    """Membuat kode kasus baru otomatis (P###) berdasarkan data yang ada."""
    kasus_list = get_all_kasus()
    max_num = 0
    for i in range(len(kasus_list)):
        kode = kasus_list[i]["kode_kasus"]
        # Ambil angka dari kode, misal P005 -> 5
        angka_str = ""
        for j in range(len(kode)):
            ch = kode[j]
            if ch.isdigit():
                angka_str = angka_str + ch
        if angka_str != "":
            num = safe_int(angka_str, 0)
            if num > max_num:
                max_num = num
    next_num = max_num + 1
    # Format jadi 3 digit: P006
    nomor = str(next_num)
    while len(nomor) < 3:
        nomor = "0" + nomor
    return "P" + nomor


def _reset_form(gejala_list):
    """Callback: kosongkan input dan hasil perhitungan."""
    for g in gejala_list:
        st.session_state[f"konsul_{g['id']}"] = False
    st.session_state["konsul_nama"] = ""
    st.session_state["konsul_catatan"] = ""
    st.session_state["hasil_cbr"] = None
    st.session_state["kasus_baru_input"] = None


def _ekspansi_dot_product(vektor_baru, vektor_lama):
    """Teks penjabaran dot product (hanya suku non-nol) untuk tampilan."""
    suku = []
    for i in range(len(vektor_baru)):
        if vektor_baru[i] != 0 and vektor_lama[i] != 0:
            suku.append(f"({vektor_baru[i]}×{vektor_lama[i]})")
    if len(suku) == 0:
        return "tidak ada gejala yang beririsan = 0"
    return " + ".join(suku)


def render_konsultasi():
    """Render halaman konsultasi CBR."""
    hero(
        "Konsultasi CBR",
        "Masukkan gejala kasus baru. Sistem menghitung Cosine Similarity secara manual "
        "terhadap seluruh basis kasus, lalu memberikan rekomendasi diagnosis.",
        eyebrow="Diagnosis Penyakit Jantung",
    )

    gejala_list = get_all_gejala()
    if len(gejala_list) == 0:
        st.warning("Belum ada data gejala. Tambahkan gejala terlebih dahulu.")
        return

    kasus_lama = get_all_kasus_dengan_vektor()
    if len(kasus_lama) == 0:
        st.warning("Basis kasus masih kosong. Tambahkan kasus terlebih dahulu.")
        return

    # Inisialisasi session state untuk menyimpan hasil perhitungan.
    if "hasil_cbr" not in st.session_state:
        st.session_state["hasil_cbr"] = None
    if "kasus_baru_input" not in st.session_state:
        st.session_state["kasus_baru_input"] = None

    # Tampilkan alur CBR secara tetap (tidak berubah-ubah).
    stepper()

    # =============== 1. INPUT ===============
    section("Input Kasus Baru", "Isi data pasien lalu atur bobot tiap gejala.", nomor=1)
    lama = st.session_state["kasus_baru_input"]
    with st.form("form_konsultasi"):
        c1, c2 = st.columns([1, 2])
        nama_pasien = c1.text_input("Nama Pasien (opsional)", key="konsul_nama", placeholder="mis. Bapak Andi")
        catatan = c2.text_area("Catatan (opsional)", key="konsul_catatan", height=96,
                               placeholder="Keluhan tambahan, riwayat singkat, dsb.")

        st.markdown(
            "**Pilih gejala yang dialami** "
            "<span style='color:#6B7385;font-size:.82rem'>(klik/centang gejala yang sesuai, kosongkan jika tidak dialami)</span>",
            unsafe_allow_html=True,
        )

        col_kiri, col_kanan = st.columns(2, gap="large")
        bobot_input = {}
        for i in range(len(gejala_list)):
            g = gejala_list[i]
            label = f"{g['kode_gejala']} - {g['nama_gejala']}"
            default_checked = False
            # Jika ada hasil sebelumnya, pertahankan input.
            if lama is not None:
                old = lama.get("bobot_input", {})
                if g["id"] in old:
                    default_checked = safe_int(old[g["id"]], 0) > 0

            kolom = col_kiri if i % 2 == 0 else col_kanan
            with kolom:
                checked = st.checkbox(label, value=default_checked, key=f"konsul_{g['id']}")
            # Bobot 1 jika dicentang, 0 jika tidak (sesuai input klik sederhana).
            bobot_input[g["id"]] = 1 if checked else 0

        btn_hitung = st.form_submit_button("🧮  Hitung Similarity (Retrieve & Reuse)", type="primary")

    st.button("↺  Reset input", on_click=_reset_form, args=(gejala_list,), key="btn_reset_konsul")

    if btn_hitung:
        # Bentuk vektor kasus baru sesuai urutan gejala_list (kode_gejala ASC dari repo).
        vektor_baru = []
        for i in range(len(gejala_list)):
            gid = gejala_list[i]["id"]
            vektor_baru.append(safe_int(bobot_input.get(gid, 0), 0))

        semua_nol = True
        for i in range(len(vektor_baru)):
            if vektor_baru[i] != 0:
                semua_nol = False
                break
        if semua_nol:
            st.error("Minimal satu gejala harus memiliki bobot > 0 untuk melakukan perhitungan.")
        else:
            # Tahap RETRIEVE
            hasil_retrieve = retrieve(vektor_baru, kasus_lama)
            # Tahap REUSE
            rekomendasi = reuse(hasil_retrieve)

            st.session_state["hasil_cbr"] = {
                "vektor_baru": vektor_baru,
                "hasil_retrieve": hasil_retrieve,
                "rekomendasi": rekomendasi,
            }
            st.session_state["kasus_baru_input"] = {
                "nama_pasien": nama_pasien,
                "catatan": catatan,
                "bobot_input": bobot_input,
            }
            st.rerun()

    # =============== HASIL ===============
    hasil_cbr = st.session_state["hasil_cbr"]
    kasus_baru_input = st.session_state["kasus_baru_input"]
    if hasil_cbr is None or kasus_baru_input is None:
        return

    vektor_baru = hasil_cbr["vektor_baru"]
    hasil_retrieve = hasil_cbr["hasil_retrieve"]
    rekomendasi = hasil_cbr["rekomendasi"]

    # Ringkasan gejala yang dimasukkan.
    st.success("Perhitungan selesai. Hasil ditampilkan di bawah.", icon="✅")
    aktif = []
    for i in range(len(gejala_list)):
        aktif.append((gejala_list[i]["kode_gejala"], gejala_list[i]["nama_gejala"], vektor_baru[i]))

    # =============== 2. RETRIEVE ===============
    section("Hasil Retrieve — Cosine Similarity", "Kemiripan kasus baru terhadap setiap kasus lama, diurutkan dari tertinggi.", nomor=2)
    st.markdown("<div class='mini'>Gejala aktif pada kasus baru</div>", unsafe_allow_html=True)
    chips_gejala(aktif)
    st.markdown("<div class='mini'>Vektor kasus baru (urutan sesuai kode gejala)</div>", unsafe_allow_html=True)
    st.code(vektor_ke_string(vektor_baru), language=None)

    if len(hasil_retrieve) == 0:
        st.warning("Tidak ada kasus pembanding yang valid.")
        return

    tab_rank, tab_detail = st.tabs(["🏆  Peringkat Kemiripan", "🧮  Langkah Perhitungan"])

    with tab_rank:
        tabel_hasil = []
        for i in range(len(hasil_retrieve)):
            h = hasil_retrieve[i]
            tabel_hasil.append({
                "Peringkat": h["peringkat"],
                "Kode Kasus": h["kode_kasus"],
                "Diagnosis": h["nama_diagnosis"],
                "Kemiripan (%)": float(h["persentase"]),
                "Dot Product": format_angka(h["dot_product"], 4),
                "|A| Kasus Baru": format_angka(h["panjang_vektor_baru"], 4),
                "|B| Kasus Lama": format_angka(h["panjang_vektor_lama"], 4),
                "Cosine Similarity": format_angka(h["similarity"], 6),
            })
        tampil_tabel(
            tabel_hasil,
            column_config={
                "Peringkat": st.column_config.NumberColumn("🏅 #", width="small"),
                "Kemiripan (%)": st.column_config.ProgressColumn(
                    "Kemiripan", format="%.2f%%", min_value=0, max_value=100
                ),
            },
        )

    with tab_detail:
        st.caption("Rumus: Cosine Similarity = (A · B) / (|A| × |B|). A = kasus baru, B = kasus lama.")
        for i in range(len(hasil_retrieve)):
            h = hasil_retrieve[i]
            _, tone, _ = tone_similarity(float(h["persentase"]))
            judul = f"#{h['peringkat']}  ·  {h['kode_kasus']} — {h['nama_diagnosis']}  ·  {format_persen(h['persentase'], 2)}"
            with st.expander(judul, expanded=(i == 0)):
                st.markdown("<div class='mini'>Vektor kasus lama (B)</div>", unsafe_allow_html=True)
                st.code(vektor_ke_string(h["vektor_kasus_lama"]), language=None)
                st.markdown("<div class='mini'>1 · Dot product (A·B)</div>", unsafe_allow_html=True)
                st.markdown(
                    mono(f"{_ekspansi_dot_product(vektor_baru, h['vektor_kasus_lama'])} = {format_angka(h['dot_product'], 4)}"),
                    unsafe_allow_html=True,
                )
                st.markdown("<div class='mini'>2 · Panjang vektor & penyebut</div>", unsafe_allow_html=True)
                m1, m2, m3 = st.columns(3)
                m1.metric("|A| kasus baru", format_angka(h["panjang_vektor_baru"], 6))
                m2.metric("|B| kasus lama", format_angka(h["panjang_vektor_lama"], 6))
                m3.metric("|A| × |B|", format_angka(h["penyebut"], 6))
                st.markdown("<div class='mini'>3 · Cosine Similarity</div>", unsafe_allow_html=True)
                st.markdown(
                    mono(
                        f"{format_angka(h['dot_product'], 4)} / {format_angka(h['penyebut'], 6)} "
                        f"= {format_angka(h['similarity'], 6)}  →  {format_persen(h['persentase'], 2)}"
                    ),
                    unsafe_allow_html=True,
                )
                st.markdown(f"<div class='mini'>Solusi kasus</div>{esc(h['solusi'])}", unsafe_allow_html=True)

    # =============== 3. REUSE ===============
    section("Hasil Reuse — Rekomendasi", "Diagnosis dan solusi diambil dari kasus dengan kemiripan tertinggi.", nomor=3)
    if rekomendasi is None:
        st.warning("Tidak ada rekomendasi karena tidak ada kasus pembanding.")
    else:
        kartu_rekomendasi(
            rekomendasi["kode_kasus"],
            rekomendasi["nama_diagnosis"],
            float(rekomendasi["persentase"]),
            format_angka(rekomendasi["similarity"], 6),
            rekomendasi["solusi"],
        )

    # =============== 4. REVISE & RETAIN ===============
    section("Revise & Retain — Validasi dan Simpan", "Tinjau rekomendasi, ubah bila perlu, lalu simpan.", nomor=4)
    st.markdown(
        '<div class="grid g2" style="margin-bottom:1rem">'
        '<div class="card"><h4>💾 Simpan Riwayat</h4>Hanya mencatat konsultasi ini di Riwayat. Basis kasus tidak berubah.</div>'
        '<div class="card"><h4>🔁 Simpan + Retain</h4>Mencatat riwayat <b>dan</b> menambahkan kasus ini ke basis kasus untuk perhitungan berikutnya.</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    default_diag = rekomendasi["nama_diagnosis"] if rekomendasi else ""
    default_solusi = rekomendasi["solusi"] if rekomendasi else ""

    with st.form("form_revise_retain"):
        diagnosis_akhir = st.text_input("Diagnosis Akhir (hasil validasi)", value=default_diag)
        solusi_akhir = st.text_area("Solusi Akhir (hasil validasi)", value=default_solusi)
        catatan_revisi = st.text_area("Catatan Revisi", value=kasus_baru_input.get("catatan", ""))

        col1, col2 = st.columns(2)
        btn_simpan_riwayat = col1.form_submit_button("💾  Simpan Riwayat Konsultasi")
        btn_retain = col2.form_submit_button("🔁  Simpan Riwayat + Retain ke Basis Kasus", type="primary")

    # Proses simpan riwayat saja.
    if btn_simpan_riwayat:
        hasil_revise = revise(rekomendasi, solusi_akhir, diagnosis_akhir, catatan_revisi)
        simpan_riwayat_konsultasi(kasus_baru_input, vektor_baru, hasil_retrieve, rekomendasi, hasil_revise)
        st.success("Riwayat konsultasi berhasil disimpan.")

    # Proses retain: simpan riwayat + simpan sebagai kasus baru.
    if btn_retain:
        hasil_revise = revise(rekomendasi, solusi_akhir, diagnosis_akhir, catatan_revisi)

        kasus_baru_obj = {"vektor": vektor_baru}
        valid, pesan = retain_valid(kasus_baru_obj, hasil_revise)
        if not valid:
            st.error(f"Retain gagal: {pesan}")
        else:
            simpan_riwayat_konsultasi(kasus_baru_input, vektor_baru, hasil_retrieve, rekomendasi, hasil_revise)

            kode_baru = _generate_kode_kasus_baru()
            bobot_per_gejala = {}
            for i in range(len(gejala_list)):
                gid = gejala_list[i]["id"]
                bobot_per_gejala[gid] = safe_int(vektor_baru[i], 0)

            try:
                tambah_kasus(kode_baru, hasil_revise["diagnosis_akhir"], hasil_revise["solusi_akhir"], bobot_per_gejala)
                st.success(
                    f"Kasus baru berhasil disimpan ke basis kasus sebagai {kode_baru} (Retain). "
                    "Kasus ini akan digunakan pada perhitungan berikutnya."
                )
                st.balloons()
            except Exception as e:
                st.error(f"Riwayat tersimpan, tetapi gagal retain kasus baru: {e}")


def simpan_riwayat_konsultasi(kasus_baru_input, vektor_baru, hasil_retrieve, rekomendasi, hasil_revise):
    """Helper untuk menyimpan riwayat konsultasi ke database."""
    similarity_tertinggi = 0
    kasus_terpilih_id = None
    if rekomendasi is not None:
        similarity_tertinggi = rekomendasi["similarity"]
        kasus_terpilih_id = rekomendasi["kasus_id"]

    data_konsultasi = {
        "nama_pasien": kasus_baru_input.get("nama_pasien", ""),
        "catatan": hasil_revise.get("catatan_revisi", ""),
        "vektor_kasus_baru": vektor_baru,
        "diagnosis_rekomendasi": hasil_revise.get("diagnosis_awal", ""),
        "solusi_rekomendasi": hasil_revise.get("solusi_awal", ""),
        "diagnosis_akhir": hasil_revise.get("diagnosis_akhir", ""),
        "solusi_akhir": hasil_revise.get("solusi_akhir", ""),
        "similarity_tertinggi": similarity_tertinggi,
        "status_revisi": "Sudah Direvisi" if hasil_revise.get("catatan_revisi", "").strip() != "" else "Direview",
        "kasus_terpilih_id": kasus_terpilih_id,
    }
    simpan_konsultasi(data_konsultasi, hasil_retrieve)
