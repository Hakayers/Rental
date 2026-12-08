// JavaScript RentRide: tampilan, navigasi, dan koneksi ke Flask API (app.py).

const PAGE = location.pathname.split("/").pop() || "index.html";
const app = document.getElementById("app");
let currentUser = null;
let accountDetail = "";

// ==================================
// HELPER
// ==================================

// Template HTML: semua nilai otomatis di-escape, kecuali hasil html`` lain.
class Markup {
    constructor(text) { this.text = text; }
    toString() { return this.text; }
}

function render(value) {
    if (Array.isArray(value)) return value.map(render).join("");
    if (value instanceof Markup) return value.text;
    if (value === null || value === undefined || value === false) return "";
    return String(value).replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
}

const html = (strings, ...values) => new Markup(
    strings.reduce((out, part, i) => out + render(values[i - 1]) + part)
);

const byId = id => document.getElementById(id);
const valueOf = id => byId(id).value.trim();
const money = value => "Rp" + Math.round(value || 0).toLocaleString("id-ID");
const rentalCode = id => "RNT" + String(id).padStart(3, "0");
const formatDate = value => value
    ? new Date(value).toLocaleDateString("id-ID", { day: "2-digit", month: "short", year: "numeric" })
    : "-";
// Tanggal lokal berformat YYYY-MM-DD untuk input date.
const isoDate = date => [
    date.getFullYear(),
    String(date.getMonth() + 1).padStart(2, "0"),
    String(date.getDate()).padStart(2, "0")
].join("-");

async function api(path, method = "GET", body) {
    const options = { method, headers: {} };

    if (body !== undefined) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }

    let result;
    try {
        const response = await fetch("/api" + path, options);
        result = await response.json();
    } catch (error) {
        throw new Error("Tidak bisa terhubung ke server. Pastikan app.py sedang berjalan.");
    }

    if (!result.success) throw new Error(result.message);
    return result.data;
}

function toast(message) {
    const el = byId("toast");
    el.textContent = message;
    el.classList.add("show");
    clearTimeout(el.timer);
    el.timer = setTimeout(() => el.classList.remove("show"), 3500);
}

// Menjalankan aksi saat form dikirim, sekaligus mencegah klik ganda.
function onSubmit(id, action) {
    const form = byId(id);
    if (!form) return;

    form.addEventListener("submit", async event => {
        event.preventDefault();
        const button = form.querySelector('[type="submit"]');
        button.disabled = true;
        try {
            await action(form);
        } catch (error) {
            toast(error.message);
        } finally {
            button.disabled = false;
        }
    });
}

// Pindah ke halaman/tampilan lain sambil membawa pesan notifikasi.
function goWithMessage(url, message) {
    sessionStorage.setItem("rentrideMessage", message);
    const target = new URL(url, location.href);
    if (target.pathname === location.pathname) {
        location.hash = target.hash;
        showPendingMessage();
    } else {
        location.href = url;
    }
}

function showPendingMessage() {
    const message = sessionStorage.getItem("rentrideMessage");
    if (message) {
        sessionStorage.removeItem("rentrideMessage");
        toast(message);
    }
}

// ==================================
// TAMPILAN FORM LOGIN DAN REGISTRASI
// ==================================

function toggleForms(prefix, suffix, role) {
    byId(prefix + "Choice")?.classList.toggle("hidden", Boolean(role));
    byId("customer" + suffix)?.classList.toggle("hidden", role !== "customer");
    byId("owner" + suffix)?.classList.toggle("hidden", role !== "owner");
}

function showLoginForm(role) { toggleForms("login", "Login", role); }
function backToLoginChoice() { toggleForms("login", "Login", null); }
function showRegisterForm(role) { toggleForms("register", "Register", role); }
function backToChoice() { toggleForms("register", "Register", null); }

function setupAuthForms() {
    onSubmit("loginCustomerForm", async () => {
        await api("/login/customer", "POST", {
            nik: valueOf("customerIdentity"),
            no_hp: valueOf("customerPhone")
        });
        goWithMessage("customer.html", "Login berhasil! Selamat datang di RentRide.");
    });

    onSubmit("loginOwnerForm", async () => {
        await api("/login/admin", "POST", {
            username: valueOf("ownerIdentity"),
            password: byId("ownerPassword").value
        });
        goWithMessage("dashboard.html", "Login berhasil! Selamat datang di RentRide.");
    });

    onSubmit("registerCustomerForm", async () => {
        await api("/register/customer", "POST", {
            nik: valueOf("registerNik"),
            nama: valueOf("registerNama"),
            no_hp: valueOf("registerHp"),
            alamat: valueOf("registerAlamat")
        });
        goWithMessage("login.html", "Pendaftaran berhasil! Silakan masuk.");
    });

    onSubmit("registerDashboardForm", async () => {
        if (byId("ownerPassword").value !== byId("ownerConfirm").value) {
            throw new Error("Konfirmasi password tidak sesuai!");
        }
        await api("/register/admin", "POST", {
            nama: valueOf("ownerNama"),
            username: valueOf("ownerIdentity"),
            password: byId("ownerPassword").value
        });
        goWithMessage("login.html", "Pendaftaran rental berhasil! Silakan masuk.");
    });
}

