"""
Halaman Tentang / Penjelasan Metode.

Halaman ini menjelaskan CBR, Cosine Similarity, dan alur sistem
agar mudah dipresentasikan secara akademis.
"""

import streamlit as st
from utils.ui import hero, section


def render_tentang():
    """Render halaman penjelasan metode."""
    hero(
        "Tentang Metode CBR & Cosine Similarity",
        "Penjelasan konsep, rumus, dan alur data aplikasi untuk keperluan presentasi akademis.",
        eyebrow="Landasan Teori",
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        ["🧠  Konsep CBR", "📐  Cosine Similarity", "💻  Implementasi", "🔄  Alur Data"]
    )

    # ---------- Konsep CBR ----------
    with tab1:
        section("Apa itu Case-Based Reasoning (CBR)?")
        st.write(
            "Case-Based Reasoning (CBR) adalah metode pemecahan masalah dengan cara "
            "membandingkan **kasus baru** dengan **kasus-kasus lama** yang pernah terjadi, "
            "kemudian mengambil solusi dari kasus yang paling mirip."
        )
        section("Tahapan CBR dalam aplikasi ini")
        st.markdown(
            '<div class="grid g2">'
            '<div class="card"><h4>1 · Retrieve</h4>Sistem mengambil semua kasus lama dari database dan menghitung '
            'tingkat kemiripan antara kasus baru dengan setiap kasus lama menggunakan Cosine Similarity.</div>'
            '<div class="card"><h4>2 · Reuse</h4>Sistem mengambil diagnosis dan solusi dari kasus dengan nilai '
            'kemiripan tertinggi sebagai rekomendasi awal.</div>'
            '<div class="card"><h4>3 · Revise</h4>Pengguna (atau pakar) meninjau rekomendasi. Diagnosis/solusi '
            'dapat disesuaikan sebelum ditetapkan sebagai hasil akhir.</div>'
            '<div class="card"><h4>4 · Retain</h4>Kasus baru yang sudah divalidasi dapat disimpan ke basis kasus '
            'sehingga dapat digunakan pada perhitungan berikutnya.</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    # ---------- Cosine Similarity ----------
    with tab2:
        section("Apa itu Cosine Similarity?")
        st.write(
            "Cosine Similarity mengukur kemiripan dua vektor berdasarkan sudut di antara "
            "keduanya. Dalam CBR, setiap kasus direpresentasikan sebagai vektor bobot gejala."
        )
        section("Rumus")
        st.latex(r"\text{Cosine Similarity} = \frac{A \cdot B}{|A| \times |B|}")
        st.markdown(
            '<div class="grid g3">'
            '<div class="card"><h4>A · B</h4>Dot Product: jumlah perkalian elemen yang posisinya sama.</div>'
            '<div class="card"><h4>|A|</h4>Panjang vektor kasus baru = akar dari jumlah kuadrat elemen A.</div>'
            '<div class="card"><h4>|B|</h4>Panjang vektor kasus lama = akar dari jumlah kuadrat elemen B.</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        section("Contoh sederhana")
        st.markdown("**A** = [1, 2, 3] &nbsp;&nbsp; **B** = [4, 5, 6]")
        st.latex(r"A \cdot B = (1{\times}4)+(2{\times}5)+(3{\times}6) = 32")
        st.latex(r"|A| = \sqrt{1^2+2^2+3^2} = \sqrt{14} = 3{,}7417")
        st.latex(r"|B| = \sqrt{4^2+5^2+6^2} = \sqrt{77} = 8{,}7750")
        st.latex(r"\text{Cosine} = \frac{32}{3{,}7417 \times 8{,}7750} = 0{,}9746")
        section("Interpretasi nilai")
        c1, c2 = st.columns(2)
        c1.success("Mendekati **1** → sangat mirip.")
        c2.warning("Mendekati **0** → tidak mirip (untuk vektor non-negatif).")

    # ---------- Implementasi ----------
    with tab3:
        section("Implementasi Manual di Project Ini")
        st.write(
            "Sesuai ketentuan akademis, perhitungan inti **tidak** menggunakan library seperti "
            "NumPy, Pandas, Scikit-learn, atau SciPy. Semua perhitungan dibuat dengan:"
        )
        st.markdown(
            '<div class="chips">'
            + "".join(
                f'<span class="chip">{x}</span>'
                for x in ["Variabel", "List", "Perulangan for", "Percabangan if/else", "Fungsi def", "Operasi aritmatika dasar"]
            )
            + "</div>",
            unsafe_allow_html=True,
        )
        section("Lokasi kode perhitungan")
        st.markdown(
            '<div class="grid g2">'
            '<div class="card"><h4><code>cbr/cosine_similarity.py</code></h4>Dot product, panjang vektor, cosine similarity.</div>'
            '<div class="card"><h4><code>cbr/cbr_engine.py</code></h4>Alur Retrieve, Reuse, Revise, Retain.</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        section("Catatan akademis")
        st.info(
            "Library pendukung seperti Streamlit dan SQLite digunakan untuk tampilan dan "
            "penyimpanan data, **bukan** untuk perhitungan CBR."
        )
        st.info("Urutan atribut/gejala harus konsisten antara kasus baru dan kasus lama.")
        st.info(
            "Jika penyebut cosine similarity bernilai 0, sistem mengembalikan similarity 0 "
            "untuk mencegah pembagian dengan nol."
        )

    # ---------- Alur data ----------
    with tab4:
        section("Alur Data Aplikasi")
        langkah = [
            "Pengguna memasukkan bobot gejala kasus baru melalui form.",
            "Sistem membentuk vektor kasus baru sesuai urutan gejala di database.",
            "Sistem mengambil semua kasus lama dan vektornya dari database.",
            "Sistem menghitung cosine similarity untuk setiap kasus lama.",
            "Hasil diurutkan dari kemiripan tertinggi ke terendah.",
            "Sistem menampilkan rekomendasi (Reuse).",
            "Pengguna memvalidasi/revisi hasil (Revise).",
            "Pengguna dapat menyimpan kasus baru ke basis kasus (Retain).",
        ]
        for i, teks in enumerate(langkah, start=1):
            section(teks, nomor=i)
