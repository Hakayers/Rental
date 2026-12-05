from datetime import timedelta
import math


class Penalty:
    HOURLY_RATE = 25000
    MAX_TOLERANCE_HOURS = 6

    def calculate_late_fee(self, daily_rate, late_duration):
        if daily_rate < 0:
            raise ValueError("Tarif harian tidak boleh negatif.")

        if not isinstance(late_duration, timedelta):
            raise ValueError("Durasi keterlambatan tidak valid.")

        if late_duration < timedelta(0):
            raise ValueError("Durasi keterlambatan tidak valid.")

        if late_duration == timedelta(0):
            return 0

        late_hours = late_duration.total_seconds() / 3600

        if late_hours <= self.MAX_TOLERANCE_HOURS:
            return math.ceil(late_hours) * self.HOURLY_RATE

        additional_days = 1 + math.floor(
            (late_duration - timedelta(hours=6))
            / timedelta(hours=24)
        )

        return daily_rate * additional_days

    def calculate_damage_fee(self, repair_cost):
        if repair_cost < 0:
            raise ValueError("Biaya kerusakan tidak boleh negatif.")

        return repair_cost

    def calculate_ticket_fee(self, ticket_cost):
        if ticket_cost < 0:
            raise ValueError("Biaya tilang tidak boleh negatif.")

        return ticket_cost

    def calculate_fuel_fee(self, missing_liters, fuel_price):
        if missing_liters < 0 or fuel_price < 0:
            raise ValueError("Perhitungan biaya BBM tidak valid.")

        return missing_liters * fuel_price