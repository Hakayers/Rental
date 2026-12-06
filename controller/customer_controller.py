
import sqlite3
from contextlib import closing

from model.customer import Customer
from model.database import Database


class CustomerController:

    # Menambahkan pelanggan
    def add_customer(self, nik, name, phone, address):

        # Validasi menggunakan Model Customer
        customer = Customer(nik, name, phone, address)

        try:
            with closing(Database().get_connection()) as connection:
                with connection:
                    connection.execute("""
                        INSERT INTO customer
                        (nik, nama, no_hp, alamat)
                        VALUES (?, ?, ?, ?)
                    """, (
                        customer.nik,
                        customer.name,
                        customer.phone,
                        customer.address
                    ))

            return customer

        except sqlite3.IntegrityError:
            raise ValueError("NIK pelanggan sudah terdaftar.")

    # Mengambil satu pelanggan berdasarkan NIK
    def get_customer(self, nik):

        with closing(Database().get_connection()) as connection:
            row = connection.execute("""
                SELECT nik, nama, no_hp, alamat
                FROM customer
                WHERE nik = ?
            """, (nik,)).fetchone()

        if row is None:
            return None

        return Customer(
            row["nik"],
            row["nama"],
            row["no_hp"],
            row["alamat"]
        )

    # Mengambil seluruh data pelanggan
    def get_all_customers(self):

        with closing(Database().get_connection()) as connection:
            rows = connection.execute("""
                SELECT nik, nama, no_hp, alamat
                FROM customer
            """).fetchall()

        return [
            Customer(
                row["nik"],
                row["nama"],
                row["no_hp"],
                row["alamat"]
            )
            for row in rows
        ]

    # Menampilkan seluruh pelanggan
    def show_customers(self):

        customers = self.get_all_customers()

        if not customers:
            print("Belum ada pelanggan terdaftar.")
            return

        print("\n=== DAFTAR PELANGGAN ===")

        for customer in customers:
            print("-------------------------")
            customer.display_info()
