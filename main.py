from flask import Flask
from flask_restful import Api, Resource, reqparse, abort, fields, marshal_with

import json
import os

app = Flask(__name__)
api = Api(app)

# ─────────────────────────────────────────────
# Helpers: baca / tulis file JSON
# ─────────────────────────────────────────────

DATA_FILE = os.path.join(os.path.dirname(__file__), "books.json")

def read_books():
    """Membaca isi books.json dan mengembalikan list dict."""
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def write_books(data):
    """Menyimpan list dict ke books.json."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# ─────────────────────────────────────────────
# Request parsers
# ─────────────────────────────────────────────

# Parser untuk POST (insert via body) — id_buku dikirim di body, semua field wajib
buku_post_args = reqparse.RequestParser()
buku_post_args.add_argument("id_buku", type=int, help="ID buku harus diisi",     required=True)
buku_post_args.add_argument("judul",   type=str, help="Judul buku harus diisi",  required=True)
buku_post_args.add_argument("penulis", type=str, help="Penulis harus diisi",     required=True)
buku_post_args.add_argument("tahun",   type=int, help="Tahun terbit harus diisi",required=True)
buku_post_args.add_argument("stok",    type=int, help="Stok buku harus diisi",   required=True)

# Parser untuk PUT (insert via URL) — id_buku di URL, semua field wajib
buku_put_args = reqparse.RequestParser()
buku_put_args.add_argument("judul",   type=str, help="Judul buku harus diisi",   required=True)
buku_put_args.add_argument("penulis", type=str, help="Penulis buku harus diisi", required=True)
buku_put_args.add_argument("tahun",   type=int, help="Tahun terbit harus diisi", required=True)
buku_put_args.add_argument("stok",    type=int, help="Stok buku harus diisi",    required=True)

# Parser untuk PATCH (update) — semua field opsional
buku_update_args = reqparse.RequestParser()
buku_update_args.add_argument("judul",   type=str, help="Judul buku")
buku_update_args.add_argument("penulis", type=str, help="Penulis buku")
buku_update_args.add_argument("tahun",   type=int, help="Tahun terbit")
buku_update_args.add_argument("stok",    type=int, help="Stok buku")

# ─────────────────────────────────────────────
# Format output (response fields)
# ─────────────────────────────────────────────

resource_fields = {
    "id_buku": fields.Integer,
    "judul":   fields.String,
    "penulis": fields.String,
    "tahun":   fields.Integer,
    "stok":    fields.Integer,
}

# ─────────────────────────────────────────────
# Resource: GET semua buku / GET filter by penulis
# Endpoint: /books/
# ─────────────────────────────────────────────

class getAll(Resource):
    def get(self):
        """
        GET /books/
        Mengembalikan seluruh data buku dari books.json.
        """
        books = read_books()
        if not books:
            abort(404, message="Data buku kosong")
        return books, 200

    def post(self):
        """
        POST /books/
        Menambahkan buku baru. id_buku dikirim di dalam body request.
        """
        args  = buku_post_args.parse_args()
        books = read_books()

        # Cek duplikat ID
        if any(b["id_buku"] == args["id_buku"] for b in books):
            abort(409, message="ID Buku sudah ada")

        buku_baru = {
            "id_buku": args["id_buku"],
            "judul":   args["judul"],
            "penulis": args["penulis"],
            "tahun":   args["tahun"],
            "stok":    args["stok"],
        }
        books.append(buku_baru)
        write_books(books)
        return buku_baru, 201


# ─────────────────────────────────────────────
# Resource: GET buku by ID
# Endpoint: /books/<id_buku>
# ─────────────────────────────────────────────

class getData(Resource):
    def get(self, id_buku):
        """
        GET /books/<id_buku>
        Mencari dan mengembalikan satu buku berdasarkan id_buku.
        """
        books = read_books()
        result = next((b for b in books if b["id_buku"] == id_buku), None)
        if not result:
            abort(404, message="Buku tidak ditemukan")
        return result, 200


# ─────────────────────────────────────────────
# Resource: GET filter by penulis
# Endpoint: /books/penulis/<string:nama_penulis>
# ─────────────────────────────────────────────

class getByPenulis(Resource):
    def get(self, nama_penulis):
        """
        GET /books/penulis/<nama_penulis>
        Mengembalikan daftar buku berdasarkan nama penulis.
        Pencocokan bersifat case-insensitive.
        """
        books = read_books()
        hasil = [b for b in books if b["penulis"].lower() == nama_penulis.lower()]
        if not hasil:
            abort(404, message=f"Tidak ada buku dengan penulis '{nama_penulis}'")
        return hasil, 200


# ─────────────────────────────────────────────
# Resource: PUT (tambah buku baru)
# Endpoint: /books/insert/<id_buku>
# ─────────────────────────────────────────────

class insert(Resource):
    def put(self, id_buku):
        """
        PUT /books/insert/<id_buku>
        Menambahkan buku baru ke books.json.
        Jika id_buku sudah ada → error 409.
        """
        args  = buku_put_args.parse_args()
        books = read_books()

        # Cek duplikat ID
        if any(b["id_buku"] == id_buku for b in books):
            abort(409, message="ID Buku sudah ada")

        buku_baru = {
            "id_buku": id_buku,
            "judul":   args["judul"],
            "penulis": args["penulis"],
            "tahun":   args["tahun"],
            "stok":    args["stok"],
        }
        books.append(buku_baru)
        write_books(books)

        return buku_baru, 201


# ─────────────────────────────────────────────
# Resource: PATCH (update data buku)
# Endpoint: /books/update/<id_buku>
# ─────────────────────────────────────────────

class update(Resource):
    def patch(self, id_buku):
        """
        PATCH /books/update/<id_buku>
        Memperbarui satu atau lebih field buku berdasarkan id_buku.
        Hanya field yang dikirim yang akan berubah.
        """
        args  = buku_update_args.parse_args()
        books = read_books()

        buku = next((b for b in books if b["id_buku"] == id_buku), None)
        if not buku:
            abort(404, message="Buku tidak ditemukan")

        if args["judul"]   is not None: buku["judul"]   = args["judul"]
        if args["penulis"] is not None: buku["penulis"] = args["penulis"]
        if args["tahun"]   is not None: buku["tahun"]   = args["tahun"]
        if args["stok"]    is not None: buku["stok"]    = args["stok"]

        write_books(books)
        return buku, 200


# ─────────────────────────────────────────────
# Resource: DELETE semua buku
# Endpoint: /books/delete/
# ─────────────────────────────────────────────

class deleteAll(Resource):
    def delete(self):
        """
        DELETE /books/delete/
        Menghapus semua buku dari books.json.
        """
        write_books([])
        return {"message": "Semua data buku berhasil dihapus"}, 200


# ─────────────────────────────────────────────
# Resource: DELETE satu buku by ID
# Endpoint: /books/delete/<id_buku>
# ─────────────────────────────────────────────

class deleteData(Resource):
    def delete(self, id_buku):
        """
        DELETE /books/delete/<id_buku>
        Menghapus satu buku berdasarkan id_buku.
        """
        books  = read_books()
        buku   = next((b for b in books if b["id_buku"] == id_buku), None)
        if not buku:
            abort(404, message="Buku tidak ditemukan")

        books.remove(buku)
        write_books(books)
        return {"message": "Data buku berhasil dihapus"}, 200


# ─────────────────────────────────────────────
# Registrasi Route
# ─────────────────────────────────────────────

api.add_resource(getAll,       "/books/")
api.add_resource(getData,      "/books/<int:id_buku>")
api.add_resource(getByPenulis, "/books/penulis/<string:nama_penulis>")
api.add_resource(insert,       "/books/insert/<int:id_buku>")
api.add_resource(update,       "/books/update/<int:id_buku>")
api.add_resource(deleteAll,    "/books/delete/")
api.add_resource(deleteData,   "/books/delete/<int:id_buku>")

if __name__ == "__main__":
    app.run(debug=True)