// ==================================
// NAVBAR DAN INFORMASI AKUN
// ==================================

// [halaman, hash, teks, ikon]
const CUSTOMER_MENU = [
    ["customer.html", "", "Beranda"],
    ["vehicle.html", "", "Kendaraan"],
    ["rental.html", "#sewa", "Sewa"],
    ["rental.html", "#riwayat", "Riwayat Penyewaan"],
    ["rental.html", "#pengembalian", "Pengembalian"]
];

const OWNER_MENU = [
    ["dashboard.html", "", "Dashboard", "▦"],
    ["vehicle.html", "", "Data Kendaraan", "🚗"],
    ["dashboard.html", "#penyewa", "Data Penyewa", "👤"],
    ["rental.html", "#penyewaan", "Data Penyewaan", "📋"],
    ["rental.html", "#pengembalian", "Data Pengembalian", "↩️"],
    ["dashboard.html", "#pendapatan", "Pendapatan", "👛"],
    ["dashboard.html", "#pengaturan", "Pengaturan", "⚙️"]
];

const route = () => location.hash.slice(1).split("/");

function isActive(page, hash) {
    if (page !== PAGE) return false;
    let name = route()[0];
    if (PAGE === "rental.html" && !name) {
        name = currentUser?.role === "admin" ? "penyewaan" : "sewa";
    }
    if (name === "proses") name = "pengembalian";
    if (PAGE === "vehicle.html" || PAGE === "customer.html" || PAGE === "index.html") return true;
    return hash.slice(1) === name;
}

function updateNavbar() {
    const navbar = document.querySelector(".navbar");

    if (!currentUser) {
        navbar.className = "navbar";
        navbar.innerHTML = render(html`
            <a href="index.html" class="logo">Rent<span>Ride</span></a>
            <nav>
                <a href="index.html" class="${isActive("index.html", "") ? "active" : ""}">Beranda</a>
                <a href="vehicle.html" class="${isActive("vehicle.html", "") ? "active" : ""}">Kendaraan</a>
            </nav>
            <a href="login.html" class="btn btn-primary">Masuk</a>`);
        return;
    }

    const isOwner = currentUser.role === "admin";
    const roleName = isOwner ? "Pemilik Rental" : "Penyewa";
    const menu = isOwner ? OWNER_MENU : CUSTOMER_MENU;

    navbar.className = "navbar " + (isOwner ? "pemilik" : "penyewa");
    navbar.innerHTML = render(html`
        <div class="navbar-left">
            <button type="button" class="menu-toggle" id="menuToggle" aria-label="Buka menu">☰</button>
            <a href="${menu[0][0]}" class="logo">Rent<span>Ride</span></a>
        </div>
        <nav class="side-nav" id="sideNav">
            ${menu.map(([page, hash, text, icon]) => html`
                <a href="${page + hash}" class="${isActive(page, hash) ? "active" : ""}"
                    ${icon ? html`data-icon="${icon}"` : ""}>${text}</a>`)}
        </nav>
        <div class="nav-right">
            <div class="account">
                <button type="button" class="account-button" id="accountButton"
                    aria-expanded="false" aria-label="Informasi akun: ${roleName}"
                    title="${currentUser.nama} (${roleName})">
                    <span class="account-icon">${isOwner ? "🏢" : "👤"}</span>
                    <span class="account-label">${roleName}</span>
                </button>
                <div class="account-panel hidden" id="accountPanel">
                    <strong>${currentUser.nama}</strong>
                    <span class="badge">${roleName}</span>
                    <p>${accountDetail}</p>
                </div>
            </div>
            <button type="button" class="btn btn-primary" id="logoutButton">Keluar</button>
        </div>`);

    byId("menuToggle").onclick = () => byId("sideNav").classList.toggle("open");
    byId("logoutButton").onclick = logout;
    byId("accountButton").onclick = event => {
        event.stopPropagation();
        const hidden = byId("accountPanel").classList.toggle("hidden");
        byId("accountButton").setAttribute("aria-expanded", String(!hidden));
    };
}

document.addEventListener("click", event => {
    if (!event.target.closest(".account")) byId("accountPanel")?.classList.add("hidden");
});

async function logout() {
    try {
        await api("/logout", "POST");
    } catch (error) {
        toast(error.message);
        return;
    }
    goWithMessage("index.html", "Kamu berhasil keluar dari akun.");
}

// ==================================
// KOMPONEN BERSAMA
// ==================================

