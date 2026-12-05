

import sqlite3

conn = sqlite3.connect("SistemRental.db")
cursor = conn.cursor()

try:
    cursor.execute("""
        DELETE FROM mobil
        WHERE id_kendaraan = ?
    """, ("MBL06",))

    conn.commit()

    if cursor.rowcount > 0:
        print("Data mobil berhasil dihapus!")
    else:
        print("Data mobil tidak ditemukan!")

except sqlite3.Error as e:
    conn.rollback()
    print("Gagal menghapus data:", e)

finally:
    conn.close()
