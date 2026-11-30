"""
Modul seed data awal.

Data awal diambil dari kasus referensi pada prompt/cbr.py agar hasil
perhitungan dapat dibandingkan dan dipertanggungjawabkan.

Catatan:
- Data ini dimasukkan ke database hanya jika database masih kosong.
- Perhitungan CBR tetap dilakukan manual oleh modul cbr/, bukan di sini.
"""

from database.repository import (
    get_all_gejala,
    get_all_kasus,
    tambah_gejala,
    tambah_kasus,
)


# Daftar 19 gejala sesuai referensi.
GEJALA_AWAL = [
    ("G001", "Nyeri dada mendadak", ""),
    ("G002", "Nyeri dada menjalar ke leher/lengan", ""),
    ("G003", "Nyeri dada terasa seperti tertindih", ""),
    ("G004", "Sesak napas saat beraktivitas", ""),
    ("G005", "Sesak napas saat berbaring", ""),
    ("G006", "Mudah lelah dan lemas", ""),
    ("G007", "Jantung berdebar-debar (Palpitasi)", ""),
    ("G008", "Pusing / pusing seperti berputar", ""),
    ("G009", "Kaki / pergelangan kaki membengkak", ""),
    ("G010", "Pingsan / hampir pingsan (Syncope)", ""),
    ("G011", "Keringat dingin berlebihan", ""),
    ("G012", "Mual atau muntah", ""),
    ("G013", "Batuk terus menerus", ""),
    ("G014", "Bibir / ujung jari kebiruan (Sianosis)", ""),
    ("G015", "Detak jantung terlalu cepat/lambat", ""),
    ("G016", "Nyeri bertambah saat bernapas dalam", ""),
    ("G017", "Perut terasa kembung/membesar", ""),
    ("G018", "Nafsu makan menurun", ""),
    ("G019", "Demam ringan berulang", ""),
]


# Dataset kasus dari prompt (cbr.py). Urutan bobot mengikuti urutan G001-G019.
KASUS_AWAL = [
    {
        "kode_kasus": "P001",
        "nama_diagnosis": "Gagal Jantung",
        "solusi": "Pemeriksaan lanjutan oleh dokter, pengaturan cairan/garam, dan terapi gagal jantung sesuai kondisi pasien.",
        "bobot": [5, 0, 0, 5, 0, 0, 5, 5, 3, 0, 0, 1, 1, 0, 0, 0, 5, 5, 1],
    },
    {
        "kode_kasus": "P002",
        "nama_diagnosis": "Heart Valve Disease",
        "solusi": "Evaluasi katup jantung dengan echocardiography, kontrol rutin, dan penanganan medis/tindakan sesuai derajat kerusakan.",
        "bobot": [0, 5, 3, 0, 0, 5, 0, 5, 5, 0, 0, 1, 0, 3, 0, 3, 0, 5, 0],
    },
    {
        "kode_kasus": "P003",
        "nama_diagnosis": "Aritmia",
        "solusi": "Pemeriksaan EKG/Holter, identifikasi pemicu, dan terapi pengaturan irama jantung oleh dokter.",
        "bobot": [5, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 5, 0],
    },
    {
        "kode_kasus": "P004",
        "nama_diagnosis": "Perikarditis",
        "solusi": "Pemeriksaan dokter untuk konfirmasi peradangan perikard, terapi antiinflamasi, dan pemantauan komplikasi.",
        "bobot": [5, 0, 0, 0, 5, 5, 5, 0, 5, 5, 0, 3, 1, 0, 0, 0, 5, 0, 5],
    },
    {
        "kode_kasus": "P005",
        "nama_diagnosis": "Jantung Koroner",
        "solusi": "Evaluasi faktor risiko, pemeriksaan jantung lanjutan, pengaturan gaya hidup, dan terapi sesuai anjuran dokter.",
        "bobot": [5, 0, 0, 5, 0, 5, 0, 5, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0],
    },
]


def seed_data_awal():
    """
    Mengisi database dengan gejala dan kasus awal jika masih kosong.

    Fungsi ini aman dipanggil berulang kali karena hanya berjalan saat
    tabel gejala/kasus belum memiliki data.
    """
    gejala_ada = get_all_gejala()
    kasus_ada = get_all_kasus()

    # Jika sudah ada data, jangan menimpa data pengguna.
    if len(gejala_ada) > 0 or len(kasus_ada) > 0:
        return False

    # Tambahkan gejala awal.
    id_gejala_urut = []
    for i in range(len(GEJALA_AWAL)):
        kode, nama, ket = GEJALA_AWAL[i]
        gejala_id = tambah_gejala(kode, nama, ket)
        id_gejala_urut.append(gejala_id)

    # Tambahkan kasus awal dengan bobot sesuai urutan gejala.
    for i in range(len(KASUS_AWAL)):
        kasus = KASUS_AWAL[i]
        bobot_per_gejala = {}
        for j in range(len(id_gejala_urut)):
            gejala_id = id_gejala_urut[j]
            # Ambil bobot pada posisi j; default 0 jika index tidak ada.
            if j < len(kasus["bobot"]):
                bobot_per_gejala[gejala_id] = kasus["bobot"][j]
            else:
                bobot_per_gejala[gejala_id] = 0

        tambah_kasus(
            kasus["kode_kasus"],
            kasus["nama_diagnosis"],
            kasus["solusi"],
            bobot_per_gejala,
        )

    return True
