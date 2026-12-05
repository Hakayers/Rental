from vehicle import Vehicle


class Truck(Vehicle):
    def __init__(
        self,
        vehicle_id,
        brand,
        tonnage,
        rate_per_ton,
        fuel_type,
        fuel_capacity
    ):
        if tonnage <= 0:
            raise ValueError("Tonase harus lebih dari 0.")

        if rate_per_ton <= 0:
            raise ValueError("Tarif per ton harus lebih dari 0.")

        self.__tonnage = tonnage
        self.__rate_per_ton = rate_per_ton

        daily_rate = tonnage * rate_per_ton

        super().__init__(
            vehicle_id,
            brand,
            daily_rate,
            fuel_type,
            fuel_capacity
        )

    @property
    def tonnage(self):
        return self.__tonnage

    @property
    def rate_per_ton(self):
        return self.__rate_per_ton

    def calculate_rental_cost(self, duration, unit="day"):
        if duration <= 0:
            raise ValueError("Durasi sewa harus lebih dari 0.")

        if unit == "day":
            return duration * self.daily_rate

        elif unit == "week":
            return duration * 7 * self.daily_rate

        else:
            raise ValueError("Unit sewa harus day atau week.")

    def display_info(self):
        super().display_info()
        print(f"Tonase           : {self.tonnage} ton")
        print(f"Tarif per Ton    : Rp{self.rate_per_ton:,.0f}")