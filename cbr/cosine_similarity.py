"""
Modul perhitungan Cosine Similarity secara manual.

ATURAN PENTING:
- Modul ini hanya menggunakan Python dasar.
- Tidak menggunakan NumPy, Pandas, Scikit-learn, SciPy, atau library sejenis
  untuk perhitungan dot product, panjang vektor, maupun cosine similarity.
- Semua perhitungan dilakukan dengan variabel, perulangan for, percabangan,
  dan operasi aritmatika dasar agar mudah dijelaskan secara akademis.
"""


def hitung_dot_product(vektor_a, vektor_b):
    """
    Menghitung dot product (perkalian titik) antara dua vektor.

    Dot product adalah jumlah dari hasil perkalian elemen-elemen yang posisinya
    sama pada dua vektor.

    Contoh:
    vektor_a = [1, 2, 3]
    vektor_b = [4, 5, 6]
    dot product = (1*4) + (2*5) + (3*6) = 32

    Parameter:
    - vektor_a: list angka untuk kasus baru.
    - vektor_b: list angka untuk kasus lama/pembanding.

    Return:
    - Angka hasil dot product.
    """
    # Variabel total digunakan untuk menampung hasil penjumlahan perkalian.
    total = 0

    # Perulangan for berjalan berdasarkan indeks elemen vektor.
    # Kita menggunakan len(vektor_a) agar jumlah elemen mengikuti data aktual.
    for i in range(len(vektor_a)):
        # Ambil elemen pada posisi i dari masing-masing vektor.
        nilai_a = vektor_a[i]
        nilai_b = vektor_b[i]

        # Kalikan kedua elemen, lalu tambahkan ke total.
        total = total + (nilai_a * nilai_b)

    # Kembalikan hasil akhir dot product.
    return total


def hitung_panjang_vektor(vektor):
    """
    Menghitung panjang vektor (magnitude/norm).

    Rumus panjang vektor:
    |V| = akar kuadrat dari (v1^2 + v2^2 + ... + vn^2)

    Dalam Python dasar, akar kuadrat dihitung dengan pangkat 0.5.
    Contoh: 9 ** 0.5 = 3.0

    Parameter:
    - vektor: list angka.

    Return:
    - Panjang vektor dalam bentuk float.
    """
    # Variabel total_kuadrat menampung jumlah kuadrat setiap elemen.
    total_kuadrat = 0

    # Perulangan for untuk menjumlahkan kuadrat setiap nilai dalam vektor.
    for i in range(len(vektor)):
        nilai = vektor[i]
        # nilai ** 2 artinya nilai dipangkatkan dua.
        total_kuadrat = total_kuadrat + (nilai ** 2)

    # Akar kuadrat dari total_kuadrat menghasilkan panjang vektor.
    panjang = total_kuadrat ** 0.5
    return panjang


def hitung_cosine_similarity(vektor_a, vektor_b):
    """
    Menghitung Cosine Similarity antara dua vektor.

    Rumus:
    Cosine Similarity = Dot Product / (|A| x |B|)

    Nilai cosine similarity biasanya berada pada rentang 0 sampai 1
    untuk vektor dengan nilai non-negatif seperti bobot gejala.

    - Nilai mendekati 1: kedua kasus sangat mirip.
    - Nilai mendekati 0: kedua kasus tidak mirip.

    Penanganan khusus:
    Jika salah satu panjang vektor bernilai 0, maka pembagian tidak boleh
    dilakukan karena akan menyebabkan error pembagian dengan nol.
    Pada kondisi ini fungsi mengembalikan 0.

    Parameter:
    - vektor_a: list angka kasus baru.
    - vektor_b: list angka kasus lama.

    Return:
    - Dictionary berisi detail perhitungan agar transparan di UI.
    """
    # Hitung dot product antara vektor kasus baru dan kasus lama.
    dot_product = hitung_dot_product(vektor_a, vektor_b)

    # Hitung panjang masing-masing vektor.
    panjang_a = hitung_panjang_vektor(vektor_a)
    panjang_b = hitung_panjang_vektor(vektor_b)

    # Hitung penyebut rumus cosine similarity.
    penyebut = panjang_a * panjang_b

    # Cegah pembagian dengan nol.
    # Jika penyebut 0, artinya salah satu vektor tidak memiliki nilai.
    if penyebut == 0:
        similarity = 0
    else:
        # Rumus cosine similarity sesuai prinsip matematika CBR.
        similarity = dot_product / penyebut

    # Kembalikan detail lengkap agar proses bisa ditampilkan di halaman hasil.
    return {
        "dot_product": dot_product,
        "panjang_vektor_a": panjang_a,
        "panjang_vektor_b": panjang_b,
        "penyebut": penyebut,
        "similarity": similarity,
        "persentase": similarity * 100,
    }


def urutkan_hasil_kemiripan(daftar_hasil):
    """
    Mengurutkan daftar hasil kemiripan dari nilai tertinggi ke terendah.

    Python memiliki fungsi sort(), tetapi untuk menjaga logika tetap mudah
    dipahami dan dapat dijelaskan, kita menampilkan konsep perbandingan
    menggunakan bubble sort sederhana.

    Parameter:
    - daftar_hasil: list of dict, setiap dict memiliki key 'similarity'.

    Return:
    - List baru yang sudah terurut menurun.
    """
    # Salin list agar data asli tidak berubah langsung.
    hasil = []
    for i in range(len(daftar_hasil)):
        hasil.append(daftar_hasil[i])

    # Bubble sort: bandingkan elemen bersebelahan dan tukar jika urutan salah.
    n = len(hasil)
    for i in range(n):
        for j in range(0, n - i - 1):
            # Jika nilai saat ini lebih kecil dari berikutnya, tukar posisinya.
            if hasil[j]["similarity"] < hasil[j + 1]["similarity"]:
                sementara = hasil[j]
                hasil[j] = hasil[j + 1]
                hasil[j + 1] = sementara

    # Tambahkan peringkat setelah data diurutkan.
    for i in range(len(hasil)):
        hasil[i]["peringkat"] = i + 1

    return hasil
