from model.vehicle import VehicleStatus


class VehicleController:
    def __init__(self, rental_engine):
        self.__engine = rental_engine

    def add_vehicle(self, vehicle):
        self.__engine.add_vehicle(vehicle)

    def get_vehicle(self, vehicle_id):
        return self.__engine.get_vehicle(vehicle_id)

    def show_vehicles(self):
        self.__engine.show_vehicles()

    def check_availability(self, vehicle_id):
        vehicle = self.__engine.get_vehicle(vehicle_id)

        if vehicle is None:
            return False

        return vehicle.status == VehicleStatus.AVAILABLE

    def set_maintenance(self, vehicle_id):
        vehicle = self.__engine.get_vehicle(vehicle_id)

        if vehicle is None:
            raise ValueError("Kendaraan tidak ditemukan.")

        if self.__engine.has_active_rental(vehicle_id):
            raise ValueError(
                "Kendaraan sedang disewa dan tidak bisa masuk perawatan."
            )

        vehicle.set_status(VehicleStatus.UNDER_MAINTENANCE)

    def set_available(self, vehicle_id):
        vehicle = self.__engine.get_vehicle(vehicle_id)

        if vehicle is None:
            raise ValueError("Kendaraan tidak ditemukan.")

        if self.__engine.has_active_rental(vehicle_id):
            raise ValueError(
                "Kendaraan masih memiliki transaksi aktif."
            )

        vehicle.set_status(VehicleStatus.AVAILABLE)