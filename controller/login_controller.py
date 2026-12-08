import hashlib
import hmac
import secrets
import sqlite3
from contextlib import closing

from model.database import Database
from controller.customer_controller import CustomerController


class LoginController:
    """
    Controller untuk autentikasi Customer dan Admin.

    Customer masuk menggunakan NIK + nomor HP (tanpa password).
    Admin masuk menggunakan username + password.

    Controller ini tidak bergantung pada Flask agar bisa dipakai
    oleh app.py maupun diuji secara terpisah.
    """

    HASH_ALGORITHM = "pbkdf2_sha256"
    HASH_ITERATIONS = 260_000

    def __init__(self):
        self.customer_controller = CustomerController()

    # ==================================================
    # CUSTOMER
    # ==================================================

    @staticmethod
    def _normalize_phone(phone):
        """Membandingkan nomor HP dengan mengabaikan spasi/tanda baca."""
        return "".join(char for char in str(phone) if char.isdigit())

    def register_customer(self, nik, name, phone, address):
        """Mendaftarkan Customer tanpa membuat password."""
        nik = str(nik).strip()
        name = str(name).strip()
        phone = str(phone).strip()
        address = str(address).strip()

        if not nik or not name or not phone or not address:
            raise ValueError("Semua data penyewa wajib diisi.")

        if not nik.isdigit() or len(nik) != 16:
            raise ValueError("NIK harus terdiri dari 16 angka.")

        if not self._normalize_phone(phone):
            raise ValueError("Nomor telepon tidak valid.")

        customer = self.customer_controller.add_customer(
            nik, name, phone, address
        )

        return {
            "role": "customer",
            "nik": customer.nik,
            "nama": customer.name,
            "no_hp": customer.phone,
            "alamat": customer.address
        }

    def login_customer(self, nik, phone):
        """Memverifikasi Customer berdasarkan NIK dan nomor HP."""
        nik = str(nik).strip()
        phone = str(phone).strip()

        if not nik or not phone:
            raise ValueError("NIK dan nomor telepon wajib diisi.")

        customer = self.customer_controller.get_customer(nik)

        if customer is None:
            raise ValueError("Akun penyewa tidak ditemukan.")

        if self._normalize_phone(customer.phone) != self._normalize_phone(phone):
            raise ValueError("NIK atau nomor telepon tidak sesuai.")

        return {
            "role": "customer",
            "nik": customer.nik,
            "nama": customer.name,
            "no_hp": customer.phone,
            "alamat": customer.address
        }

    # ==================================================
    # ADMIN
    # ==================================================

    @classmethod
    def _hash_password(cls, password):
        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            cls.HASH_ITERATIONS
        ).hex()

        return (
            f"{cls.HASH_ALGORITHM}${cls.HASH_ITERATIONS}"
            f"${salt}${password_hash}"
        )

    @classmethod
    def _verify_password(cls, password, stored_password):
        """
        Mendukung hash PBKDF2 untuk akun baru dan password teks biasa
        untuk akun lama yang sudah tersimpan di database.
        """
        if not stored_password:
            return False

        if stored_password.startswith(f"{cls.HASH_ALGORITHM}$"):
            try:
                algorithm, iterations, salt, expected_hash = (
                    stored_password.split("$", 3)
                )
                if algorithm != cls.HASH_ALGORITHM:
                    return False

                actual_hash = hashlib.pbkdf2_hmac(
                    "sha256",
                    password.encode("utf-8"),
                    salt.encode("utf-8"),
                    int(iterations)
                ).hex()

                return hmac.compare_digest(actual_hash, expected_hash)
            except (ValueError, TypeError):
                return False

        # Kompatibilitas dengan akun Admin lama di database Rental-1.
        return hmac.compare_digest(password, stored_password)

    @staticmethod
    def _generate_admin_id(connection):
        """Membuat ID Admin berikutnya dengan pola ADM01, ADM02, dst."""
        rows = connection.execute(
            "SELECT id_admin FROM admin"
        ).fetchall()

        highest_number = 0
        for row in rows:
            admin_id = str(row["id_admin"] or "")
            if admin_id.startswith("ADM"):
                suffix = admin_id[3:]
                if suffix.isdigit():
                    highest_number = max(highest_number, int(suffix))

        return f"ADM{highest_number + 1:02d}"

    def register_admin(self, name, username, password):
        """Mendaftarkan akun Admin/Pemilik Rental."""
        name = str(name).strip()
        username = str(username).strip()
        password = str(password)

        if not name or not username or not password:
            raise ValueError("Nama, username, dan password wajib diisi.")

        if len(password) < 8:
            raise ValueError("Password Admin minimal 8 karakter.")

        try:
            with closing(Database().get_connection()) as connection:
                with connection:
                    existing = connection.execute(
                        """
                        SELECT id_admin
                        FROM admin
                        WHERE username = ? COLLATE NOCASE
                        """,
                        (username,)
                    ).fetchone()

                    if existing is not None:
                        raise ValueError("Username sudah digunakan.")

                    admin_id = self._generate_admin_id(connection)
                    connection.execute(
                        """
                        INSERT INTO admin (id_admin, username, password, nama)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            admin_id,
                            username,
                            self._hash_password(password),
                            name
                        )
                    )

            return {
                "role": "admin",
                "id_admin": admin_id,
                "username": username,
                "nama": name
            }

        except sqlite3.IntegrityError as error:
            raise ValueError(
                "Pendaftaran Admin gagal karena data sudah terdaftar."
            ) from error

    def login_admin(self, username, password):
        """Memverifikasi Admin menggunakan username dan password."""
        username = str(username).strip()
        password = str(password)

        if not username or not password:
            raise ValueError("Username dan password wajib diisi.")

        with closing(Database().get_connection()) as connection:
            admin = connection.execute(
                """
                SELECT id_admin, username, password, nama
                FROM admin
                WHERE username = ? COLLATE NOCASE
                """,
                (username,)
            ).fetchone()

        if admin is None or not self._verify_password(
            password, admin["password"]
        ):
            raise ValueError("Username atau password salah.")

        return {
            "role": "admin",
            "id_admin": admin["id_admin"],
            "username": admin["username"],
            "nama": admin["nama"]
        }
