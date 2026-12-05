
from .vehicle import Vehicle


class Truck(Vehicle):

    def __init__(
        self,
        vehicle_id,
        brand,
        daily_rate,
        fuel_type,
        fuel_capacity,
        tonnage,
        plate_number=None,
        model=None,
        fuel_id=None
    ):

        if tonnage <= 0:
            raise ValueError(
                "Kapasitas tonase harus lebih dari 0."
            )

        super().__init__(
            vehicle_id,
            brand,
            daily_rate,
            fuel_type,
            fuel_capacity,
            plate_number,
            model,
            fuel_id
        )

        self.__tonnage = tonnage

    @property
    def tonnage(self):
        return self.__tonnage

    def calculate_rental_cost(self, duration, unit="day"):

        if duration <= 0:
            raise ValueError(
                "Durasi sewa harus lebih dari 0."
            )

        if unit == "day":
            return self.daily_rate * duration

        elif unit == "week":
            return self.daily_rate * 7 * duration

        else:
            raise ValueError(
                "Satuan sewa tidak valid."
            )

    def display_info(self):
        super().display_info()
        print(f"Kapasitas Tonase : {self.tonnage} ton")
