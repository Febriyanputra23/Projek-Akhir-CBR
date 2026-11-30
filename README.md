# SPK CBR Penyakit Jantung (Streamlit)

Aplikasi web **Sistem Pendukung Keputusan (SPK)** berbasis **Case-Based Reasoning (CBR)** untuk rekomendasi diagnosis penyakit jantung. Aplikasi ini dibangun dengan **Streamlit** dan **SQLite**, dengan perhitungan inti **Cosine Similarity dibuat manual menggunakan Python dasar** (tanpa NumPy/Scikit-learn/SciPy untuk logika inti).

## 1. Tujuan Project

Project ini dibuat untuk tugas akhir mata kuliah Sistem Pendukung Keputusan. Fokus utamanya adalah:
- Mengimplementasikan tahapan CBR: **Retrieve, Reuse, Revise, Retain**.
- Mengimplementasikan **Cosine Similarity secara manual** agar mudah dijelaskan secara akademis.
- Menyediakan aplikasi web dinamis dengan database, CRUD kasus, konsultasi, dan riwayat.

## 2. Fitur Utama

Aplikasi memakai **4 menu utama**:

- **Dashboard** 🏠: ringkasan jumlah kasus, gejala, konsultasi, dan konsultasi terakhir.
- **Perhitungan** 🧠 (Konsultasi CBR): input kasus baru → Retrieve → Reuse → Revise → Retain.
- **Metode** 📘: konsep CBR, rumus Cosine Similarity, implementasi kode, dan alur data (4 tab).
- **Data** 🗂️: satu menu berisi 3 tab:
  - **Gejala**: CRUD gejala sebagai atribut vektor.
  - **Kasus**: CRUD kasus, solusi, dan bobot gejala per kasus.
  - **Riwayat**: daftar dan detail perhitungan konsultasi sebelumnya.

## 3. Struktur Folder

```text
cbr-streamlit/
├── app.py                      # Entry point + 4 menu: Dashboard / Perhitungan / Metode / Data
├── requirements.txt            # Dependency Python
├── README.md                   # Dokumentasi project
├── .gitignore
├── cbr.py                      # Kode dasar referensi (dari prompt)
├── cbr/                        # Logika inti CBR (MANUAL)
│   ├── __init__.py
│   ├── cosine_similarity.py    # Dot product, panjang vektor, cosine similarity
│   └── cbr_engine.py           # Retrieve, Reuse, Revise, Retain
├── database/                   # Layer database SQLite
│   ├── __init__.py
│   ├── db.py                   # Koneksi dan pembuatan tabel
│   ├── repository.py           # CRUD dan query data
│   └── seed.py                 # Data awal gejala/kasus referensi
├── views/                      # Halaman UI Streamlit
│   ├── __init__.py
│   ├── dashboard.py
│   ├── data_gejala.py
│   ├── data_kasus.py
│   ├── konsultasi.py
│   ├── riwayat.py
│   └── tentang.py
├── utils/
│   ├── __init__.py
│   └── helpers.py              # Validasi/formatting (bukan perhitungan CBR)
└── data/
    └── cbr_jantung.db          # Database SQLite (dibuat otomatis saat app jalan)
```

## 4. Teknologi yang Digunakan

| Kebutuhan | Teknologi | Alasan |
|---|---|---|
| Web UI | Streamlit | Sederhana, cepat dibuat, cocok untuk mahasiswa Python |
| Database | SQLite (`sqlite3`) | Ringan, bawaan Python, tidak perlu server DB terpisah |
| Excel support (opsional/pengembangan) | openpyxl, pandas | Diperbolehkan sebagai library pendukung teknis |
| Perhitungan CBR | Python dasar | **Wajib manual** sesuai ketentuan akademis |

> **Penting:** `pandas`/`openpyxl` ada di `requirements.txt` sebagai pendukung teknis, tetapi **tidak digunakan** untuk menghitung dot product, panjang vektor, atau cosine similarity.

## 5. Implementasi CBR (Manual)

### 5.1 Retrieve
File: `cbr/cbr_engine.py` fungsi `retrieve()`
- Ambil vektor kasus baru.
- Ambil semua kasus lama dari database.
- Untuk setiap kasus lama, hitung cosine similarity.
- Urutkan hasil dari kemiripan tertinggi ke terendah.

### 5.2 Reuse
Fungsi `reuse()`
- Ambil kasus peringkat 1 (paling mirip).
- Gunakan diagnosis dan solusi kasus tersebut sebagai rekomendasi awal.

### 5.3 Revise
Fungsi `revise()`
- Pengguna dapat mengubah diagnosis/solusi akhir di UI.
- Sistem menyimpan diagnosis awal, solusi awal, diagnosis akhir, solusi akhir, dan catatan revisi.

