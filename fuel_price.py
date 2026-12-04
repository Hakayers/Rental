class FuelPrice:
    PRICES = {
        "Pertalite": 10000,
        "Pertamax": 12000,
        "Solar": 6800
    }

    @classmethod
    def get_price(cls, fuel_type):
        if fuel_type not in cls.PRICES:
            raise ValueError("Jenis BBM belum memiliki harga.")

        return cls.PRICES[fuel_type]