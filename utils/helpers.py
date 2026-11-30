"""
Fungsi bantuan umum untuk validasi dan formatting.

Modul ini tidak berisi perhitungan CBR/Cosine Similarity.
"""


def safe_float(value, default=0.0):
    """Mengubah nilai ke float dengan aman."""
    try:
        return float(value)
    except Exception:
        return default


def safe_int(value, default=0):
    """Mengubah nilai ke int dengan aman."""
    try:
        return int(value)
    except Exception:
        return default


def format_angka(value, digit=4):
    """Format angka float agar mudah dibaca."""
    try:
        angka = float(value)
    except Exception:
        angka = 0.0
    fmt = "{:." + str(digit) + "f}"
    return fmt.format(angka)


def format_persen(value, digit=2):
    """Format persentase."""
    return format_angka(value, digit) + "%"


def vektor_ke_string(vektor):
    """Mengubah list vektor menjadi string untuk tampilan."""
    bagian = []
    for i in range(len(vektor)):
        bagian.append(str(vektor[i]))
    return "[" + ", ".join(bagian) + "]"


def validasi_bobot(bobot):
    """
    Validasi bobot gejala.

    Bobot harus angka >= 0. Kita batasi 0-5 sesuai skala referensi.
    """
    nilai = safe_int(bobot, -1)
    if nilai < 0:
        return False, "Bobot tidak boleh negatif."
    if nilai > 5:
        return False, "Bobot maksimal 5 (skala 0-5)."
    return True, ""
