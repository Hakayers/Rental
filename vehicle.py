from abc import ABC, abstractmethod
from enum import Enum


class VehicleStatus(Enum):
    AVAILABLE = "Available"
    RENTED = "Rented"
    UNDER_MAINTENANCE = "Under Maintenance"


class Vehicle(ABC):
    def __init__(
        self,
        vehicle_id,
        brand,
        daily_rate,
        fuel_type,
        fuel_capacity
    ):
        if daily_rate <= 0:
            raise ValueError("Tarif harian harus lebih dari 0.")

        if not fuel_type:
            raise ValueError("Jenis BBM harus diisi.")

        if fuel_capacity <= 0:
            raise ValueError("Kapasitas tangki harus lebih dari 0.")

        self.__vehicle_id = vehicle_id
        self.__brand = brand
        self.__daily_rate = daily_rate
        self.__fuel_type = fuel_type
        self.__fuel_capacity = fuel_capacity
        self.__status = VehicleStatus.AVAILABLE

    @property
    def vehicle_id(self):
        return self.__vehicle_id

    @property
    def brand(self):
        return self.__brand

    @property
    def daily_rate(self):
        return self.__daily_rate

    @property
    def fuel_type(self):
        return self.__fuel_type

    @property
    def fuel_capacity(self):
        return self.__fuel_capacity

    @property
    def status(self):
        return self.__status

    def set_status(self, new_status):
        if not isinstance(new_status, VehicleStatus):
            raise ValueError("Status kendaraan tidak valid.")

        self.__status = new_status

    @abstractmethod
    def calculate_rental_cost(self, duration, unit="day"):
        pass

    def display_info(self):
        print(f"ID Kendaraan     : {self.vehicle_id}")
        print(f"Merek            : {self.brand}")
        print(f"Tarif Harian     : Rp{self.daily_rate:,.0f}")
        print(f"Jenis BBM        : {self.fuel_type}")
        print(f"Kapasitas Tangki : {self.fuel_capacity} liter")
        print(f"Status           : {self.status.value}")