
# Dataset penyakit
datasetawal = [
    [5,0,0,5,0,0,5,5,3,0,0,1,1,0,0,0,5,5,1],
    [0,5,3,0,0,5,0,5,5,0,0,1,0,3,0,3,0,5,0],
    [5,0,0,0,0,5,0,0,0,0,0,0,1,0,0,0,0,5,0],
    [5,0,0,0,5,5,5,0,5,5,0,3,1,0,0,0,5,0,5],
    [5,0,0,5,0,5,0,5,0,0,0,0,0,0,0,3,0,0,0]
]

pbaru = [0,0,0,0,0,1,0,1,1,0,0,0,0,0,0,1,0,1,0]

nama = ["Gagal Jantung", "Heart Valve Disease", "Aritmia",
        "Perikarditis", "Jantung Koroner"]


# Menghitung panjang vektor
def panjang(data):
    total = 0

    for i in range(19):
        total += data[i] ** 2

    return total ** 0.5


# Menghitung Cosine Similarity
def cosine(a, b):
    dot = 0

    for i in range(19):
        dot += a[i] * b[i]

    return dot / (panjang(a) * panjang(b))


# Menghitung semua penyakit
hasil = []

for i in range(5):
    nilai = cosine(datasetawal[i], pbaru)
    hasil.append([nama[i], nilai])

# Mengurutkan hasil
hasil.sort(key=lambda x: x[1], reverse=True)

# Menampilkan hasil
for i in range(5):
    print(i + 1, hasil[i][0],
          round(hasil[i][1], 4),
          round(hasil[i][1] * 100, 2), "%")
