
from model.generic_repository import GenericRepository


class Product:
    def __init__(self, name):
        self.name = name


repository = GenericRepository[Product]()

product1 = Product("Mobil")
product2 = Product("Motor")

repository.add("MBL01", product1)
repository.add("MTR01", product2)

print("Jumlah data:", repository.count())
print("Data MBL01:", repository.get("MBL01").name)

print("\nSemua data:")
for product in repository.get_all():
    print(product.name)

repository.remove("MTR01")

print("\nJumlah setelah penghapusan:", repository.count())
