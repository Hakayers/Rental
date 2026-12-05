
from model.database import Database

try:
    connection = Database.get_connection()

    print("Koneksi database berhasil!")

    cursor = connection.cursor()

    # Memeriksa tabel yang tersedia
    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """)

    tables = cursor.fetchall()

    print("\nDaftar tabel dalam database:")

    for table in tables:
        print("-", table["name"])

    connection.close()

except Exception as e:
    print("Koneksi database gagal!")
    print("Penyebab:", e)
