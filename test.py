import requests

BASE    = "http://127.0.0.1:5000/"
HEADERS = {"Content-type": "application/json", "Accept": "application/json"}

# ─── GET ALL ──────────────────────────────────────────────────────────────────
def getAll():
    response = requests.get(BASE + "books/")
    print("=== GET ALL ===")
    print(response.json())
    print()

# ─── GET BY ID ────────────────────────────────────────────────────────────────
def getData(id_buku):
    response = requests.get(BASE + f"books/{id_buku}")
    print(f"=== GET id={id_buku} ===")
    print(response.json())
    print()

# ─── GET BY PENULIS ───────────────────────────────────────────────────────────
def getByPenulis(nama_penulis):
    response = requests.get(BASE + f"books/penulis/{nama_penulis}")
    print(f"=== GET penulis={nama_penulis} ===")
    print(response.json())
    print()

# ─── INSERT (PUT) ─────────────────────────────────────────────────────────────
def insert(id_buku, data):
    response = requests.put(BASE + f"books/insert/{id_buku}", json=data, headers=HEADERS)
    print(f"=== PUT INSERT id={id_buku} ===")
    print(response.json())
    print()

# ─── UPDATE (PATCH) ───────────────────────────────────────────────────────────
def update(id_buku, data):
    response = requests.patch(BASE + f"books/update/{id_buku}", json=data, headers=HEADERS)
    print(f"=== PATCH UPDATE id={id_buku} ===")
    print(response.json())
    print()

# ─── DELETE ALL ───────────────────────────────────────────────────────────────
def deleteAll():
    response = requests.delete(BASE + "books/delete/")
    print("=== DELETE ALL ===")
    print(response.json())
    print()

# ─── DELETE ONE ───────────────────────────────────────────────────────────────
def deleteData(id_buku):
    response = requests.delete(BASE + f"books/delete/{id_buku}")
    print(f"=== DELETE id={id_buku} ===")
    print(response.json())
    print()


# ─── Jalankan skenario pengujian ──────────────────────────────────────────────
if __name__ == "__main__":
    # Tambah buku baru
    insert(3, {
        "judul":   "Jaringan Komputer",
        "penulis": "Rudi Hartono",
        "tahun":   2024,
        "stok":    10,
    })

    # Lihat semua buku
    getAll()

    # Cari buku by ID
    getData(1)

    # Filter by penulis
    getByPenulis("Andi Wijaya")

    # Update stok buku
    update(3, {"stok": 15})

    # Hapus satu buku
    deleteData(3)

    # Lihat semua setelah dihapus
    getAll()

    # Uncomment untuk hapus semua:
    # deleteAll()
