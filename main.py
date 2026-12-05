
from datetime import timedelta

from model.rental_engine import RentalEngine

from controller.customer_controller import CustomerController
from controller.vehicle_controller import VehicleController
from controller.rental_controller import RentalController


def main():

    # ==============================
    # INISIALISASI MODEL DAN CONTROLLER
    # ==============================

    engine = RentalEngine()

    customer_controller = CustomerController()
    vehicle_controller = VehicleController(engine)
    rental_controller = RentalController(engine)

    # ==============================
    # MEMUAT DATA DARI DATABASE
    # ==============================

    try:
        total_vehicles = vehicle_controller.load_vehicles()

        print("\n=== INISIALISASI DATABASE ===")
        print(f"Berhasil memuat {total_vehicles} kendaraan.")

        restored_count = rental_controller.restore_active_rentals()

        print(
            f"Berhasil memulihkan {restored_count} "
            "transaksi aktif."
        )

    except Exception as e:
        print(f"Gagal menginisialisasi aplikasi: {e}")
        return

    # ==============================
    # MENU UTAMA
    # ==============================

    while True:

        print("\n========== VEHICLE RENTAL ==========")
        print("1. Lihat Kendaraan")
        print("2. Sewa Kendaraan")
        print("3. Kembalikan Kendaraan")
        print("4. Lihat Penyewaan Aktif")
        print("5. Lihat Riwayat Penyewaan")
        print("6. Lihat Data Pelanggan")
        print("7. Keluar")
        print("====================================")

        choice = input("Pilih menu: ")

        # ==============================
        # MENU 1: LIHAT KENDARAAN
        # ==============================

        if choice == "1":

            vehicle_controller.show_vehicles()

        # ==============================
        # MENU 2: SEWA KENDARAAN
        # ==============================

        elif choice == "2":

            print("\n=== SEWA KENDARAAN ===")

            vehicle_controller.show_vehicles()

            vehicle_id = input("\nMasukkan ID kendaraan: ")

            vehicle = vehicle_controller.get_vehicle(vehicle_id)

            if vehicle is None:
                print("Kendaraan tidak ditemukan.")
                continue

            if not vehicle_controller.check_availability(vehicle_id):
                print("Kendaraan sedang tidak tersedia.")
                continue

            try:

                print("\n=== DATA PENYEWA ===")

                nik = input("NIK pelanggan: ")
                name = input("Nama pelanggan: ")
                phone = input("Nomor telepon: ")
                address = input("Alamat pelanggan: ")

                customer = customer_controller.add_customer(
                    nik,
                    name,
                    phone,
                    address
                )

                print("\n=== DURASI PENYEWAAN ===")
                print("1. Harian")
                print("2. Mingguan")

                unit_choice = input("Pilih unit sewa: ")

                if unit_choice == "1":
                    unit = "day"

                elif unit_choice == "2":
                    unit = "week"

                else:
                    print("Pilihan unit tidak valid.")
                    continue

                duration = int(input("Durasi sewa: "))

                print(
                    f"\nKapasitas tangki kendaraan: "
                    f"{vehicle.fuel_capacity} liter"
                )

                initial_fuel_liters = float(
                    input("Jumlah BBM awal (liter): ")
                )

                rental_controller.rent_vehicle(
                    customer,
                    vehicle_id,
                    duration,
                    initial_fuel_liters,
                    unit
                )

            except ValueError as e:
                print(f"Penyewaan gagal: {e}")

        # ==============================
        # MENU 3: PENGEMBALIAN KENDARAAN
        # ==============================

        elif choice == "3":

            print("\n=== PENGEMBALIAN KENDARAAN ===")

            vehicle_id = input("Masukkan ID kendaraan: ")

            if not rental_controller.has_active_rental(vehicle_id):

                print(
                    "Pengembalian gagal. "
                    "Tidak ada transaksi aktif untuk kendaraan ini."
                )

                continue

            try:

                vehicle = vehicle_controller.get_vehicle(vehicle_id)

                print(
                    f"\nKapasitas tangki kendaraan: "
                    f"{vehicle.fuel_capacity} liter"
                )

                late_hours = float(
                    input("Jumlah jam keterlambatan: ")
                )

                if late_hours < 0:
                    raise ValueError(
                        "Jam keterlambatan tidak boleh negatif."
                    )

                late_duration = timedelta(hours=late_hours)

                final_fuel_liters = float(
                    input("Jumlah BBM akhir (liter): ")
                )

                if final_fuel_liters < 0:
                    raise ValueError(
                        "Jumlah BBM akhir tidak boleh negatif."
                    )

                if final_fuel_liters > vehicle.fuel_capacity:
                    raise ValueError(
                        "Jumlah BBM akhir melebihi kapasitas tangki."
                    )

                damage_fee = int(
                    input("Biaya kerusakan: Rp")
                )

                ticket_fee = int(
                    input("Biaya tilang: Rp")
                )

                rental_controller.return_vehicle(
                    vehicle_id,
                    late_duration,
                    final_fuel_liters,
                    damage_fee,
                    ticket_fee
                )

                print("\nPengembalian berhasil.")

            except ValueError as e:
                print(f"Pengembalian gagal: {e}")

        # ==============================
        # MENU 4: PENYEWAAN AKTIF
        # ==============================

        elif choice == "4":

            rental_controller.show_active_rentals()

        # ==============================
        # MENU 5: RIWAYAT PENYEWAAN
        # ==============================

        elif choice == "5":

            rental_controller.show_rental_history()

        # ==============================
        # MENU 6: DATA PELANGGAN
        # ==============================

        elif choice == "6":

            customer_controller.show_customers()

        # ==============================
        # MENU 7: KELUAR
        # ==============================

        elif choice == "7":

            print(
                "Terima kasih telah menggunakan Vehicle Rental."
            )

            break

        else:

            print("Pilihan menu tidak valid.")


if __name__ == "__main__":
    main()
