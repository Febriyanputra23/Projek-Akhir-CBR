"""
Modul repository untuk operasi CRUD database.

Modul ini berisi fungsi-fungsi akses data (SQL). Tujuannya memisahkan
query database dari logika UI dan logika perhitungan CBR.

PENTING: Modul ini tidak melakukan perhitungan Cosine Similarity.
"""

import json
from database.db import get_connection


# =============================
# FUNGSI BANTUAN
# =============================

def _row_to_dict(row):
    """Mengubah sqlite3.Row menjadi dictionary biasa."""
    if row is None:
        return None
    data = {}
    keys = row.keys()
    for i in range(len(keys)):
        key = keys[i]
        data[key] = row[key]
    return data


def _rows_to_dicts(rows):
    """Mengubah list sqlite3.Row menjadi list dictionary."""
    hasil = []
    for i in range(len(rows)):
        hasil.append(_row_to_dict(rows[i]))
    return hasil


# =============================
# CRUD GEJALA
# =============================

def get_all_gejala():
    """Mengambil semua gejala, diurutkan berdasarkan kode_gejala."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM gejala ORDER BY kode_gejala ASC")
    rows = cursor.fetchall()
    conn.close()
    return _rows_to_dicts(rows)


def get_gejala_by_id(gejala_id):
    """Mengambil satu gejala berdasarkan ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM gejala WHERE id = ?", (gejala_id,))
    row = cursor.fetchone()
    conn.close()
    return _row_to_dict(row)


def tambah_gejala(kode_gejala, nama_gejala, keterangan=""):
    """
    Menambah gejala baru.

    Setelah gejala ditambah, kasus lama yang sudah ada harus punya entri
    bobot untuk gejala ini. Kita set default 0 agar vektor tetap konsisten.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO gejala (kode_gejala, nama_gejala, keterangan) VALUES (?, ?, ?)",
        (kode_gejala, nama_gejala, keterangan),
    )
    gejala_id = cursor.lastrowid

    # Tambahkan bobot 0 untuk semua kasus lama pada gejala baru ini.
    cursor.execute("SELECT id FROM kasus")
    kasus_rows = cursor.fetchall()
    for i in range(len(kasus_rows)):
        kasus_id = kasus_rows[i]["id"]
        cursor.execute(
            "INSERT OR IGNORE INTO nilai_kasus (kasus_id, gejala_id, bobot) VALUES (?, ?, 0)",
            (kasus_id, gejala_id),
        )

    conn.commit()
    conn.close()
    return gejala_id


def update_gejala(gejala_id, kode_gejala, nama_gejala, keterangan=""):
    """Memperbarui data gejala."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE gejala SET kode_gejala = ?, nama_gejala = ?, keterangan = ? WHERE id = ?",
        (kode_gejala, nama_gejala, keterangan, gejala_id),
    )
    conn.commit()
    conn.close()


def hapus_gejala(gejala_id):
    """
    Menghapus gejala.

    Nilai bobot gejala pada kasus juga dihapus agar tidak ada data yatim.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM nilai_kasus WHERE gejala_id = ?", (gejala_id,))
    cursor.execute("DELETE FROM gejala WHERE id = ?", (gejala_id,))
    conn.commit()
    conn.close()


# =============================
# CRUD KASUS
# =============================

def get_all_kasus():
    """Mengambil semua kasus beserta ringkasannya."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM kasus ORDER BY kode_kasus ASC")
    rows = cursor.fetchall()
    conn.close()
    return _rows_to_dicts(rows)


