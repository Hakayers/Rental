import sqlite3
import os


class Database:
    # Menyimpan satu-satunya instance Database
    _instance = None

    def __new__(cls):
        # Jika instance belum ada, buat instance baru
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        # Jika sudah ada, gunakan instance yang sama
        return cls._instance

    def __init__(self):
        # Mencegah inisialisasi berulang
        if not hasattr(self, "_initialized"):
            # Menentukan lokasi database
            BASE_DIR = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            self.database_path = os.path.join(
                BASE_DIR, "SistemRental.db"
            )

            self._initialized = True

    def get_connection(self):
        # Membuat koneksi SQLite
        connection = sqlite3.connect(self.database_path)

        # Hasil query dapat diakses menggunakan nama kolom
        connection.row_factory = sqlite3.Row

        # Mengaktifkan foreign key
        connection.execute("PRAGMA foreign_keys = ON")

        return connection