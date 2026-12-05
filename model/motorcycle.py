
from .vehicle import Vehicle


class Motorcycle(Vehicle):

    def __init__(
        self,
        vehicle_id,
        brand,
        daily_rate,
        fuel_type,
        fuel_capacity,
        plate_number=None,
        model=None,
        fuel_id=None
    ):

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