### 5.4 Retain
Fungsi `retain_valid()` + proses simpan di `views/konsultasi.py`
- Jika data valid dan pengguna memilih retain, kasus baru disimpan ke tabel `kasus` dan `nilai_kasus`.
- Kasus baru ini akan ikut dibandingkan pada konsultasi berikutnya.

## 6. Implementasi Cosine Similarity (Manual)

File: `cbr/cosine_similarity.py`

### 6.1 Dot Product
```python
total = 0
for i in range(len(vektor_a)):
    total = total + (vektor_a[i] * vektor_b[i])
```

### 6.2 Panjang Vektor
```python
total_kuadrat = 0
for i in range(len(vektor)):
    total_kuadrat = total_kuadrat + (vektor[i] ** 2)
panjang = total_kuadrat ** 0.5
```

### 6.3 Cosine Similarity
```python
penyebut = panjang_a * panjang_b
if penyebut == 0:
    similarity = 0
else:
    similarity = dot_product / penyebut
```

### 6.4 Penanganan Pembagian Nol
Jika panjang salah satu vektor 0 (misalnya semua bobot 0), maka `similarity = 0` untuk mencegah error.

## 7. Database

Database SQLite dibuat otomatis di `data/cbr_jantung.db`.

### Tabel
- **gejala**: daftar gejala/kriteria (`kode_gejala`, `nama_gejala`, `keterangan`).
- **kasus**: basis kasus (`kode_kasus`, `nama_diagnosis`, `solusi`).
- **nilai_kasus**: bobot gejala per kasus (`kasus_id`, `gejala_id`, `bobot`).
- **konsultasi**: riwayat konsultasi, vektor input, rekomendasi, hasil akhir.
- **detail_konsultasi**: detail perbandingan per kasus (dot product, panjang vektor, similarity, peringkat).

Struktur ini mendukung penambahan gejala/kasus di masa depan karena bobot disimpan per pasangan kasus-gejala.

## 8. Data Awal Referensi

Saat pertama kali dijalankan dan database masih kosong, aplikasi mengisi data awal dari referensi `cbr.py`:
- 5 kasus penyakit jantung (P001-P005).
- 19 gejala (G001-G019).
- Bobot sesuai dataset pada prompt.

Kasus uji referensi: `pbaru = [0,0,0,0,0,1,0,1,1,0,0,0,0,0,0,1,0,1,0]`

Hasil yang diharapkan (sesuai perhitungan manual):
1. Heart Valve Disease - 0.6284 (62.84%)
2. Jantung Koroner - 0.5557 (55.57%)
3. Perikarditis - 0.3939 (39.39%)
4. Gagal Jantung - 0.3632 (36.32%)
5. Aritmia - 0.2887 (28.87%)

## 9. Cara Menjalankan Project

### 9.1 Prasyarat
- Python 3.10+ (disarankan 3.11/3.12)
- pip

### 9.2 Instalasi

Buka terminal di folder project:

```bash
cd "E:\Tugas Semester 5\Sistem Pendukung Keputusan\terbaru\cbr-streamlit"
```

(Opsional tapi disarankan) buat virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependency:

```bash
pip install -r requirements.txt
```

### 9.3 Jalankan Aplikasi

```bash
streamlit run app.py
```

Streamlit akan menampilkan URL lokal, biasanya `http://localhost:8501`.

## 10. Cara Uji Perhitungan Manual

Untuk memastikan logika sama dengan referensi `cbr.py`, jalankan:

```bash
python cbr.py
```

Lalu bandingkan dengan hasil di menu **Perhitungan** menggunakan bobot gejala yang sama dengan `pbaru`.

## 11. Catatan Penting

- **Perhitungan inti CBR/Cosine Similarity manual**: ada di `cbr/cosine_similarity.py` dan `cbr/cbr_engine.py`.
- **Streamlit/SQLite** hanya untuk UI dan penyimpanan data.
- Urutan gejala harus konsisten karena vektor dibandingkan berdasarkan posisi indeks.
- Data seed hanya diisi saat database kosong, agar tidak menimpa data pengguna.

## 12. Pengembangan Lanjutan (Opsional)

- Export/import kasus dari Excel (menggunakan openpyxl/pandas sebagai pendukung).
- Tambah autentikasi pengguna.
- Tambah grafik visualisasi similarity.
- Tambah manajemen bobot gejala dinamis per domain.

## 13. Lisensi / Penggunaan Akademis

Project ini dibuat untuk keperluan pembelajaran dan tugas akademis SPK. Silakan gunakan dan modifikasi dengan tetap menjaga keterjelasan logika perhitungan manual CBR.
