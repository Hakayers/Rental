
from datetime import datetime, timedelta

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

        if unit not in ("day", "week"):
            raise ValueError("Unit sewa harus day atau week.")

        if vehicle.status != VehicleStatus.AVAILABLE:
            raise ValueError("Kendaraan tidak tersedia untuk disewa.")

        if initial_fuel_liters < 0:
            raise ValueError("BBM awal tidak boleh negatif.")

        if initial_fuel_liters > vehicle.fuel_capacity:
            raise ValueError("BBM awal melebihi kapasitas tangki.")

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

        self.__rental_time = datetime.now()

        if unit == "week":
            self.__duration_days = duration * 7
        else:
            self.__duration_days = duration

        self.__due_time = self.__rental_time + timedelta(
            days=self.__duration_days
        )

        self.__returned = False
        self.__return_details = None

        vehicle.set_status(VehicleStatus.RENTED)

    # ==================================
    # MEMULIHKAN TRANSAKSI DARI DATABASE
    # ==================================

    @classmethod
    def restore(
        cls,
        customer,
        vehicle,
        duration_days,
        fuel_price,
        initial_fuel_liters,
        rental_time,
        due_time,
        rental_cost=None
    ):
        if vehicle.status != VehicleStatus.RENTED:
            raise ValueError(
                "Kendaraan harus berstatus Disewa untuk memulihkan transaksi."
            )

        if duration_days <= 0:
            raise ValueError("Durasi sewa tidak valid.")

        if initial_fuel_liters < 0:
            raise ValueError("BBM awal tidak boleh negatif.")

        if initial_fuel_liters > vehicle.fuel_capacity:
            raise ValueError("BBM awal melebihi kapasitas tangki.")

        rental = cls.__new__(cls)

        rental.__customer = customer
        rental.__vehicle = vehicle
        rental.__duration = duration_days
        rental.__unit = "day"
        rental.__duration_days = duration_days

        rental.__penalty = Penalty()

        if rental_cost is None:
            rental.__rental_cost = vehicle.calculate_rental_cost(
                duration_days, "day"
            )
        else:
            rental.__rental_cost = rental_cost

        rental.__daily_rate = vehicle.calculate_rental_cost(1, "day")

        rental.__initial_fuel_liters = initial_fuel_liters
        rental.__fuel_price = fuel_price

        rental.__rental_time = rental_time
        rental.__due_time = due_time

        rental.__returned = False
        rental.__return_details = None

        return rental

    # ==================================
    # PROPERTY DATA RENTAL
    # ==================================

    @property
    def customer(self):
        return self.__customer

    @property
    def vehicle(self):
        return self.__vehicle

    @property
    def duration(self):
        return self.__duration

    @property
    def unit(self):
        return self.__unit

    @property
    def duration_days(self):
        return self.__duration_days

    @property
    def rental_cost(self):
        return self.__rental_cost

    @property
    def daily_rate(self):
        return self.__daily_rate

    @property
    def initial_fuel_liters(self):
        return self.__initial_fuel_liters

    @property
    def fuel_price(self):
        return self.__fuel_price

    @property
    def rental_time(self):
        return self.__rental_time

    @property
    def due_time(self):
        return self.__due_time

    @property
    def is_returned(self):
        return self.__returned

    @property
    def return_details(self):
        if self.__return_details is None:
            return None

        return self.__return_details.copy()

    # ==================================
    # PENGEMBALIAN KENDARAAN
    # ==================================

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
            raise ValueError("BBM akhir tidak boleh negatif.")

        if final_fuel_liters > self.__vehicle.fuel_capacity:
            raise ValueError("BBM akhir melebihi kapasitas tangki.")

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

        self.__return_details = {
            "bbm_akhir": final_fuel_liters,
            "denda_keterlambatan": late_penalty,
            "kerusakan_kendaraan": damage_penalty,
            "kebersihan": 0,
            "bbm": fuel_penalty,
            "tilang": ticket_penalty,
            "total_denda": total_penalty,
            "total_pembayaran": total_payment
        }

        self.__vehicle.set_status(VehicleStatus.AVAILABLE)
        self.__returned = True

        print("\n=== RINCIAN PENGEMBALIAN ===")
        print(f"Biaya sewa       : Rp{self.__rental_cost:,.0f}")
        print(f"Denda keterlambatan: Rp{late_penalty:,.0f}")
        print(f"Denda kerusakan  : Rp{damage_penalty:,.0f}")
        print(f"Denda BBM        : Rp{fuel_penalty:,.0f}")
        print(f"Denda tilang     : Rp{ticket_penalty:,.0f}")
        print(f"Total denda      : Rp{total_penalty:,.0f}")
        print(f"Total pembayaran: Rp{total_payment:,.0f}")

        return total_payment
