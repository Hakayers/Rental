from .rental import Rental
from .fuel_price import FuelPrice


class RentalEngine:
    def __init__(self):
        self.__vehicles = {}
        self.__active_rentals = {}
        self.__rental_history = []

    def add_vehicle(self, vehicle):
        if vehicle.vehicle_id in self.__vehicles:
            raise ValueError("ID kendaraan sudah terdaftar.")

        self.__vehicles[vehicle.vehicle_id] = vehicle

    def get_vehicle(self, vehicle_id):
        return self.__vehicles.get(vehicle_id)

    def has_active_rental(self, vehicle_id):
        return vehicle_id in self.__active_rentals

    def show_vehicles(self):
        print("\n=== DAFTAR KENDARAAN ===")

        if not self.__vehicles:
            print("Belum ada kendaraan terdaftar.")
            return

        for vehicle in self.__vehicles.values():
            print("\n-------------------------")
            vehicle.display_info()

    def rent_vehicle(
        self,
        customer,
        vehicle_id,
        duration,
        initial_fuel_liters,
        unit="day"
    ):
        if vehicle_id not in self.__vehicles:
            raise ValueError("Kendaraan tidak ditemukan.")

        if vehicle_id in self.__active_rentals:
            raise ValueError("Kendaraan sedang disewa.")

        vehicle = self.__vehicles[vehicle_id]

        fuel_price = FuelPrice.get_price(vehicle.fuel_type)

        rental = Rental(
            customer,
            vehicle,
            duration,
            fuel_price,
            initial_fuel_liters,
            unit
        )

        self.__active_rentals[vehicle_id] = rental
        self.__rental_history.append(rental)

        print("\nPenyewaan berhasil!")
        print(f"ID Kendaraan : {vehicle.vehicle_id}")
        print(f"Nama Penyewa : {customer.name}")
        print(f"Biaya Sewa   : Rp{rental.rental_cost:,.0f}")

        return rental

    def return_vehicle(
        self,
        vehicle_id,
        late_duration,
        final_fuel_liters,
        damage_fee=0,
        ticket_fee=0
    ):
        if vehicle_id not in self.__active_rentals:
            raise ValueError(
                "Tidak ada transaksi aktif untuk kendaraan ini."
            )

        rental = self.__active_rentals[vehicle_id]

        total_payment = rental.return_vehicle(
            late_duration,
            final_fuel_liters,
            damage_fee,
            ticket_fee
        )

        del self.__active_rentals[vehicle_id]

        return total_payment

    def show_active_rentals(self):
        print("\n=== PENYEWAAN AKTIF ===")

        if not self.__active_rentals:
            print("Tidak ada penyewaan aktif.")
            return

        for vehicle_id, rental in self.__active_rentals.items():
            print("\n-------------------------")
            print(f"ID Kendaraan : {vehicle_id}")
            print(f"Nama Penyewa : {rental.customer.name}")
            print(f"Merek        : {rental.vehicle.brand}")
            print(f"Biaya Sewa   : Rp{rental.rental_cost:,.0f}")

    def show_rental_history(self):
        print("\n=== RIWAYAT PENYEWAAN ===")

        if not self.__rental_history:
            print("Belum ada riwayat penyewaan.")
            return

        for index, rental in enumerate(self.__rental_history, start=1):
            status = (
                "Sudah Dikembalikan"
                if rental.is_returned
                else "Masih Disewa"
            )

            print(f"\nTransaksi ke-{index}")
            print(f"ID Kendaraan : {rental.vehicle.vehicle_id}")
            print(f"Merek        : {rental.vehicle.brand}")
            print(f"Penyewa      : {rental.customer.name}")
            print(f"Biaya Sewa   : Rp{rental.rental_cost:,.0f}")
            print(f"Status       : {status}")