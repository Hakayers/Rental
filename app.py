"""
Flask REST API untuk RentRide.

Jalankan:
    pip install flask
    python app.py

Buka website di http://127.0.0.1:5000
"""

import math
import os
import re
import secrets
import sqlite3
import threading
from contextlib import closing
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Flask, jsonify, redirect, request, send_from_directory, session
)
from werkzeug.exceptions import HTTPException

from controller.login_controller import LoginController
from controller.rental_controller import RentalController
from controller.vehicle_controller import VehicleController
from model.car import Car
from model.database import Database
from model.motorcycle import Motorcycle
from model.rental_engine import RentalEngine
from model.truck import Truck


app = Flask(__name__, static_folder="view/static")

PAGE_DIR = os.path.join(app.root_path, "view", "templates")

# halaman -> role yang boleh membuka (None berarti semua orang)
PAGES = {
    "index.html": None,
    "login.html": None,
    "register.html": None,
    "vehicle.html": None,
    "customer.html": ("customer",),
    "dashboard.html": ("admin",),
    "rental.html": ("customer", "admin"),
}

# Tanpa SECRET_KEY di environment, semua sesi login hilang saat server restart.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.json.sort_keys = False

login_controller = LoginController()

# Mencegah dua request mengubah data yang sama secara bersamaan
# (berlaku untuk satu proses server).
write_lock = threading.Lock()

# jenis -> (tabel, awalan ID, kolom plat, kolom merk, kolom model)
VEHICLE_TYPES = {
    "mobil": ("mobil", "MBL", "plat_mobil", "merk", "model"),
    "motor": ("motor", "MTR", "plat_motor", "merk_motor", "model_motor"),
    "truck": ("truck", "TRK", "plat_truck", "merk", "model"),
}

MAX_NUMBER = 1_000_000_000

CONDITIONS = ("Baik", "Rusak Ringan", "Rusak Berat")
EQUIPMENT = (
    "STNK",
    "Kunci kendaraan",
    "Helm (untuk motor)",
    "Ban cadangan (untuk mobil)",
    "Peralatan kendaraan",
)