const ICONS = { mobil: "🚗", motor: "🛵", truck: "🚚" };
const TYPE_NAMES = { mobil: "Mobil", motor: "Motor", truck: "Truck" };
const statusText = status => status === "Dalam Perawatan" ? "Perawatan" : status;
const statusClass = status =>
    status === "Tersedia" ? "" : status === "Disewa" ? "danger" : "warning";
const vehicleName = v => v ? `${v.merk} ${v.model}` : "-";

function capacityText(v) {
    if (v.jenis_kendaraan === "mobil") return `${v.kapasitas_kursi} kursi`;
    if (v.jenis_kendaraan === "truck") return `${v.kapasitas} ton`;
    return "2 kursi";
}

function page(title, description, content) {
    return html`
        <section class="page container">
            <div class="page-heading">
                <h1>${title}</h1>
                <p>${description}</p>
            </div>
            ${content}
        </section>`;
}

function table(headers, rows, emptyText) {
    if (!rows.length) return html`<div class="empty-state">${emptyText}</div>`;
    return html`
        <div class="table-wrap">
            <table>
                <thead><tr>${headers.map(h => html`<th>${h}</th>`)}</tr></thead>
                <tbody>${rows.map(row => html`<tr>${row.map(cell => html`<td>${cell}</td>`)}</tr>`)}</tbody>
            </table>
        </div>`;
}

const notFound = text => html`<section class="page container"><div class="empty-state">${text}</div></section>`;

function rentalStatus(r) {
    if (r.status === "Selesai") return html`<span class="badge">Selesai</span>`;
    if (r.waktu_pengajuan) return html`<span class="badge warning">Menunggu</span>`;
    return html`<span class="badge danger">Disewa</span>`;
}

// Mengambil transaksi beserta nama kendaraannya.
async function loadRentals() {
    const [rentals, vehicles] = await Promise.all([api("/rentals"), api("/vehicles")]);
    rentals.forEach(r => {
        r.kendaraan = vehicleName(vehicles.find(v => v.id_kendaraan === r.id_kendaraan));
    });
    return rentals;
}

const rentalRows = rentals => rentals.map(r =>
    [rentalCode(r.id_rental), r.nama, r.kendaraan, rentalStatus(r), money(r.total_sewa)]);
const RENTAL_HEADERS = ["Kode", "Penyewa", "Kendaraan", "Status", "Biaya"];

// ==================================
// BERANDA DAN KENDARAAN
// ==================================

function vehicleCard(v) {
    return html`
        <article class="card">
            <div class="vehicle-image">${ICONS[v.jenis_kendaraan]}</div>
            <span class="badge ${statusClass(v.status)}">${statusText(v.status)}</span>
            <h3>${vehicleName(v)}</h3>
            <p class="muted">${TYPE_NAMES[v.jenis_kendaraan]} · ${capacityText(v)}</p>
            <p class="price">${money(v.harga_sewa)} / hari</p>
            ${v.status === "Tersedia"
                ? html`<a class="btn btn-primary" href="vehicle.html#detail/${v.id_kendaraan}">Lihat Detail</a>`
                : html`<button type="button" class="btn btn-primary" disabled>Lihat Detail</button>`}
        </article>`;
}

async function homePage() {
    const vehicles = await api("/vehicles");
    const featured = vehicles.filter(v => v.status === "Tersedia").slice(0, 4);

    app.innerHTML = render(html`
        <section class="hero">
            <div class="container hero-content">
                <div>
                    <span class="badge">Rental kendaraan lebih mudah</span>
                    <h1>Temukan Kendaraan untuk <span>Perjalananmu</span></h1>
                    <p>Sewa kendaraan dengan mudah melalui RentRide. Pilih kendaraan,
                        tentukan tanggal, dan lakukan pemesanan dalam satu tempat.</p>
                    <a href="vehicle.html" class="search-link">Cari Kendaraan</a>
                    ${currentUser ? "" : html`<a href="login.html" class="btn btn-light">Mulai Sekarang</a>`}
                </div>
                <div class="hero-visual">🚘</div>
            </div>
        </section>
        <section class="section container">
            <div class="section-title">
                <h2>Kendaraan Pilihan</h2>
                <p>Beberapa kendaraan yang tersedia untuk disewa.</p>
            </div>
            <div class="grid">
                ${featured.length ? featured.map(vehicleCard)
                    : html`<div class="empty-state">Belum ada kendaraan tersedia.</div>`}
            </div>
        </section>`);
}

