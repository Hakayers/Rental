
from contextlib import closing
from datetime import datetime

from .rental import Rental
from .fuel_price import FuelPrice
from .database import Database
from .customer import Customer
from .vehicle import Vehicle, VehicleStatus
from .generic_repository import GenericRepository


class RentalEngine:
    def __init__(self):
        self.__vehicles = GenericRepository[Vehicle]()
        self.__active_rentals = {}
        self.__rental_history = []

    # ==================================
    # KENDARAAN
    # ==================================

    def add_vehicle(self, vehicle):
        if self.__vehicles.get(vehicle.vehicle_id) is not None:
            raise ValueError("ID kendaraan sudah terdaftar.")

        self.__vehicles.add(vehicle.vehicle_id, vehicle)

    def get_vehicle(self, vehicle_id):
        return self.__vehicles.get(vehicle_id)

    def get_active_rental(self, vehicle_id):
        return self.__active_rentals.get(vehicle_id)

    def has_active_rental(self, vehicle_id):
        return vehicle_id in self.__active_rentals

    def show_vehicles(self):
        print("\n=== DAFTAR KENDARAAN ===")

        if self.__vehicles.count() == 0:
            print("Belum ada kendaraan terdaftar.")
            return

        for vehicle in self.__vehicles.get_all():
            print("\n-------------------------")
            vehicle.display_info()

    # ==================================
    # MEMULIHKAN TRANSAKSI DARI DATABASE
    # ==================================

    def restore_active_rentals(self):
        restored_count = 0

        with closing(Database().get_connection()) as connection:
            rows = connection.execute("""
                SELECT
                    r.id_rental,
                    r.nik,
                    r.id_kendaraan,
                    r.waktu_sewa,
                    r.waktu_jatuh_tempo,
                    r.bbm_awal,
                    r.durasi_sewa,
                    r.total_sewa,
                    c.nama,
                    c.no_hp,
                    c.alamat
                FROM rental r
                JOIN customer c ON r.nik = c.nik
                WHERE r.status = 'Aktif'
            """).fetchall()

        for row in rows:
            vehicle_id = row["id_kendaraan"]

            vehicle = self.__vehicles.get(vehicle_id)

            if vehicle is None:
                raise ValueError(
                    f"Kendaraan {vehicle_id} belum dimuat ke RentalEngine."
                )

            if vehicle_id in self.__active_rentals:
                continue

            if vehicle.status != VehicleStatus.RENTED:
                raise ValueError(
                    f"Status kendaraan {vehicle_id} tidak sesuai "
                    "dengan transaksi aktif."
                )

            customer = Customer(
                row["nik"],
                row["nama"],
                row["no_hp"],
                row["alamat"]
            )

            rental_time = datetime.fromisoformat(
                row["waktu_sewa"]
            )

            due_time = datetime.fromisoformat(
                row["waktu_jatuh_tempo"]
            )

            fuel_price = FuelPrice.get_price(
                vehicle.fuel_type
            )

            rental = Rental.restore(
                customer=customer,
                vehicle=vehicle,
                duration_days=row["durasi_sewa"],
                fuel_price=fuel_price,
                initial_fuel_liters=row["bbm_awal"],
                rental_time=rental_time,
                due_time=due_time,
                rental_cost=row["total_sewa"]
            )

            self.__active_rentals[vehicle_id] = rental
            self.__rental_history.append(rental)

            restored_count += 1

        print(
            f"\nPemulihan transaksi berhasil: "
            f"{restored_count} transaksi aktif."
        )

        return restored_count

    # ==================================
    # PENYEWAAN
    # ==================================

    def rent_vehicle(
        self,
        customer,
        vehicle_id,
        duration,
        initial_fuel_liters,
        unit="day"
    ):
        vehicle = self.__vehicles.get(vehicle_id)

        if vehicle is None:
            raise ValueError("Kendaraan tidak ditemukan.")

        if vehicle_id in self.__active_rentals:
            raise ValueError("Kendaraan sedang disewa.")

        fuel_price = FuelPrice.get_price(
            vehicle.fuel_type
        )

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

    # ==================================
    # PENGEMBALIAN
    # ==================================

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

    # ==================================
    # MENAMPILKAN TRANSAKSI AKTIF
    # ==================================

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

    # ==================================
    # RIWAYAT PENYEWAAN
    # ==================================

    def show_rental_history(self):
        print("\n=== RIWAYAT PENYEWAAN ===")

        if not self.__rental_history:
            print("Belum ada riwayat penyewaan.")
            return

        for index, rental in enumerate(
            self.__rental_history,
            start=1
        ):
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
