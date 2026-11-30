"""
Modul mesin CBR (Case-Based Reasoning).

Modul ini mengatur alur tahapan CBR:
1. Retrieve  : mencari kasus lama paling mirip.
2. Reuse     : mengambil solusi dari kasus paling mirip.
3. Revise    : menyediakan struktur untuk validasi/revisi oleh pengguna.
4. Retain    : menyimpan kasus baru yang sudah divalidasi ke basis kasus.

Perhitungan kemiripan memanggil modul cosine_similarity.py yang dibuat manual.
"""

from cbr.cosine_similarity import hitung_cosine_similarity, urutkan_hasil_kemiripan


def retrieve(kasus_baru_vektor, daftar_kasus_lama):
    """
    Tahap RETRIEVE: membandingkan kasus baru dengan seluruh kasus lama.

    Parameter:
    - kasus_baru_vektor: list angka bobot gejala kasus baru.
    - daftar_kasus_lama: list dict kasus dari database. Setiap kasus harus punya:
      - id, kode_kasus, nama_penyakit/diagnosis, solusi, vektor

    Return:
    - List hasil perbandingan yang sudah diurutkan berdasarkan similarity tertinggi.
    """
    hasil_semua = []

    # Loop semua kasus lama dari database.
    for i in range(len(daftar_kasus_lama)):
        kasus_lama = daftar_kasus_lama[i]
        vektor_lama = kasus_lama["vektor"]

        # Validasi sederhana: jumlah atribut harus sama agar perbandingan valid.
        if len(kasus_baru_vektor) != len(vektor_lama):
            # Jika tidak sama, kasus ini dilewati agar tidak salah hitung.
            continue

        # Hitung cosine similarity secara manual.
        detail = hitung_cosine_similarity(kasus_baru_vektor, vektor_lama)

        # Gabungkan informasi kasus dengan detail perhitungan.
        hasil = {
            "kasus_id": kasus_lama["id"],
            "kode_kasus": kasus_lama["kode_kasus"],
            "nama_diagnosis": kasus_lama["nama_diagnosis"],
            "solusi": kasus_lama["solusi"],
            "vektor_kasus_lama": vektor_lama,
            "dot_product": detail["dot_product"],
            "panjang_vektor_baru": detail["panjang_vektor_a"],
            "panjang_vektor_lama": detail["panjang_vektor_b"],
            "penyebut": detail["penyebut"],
            "similarity": detail["similarity"],
            "persentase": detail["persentase"],
        }
        hasil_semua.append(hasil)

    # Urutkan dari kemiripan tertinggi ke terendah.
    hasil_terurut = urutkan_hasil_kemiripan(hasil_semua)
    return hasil_terurut


def reuse(hasil_retrieve):
    """
    Tahap REUSE: menggunakan solusi dari kasus paling mirip.

    Parameter:
    - hasil_retrieve: hasil retrieve yang sudah terurut.

    Return:
    - Dict rekomendasi solusi, atau None jika tidak ada kasus pembanding.
    """
    # Jika tidak ada hasil, tidak ada solusi yang bisa direuse.
    if len(hasil_retrieve) == 0:
        return None

    # Kasus peringkat 1 adalah yang paling mirip.
    kasus_terbaik = hasil_retrieve[0]

    rekomendasi = {
        "kasus_id": kasus_terbaik["kasus_id"],
        "kode_kasus": kasus_terbaik["kode_kasus"],
        "nama_diagnosis": kasus_terbaik["nama_diagnosis"],
        "solusi": kasus_terbaik["solusi"],
        "similarity": kasus_terbaik["similarity"],
        "persentase": kasus_terbaik["persentase"],
    }
    return rekomendasi


def revise(rekomendasi, solusi_validasi=None, diagnosis_validasi=None, catatan=""):
    """
    Tahap REVISE: meninjau/menyesuaikan rekomendasi sebelum disimpan.

    Pada aplikasi ini, revisi dilakukan melalui input pengguna di UI.
    Fungsi ini menyiapkan data hasil revisi secara terstruktur.

    Parameter:
    - rekomendasi: hasil dari tahap reuse.
    - solusi_validasi: solusi akhir setelah ditinjau pengguna.
    - diagnosis_validasi: diagnosis akhir setelah ditinjau pengguna.
    - catatan: catatan revisi.

    Return:
    - Dict hasil revisi.
    """
    # Jika tidak ada rekomendasi awal, gunakan nilai default.
    if rekomendasi is None:
        diagnosis_awal = ""
        solusi_awal = ""
    else:
        diagnosis_awal = rekomendasi["nama_diagnosis"]
        solusi_awal = rekomendasi["solusi"]

    # Jika pengguna tidak mengisi validasi, gunakan rekomendasi awal.
    if diagnosis_validasi is None or diagnosis_validasi == "":
        diagnosis_akhir = diagnosis_awal
    else:
        diagnosis_akhir = diagnosis_validasi

    if solusi_validasi is None or solusi_validasi == "":
        solusi_akhir = solusi_awal
    else:
        solusi_akhir = solusi_validasi

    return {
        "diagnosis_awal": diagnosis_awal,
        "solusi_awal": solusi_awal,
        "diagnosis_akhir": diagnosis_akhir,
        "solusi_akhir": solusi_akhir,
        "catatan_revisi": catatan,
    }


def retain_valid(kasus_baru, hasil_revise):
    """
    Mengecek apakah data cukup untuk tahap RETAIN.

    Retain hanya boleh dilakukan jika kasus baru memiliki data yang valid
    dan hasil revisi memiliki diagnosis/solusi akhir.

    Parameter:
    - kasus_baru: dict data kasus baru.
    - hasil_revise: dict hasil revisi.

    Return:
    - (bool, pesan)
    """
    # Cek vektor kasus baru.
    if kasus_baru is None:
        return False, "Data kasus baru tidak tersedia."

    vektor = kasus_baru.get("vektor", [])
    if len(vektor) == 0:
        return False, "Vektor kasus baru kosong."

    # Cek apakah semua nilai nol. Kasus semua nol tidak informatif.
    ada_nilai = False
    for i in range(len(vektor)):
        if vektor[i] != 0:
            ada_nilai = True
            break
    if not ada_nilai:
        return False, "Kasus baru tidak memiliki gejala aktif, tidak dapat disimpan sebagai kasus baru."

    # Cek hasil revisi.
    diagnosis_akhir = hasil_revise.get("diagnosis_akhir", "")
    solusi_akhir = hasil_revise.get("solusi_akhir", "")
    if diagnosis_akhir.strip() == "":
        return False, "Diagnosis akhir belum diisi."
    if solusi_akhir.strip() == "":
        return False, "Solusi akhir belum diisi."

    return True, "Data siap disimpan ke basis kasus (Retain)."
