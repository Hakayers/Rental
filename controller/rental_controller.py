class RentalController:
    def __init__(self, rental_engine):
        self.__engine = rental_engine

    def rent_vehicle(
        self,
        customer,
        vehicle_id,
        duration,
        initial_fuel_liters,
        unit="day"
    ):
        return self.__engine.rent_vehicle(
            customer,
            vehicle_id,
            duration,
            initial_fuel_liters,
            unit
        )

    def return_vehicle(
        self,
        vehicle_id,
        late_duration,
        final_fuel_liters,
        damage_fee=0,
        ticket_fee=0
    ):
        if not self.__engine.has_active_rental(vehicle_id):
            raise ValueError(
                "Tidak ada transaksi aktif untuk kendaraan ini."
            )

        return self.__engine.return_vehicle(
            vehicle_id,
            late_duration,
            final_fuel_liters,
            damage_fee,
            ticket_fee
        )

    def has_active_rental(self, vehicle_id):
        return self.__engine.has_active_rental(vehicle_id)

    def show_active_rentals(self):
        self.__engine.show_active_rentals()

    def show_rental_history(self):
        self.__engine.show_rental_history()