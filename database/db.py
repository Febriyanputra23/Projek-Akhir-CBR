"""
Modul koneksi dan inisialisasi database SQLite.

Database digunakan untuk menyimpan:
- gejala/kriteria
- kasus
- nilai bobot gejala per kasus
- riwayat konsultasi
- detail hasil perbandingan konsultasi

Library sqlite3 adalah library bawaan Python (pendukung teknis),
bukan library untuk menghitung Cosine Similarity/CBR.
"""

import os
import sqlite3


# Lokasi file database disimpan di folder data agar rapi.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "cbr_jantung.db")


def get_connection():
    """
    Membuat dan mengembalikan koneksi SQLite.

    check_same_thread=False diperlukan karena Streamlit dapat menjalankan
    operasi di thread berbeda. Kita tetap menjaga query sederhana.
    """
    # Pastikan folder data ada.
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    # row_factory agar hasil query bisa diakses seperti dictionary.
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Membuat tabel-tabel yang dibutuhkan jika belum ada.

    Struktur dirancang agar mudah dipahami dan mendukung penambahan
    gejala/kasus di masa depan.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Tabel gejala/kriteria: menyimpan daftar gejala yang digunakan.
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS gejala (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_gejala TEXT NOT NULL UNIQUE,
            nama_gejala TEXT NOT NULL,
            keterangan TEXT DEFAULT ''
        )
        """
    )

    # Tabel kasus: menyimpan kasus lama (basis kasus).
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS kasus (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_kasus TEXT NOT NULL UNIQUE,
            nama_diagnosis TEXT NOT NULL,
            solusi TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Tabel nilai_kasus: bobot gejala untuk setiap kasus.
    # Satu kasus punya banyak baris nilai (satu per gejala).
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS nilai_kasus (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kasus_id INTEGER NOT NULL,
            gejala_id INTEGER NOT NULL,
            bobot INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (kasus_id) REFERENCES kasus(id) ON DELETE CASCADE,
            FOREIGN KEY (gejala_id) REFERENCES gejala(id) ON DELETE CASCADE,
            UNIQUE(kasus_id, gejala_id)
        )
        """
    )

    # Tabel konsultasi: riwayat input kasus baru dan hasil rekomendasi.
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS konsultasi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT DEFAULT CURRENT_TIMESTAMP,
            nama_pasien TEXT DEFAULT '',
            catatan TEXT DEFAULT '',
            vektor_kasus_baru TEXT NOT NULL,
            diagnosis_rekomendasi TEXT DEFAULT '',
            solusi_rekomendasi TEXT DEFAULT '',
            diagnosis_akhir TEXT DEFAULT '',
            solusi_akhir TEXT DEFAULT '',
            similarity_tertinggi REAL DEFAULT 0,
            status_revisi TEXT DEFAULT 'Belum Direvisi',
            kasus_terpilih_id INTEGER,
            FOREIGN KEY (kasus_terpilih_id) REFERENCES kasus(id)
        )
        """
    )

    # Tabel detail_konsultasi: menyimpan detail perbandingan tiap kasus.
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS detail_konsultasi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            konsultasi_id INTEGER NOT NULL,
            kasus_id INTEGER NOT NULL,
            kode_kasus TEXT NOT NULL,
            nama_diagnosis TEXT NOT NULL,
            dot_product REAL NOT NULL,
            panjang_vektor_baru REAL NOT NULL,
            panjang_vektor_lama REAL NOT NULL,
            similarity REAL NOT NULL,
            persentase REAL NOT NULL,
            peringkat INTEGER NOT NULL,
            FOREIGN KEY (konsultasi_id) REFERENCES konsultasi(id) ON DELETE CASCADE,
            FOREIGN KEY (kasus_id) REFERENCES kasus(id)
        )
        """
    )

    conn.commit()
    conn.close()
