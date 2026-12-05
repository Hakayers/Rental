
from .vehicle import Vehicle


class Car(Vehicle):

    def __init__(
        self,
        vehicle_id,
        brand,
        daily_rate,
        fuel_type,
        fuel_capacity,
        passenger_capacity,
        plate_number=None,
        model=None,
        fuel_id=None
    ):

        if passenger_capacity <= 0:
            raise ValueError(
                "Kapasitas penumpang harus lebih dari 0."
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

        self.__passenger_capacity = passenger_capacity

    @property
    def passenger_capacity(self):
        return self.__passenger_capacity

    def calculate_rental_cost(self, duration, unit="day"):

        if duration <= 0:
            raise ValueError(
                "Durasi sewa harus lebih dari 0."
            )

        if unit == "day":
            return duration * self.daily_rate

        elif unit == "week":
            return duration * 7 * self.daily_rate

        else:
            raise ValueError(
                "Unit sewa harus day atau week."
            )

    def display_info(self):
        super().display_info()

        print(
            f"Kapasitas Penumpang: {self.passenger_capacity} orang"
        )