def init_extra_tables():
    """Tabel tambahan untuk catatan sewa dan pengajuan pengembalian."""
    with closing(Database().get_connection()) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS catatan_sewa (
                    id_rental INTEGER PRIMARY KEY REFERENCES rental(id_rental),
                    catatan TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS pengajuan_pengembalian (
                    id_rental INTEGER PRIMARY KEY REFERENCES rental(id_rental),
                    kondisi TEXT NOT NULL,
                    kelengkapan TEXT NOT NULL,
                    catatan TEXT NOT NULL,
                    waktu_pengajuan TEXT NOT NULL
                )
            """)


init_extra_tables()


class ApiError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


# ==================================
# HELPER
# ==================================

def success(data=None, message=None, status=200):
    body = {"success": True}

    if message:
        body["message"] = message

    if data is not None:
        body["data"] = data

    return jsonify(body), status


def failure(message, status):
    return jsonify({"success": False, "message": message}), status


def get_body():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ApiError("Body request harus berupa JSON.")

    return data


def get_text(data, key):
    value = data.get(key)

    if not isinstance(value, str) or not value.strip():
        raise ApiError(f"Field '{key}' wajib diisi (teks).")

    return value.strip()


def get_number(data, key, default=None, integer=False):
    value = data.get(key, default)

    if value is None or value == "":
        raise ApiError(f"Field '{key}' wajib diisi.")

    if isinstance(value, bool):
        raise ApiError(f"Field '{key}' harus berupa angka.")

    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ApiError(f"Field '{key}' harus berupa angka.")

    if not math.isfinite(number) or abs(number) > MAX_NUMBER:
        raise ApiError(f"Field '{key}' di luar batas yang diizinkan.")

    if integer:
        if not number.is_integer():
            raise ApiError(f"Field '{key}' harus berupa bilangan bulat.")
        return int(number)

    return number


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = session.get("user")

            if user is None:
                raise ApiError("Silakan login terlebih dahulu.", 401)

            if user["role"] not in roles:
                raise ApiError("Kamu tidak memiliki akses.", 403)

            return view(*args, **kwargs)

        return wrapper

    return decorator


def query_all(sql, params=()):
    with closing(Database().get_connection()) as connection:
        return [dict(row) for row in connection.execute(sql, params).fetchall()]


def get_vehicles():
    vehicles = []

    for vehicle_type, (table, _, plate, brand, model) in VEHICLE_TYPES.items():
        rows = query_all(f"""
            SELECT v.*, b.jenis_bbm
            FROM {table} v
            JOIN bbm b ON v.id_bbm = b.id_bbm
            ORDER BY v.id_kendaraan
        """)

        for row in rows:
            vehicle = {
                "id_kendaraan": row["id_kendaraan"],
                "jenis_kendaraan": vehicle_type,
                "plat": row[plate],
                "merk": row[brand],
                "model": row[model],
                "kapasitas_tangki": row["kapasitas_tangki"],
                "id_bbm": row["id_bbm"],
                "jenis_bbm": row["jenis_bbm"],
                "harga_sewa": row["hargaSewa"],
                "status": row["status"],
            }

            if vehicle_type == "mobil":
                vehicle["kapasitas_kursi"] = row["kapasitas_kursi"]
            elif vehicle_type == "truck":
                vehicle["kapasitas"] = row["kapasitas"]

            vehicles.append(vehicle)

    return vehicles


def find_vehicle(vehicle_id):
    for vehicle in get_vehicles():
        if vehicle["id_kendaraan"] == vehicle_id:
            return vehicle

    raise ApiError("Kendaraan tidak ditemukan.", 404)


def build_controllers():
    """
    Memuat ulang RentalEngine dari database untuk setiap operasi,
    sehingga datanya selalu sama dengan isi database.
    """
    engine = RentalEngine()
    vehicle_controller = VehicleController(engine)
    rental_controller = RentalController(engine)

    try:
        vehicle_controller.load_vehicles()
        rental_controller.restore_active_rentals()
    except ValueError as error:
        raise ApiError(f"Data database tidak konsisten: {error}", 500)

    return vehicle_controller, rental_controller


# ==================================
# ERROR HANDLER
# ==================================

@app.errorhandler(ApiError)
def handle_api_error(error):
    return failure(error.message, error.status)


@app.errorhandler(ValueError)
def handle_value_error(error):
    return failure(str(error), 400)


@app.errorhandler(HTTPException)
def handle_http_error(error):
    return failure(error.description, error.code)


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    app.logger.exception(error)
    return failure("Terjadi kesalahan pada server.", 500)


# ==================================
# HALAMAN WEBSITE
# ==================================

@app.get("/")
@app.get("/<page>")
def show_page(page="index.html"):
    if page not in PAGES:
        raise ApiError("Halaman tidak ditemukan.", 404)

    roles = PAGES[page]
    user = session.get("user")

    if roles and (user is None or user["role"] not in roles):
        return redirect("/login.html")

    return send_from_directory(PAGE_DIR, page)


# ==================================
# UMUM
# ==================================

@app.get("/api")
def api_index():
    return success(message="RentRide API aktif.")


# ==================================
# AUTENTIKASI
# ==================================

@app.post("/api/register/customer")
def register_customer():
    data = get_body()

    with write_lock:
        user = login_controller.register_customer(
            get_text(data, "nik"),
            get_text(data, "nama"),
            get_text(data, "no_hp"),
            get_text(data, "alamat"),
        )

    return success(user, "Pendaftaran penyewa berhasil.", 201)


@app.post("/api/register/admin")
def register_admin():
    data = get_body()
    name = get_text(data, "nama")
    username = get_text(data, "username")
    password = get_text(data, "password")

    with write_lock:
        user = login_controller.register_admin(name, username, password)

    return success(user, "Pendaftaran pemilik rental berhasil.", 201)


@app.post("/api/login/customer")
def login_customer():
    data = get_body()
    nik = get_text(data, "nik")
    phone = get_text(data, "no_hp")

    try:
        user = login_controller.login_customer(nik, phone)
    except ValueError:
        raise ApiError("NIK atau nomor telepon tidak sesuai.", 401)

    session.clear()
    session["user"] = {"role": "customer", "nik": user["nik"]}

    return success(user, "Login berhasil.")


@app.post("/api/login/admin")
def login_admin():
    data = get_body()
    username = get_text(data, "username")
    password = get_text(data, "password")

    try:
        user = login_controller.login_admin(username, password)
    except ValueError as error:
        raise ApiError(str(error), 401)

    session.clear()
    session["user"] = {"role": "admin", "id_admin": user["id_admin"]}

    return success(user, "Login berhasil.")


@app.post("/api/logout")
def logout():
    session.clear()
    return success(message="Logout berhasil.")


@app.get("/api/me")
@roles_required("customer", "admin")
def current_user():
    user = session["user"]

    if user["role"] == "customer":
        rows = query_all(
            "SELECT nik, nama, no_hp, alamat FROM customer WHERE nik = ?",
            (user["nik"],),
        )
    else:
        rows = query_all(
            "SELECT id_admin, username, nama FROM admin WHERE id_admin = ?",
            (user["id_admin"],),
        )

    if not rows:
        session.clear()
        raise ApiError("Akun tidak ditemukan.", 401)

    return success({"role": user["role"], **rows[0]})


@app.put("/api/account")
@roles_required("admin")
def update_account():
    data = get_body()
    admin_id = session["user"]["id_admin"]
    name = get_text(data, "nama")
    username = get_text(data, "username")
    current = get_text(data, "password_lama")
    new_password = data.get("password_baru") or ""

    if not isinstance(new_password, str):
        raise ApiError("Password baru tidak valid.")

    if new_password and len(new_password) < 8:
        raise ApiError("Password baru minimal 8 karakter.")

    with write_lock:
        rows = query_all(
            "SELECT password FROM admin WHERE id_admin = ?", (admin_id,)
        )

        # get_text membuang spasi tepi, jadi password dibaca apa adanya.
        current = data.get("password_lama", current)

        if not rows or not login_controller._verify_password(
            current, rows[0]["password"]
        ):
            raise ApiError("Password lama salah.")

        if query_all(
            "SELECT 1 FROM admin "
            "WHERE username = ? COLLATE NOCASE AND id_admin <> ?",
            (username, admin_id),
        ):
            raise ApiError("Username sudah digunakan.", 409)

        password = (
            login_controller._hash_password(new_password)
            if new_password else rows[0]["password"]
        )

        with closing(Database().get_connection()) as connection:
            with connection:
                connection.execute(
                    "UPDATE admin SET nama = ?, username = ?, password = ? "
                    "WHERE id_admin = ?",
                    (name, username, password, admin_id),
                )

    return success(message="Pengaturan berhasil disimpan.")


# ==================================
# KENDARAAN DAN BBM
# ==================================

@app.get("/api/bbm")
def list_fuels():
    return success(query_all("""
        SELECT id_bbm, jenis_bbm, harga_per_liter
        FROM bbm
        ORDER BY id_bbm
    """))


@app.get("/api/vehicles")
def list_vehicles():
    vehicles = get_vehicles()

    # Filter opsional: ?jenis=mobil&status=Tersedia
    vehicle_type = request.args.get("jenis")
    status = request.args.get("status")

    if vehicle_type:
        vehicles = [
            v for v in vehicles
            if v["jenis_kendaraan"] == vehicle_type.lower()
        ]

    if status:
        vehicles = [
            v for v in vehicles
            if v["status"].lower() == status.lower()
        ]

    return success(vehicles)


@app.get("/api/vehicles/<vehicle_id>")
def vehicle_detail(vehicle_id):
    return success(find_vehicle(vehicle_id.upper()))


@app.post("/api/vehicles")
@roles_required("admin")
def add_vehicle():
    data = get_body()
    vehicle_type = get_text(data, "jenis_kendaraan").lower()

    if vehicle_type not in VEHICLE_TYPES:
        raise ApiError("Jenis kendaraan harus mobil, motor, atau truck.")

    table, prefix, plate_column, brand_column, model_column = (
        VEHICLE_TYPES[vehicle_type]
    )

    vehicle_id = get_text(data, "id_kendaraan").upper()

    if not re.fullmatch(prefix + r"[0-9]+", vehicle_id):
        raise ApiError(
            f"ID {vehicle_type} harus berformat {prefix} diikuti angka."
        )

    plate = get_text(data, "plat").upper()
    brand = get_text(data, "merk")
    model = get_text(data, "model")
    tank = get_number(data, "kapasitas_tangki")
    fuel_id = get_number(data, "id_bbm", integer=True)
    price = get_number(data, "harga_sewa", integer=True)

    with write_lock:
        fuel = query_all(
            "SELECT jenis_bbm FROM bbm WHERE id_bbm = ?", (fuel_id,)
        )

        if not fuel:
            raise ApiError("Jenis BBM tidak ditemukan.")

        values = {
            "id_kendaraan": vehicle_id,
            plate_column: plate,
            brand_column: brand,
            model_column: model,
            "kapasitas_tangki": tank,
            "id_bbm": fuel_id,
            "hargaSewa": price,
        }

        arguments = (vehicle_id, brand, price, fuel[0]["jenis_bbm"], tank)

        # Objek model dibuat untuk menjalankan validasinya.
        if vehicle_type == "mobil":
            seats = get_number(data, "kapasitas_kursi", integer=True)
            Car(*arguments, seats)
            values["kapasitas_kursi"] = seats
        elif vehicle_type == "truck":
            capacity = get_number(data, "kapasitas")
            Truck(*arguments, capacity)
            values["kapasitas"] = capacity
        else:
            Motorcycle(*arguments)

        columns = ", ".join(values)
        placeholders = ", ".join("?" for _ in values)

        try:
            with closing(Database().get_connection()) as connection:
                with connection:
                    connection.execute(
                        f"INSERT INTO {table} ({columns}) "
                        f"VALUES ({placeholders})",
                        tuple(values.values()),
                    )
        except sqlite3.IntegrityError:
            raise ApiError(
                "ID kendaraan atau nomor plat sudah terdaftar.", 409
            )

    return success(
        find_vehicle(vehicle_id), "Kendaraan berhasil ditambahkan.", 201
    )


@app.patch("/api/vehicles/<vehicle_id>/status")
@roles_required("admin")
def update_vehicle_status(vehicle_id):
    vehicle_id = vehicle_id.upper()
    status = get_text(get_body(), "status")

    if status not in ("Tersedia", "Dalam Perawatan"):
        raise ApiError("Status harus 'Tersedia' atau 'Dalam Perawatan'.")

    with write_lock:
        find_vehicle(vehicle_id)
        vehicle_controller, _ = build_controllers()

        if status == "Tersedia":
            vehicle_controller.set_available(vehicle_id)
        else:
            vehicle_controller.set_maintenance(vehicle_id)

    return success(find_vehicle(vehicle_id), "Status kendaraan diperbarui.")


@app.put("/api/vehicles/<vehicle_id>")
@roles_required("admin")
def update_vehicle(vehicle_id):
    data = get_body()
    vehicle_id = vehicle_id.upper()
    brand = get_text(data, "merk")
    model = get_text(data, "model")
    price = get_number(data, "harga_sewa", integer=True)
    status = get_text(data, "status")

    if price <= 0:
        raise ApiError("Harga sewa harus lebih dari 0.")

    with write_lock:
        vehicle = find_vehicle(vehicle_id)
        table, _, _, brand_column, model_column = (
            VEHICLE_TYPES[vehicle["jenis_kendaraan"]]
        )
        rented = bool(query_all(
            "SELECT 1 FROM rental "
            "WHERE id_kendaraan = ? AND status = 'Aktif'",
            (vehicle_id,),
        ))

        if rented and (
            status != vehicle["status"] or price != vehicle["harga_sewa"]
        ):
            raise ApiError(
                "Kendaraan sedang disewa. Status dan harga belum bisa diubah."
            )

        if status != vehicle["status"] and status not in (
            "Tersedia", "Dalam Perawatan"
        ):
            raise ApiError("Status harus 'Tersedia' atau 'Dalam Perawatan'.")

        with closing(Database().get_connection()) as connection:
            with connection:
                connection.execute(
                    f"UPDATE {table} SET {brand_column} = ?, "
                    f"{model_column} = ?, hargaSewa = ?, status = ? "
                    "WHERE id_kendaraan = ?",
                    (brand, model, price, status, vehicle_id),
                )

    return success(find_vehicle(vehicle_id), "Data kendaraan diperbarui.")


# ==================================
# PELANGGAN
# ==================================

@app.get("/api/customers")
@roles_required("admin")
def list_customers():
    return success(query_all(
        "SELECT nik, nama, no_hp, alamat FROM customer ORDER BY nama"
    ))


# ==================================
# PENYEWAAN
# ==================================

RENTAL_QUERY = """
    SELECT
        r.id_rental, r.nik, c.nama, r.id_kendaraan, r.jenis_kendaraan,
        r.waktu_sewa, r.waktu_jatuh_tempo, r.waktu_pengembalian,
        r.bbm_awal, r.bbm_akhir, r.durasi_sewa, r.total_sewa, r.status,
        d.denda_keterlambatan, d.kerusakan_kendaraan, d.kebersihan,
        d.bbm AS denda_bbm, d.tilang, d.kehilangan_barang, d.total_denda,
        n.catatan AS catatan_sewa,
        p.kondisi, p.kelengkapan, p.catatan AS catatan_kerusakan,
        p.waktu_pengajuan
    FROM rental r
    JOIN customer c ON r.nik = c.nik
    LEFT JOIN denda d ON r.id_rental = d.id_rental
    LEFT JOIN catatan_sewa n ON r.id_rental = n.id_rental
    LEFT JOIN pengajuan_pengembalian p ON r.id_rental = p.id_rental
"""


@app.get("/api/rentals")
@roles_required("customer", "admin")
def list_rentals():
    user = session["user"]
    conditions = []
    params = []

    # Penyewa hanya boleh melihat transaksinya sendiri.
    if user["role"] == "customer":
        conditions.append("r.nik = ?")
        params.append(user["nik"])

    # Filter opsional: ?status=Aktif atau ?status=Selesai
    status = request.args.get("status")

    if status:
        conditions.append("r.status = ? COLLATE NOCASE")
        params.append(status)

    sql = RENTAL_QUERY

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " ORDER BY r.id_rental DESC"

    return success(query_all(sql, params))


@app.post("/api/rentals")
@roles_required("customer", "admin")
def create_rental():
    data = get_body()
    user = session["user"]

    # Penyewa memakai NIK dari sesi; admin wajib mengirim NIK pelanggan.
    if user["role"] == "customer":
        nik = user["nik"]
    else:
        nik = get_text(data, "nik")

    vehicle_id = get_text(data, "id_kendaraan").upper()
    duration = get_number(data, "durasi", integer=True)
    initial_fuel = get_number(data, "bbm_awal")
    unit = data.get("unit", "day")
    note = str(data.get("catatan") or "").strip()[:500]

    if duration > 365:
        raise ApiError("Durasi sewa terlalu panjang (maksimal 365).")

    with write_lock:
        customer = login_controller.customer_controller.get_customer(nik)

        if customer is None:
            raise ApiError("Pelanggan tidak ditemukan.", 404)

        find_vehicle(vehicle_id)
        _, rental_controller = build_controllers()

        rental = rental_controller.rent_vehicle(
            customer, vehicle_id, duration, initial_fuel, unit
        )

        rows = query_all(
            RENTAL_QUERY
            + " WHERE r.id_kendaraan = ? AND r.status = 'Aktif'",
            (rental.vehicle.vehicle_id,),
        )

        if note:
            with closing(Database().get_connection()) as connection:
                with connection:
                    connection.execute(
                        "INSERT OR REPLACE INTO catatan_sewa VALUES (?, ?)",
                        (rows[0]["id_rental"], note),
                    )
            rows[0]["catatan_sewa"] = note

    return success(rows[0], "Penyewaan berhasil.", 201)


@app.post("/api/rentals/<int:rental_id>/return-request")
@roles_required("customer")
def request_return(rental_id):
    data = get_body()
    condition = get_text(data, "kondisi")
    equipment = data.get("kelengkapan", [])
    note = str(data.get("catatan") or "").strip()[:500]

    if condition not in CONDITIONS:
        raise ApiError("Kondisi kendaraan tidak valid.")

    if not isinstance(equipment, list) or any(
        item not in EQUIPMENT for item in equipment
    ):
        raise ApiError("Data kelengkapan tidak valid.")

    with write_lock:
        rows = query_all(
            "SELECT status FROM rental WHERE id_rental = ? AND nik = ?",
            (rental_id, session["user"]["nik"]),
        )

        if not rows:
            raise ApiError("Transaksi tidak ditemukan.", 404)

        if rows[0]["status"] != "Aktif":
            raise ApiError("Transaksi ini sudah selesai.", 409)

        with closing(Database().get_connection()) as connection:
            with connection:
                connection.execute(
                    "INSERT OR REPLACE INTO pengajuan_pengembalian "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        rental_id,
                        condition,
                        ", ".join(equipment),
                        note,
                        datetime.now().isoformat(timespec="seconds"),
                    ),
                )

    return success(message="Pengajuan pengembalian terkirim.", status=201)


@app.post("/api/rentals/<int:rental_id>/return")
@roles_required("admin")
def return_rental(rental_id):
    data = get_body()
    late_hours = get_number(data, "jam_terlambat", default=0)
    final_fuel = get_number(data, "bbm_akhir")
    damage_fee = get_number(data, "biaya_kerusakan", default=0, integer=True)
    ticket_fee = get_number(data, "biaya_tilang", default=0, integer=True)

    if late_hours < 0 or late_hours > 24 * 365:
        raise ApiError("Jam keterlambatan harus antara 0 dan 8760.")

    with write_lock:
        rows = query_all(
            "SELECT id_kendaraan, status FROM rental WHERE id_rental = ?",
            (rental_id,),
        )

        if not rows:
            raise ApiError("Transaksi tidak ditemukan.", 404)

        if rows[0]["status"] != "Aktif":
            raise ApiError("Transaksi ini sudah selesai.", 409)

        _, rental_controller = build_controllers()

        total_payment = rental_controller.return_vehicle(
            rows[0]["id_kendaraan"],
            timedelta(hours=late_hours),
            final_fuel,
            damage_fee,
            ticket_fee,
        )

        result = query_all(
            RENTAL_QUERY + " WHERE r.id_rental = ?", (rental_id,)
        )[0]

    result["total_pembayaran"] = total_payment

    return success(result, "Pengembalian berhasil.")


# ==================================
# DASHBOARD PEMILIK
# ==================================

@app.get("/api/dashboard")
@roles_required("admin")
def dashboard():
    vehicles = get_vehicles()

    # Pendapatan = biaya sewa + denda dari transaksi yang sudah selesai.
    income = query_all("""
        SELECT COALESCE(
            SUM(r.total_sewa + COALESCE(d.total_denda, 0)), 0
        ) AS total
        FROM rental r
        LEFT JOIN denda d ON r.id_rental = d.id_rental
        WHERE r.status = 'Selesai'
    """)[0]["total"]

    return success({
        "total_kendaraan": len(vehicles),
        "kendaraan_disewa": sum(v["status"] == "Disewa" for v in vehicles),
        "total_pendapatan": income,
    })


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
