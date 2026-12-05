
class Customer:
    def __init__(self, nik, name, phone, address):
        if not nik:
            raise ValueError("NIK harus diisi.")

        if not name:
            raise ValueError("Nama pelanggan harus diisi.")

        if not phone:
            raise ValueError("Nomor HP harus diisi.")

        if not address:
            raise ValueError("Alamat harus diisi.")

        self.__nik = nik
        self.__name = name
        self.__phone = phone
        self.__address = address

    @property
    def nik(self):
        return self.__nik

    @property
    def name(self):
        return self.__name

    @property
    def phone(self):
        return self.__phone

    @property
    def address(self):
        return self.__address

    def display_info(self):
        print(f"NIK       : {self.nik}")
        print(f"Nama      : {self.name}")
        print(f"Nomor HP  : {self.phone}")
        print(f"Alamat    : {self.address}")