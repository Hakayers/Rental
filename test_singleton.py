
from model.database import Database

db1 = Database()
db2 = Database()

print("Database 1:", id(db1))
print("Database 2:", id(db2))

if db1 is db2:
    print("Singleton berhasil diterapkan!")
else:
    print("Singleton gagal diterapkan!")
