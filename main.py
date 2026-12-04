from datetime import timedelta

from car import Car
from motorcycle import Motorcycle
from truck import Truck
from customer import Customer
from rental_engine import RentalEngine
from vehicle import VehicleStatus


def main():
    engine = RentalEngine()

    # Data kendaraan
    engine.add_vehicle(
        Car("C001", "Toyota Avanza", 300000, "Pertamax", 43, 7)
    )

    engine.add_vehicle(
        Car("C002", "Toyota Innova", 400000, "Pertamax", 55, 7)
    )

    engine.add_vehicle(
        Motorcycle("M001", "Honda Vario", 60000, "Pertalite", 5.5)
    )

    engine.add_vehicle(
        Truck("T001", "Mitsubishi Fuso", 5, 100000, "Solar", 100)
    )

    while True:
        print("\n========== VEHICLE RENTAL ==========")
        print("1. Lihat Kendaraan")
        print("2. Sewa Kendaraan")
        print("3. Kembalikan Kendaraan")
        print("4. Lihat Penyewaan Aktif")
        print("5. Lihat Riwayat Penyewaan")
        print("6. Keluar")
        print("====================================")

        choice = input("Pilih menu: ")

        # MENU 1: LIHAT KENDARAAN
        if choice == "1":
            engine.show_vehicles()

        # MENU 2: SEWA KENDARAAN
        elif choice == "2":
            print("\n=== SEWA KENDARAAN ===")

            engine.show_vehicles()

            vehicle_id = input("\nMasukkan ID kendaraan: ")

            vehicle = engine.get_vehicle(vehicle_id)

            if vehicle is None:
                print("Kendaraan tidak ditemukan.")
                continue

            if vehicle.status != VehicleStatus.AVAILABLE:
                print("Kendaraan sedang tidak tersedia.")
                continue

            try:
                print("\n=== DATA PENYEWA ===")

                customer_id = input("ID pelanggan: ")
                name = input("Nama pelanggan: ")
                phone = input("Nomor telepon: ")

                customer = Customer(
                    customer_id,
                    name,
                    phone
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
                    f"Kapasitas tangki kendaraan: "
                    f"{vehicle.fuel_capacity} liter"
                )

                initial_fuel_liters = float(
                    input("Jumlah BBM awal (liter): ")
                )

                engine.rent_vehicle(
                    customer,
                    vehicle_id,
                    duration,
                    initial_fuel_liters,
                    unit
                )

            except ValueError as e:
                print(f"Penyewaan gagal: {e}")

        # MENU 3: PENGEMBALIAN KENDARAAN
        elif choice == "3":
            print("\n=== PENGEMBALIAN KENDARAAN ===")

            vehicle_id = input("Masukkan ID kendaraan: ")

            # Cek transaksi aktif sebelum meminta data lainnya
            if not engine.has_active_rental(vehicle_id):
                print(
                    "Pengembalian gagal. "
                    "Tidak ada transaksi aktif untuk kendaraan ini."
                )
                continue

            try:
                vehicle = engine.get_vehicle(vehicle_id)

                print(
                    f"Kapasitas tangki kendaraan: "
                    f"{vehicle.fuel_capacity} liter"
                )

                late_hours = float(
                    input("Jumlah jam keterlambatan: ")
                )

                late_duration = timedelta(hours=late_hours)

                final_fuel_liters = float(
                    input("Jumlah BBM akhir (liter): ")
                )

                # Validasi langsung setelah input BBM akhir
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

                engine.return_vehicle(
                    vehicle_id,
                    late_duration,
                    final_fuel_liters,
                    damage_fee,
                    ticket_fee
                )

                print("\nPengembalian berhasil.")

            except ValueError as e:
                print(f"Pengembalian gagal: {e}")

        # MENU 4: PENYEWAAN AKTIF
        elif choice == "4":
            engine.show_active_rentals()

        # MENU 5: RIWAYAT PENYEWAAN
        elif choice == "5":
            engine.show_rental_history()

        # MENU 6: KELUAR
        elif choice == "6":
            print("Terima kasih telah menggunakan Vehicle Rental.")
            break

        else:
            print("Pilihan menu tidak valid.")


if __name__ == "__main__":
    main()