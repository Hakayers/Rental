class Customer:
    def __init__(self, customer_id, name, phone):
        if not customer_id:
            raise ValueError("ID pelanggan harus diisi.")

        if not name:
            raise ValueError("Nama pelanggan harus diisi.")

        if not phone:
            raise ValueError("Nomor telepon harus diisi.")

        self.__customer_id = customer_id
        self.__name = name
        self.__phone = phone

    @property
    def customer_id(self):
        return self.__customer_id

    @property
    def name(self):
        return self.__name

    @property
    def phone(self):
        return self.__phone

    def display_info(self):
        print(f"ID Pelanggan : {self.customer_id}")
        print(f"Nama         : {self.name}")
        print(f"Nomor Telepon: {self.phone}")