def get_kasus_by_id(kasus_id):
    """Mengambil satu kasus berdasarkan ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM kasus WHERE id = ?", (kasus_id,))
    row = cursor.fetchone()
    conn.close()
    return _row_to_dict(row)


def get_nilai_kasus(kasus_id):
    """
    Mengambil bobot gejala untuk satu kasus.

    Return list dict dengan info gejala dan bobot, diurutkan kode_gejala.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT nk.id, nk.kasus_id, nk.gejala_id, nk.bobot,
               g.kode_gejala, g.nama_gejala
        FROM nilai_kasus nk
        JOIN gejala g ON g.id = nk.gejala_id
        WHERE nk.kasus_id = ?
        ORDER BY g.kode_gejala ASC
        """,
        (kasus_id,),
    )
    rows = cursor.fetchall()
    conn.close()
    return _rows_to_dicts(rows)


def get_vektor_kasus(kasus_id):
    """
    Mengambil vektor bobot kasus sesuai urutan gejala (kode_gejala ASC).

    Urutan ini PENTING karena cosine similarity membandingkan elemen
    pada posisi yang sama.
    """
    nilai_list = get_nilai_kasus(kasus_id)
    vektor = []
    for i in range(len(nilai_list)):
        # Pastikan bobot berupa angka (int/float).
        bobot = nilai_list[i]["bobot"]
        vektor.append(bobot)
    return vektor


def get_all_kasus_dengan_vektor():
    """
    Mengambil semua kasus beserta vektornya.

    Format ini digunakan oleh mesin CBR saat retrieve.
    """
    kasus_list = get_all_kasus()
    hasil = []
    for i in range(len(kasus_list)):
        kasus = kasus_list[i]
        vektor = get_vektor_kasus(kasus["id"])
        hasil.append(
            {
                "id": kasus["id"],
                "kode_kasus": kasus["kode_kasus"],
                "nama_diagnosis": kasus["nama_diagnosis"],
                "solusi": kasus["solusi"],
                "vektor": vektor,
            }
        )
    return hasil


def tambah_kasus(kode_kasus, nama_diagnosis, solusi, bobot_per_gejala):
    """
    Menambah kasus baru beserta bobot gejalanya.

    Parameter bobot_per_gejala: dict {gejala_id: bobot}.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO kasus (kode_kasus, nama_diagnosis, solusi) VALUES (?, ?, ?)",
        (kode_kasus, nama_diagnosis, solusi),
    )
    kasus_id = cursor.lastrowid

    # Simpan bobot untuk setiap gejala.
    # Ambil semua gejala agar kasus baru punya nilai lengkap.
    cursor.execute("SELECT id FROM gejala ORDER BY kode_gejala ASC")
    gejala_rows = cursor.fetchall()
    for i in range(len(gejala_rows)):
        gejala_id = gejala_rows[i]["id"]
        bobot = 0
        # Ambil bobot dari input jika ada.
        if gejala_id in bobot_per_gejala:
            bobot = bobot_per_gejala[gejala_id]
        cursor.execute(
            "INSERT INTO nilai_kasus (kasus_id, gejala_id, bobot) VALUES (?, ?, ?)",
            (kasus_id, gejala_id, bobot),
        )

    conn.commit()
    conn.close()
    return kasus_id


def update_kasus(kasus_id, kode_kasus, nama_diagnosis, solusi, bobot_per_gejala):
    """Memperbarui data kasus dan bobot gejalanya."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE kasus SET kode_kasus = ?, nama_diagnosis = ?, solusi = ? WHERE id = ?",
        (kode_kasus, nama_diagnosis, solusi, kasus_id),
    )

    # Update bobot per gejala. Gunakan INSERT OR REPLACE/UPDATE pola sederhana.
    cursor.execute("SELECT id FROM gejala ORDER BY kode_gejala ASC")
    gejala_rows = cursor.fetchall()
    for i in range(len(gejala_rows)):
        gejala_id = gejala_rows[i]["id"]
        bobot = 0
        if gejala_id in bobot_per_gejala:
            bobot = bobot_per_gejala[gejala_id]

        # Cek apakah baris nilai sudah ada.
        cursor.execute(
            "SELECT id FROM nilai_kasus WHERE kasus_id = ? AND gejala_id = ?",
            (kasus_id, gejala_id),
        )
        existing = cursor.fetchone()
        if existing is None:
            cursor.execute(
                "INSERT INTO nilai_kasus (kasus_id, gejala_id, bobot) VALUES (?, ?, ?)",
                (kasus_id, gejala_id, bobot),
            )
        else:
            cursor.execute(
                "UPDATE nilai_kasus SET bobot = ? WHERE kasus_id = ? AND gejala_id = ?",
                (bobot, kasus_id, gejala_id),
            )

    conn.commit()
    conn.close()


def hapus_kasus(kasus_id):
    """Menghapus kasus dan nilai bobotnya."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM nilai_kasus WHERE kasus_id = ?", (kasus_id,))
    cursor.execute("DELETE FROM kasus WHERE id = ?", (kasus_id,))
    conn.commit()
    conn.close()


# =============================
# KONSULTASI / RIWAYAT
# =============================

