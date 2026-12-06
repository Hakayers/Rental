
from contextlib import closing
from datetime import datetime

from model.database import Database
from model.vehicle import VehicleStatus


class RentalController:
    def __init__(self, rental_engine):
        self.__engine = rental_engine

    # ==================================
    # HELPER DATABASE
    # ==================================

    def __get_vehicle_table(self, vehicle_id):
        if vehicle_id.startswith("MBL"):
            return "mobil", "Mobil"

        elif vehicle_id.startswith("MTR"):
            return "motor", "Motor"

        elif vehicle_id.startswith("TRK"):
            return "truck", "Truck"

        raise ValueError("Format ID kendaraan tidak valid.")

    def __update_vehicle_status(self, connection, vehicle_id, status):
        table, _ = self.__get_vehicle_table(vehicle_id)

        cursor = connection.execute(
            f"""
            UPDATE {table}
            SET status = ?
            WHERE id_kendaraan = ?
            """,
            (status, vehicle_id)
        )

        if cursor.rowcount == 0:
            raise ValueError("Kendaraan tidak ditemukan di database.")

    # ==================================
    # PEMULIHAN TRANSAKSI AKTIF
    # ==================================

    def restore_active_rentals(self):
        return self.__engine.restore_active_rentals()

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
        vehicle = self.__engine.get_vehicle(vehicle_id)

        if vehicle is None:
            raise ValueError("Kendaraan tidak ditemukan.")

        if self.__engine.has_active_rental(vehicle_id):
            raise ValueError("Kendaraan sedang disewa.")

        if vehicle.status != VehicleStatus.AVAILABLE:
            raise ValueError("Kendaraan tidak tersedia.")

        if duration <= 0:
            raise ValueError("Durasi sewa harus lebih dari 0.")

        if unit not in ("day", "week"):
            raise ValueError("Unit sewa tidak valid.")

        if initial_fuel_liters < 0:
            raise ValueError("BBM awal tidak boleh negatif.")

        if initial_fuel_liters > vehicle.fuel_capacity:
            raise ValueError("BBM awal melebihi kapasitas tangki.")

        table, vehicle_type = self.__get_vehicle_table(vehicle_id)

        duration_days = duration * 7 if unit == "week" else duration

        rental = self.__engine.rent_vehicle(
            customer,
            vehicle_id,
            duration,
            initial_fuel_liters,
            unit
        )

        try:
            with closing(Database().get_connection()) as connection:
                with connection:
                    connection.execute(
                        """
                        INSERT INTO rental (
                            nik,
                            id_kendaraan,
                            jenis_kendaraan,
                            waktu_sewa,
                            waktu_jatuh_tempo,
                            bbm_awal,
                            durasi_sewa,
                            total_sewa,
                            status
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            customer.nik,
                            vehicle_id,
                            vehicle_type,
                            rental.rental_time.isoformat(timespec="seconds"),
                            rental.due_time.isoformat(timespec="seconds"),
                            initial_fuel_liters,
                            duration_days,
                            rental.rental_cost,
                            "Aktif"
                        )
                    )

                    self.__update_vehicle_status(
                        connection,
                        vehicle_id,
                        "Disewa"
                    )

        except Exception:
            raise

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
        if not self.__engine.has_active_rental(vehicle_id):
            raise ValueError(
                "Tidak ada transaksi aktif untuk kendaraan ini."
            )

        rental = self.__engine.get_active_rental(vehicle_id)

        if rental is None:
            raise ValueError("Data transaksi aktif tidak ditemukan.")

        if final_fuel_liters < 0:
            raise ValueError("BBM akhir tidak boleh negatif.")

        if final_fuel_liters > rental.vehicle.fuel_capacity:
            raise ValueError("BBM akhir melebihi kapasitas tangki.")

        with closing(Database().get_connection()) as connection:
            with connection:
                row = connection.execute(
                    """
                    SELECT id_rental
                    FROM rental
                    WHERE id_kendaraan = ?
                    AND status = 'Aktif'
                    """,
                    (vehicle_id,)
                ).fetchone()

                if row is None:
                    raise ValueError(
                        "Transaksi aktif tidak ditemukan di database."
                    )

                rental_id = row["id_rental"]

                total_payment = self.__engine.return_vehicle(
                    vehicle_id,
                    late_duration,
                    final_fuel_liters,
                    damage_fee,
                    ticket_fee
                )

                details = rental.return_details

                connection.execute(
                    """
                    UPDATE rental
                    SET waktu_pengembalian = ?,
                        bbm_akhir = ?,
                        status = 'Selesai'
                    WHERE id_rental = ?
                    """,
                    (
                        datetime.now().isoformat(timespec="seconds"),
                        final_fuel_liters,
                        rental_id
                    )
                )

                connection.execute(
                    """
                    INSERT INTO denda (
                        id_rental,
                        denda_keterlambatan,
                        kerusakan_kendaraan,
                        kebersihan,
                        bbm,
                        tilang,
                        jenis_kehilangan,
                        kehilangan_barang,
                        total_denda
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        rental_id,
                        details["denda_keterlambatan"],
                        details["kerusakan_kendaraan"],
                        details["kebersihan"],
                        details["bbm"],
                        details["tilang"],
                        None,
                        0,
                        details["total_denda"]
                    )
                )

                self.__update_vehicle_status(
                    connection,
                    vehicle_id,
                    "Tersedia"
                )

        return total_payment

    # ==================================
    # FUNGSI LAIN
    # ==================================

    def has_active_rental(self, vehicle_id):
        return self.__engine.has_active_rental(vehicle_id)

    def show_active_rentals(self):
        self.__engine.show_active_rentals()

    def show_rental_history(self):
        self.__engine.show_rental_history()
