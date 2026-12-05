from .vehicle import VehicleStatus
from .penalty import Penalty


class Rental:
    def __init__(
        self,
        customer,
        vehicle,
        duration,
        fuel_price,
        initial_fuel_liters,
        unit="day"
    ):
        if duration <= 0:
            raise ValueError("Durasi sewa harus lebih dari 0.")

        if vehicle.status != VehicleStatus.AVAILABLE:
            raise ValueError("Kendaraan sedang tidak tersedia.")

        if initial_fuel_liters < 0:
            raise ValueError("Jumlah BBM awal tidak boleh negatif.")

        if initial_fuel_liters > vehicle.fuel_capacity:
            raise ValueError("Jumlah BBM awal melebihi kapasitas tangki.")

        if fuel_price < 0:
            raise ValueError("Harga BBM tidak boleh negatif.")

        self.__customer = customer
        self.__vehicle = vehicle
        self.__duration = duration
        self.__unit = unit
        self.__penalty = Penalty()

        self.__rental_cost = vehicle.calculate_rental_cost(
            duration, unit
        )

        self.__daily_rate = vehicle.calculate_rental_cost(1, "day")

        self.__initial_fuel_liters = initial_fuel_liters
        self.__fuel_price = fuel_price
        self.__returned = False

        vehicle.set_status(VehicleStatus.RENTED)

    @property
    def customer(self):
        return self.__customer

    @property
    def vehicle(self):
        return self.__vehicle

    @property
    def rental_cost(self):
        return self.__rental_cost

    @property
    def daily_rate(self):
        return self.__daily_rate

    @property
    def is_returned(self):
        return self.__returned

    def return_vehicle(
        self,
        late_duration,
        final_fuel_liters,
        damage_fee=0,
        ticket_fee=0
    ):
        if self.__returned:
            raise ValueError("Kendaraan sudah dikembalikan.")

        if final_fuel_liters < 0:
            raise ValueError("Jumlah BBM akhir tidak boleh negatif.")

        if final_fuel_liters > self.__vehicle.fuel_capacity:
            raise ValueError("Jumlah BBM akhir melebihi kapasitas tangki.")

        late_penalty = self.__penalty.calculate_late_fee(
            self.__daily_rate,
            late_duration
        )

        damage_penalty = self.__penalty.calculate_damage_fee(
            damage_fee
        )

        ticket_penalty = self.__penalty.calculate_ticket_fee(
            ticket_fee
        )

        missing_liters = max(
            0,
            self.__initial_fuel_liters - final_fuel_liters
        )

        fuel_penalty = self.__penalty.calculate_fuel_fee(
            missing_liters,
            self.__fuel_price
        )

        total_penalty = (
            late_penalty
            + damage_penalty
            + ticket_penalty
            + fuel_penalty
        )

        total_payment = self.__rental_cost + total_penalty

        self.__vehicle.set_status(VehicleStatus.AVAILABLE)
        self.__returned = True

        print("\n=== RINCIAN PENGEMBALIAN ===")
        print(f"Biaya sewa       : Rp{self.__rental_cost:,.0f}")
        print(f"Denda terlambat  : Rp{late_penalty:,.0f}")
        print(f"Biaya kerusakan  : Rp{damage_penalty:,.0f}")
        print(f"Biaya tilang     : Rp{ticket_penalty:,.0f}")
        print(f"BBM awal         : {self.__initial_fuel_liters} liter")
        print(f"BBM akhir        : {final_fuel_liters} liter")
        print(f"Kekurangan BBM   : {missing_liters} liter")
        print(f"Biaya BBM        : Rp{fuel_penalty:,.0f}")
        print("--------------------------------")
        print(f"Total pembayaran : Rp{total_payment:,.0f}")

        return total_payment