async function vehicleListPage() {
    const vehicles = await api("/vehicles");

    app.innerHTML = render(page("Daftar Kendaraan", "Pilih kendaraan sesuai kebutuhan perjalananmu.", html`
        <div class="toolbar">
            <input id="searchVehicle" placeholder="Cari nama kendaraan..." aria-label="Cari kendaraan">
            <select id="filterType" aria-label="Jenis kendaraan">
                <option value="">Semua Jenis</option>
                <option value="mobil">Mobil</option>
                <option value="motor">Motor</option>
                <option value="truck">Truck</option>
            </select>
        </div>
        <div class="grid" id="vehicleGrid"></div>`));

    const filter = () => {
        const search = byId("searchVehicle").value.toLowerCase();
        const type = byId("filterType").value;
        const found = vehicles.filter(v =>
            vehicleName(v).toLowerCase().includes(search) &&
            (!type || v.jenis_kendaraan === type));
        byId("vehicleGrid").innerHTML = render(found.length
            ? found.map(vehicleCard)
            : html`<div class="empty-state">Kendaraan tidak ditemukan.</div>`);
    };

    byId("searchVehicle").addEventListener("input", filter);
    byId("filterType").addEventListener("change", filter);
    filter();
}

async function detailPage(id) {
    const v = (await api("/vehicles")).find(item => item.id_kendaraan === id);
    if (!v) { app.innerHTML = render(notFound("Kendaraan tidak ditemukan.")); return; }

    app.innerHTML = render(html`
        <section class="page container">
            <div class="card">
                <div class="vehicle-image">${ICONS[v.jenis_kendaraan]}</div>
                <h1>${vehicleName(v)}</h1>
                <p class="muted">${TYPE_NAMES[v.jenis_kendaraan]} · ${capacityText(v)} · ${v.jenis_bbm} · ${v.plat}</p>
                <p class="price">${money(v.harga_sewa)} / hari</p>
                <p>Status: <span class="badge ${statusClass(v.status)}">${statusText(v.status)}</span></p>
                <p>Kendaraan dalam kondisi sesuai informasi yang diberikan pemilik rental.</p>
                ${v.status !== "Tersedia"
                    ? html`<button type="button" class="btn btn-primary" disabled>Sewa Kendaraan</button>`
                    : html`<a class="btn btn-primary" href="${currentUser
                        ? "rental.html#sewa/" + v.id_kendaraan : "login.html"}">Sewa Kendaraan</a>`}
            </div>
        </section>`);
}

// ==================================
// DATA KENDARAAN (PEMILIK)
// ==================================

async function ownerVehiclesPage() {
    const vehicles = await api("/vehicles");

    app.innerHTML = render(page("Data Kendaraan", "Kelola kendaraan yang dimiliki.", html`
        <div class="page-actions">
            <a href="vehicle.html#tambah" class="btn btn-primary">+ Tambah Kendaraan</a>
        </div>
        <div class="grid">
            ${vehicles.length ? vehicles.map(v => html`
                <div class="vehicle-card">
                    <div class="vehicle-info">
                        <h3>${vehicleName(v)}</h3>
                        <p class="muted">${v.id_kendaraan} · ${v.plat}</p>
                        <p>Status: <strong>${statusText(v.status)}</strong></p>
                    </div>
                    <a class="btn btn-primary" href="vehicle.html#ubah/${v.id_kendaraan}">Ubah</a>
                </div>`)
            : html`<div class="empty-state">Belum ada kendaraan.</div>`}
        </div>`));
}

function inputGroup(label, id, type, value = "", extra = "") {
    return html`
        <div class="form-group" id="${id}Group">
            <label for="${id}">${label}</label>
            <input type="${type}" id="${id}" value="${value}" ${new Markup(extra)}>
        </div>`;
}

async function addVehiclePage() {
    const fuels = await api("/bbm");

    app.innerHTML = render(html`
        <section class="page container">
            <form class="form-card" id="addVehicleForm">
                <h2>Tambah Kendaraan</h2>
                <div class="form-group">
                    <label for="jenisKendaraan">Jenis Kendaraan</label>
                    <select id="jenisKendaraan" required>
                        <option value="mobil">Mobil</option>
                        <option value="motor">Motor</option>
                        <option value="truck">Truck</option>
                    </select>
                </div>
                ${inputGroup("ID Kendaraan", "idKendaraan", "text", "", "required")}
                ${inputGroup("Nomor Plat", "plat", "text", "", 'required placeholder="Contoh: E 1234 AB"')}
                ${inputGroup("Merk", "merk", "text", "", 'required placeholder="Contoh: Toyota"')}
                ${inputGroup("Model", "model", "text", "", 'required placeholder="Contoh: Avanza"')}
                ${inputGroup("Kapasitas Tangki (Liter)", "kapasitasTangki", "number", "", 'required min="0.1" step="any"')}
                <div class="form-group">
                    <label for="idBbm">Jenis Bahan Bakar</label>
                    <select id="idBbm" required>
                        <option value="">Pilih jenis bahan bakar</option>
                        ${fuels.map(f => html`<option value="${f.id_bbm}">${f.jenis_bbm}</option>`)}
                    </select>
                </div>
                ${inputGroup("Jumlah Kursi", "kapasitasKursi", "number", "", 'min="1" step="1"')}
                ${inputGroup("Kapasitas Truck (Ton)", "kapasitas", "number", "", 'min="0.1" step="any"')}
                ${inputGroup("Harga Sewa per Hari", "hargaSewa", "number", "", 'required min="1" step="1"')}
                <button type="submit" class="btn btn-primary">Simpan Kendaraan</button>
                <a href="vehicle.html#" class="btn btn-secondary">Batal</a>
            </form>
        </section>`);

    const type = byId("jenisKendaraan");
    const prefixes = { mobil: "MBL", motor: "MTR", truck: "TRK" };
    const updateFields = () => {
        const isCar = type.value === "mobil";
        const isTruck = type.value === "truck";
        byId("kapasitasKursiGroup").classList.toggle("hidden", !isCar);
        byId("kapasitasGroup").classList.toggle("hidden", !isTruck);
        byId("kapasitasKursi").required = isCar;
        byId("kapasitas").required = isTruck;
        byId("idKendaraan").placeholder = `Contoh: ${prefixes[type.value]}10`;
    };
    type.addEventListener("change", updateFields);
    updateFields();

    onSubmit("addVehicleForm", async () => {
        await api("/vehicles", "POST", {
            jenis_kendaraan: type.value,
            id_kendaraan: valueOf("idKendaraan"),
            plat: valueOf("plat"),
            merk: valueOf("merk"),
            model: valueOf("model"),
            kapasitas_tangki: valueOf("kapasitasTangki"),
            id_bbm: valueOf("idBbm"),
            kapasitas_kursi: valueOf("kapasitasKursi"),
            kapasitas: valueOf("kapasitas"),
            harga_sewa: valueOf("hargaSewa")
        });
        goWithMessage("vehicle.html#", "Kendaraan berhasil ditambahkan.");
    });
}

async function editVehiclePage(id) {
    const [vehicles, rentals] = await Promise.all([api("/vehicles"), api("/rentals?status=Aktif")]);
    const v = vehicles.find(item => item.id_kendaraan === id);
    if (!v) { app.innerHTML = render(notFound("Kendaraan tidak ditemukan.")); return; }

    const rented = rentals.some(r => r.id_kendaraan === id);
    const statuses = ["Tersedia", "Dalam Perawatan"];
    if (v.status === "Disewa") statuses.unshift("Disewa");

    app.innerHTML = render(html`
        <section class="page container">
            <form class="form-card" id="editVehicleForm">
                <h2>Ubah Kendaraan</h2>
                <p class="muted">Perbarui informasi dan status kendaraan rental kamu.</p>
                ${inputGroup("Merk", "editMerk", "text", v.merk, "required")}
                ${inputGroup("Model", "editModel", "text", v.model, "required")}
                ${inputGroup("Jenis Kendaraan", "editJenis", "text", TYPE_NAMES[v.jenis_kendaraan], "readonly")}
                ${inputGroup("Harga Sewa per Hari", "editHarga", "number", v.harga_sewa,
                    'required min="1" step="1"' + (rented ? " readonly" : ""))}
                <div class="form-group">
                    <label for="editStatus">Status Kendaraan</label>
                    <select id="editStatus" ${rented ? "disabled" : ""}>
                        ${statuses.map(s => html`
                            <option value="${s}" ${s === v.status ? "selected" : ""}>${statusText(s)}</option>`)}
                    </select>
                </div>
                ${rented ? html`<p class="muted">Kendaraan sedang disewa, jadi harga dan status belum bisa diubah.</p>` : ""}
                <div class="form-actions">
                    <a href="vehicle.html#" class="btn btn-secondary">Batal</a>
                    <button type="submit" class="btn btn-primary">Simpan Perubahan</button>
                </div>
            </form>
        </section>`);

    onSubmit("editVehicleForm", async () => {
        await api("/vehicles/" + encodeURIComponent(id), "PUT", {
            merk: valueOf("editMerk"),
            model: valueOf("editModel"),
            harga_sewa: valueOf("editHarga"),
            status: byId("editStatus").value
        });
        goWithMessage("vehicle.html#", "Data kendaraan berhasil diperbarui!");
    });
}

// ==================================
// SEWA, RIWAYAT, PENGEMBALIAN (PENYEWA)
// ==================================

async function rentalFormPage(preferred) {
    const vehicles = await api("/vehicles?status=Tersedia");
    const today = new Date();
    const tomorrow = new Date(today.getFullYear(), today.getMonth(), today.getDate() + 1);

    app.innerHTML = render(html`
        <section class="page container">
            <form class="form-card" id="rentalForm">
                <h2>Form Penyewaan</h2>
                <p class="muted">Penyewaan dimulai pada hari pengajuan.</p>
                <div class="form-group">
                    <label for="vehicleId">Kendaraan</label>
                    <select id="vehicleId" required>
                        <option value="">Pilih Kendaraan</option>
                        ${vehicles.map(v => html`
                            <option value="${v.id_kendaraan}" ${v.id_kendaraan === preferred ? "selected" : ""}>
                                ${vehicleName(v)} (${v.id_kendaraan}) - ${money(v.harga_sewa)} / hari
                            </option>`)}
                    </select>
                </div>
                ${inputGroup("Nama Penyewa", "namaPenyewa", "text", currentUser.nama, "readonly")}
                ${inputGroup("Nomor Telepon", "teleponPenyewa", "tel", currentUser.no_hp, "readonly")}
                ${inputGroup("Tanggal Pengambilan", "tanggalMulai", "date", isoDate(today), "readonly")}
                ${inputGroup("Tanggal Pengembalian", "tanggalSelesai", "date", "",
                    `required min="${isoDate(tomorrow)}"`)}
                ${inputGroup("BBM Awal (Liter)", "bbmAwal", "number", "", 'required min="0" step="any"')}
                <div class="form-group">
                    <label for="catatan">Catatan Tambahan</label>
                    <textarea id="catatan" maxlength="500" placeholder="Masukkan catatan jika ada"></textarea>
                </div>
                <p class="estimate" id="estimate"></p>
                <button type="submit" class="btn btn-primary">Ajukan Penyewaan</button>
            </form>
        </section>`);

    const selected = () => vehicles.find(v => v.id_kendaraan === byId("vehicleId").value);
    const days = () => Math.round(
        (new Date(byId("tanggalSelesai").value) - new Date(byId("tanggalMulai").value)) / 86400000);

    const update = () => {
        const v = selected();
        const total = v && days() > 0 ? v.harga_sewa * days() : 0;
        byId("estimate").textContent = "Estimasi biaya sewa: " + money(total);
        if (v) byId("bbmAwal").max = v.kapasitas_tangki;
    };
    byId("rentalForm").addEventListener("input", update);
    update();

    onSubmit("rentalForm", async () => {
        await api("/rentals", "POST", {
            id_kendaraan: valueOf("vehicleId"),
            durasi: days(),
            unit: "day",
            bbm_awal: valueOf("bbmAwal"),
            catatan: valueOf("catatan")
        });
        goWithMessage("rental.html#riwayat", "Penyewaan berhasil dibuat.");
    });
}

async function historyPage() {
    const rentals = await loadRentals();

    app.innerHTML = render(page("Riwayat Penyewaan", "Daftar transaksi penyewaan kendaraan.", html`
        ${table(["Kode", "Kendaraan", "Tanggal Sewa", "Jatuh Tempo", "Status", "Biaya", "Denda"],
            rentals.map(r => [rentalCode(r.id_rental), r.kendaraan, formatDate(r.waktu_sewa),
                formatDate(r.waktu_jatuh_tempo), rentalStatus(r), money(r.total_sewa),
                r.total_denda === null ? "-" : money(r.total_denda)]),
            "Belum ada riwayat penyewaan.")}
        <br>
        <a class="btn btn-primary" href="rental.html#pengembalian">Form Pengembalian</a>`));
}

const EQUIPMENT = ["STNK", "Kunci kendaraan", "Helm (untuk motor)",
    "Ban cadangan (untuk mobil)", "Peralatan kendaraan"];

async function returnRequestPage() {
    const active = (await loadRentals()).filter(r => r.status === "Aktif");

    if (!active.length) {
        app.innerHTML = render(notFound("Tidak ada kendaraan yang sedang kamu sewa."));
        return;
    }

    app.innerHTML = render(html`
        <section class="page container">
            <form class="form-card" id="returnRequestForm">
                <h2>Form Pengembalian Kendaraan</h2>
                <p class="muted">Lengkapi kondisi kendaraan saat dikembalikan.</p>
                <div class="form-group">
                    <label for="kodeSewa">Kode Penyewaan</label>
                    <select id="kodeSewa" required>
                        ${active.map(r => html`<option value="${r.id_rental}">
                            ${rentalCode(r.id_rental)} - ${r.kendaraan}${r.waktu_pengajuan ? " (sudah diajukan)" : ""}
                        </option>`)}
                    </select>
                </div>
                <div class="form-group">
                    <label for="kondisi">Kondisi Kendaraan</label>
                    <select id="kondisi" required>
                        <option value="">Pilih kondisi</option>
                        <option>Baik</option>
                        <option>Rusak Ringan</option>
                        <option>Rusak Berat</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Kelengkapan Kendaraan</label>
                    <div class="checkbox-list">
                        ${EQUIPMENT.map(item => html`
                            <label><input type="checkbox" name="kelengkapan" value="${item}"> ${item}</label>`)}
                    </div>
                </div>
                <div class="form-group">
                    <label for="catatanKerusakan">Catatan Kerusakan</label>
                    <textarea id="catatanKerusakan" maxlength="500"
                        placeholder="Jelaskan jika terdapat kerusakan"></textarea>
                </div>
                <button type="submit" class="btn btn-primary">Kirim Pengembalian</button>
            </form>
        </section>`);

    onSubmit("returnRequestForm", async () => {
        await api(`/rentals/${byId("kodeSewa").value}/return-request`, "POST", {
            kondisi: byId("kondisi").value,
            kelengkapan: [...document.querySelectorAll('[name="kelengkapan"]:checked')].map(i => i.value),
            catatan: valueOf("catatanKerusakan")
        });
        goWithMessage("rental.html#riwayat", "Pengembalian diajukan. Menunggu diproses pemilik rental.");
    });
}

// ==================================
// HALAMAN PEMILIK
// ==================================

async function dashboardPage() {
    const [vehicles, rentals] = await Promise.all([api("/vehicles"), loadRentals()]);
    const count = status => vehicles.filter(v => v.status === status).length;
    const stat = (label, value) => html`<div class="stat-card">${label}<strong>${value}</strong></div>`;

    app.innerHTML = render(page("Dashboard Pemilik Rental", "Ringkasan aktivitas rental kendaraan.", html`
        <div class="stats wide-stats">
            ${stat("Total Kendaraan", vehicles.length)}
            ${stat("Tersedia", count("Tersedia"))}
            ${stat("Sedang Disewa", count("Disewa"))}
            ${stat("Dalam Perawatan", count("Dalam Perawatan"))}
        </div>
        <h2 class="table-title">Transaksi Terbaru</h2>
        ${table(RENTAL_HEADERS, rentalRows(rentals.slice(0, 5)), "Belum ada transaksi.")}
        <br>
        <a href="vehicle.html" class="btn btn-primary">Kelola Kendaraan</a>`));
}

async function customersPage() {
    const customers = await api("/customers");

    app.innerHTML = render(page("Data Penyewa", "Daftar penyewa yang terdaftar.",
        table(["Nama", "NIK", "Telepon", "Alamat"],
            customers.map(c => [c.nama, c.nik, c.no_hp, c.alamat]),
            "Belum ada penyewa.")));
}

async function ownerRentalsPage() {
    const rentals = await loadRentals();

    app.innerHTML = render(page("Data Penyewaan", "Daftar transaksi penyewaan.",
        table(["Kode", "Penyewa", "Kendaraan", "Tanggal Sewa", "Jatuh Tempo", "Status", "Biaya", "Catatan"],
            rentals.map(r => [rentalCode(r.id_rental), r.nama, r.kendaraan, formatDate(r.waktu_sewa),
                formatDate(r.waktu_jatuh_tempo), rentalStatus(r), money(r.total_sewa), r.catatan_sewa || "-"]),
            "Belum ada transaksi.")));
}

async function ownerReturnsPage() {
    const rentals = await loadRentals();
    const active = rentals.filter(r => r.status === "Aktif");
    const done = rentals.filter(r => r.status === "Selesai");
    const condition = r => r.kondisi || (r.kerusakan_kendaraan > 0 ? "Ada kerusakan" : "Baik");

    app.innerHTML = render(page("Data Pengembalian", "Catatan pengembalian kendaraan.", html`
        <h2 class="table-title">Belum Dikembalikan</h2>
        ${table(["Kode", "Penyewa", "Kendaraan", "Kondisi", "Status", "Aksi"],
            active.map(r => [rentalCode(r.id_rental), r.nama, r.kendaraan, r.kondisi || "-", rentalStatus(r),
                html`<a class="btn btn-primary" href="rental.html#proses/${r.id_rental}">Proses</a>`]),
            "Tidak ada kendaraan yang sedang disewa.")}
        <h2 class="table-title">Sudah Dikembalikan</h2>
        ${table(["Kode", "Kendaraan", "Kondisi", "Status", "Denda"],
            done.map(r => [rentalCode(r.id_rental), r.kendaraan, condition(r),
                html`<span class="badge">Diterima</span>`, money(r.total_denda)]),
            "Belum ada pengembalian.")}`));
}

async function processReturnPage(id) {
    const r = (await loadRentals()).find(item => String(item.id_rental) === id && item.status === "Aktif");
    if (!r) { app.innerHTML = render(notFound("Transaksi aktif tidak ditemukan.")); return; }

    // Saran jam keterlambatan dihitung dari waktu jatuh tempo.
    const late = Math.max(0, Math.ceil((Date.now() - new Date(r.waktu_jatuh_tempo)) / 3600000));

    app.innerHTML = render(html`
        <section class="page container">
            <form class="form-card" id="returnForm">
                <h2>Proses Pengembalian ${rentalCode(r.id_rental)}</h2>
                <p class="muted">${r.nama} · ${r.kendaraan} · BBM awal ${r.bbm_awal} L</p>
                ${r.waktu_pengajuan ? html`<p class="muted">
                    Laporan penyewa: ${r.kondisi}. Kelengkapan: ${r.kelengkapan || "-"}.
                    Catatan: ${r.catatan_kerusakan || "-"}</p>` : ""}
                ${inputGroup("BBM Akhir (Liter)", "bbmAkhir", "number", "", 'required min="0" step="any"')}
                ${inputGroup("Jam Keterlambatan", "jamTerlambat", "number", late, 'required min="0" step="any"')}
                ${inputGroup("Biaya Kerusakan (Rp)", "biayaKerusakan", "number", 0, 'required min="0" step="1"')}
                ${inputGroup("Biaya Tilang (Rp)", "biayaTilang", "number", 0, 'required min="0" step="1"')}
                <button type="submit" class="btn btn-primary">Proses Pengembalian</button>
                <a href="rental.html#pengembalian" class="btn btn-secondary">Batal</a>
            </form>
        </section>`);

    onSubmit("returnForm", async () => {
        const result = await api(`/rentals/${r.id_rental}/return`, "POST", {
            bbm_akhir: valueOf("bbmAkhir"),
            jam_terlambat: valueOf("jamTerlambat"),
            biaya_kerusakan: valueOf("biayaKerusakan"),
            biaya_tilang: valueOf("biayaTilang")
        });
        goWithMessage("rental.html#pengembalian",
            `Pengembalian berhasil. Denda ${money(result.total_denda)}, total ${money(result.total_pembayaran)}.`);
    });
}

async function incomePage() {
    const done = (await loadRentals()).filter(r => r.status === "Selesai");
    const total = r => r.total_sewa + (r.total_denda || 0);

    app.innerHTML = render(page("Pendapatan", "Ringkasan pendapatan rental.", html`
        <div class="stats">
            <div class="stat-card">Total Pendapatan<strong>${money(done.reduce((sum, r) => sum + total(r), 0))}</strong></div>
            <div class="stat-card">Transaksi Selesai<strong>${done.length}</strong></div>
        </div>
        ${table(["Tanggal", "Keterangan", "Jumlah"],
            done.map(r => [formatDate(r.waktu_pengembalian),
                `${rentalCode(r.id_rental)} - ${r.kendaraan} (${r.nama})`, money(total(r))]),
            "Belum ada pendapatan.")}`));
}

function settingsPage() {
    app.innerHTML = render(html`
        <section class="page container">
            <form class="form-card" id="settingsForm">
                <h2>Pengaturan Akun</h2>
                ${inputGroup("Nama Pemilik", "setNama", "text", currentUser.nama, "required")}
                ${inputGroup("Username", "setUsername", "text", currentUser.username, "required")}
                ${inputGroup("Password Lama", "setPasswordLama", "password", "", 'required autocomplete="current-password"')}
                ${inputGroup("Password Baru (opsional)", "setPasswordBaru", "password", "", 'minlength="8" autocomplete="new-password"')}
                <button type="submit" class="btn btn-primary">Simpan Perubahan</button>
            </form>
        </section>`);

    onSubmit("settingsForm", async () => {
        await api("/account", "PUT", {
            nama: valueOf("setNama"),
            username: valueOf("setUsername"),
            password_lama: byId("setPasswordLama").value,
            password_baru: byId("setPasswordBaru").value
        });
        await loadUser();
        updateNavbar();
        settingsPage();
        toast("Pengaturan berhasil disimpan.");
    });
}

// ==================================
// ROUTER
// ==================================

function pageHandler() {
    const [name, id] = route();
    const isOwner = currentUser?.role === "admin";

    switch (PAGE) {
        case "index.html":
        case "customer.html":
            return homePage;
        case "vehicle.html":
            if (isOwner) {
                if (name === "tambah") return addVehiclePage;
                if (name === "ubah") return () => editVehiclePage(id);
                return ownerVehiclesPage;
            }
            return name === "detail" ? () => detailPage(id) : vehicleListPage;
        case "rental.html":
            if (isOwner) {
                if (name === "pengembalian") return ownerReturnsPage;
                if (name === "proses") return () => processReturnPage(id);
                return ownerRentalsPage;
            }
            if (name === "riwayat") return historyPage;
            if (name === "pengembalian") return returnRequestPage;
            return () => rentalFormPage(id);
        case "dashboard.html":
            if (name === "penyewa") return customersPage;
            if (name === "pendapatan") return incomePage;
            if (name === "pengaturan") return settingsPage;
            return dashboardPage;
        default:
            return null; // login.html dan register.html sudah berisi HTML
    }
}

async function showPage() {
    updateNavbar();
    const handler = pageHandler();
    if (!app || !handler) return;

    try {
        await handler();
        window.scrollTo(0, 0);
    } catch (error) {
        app.innerHTML = render(notFound(error.message));
    }
}

async function loadUser() {
    try {
        currentUser = await api("/me");
        accountDetail = currentUser.role === "admin"
            ? `Username: ${currentUser.username}`
            : `NIK: ${currentUser.nik} · Telp: ${currentUser.no_hp}`;
    } catch (error) {
        currentUser = null; // Belum login.
    }
}

document.addEventListener("DOMContentLoaded", async () => {
    setupAuthForms();
    await loadUser();
    window.addEventListener("hashchange", showPage);
    await showPage();
    showPendingMessage();
});
