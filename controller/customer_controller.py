from model.customer import Customer


class CustomerController:
    def __init__(self):
        self.__customers = {}

    def add_customer(self, nik, name, phone, address):
        if nik in self.__customers:
            raise ValueError("NIK pelanggan sudah terdaftar.")

        customer = Customer(nik, name, phone, address)
        self.__customers[nik] = customer

        return customer

    def get_customer(self, nik):
        return self.__customers.get(nik)

    def get_all_customers(self):
        return list(self.__customers.values())

    def show_customers(self):
        if not self.__customers:
            print("Belum ada pelanggan terdaftar.")
            return

        print("\n=== DAFTAR PELANGGAN ===")

        for customer in self.__customers.values():
            print("-------------------------")
            customer.display_info()