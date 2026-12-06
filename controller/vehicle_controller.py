
from contextlib import closing

from model.database import Database
from model.vehicle import VehicleStatus
from model.car import Car
from model.motorcycle import Motorcycle
from model.truck import Truck


class VehicleController:

    def __init__(self, rental_engine):
        self.__engine = rental_engine

    # Mengubah status database menjadi enum Python
    def __convert_status(self, status):
        status_mapping = {
            "Tersedia": VehicleStatus.AVAILABLE,
            "Disewa": VehicleStatus.RENTED,
            "Dalam Perawatan": VehicleStatus.UNDER_MAINTENANCE
        }

        if status not in status_mapping:
            raise ValueError(f"Status kendaraan tidak dikenal: {status}")

        return status_mapping[status]

    # Memuat seluruh kendaraan dari database
    def load_vehicles(self):

        with closing(Database().get_connection()) as connection:

            cars = connection.execute("""
                SELECT mobil.*, bbm.jenis_bbm
                FROM mobil
                JOIN bbm ON mobil.id_bbm = bbm.id_bbm
            """).fetchall()

            motorcycles = connection.execute("""
                SELECT motor.*, bbm.jenis_bbm
                FROM motor
                JOIN bbm ON motor.id_bbm = bbm.id_bbm
            """).fetchall()

            trucks = connection.execute("""
                SELECT truck.*, bbm.jenis_bbm
                FROM truck
                JOIN bbm ON truck.id_bbm = bbm.id_bbm
            """).fetchall()

        for row in cars:
            vehicle = Car(
                vehicle_id=row["id_kendaraan"],
                brand=row["merk"],
                daily_rate=row["hargaSewa"],
                fuel_type=row["jenis_bbm"],
                fuel_capacity=row["kapasitas_tangki"],
                passenger_capacity=row["kapasitas_kursi"],
                plate_number=row["plat_mobil"],
                model=row["model"],
                fuel_id=row["id_bbm"]
            )

            vehicle.set_status(self.__convert_status(row["status"]))
            self.__engine.add_vehicle(vehicle)

        for row in motorcycles:
            vehicle = Motorcycle(
                vehicle_id=row["id_kendaraan"],
                brand=row["merk_motor"],
                daily_rate=row["hargaSewa"],
                fuel_type=row["jenis_bbm"],
                fuel_capacity=row["kapasitas_tangki"],
                plate_number=row["plat_motor"],
                model=row["model_motor"],
                fuel_id=row["id_bbm"]
            )

            vehicle.set_status(self.__convert_status(row["status"]))
            self.__engine.add_vehicle(vehicle)

        for row in trucks:
            vehicle = Truck(
                vehicle_id=row["id_kendaraan"],
                brand=row["merk"],
                daily_rate=row["hargaSewa"],
                fuel_type=row["jenis_bbm"],
                fuel_capacity=row["kapasitas_tangki"],
                tonnage=row["kapasitas"],
                plate_number=row["plat_truck"],
                model=row["model"],
                fuel_id=row["id_bbm"]
            )

            vehicle.set_status(self.__convert_status(row["status"]))
            self.__engine.add_vehicle(vehicle)

        return len(cars) + len(motorcycles) + len(trucks)

    # Menentukan tabel berdasarkan awalan ID
    def __get_table(self, vehicle_id):

        if vehicle_id.startswith("MBL"):
            return "mobil"

        elif vehicle_id.startswith("MTR"):
            return "motor"

        elif vehicle_id.startswith("TRK"):
            return "truck"

        raise ValueError("Format ID kendaraan tidak valid.")

    # Mengubah status kendaraan di database
    def __update_database_status(self, vehicle_id, status):

        table = self.__get_table(vehicle_id)

        status_mapping = {
            VehicleStatus.AVAILABLE: "Tersedia",
            VehicleStatus.RENTED: "Disewa",
            VehicleStatus.UNDER_MAINTENANCE: "Dalam Perawatan"
        }

        db_status = status_mapping[status]

        with closing(Database().get_connection()) as connection:
            with connection:
                cursor = connection.execute(
                    f"""
                    UPDATE {table}
                    SET status = ?
                    WHERE id_kendaraan = ?
                    """,
                    (db_status, vehicle_id)
                )

                if cursor.rowcount == 0:
                    raise ValueError("Kendaraan tidak ditemukan di database.")

    # Menambahkan kendaraan ke RentalEngine
    def add_vehicle(self, vehicle):
        self.__engine.add_vehicle(vehicle)

    # Mengambil kendaraan berdasarkan ID
    def get_vehicle(self, vehicle_id):
        return self.__engine.get_vehicle(vehicle_id)

    # Menampilkan kendaraan
    def show_vehicles(self):
        self.__engine.show_vehicles()

    # Mengecek ketersediaan kendaraan
    def check_availability(self, vehicle_id):
        vehicle = self.__engine.get_vehicle(vehicle_id)

        if vehicle is None:
            return False

        return vehicle.status == VehicleStatus.AVAILABLE

    # Mengubah kendaraan menjadi Dalam Perawatan
    def set_maintenance(self, vehicle_id):

        vehicle = self.__engine.get_vehicle(vehicle_id)

        if vehicle is None:
            raise ValueError("Kendaraan tidak ditemukan.")

        if self.__engine.has_active_rental(vehicle_id):
            raise ValueError(
                "Kendaraan sedang disewa dan tidak bisa masuk perawatan."
            )

        self.__update_database_status(
            vehicle_id,
            VehicleStatus.UNDER_MAINTENANCE
        )

        vehicle.set_status(VehicleStatus.UNDER_MAINTENANCE)

    # Mengubah kendaraan menjadi Tersedia
    def set_available(self, vehicle_id):

        vehicle = self.__engine.get_vehicle(vehicle_id)

        if vehicle is None:
            raise ValueError("Kendaraan tidak ditemukan.")

        if self.__engine.has_active_rental(vehicle_id):
            raise ValueError(
                "Kendaraan masih memiliki transaksi aktif."
            )

        self.__update_database_status(
            vehicle_id,
            VehicleStatus.AVAILABLE
        )

        vehicle.set_status(VehicleStatus.AVAILABLE)
