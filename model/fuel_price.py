
from contextlib import closing

from .database import Database


class FuelPrice:

    @classmethod
    def get_price(cls, fuel_type):

        with closing(Database().get_connection()) as connection:
            row = connection.execute("""
                SELECT harga_per_liter
                FROM bbm
                WHERE jenis_bbm = ?
            """, (fuel_type,)).fetchone()

        if row is None:
            raise ValueError(
                "Jenis BBM belum terdaftar di database."
            )

        return row["harga_per_liter"]
