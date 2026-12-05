from model.database import Database

db = Database()

connection = db.get_connection()

print("Koneksi database berhasil!")

cursor = connection.cursor()

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
""")

print("\nDaftar tabel:")

for row in cursor.fetchall():
    print("-", row["name"])

connection.close()