def simpan_konsultasi(data_konsultasi, detail_hasil):
    """
    Menyimpan riwayat konsultasi dan detail perbandingannya.

    Parameter:
    - data_konsultasi: dict informasi konsultasi.
    - detail_hasil: list dict hasil retrieve (sudah diurutkan).
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Simpan vektor sebagai JSON string agar mudah disimpan di SQLite.
    vektor_json = json.dumps(data_konsultasi.get("vektor_kasus_baru", []))

    cursor.execute(
        """
        INSERT INTO konsultasi (
            nama_pasien, catatan, vektor_kasus_baru,
            diagnosis_rekomendasi, solusi_rekomendasi,
            diagnosis_akhir, solusi_akhir,
            similarity_tertinggi, status_revisi, kasus_terpilih_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data_konsultasi.get("nama_pasien", ""),
            data_konsultasi.get("catatan", ""),
            vektor_json,
            data_konsultasi.get("diagnosis_rekomendasi", ""),
            data_konsultasi.get("solusi_rekomendasi", ""),
            data_konsultasi.get("diagnosis_akhir", ""),
            data_konsultasi.get("solusi_akhir", ""),
            data_konsultasi.get("similarity_tertinggi", 0),
            data_konsultasi.get("status_revisi", "Belum Direvisi"),
            data_konsultasi.get("kasus_terpilih_id", None),
        ),
    )
    konsultasi_id = cursor.lastrowid

    # Simpan detail perbandingan untuk setiap kasus.
    for i in range(len(detail_hasil)):
        h = detail_hasil[i]
        cursor.execute(
            """
            INSERT INTO detail_konsultasi (
                konsultasi_id, kasus_id, kode_kasus, nama_diagnosis,
                dot_product, panjang_vektor_baru, panjang_vektor_lama,
                similarity, persentase, peringkat
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                konsultasi_id,
                h["kasus_id"],
                h["kode_kasus"],
                h["nama_diagnosis"],
                h["dot_product"],
                h["panjang_vektor_baru"],
                h["panjang_vektor_lama"],
                h["similarity"],
                h["persentase"],
                h["peringkat"],
            ),
        )

    conn.commit()
    conn.close()
    return konsultasi_id


def get_all_konsultasi():
    """Mengambil semua riwayat konsultasi, terbaru dulu."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM konsultasi ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    hasil = _rows_to_dicts(rows)
    # Parse vektor JSON agar mudah dipakai.
    for i in range(len(hasil)):
        try:
            hasil[i]["vektor_kasus_baru"] = json.loads(hasil[i]["vektor_kasus_baru"])
        except Exception:
            hasil[i]["vektor_kasus_baru"] = []
    return hasil


def get_konsultasi_by_id(konsultasi_id):
    """Mengambil satu konsultasi beserta detail perbandingannya."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM konsultasi WHERE id = ?", (konsultasi_id,))
    row = cursor.fetchone()
    if row is None:
        conn.close()
        return None, []

    konsultasi = _row_to_dict(row)
    try:
        konsultasi["vektor_kasus_baru"] = json.loads(konsultasi["vektor_kasus_baru"])
    except Exception:
        konsultasi["vektor_kasus_baru"] = []

    cursor.execute(
        "SELECT * FROM detail_konsultasi WHERE konsultasi_id = ? ORDER BY peringkat ASC",
        (konsultasi_id,),
    )
    detail_rows = cursor.fetchall()
    conn.close()
    return konsultasi, _rows_to_dicts(detail_rows)


def hapus_konsultasi(konsultasi_id):
    """Menghapus riwayat konsultasi dan detailnya."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM detail_konsultasi WHERE konsultasi_id = ?", (konsultasi_id,))
    cursor.execute("DELETE FROM konsultasi WHERE id = ?", (konsultasi_id,))
    conn.commit()
    conn.close()


# =============================
# STATISTIK DASHBOARD
# =============================

def get_statistik():
    """Mengambil ringkasan data untuk dashboard."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS total FROM kasus")
    total_kasus = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM gejala")
    total_gejala = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM konsultasi")
    total_konsultasi = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT * FROM konsultasi ORDER BY id DESC LIMIT 1"
    )
    last = cursor.fetchone()

    conn.close()

    last_dict = _row_to_dict(last)
    if last_dict is not None:
        try:
            last_dict["vektor_kasus_baru"] = json.loads(last_dict["vektor_kasus_baru"])
        except Exception:
            last_dict["vektor_kasus_baru"] = []

    return {
        "total_kasus": total_kasus,
        "total_gejala": total_gejala,
        "total_konsultasi": total_konsultasi,
        "konsultasi_terakhir": last_dict,
    }
