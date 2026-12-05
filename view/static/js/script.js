const app = document.getElementById("app");

let currentUser = JSON.parse(
  sessionStorage.getItem("rentrideUser") || "null"
);

const vehicles = [
  { id: 1, name: "Toyota Avanza", type: "Mobil", price: 350000, status: "Tersedia", icon: "🚙", seats: 7 },
  { id: 2, name: "Honda Brio", type: "Mobil", price: 300000, status: "Disewa", icon: "🚗", seats: 5 },
  { id: 3, name: "Honda Vario", type: "Motor", price: 80000, status: "Tersedia", icon: "🛵", seats: 2 },
  { id: 4, name: "Yamaha NMAX", type: "Motor", price: 120000, status: "Perawatan", icon: "🏍️", seats: 2 },
  { id: 5, name: "Mitsubishi Xpander", type: "Mobil", price: 400000, status: "Tersedia", icon: "🚙", seats: 7 },
  { id: 6, name: "Toyota Innova", type: "Mobil", price: 500000, status: "Disewa", icon: "🚐", seats: 7 }
];

const rentalRecords = [
  ["RNT001", "Andi Saputra", "Toyota Avanza", "Disewa", "Rp350.000"],
  ["RNT002", "Budi Santoso", "Honda Brio", "Selesai", "Rp300.000"],
  ["RNT003", "Citra Amelia", "Honda Vario", "Menunggu", "Rp80.000"]
];

// Penyewaan baru disimpan di browser, lengkap dengan nomor telepon akunnya
function savedRentals() {
  try {
    return JSON.parse(localStorage.getItem("rentrideRentals") || "[]");
  } catch (e) {
    return [];
  }
}

// Semua transaksi (untuk pemilik)
function allRentals() {
  return rentalRecords.concat(savedRentals().map(item => item.row));
}

// Hanya transaksi milik akun penyewa yang sedang login
function myRentals() {
  if (!currentUser || !currentUser.phone) return [];
  return savedRentals()
    .filter(item => item.phone === currentUser.phone)
    .map(item => item.row);
}

// Samakan format nomor: +62812..., 62812..., dan 0812... dianggap sama
function normalizePhone(value) {
  return value.replace(/\D/g, "").replace(/^62/, "0");
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
}

function submitRental(event, id) {
  event.preventDefault();

  if (!currentUser || currentUser.role !== "penyewa") {
    toast("Silakan masuk sebagai penyewa terlebih dahulu.");
    go("pilih-peran");
    return;
  }

  if (!currentUser.phone) {
    toast("Silakan keluar lalu masuk kembali.");
    return;
  }

  const v = vehicles.find(item => item.id === Number(id));
  const form = event.target;
  const name = form.querySelector('input[type="text"]').value.trim();
  const [start, end] = form.querySelectorAll('input[type="date"]');
  const days = (new Date(end.value) - new Date(start.value)) / 86400000;

  if (days < 0) {
    toast("Tanggal pengembalian tidak boleh sebelum tanggal pengambilan!");
    return;
  }

  const rentals = savedRentals();
  const number = rentalRecords.length + rentals.length + 1;

  rentals.push({
    phone: currentUser.phone,
    row: [
      "RNT" + String(number).padStart(3, "0"),
      escapeHtml(name),
      escapeHtml(v.name),
      "Menunggu",
      money(v.price * Math.max(1, days))
    ]
  });

  try {
    localStorage.setItem("rentrideRentals", JSON.stringify(rentals));
  } catch (e) {
    toast("Penyewaan gagal disimpan di browser ini.");
    return;
  }

  toast("Pemesanan berhasil dibuat (demo).");
  go("riwayat");
}

function money(value) {
  return "Rp" + value.toLocaleString("id-ID");
}

function toast(message) {
  const el = document.getElementById("toast");
  el.textContent = message;
  el.classList.add("show");
  setTimeout(() => el.classList.remove("show"), 2500);
}

function go(path) {
  location.hash = path;
}


function updateNavbar() {
  const navbar = document.querySelector(".navbar");

  if (!currentUser) {
    navbar.innerHTML = `
      <a href="#home" class="logo">Rent<span>Ride</span></a>

      <nav>
        <a href="#home">Beranda</a>
        <a href="#kendaraan">Kendaraan</a>
      </nav>

      <a href="#pilih-peran" class="btn btn-primary">Masuk</a>
    `;
    return;
  }

  const isOwner = currentUser.role === "pemilik";

  const menuItems = isOwner
    ? `
        <a href="#dashboard">Dashboard</a>
        <a href="#data-kendaraan">Data Kendaraan</a>
        <a href="#data-penyewa">Data Penyewa</a>
        <a href="#data-penyewaan">Data Penyewaan</a>
        <a href="#data-pengembalian">Data Pengembalian</a>
        <a href="#pendapatan">Pendapatan</a>
        <a href="#pengaturan">Pengaturan</a>
      `
    : `
        <a href="#home">Beranda</a>
        <a href="#kendaraan">Kendaraan</a>
        <a href="#riwayat">Riwayat Penyewaan</a>
        <a href="#pengembalian">Pengembalian</a>
      `;

  navbar.innerHTML = `
    <div class="navbar-left">
      <button class="menu-toggle"
        onclick="toggleMenu()"
        aria-label="Buka menu">
        ☰
      </button>

      <a href="${isOwner ? '#dashboard' : '#home'}"
        class="logo">
        Rent<span>Ride</span>
      </a>
    </div>

    <nav class="side-nav" id="sideNav">
      ${menuItems}
    </nav>

    <button class="btn btn-primary" onclick="logout()">
      Keluar
    </button>
  `;
}


function toggleMenu() {
  const menu = document.getElementById("sideNav");

  if (menu) {
    menu.classList.toggle("open");
  }
}



function vehicleCard(vehicle) {
  const statusClass =
    vehicle.status === "Tersedia" ? "" :
    vehicle.status === "Disewa" ? "danger" : "warning";

  return `
    <article class="card">
      <div class="vehicle-image">${vehicle.icon}</div>
      <span class="badge ${statusClass}">${vehicle.status}</span>
      <h3>${vehicle.name}</h3>
      <p class="muted">${vehicle.type} · ${vehicle.seats} kursi</p>
      <p class="price">${money(vehicle.price)} / hari</p>
      <button class="btn btn-primary"
        onclick="go('detail/${vehicle.id}')"
        ${vehicle.status !== "Tersedia" ? "disabled" : ""}>
        Lihat Detail
      </button>
    </article>`;
}

function homePage() {
  return `
    <section class="hero">
      <div class="container hero-content">
        <div>
          <span class="badge">Rental kendaraan lebih mudah</span>
          <h1>Temukan Kendaraan untuk <span>Perjalananmu</span></h1>
          <p>
            Sewa kendaraan dengan mudah melalui RentRide.
            Pilih kendaraan, tentukan tanggal, dan lakukan pemesanan
            dalam satu tempat.
          </p>
          <a href="#kendaraan" class="btn btn-primary">Cari Kendaraan</a>
          ${currentUser ? "" : '<a href="#pilih-peran" class="btn btn-light">Mulai Sekarang</a>'}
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
        ${vehicles.slice(0, 3).map(vehicleCard).join("")}
      </div>
    </section>`;
}


function chooseRolePage() {
  return `
    <section class="page container">
      <div class="page-heading" style="text-align:center">
        <h1>Masuk ke RentRide</h1>
        <p>Silakan pilih jenis akun untuk melanjutkan.</p>
      </div>

      <div class="grid">
        <div class="card" style="text-align:center">
          <div class="vehicle-image">🙋</div>
          <h2>Penyewa</h2>
          <p class="muted">
            Masuk untuk mencari kendaraan, melakukan penyewaan,
            dan melihat riwayat transaksi.
          </p>
          <br>
          <a class="btn btn-primary" href="#login">
            Masuk sebagai Penyewa
          </a>
        </div>

        <div class="card" style="text-align:center">
          <div class="vehicle-image">🏢</div>
          <h2>Pemilik Rental</h2>
          <p class="muted">
            Masuk untuk mengelola kendaraan, data penyewa,
            transaksi, dan pendapatan rental.
          </p>
          <br>
          <a class="btn btn-primary" href="#login-pemilik">
            Masuk sebagai Pemilik
          </a>
        </div>
      </div>
    </section>`;
}



function loginPage(owner = false) {
  return `
    <section class="page container">
      <form class="form-card" onsubmit="login(event, ${owner})">

        <div style="text-align:center; margin-bottom:25px">
          <h2 style="font-size:28px; color:#2457d6">
            RentRide
          </h2>

          <h2 style="margin-top:15px">
            ${owner ? "Kelola rental lebih mudah." : "Selamat Datang Kembali!"}
          </h2>

          <p class="muted">
            ${owner
              ? "Masuk ke dashboard pemilik rental untuk mengelola kendaraan dan transaksi."
              : "Silakan masuk untuk melanjutkan penyewaan kendaraan."}
          </p>
        </div>

        <p style="font-size:14px; margin-bottom:15px">
          ${owner
            ? "Masukkan akun pemilik rental kamu."
            : "Silakan masuk menggunakan akun yang sudah terdaftar."}
        </p>

        <div class="form-group">
          <label>
            ${owner ? "Nomor Telepon / Email" : "Nomor Telepon"}
          </label>

          <input
            type="text"
            required
            placeholder="${owner
              ? "Masukkan nomor telepon atau email"
              : "Masukkan nomor telepon"}"
          >
        </div>

        <div class="form-group">
          <label>Password</label>
          <input
            type="password"
            required
            placeholder="Masukkan password"
          >
        </div>

        <div style="display:flex; justify-content:space-between;
                    align-items:center; margin-bottom:20px;
                    font-size:13px">

          <label style="display:flex; align-items:center; gap:7px">
            <input type="checkbox" style="width:auto">
            Ingat Saya
          </label>

          <a href="#lupa-password" class="action-link">
            Lupa Password?
          </a>
        </div>

        <button type="submit" class="btn btn-primary">
          MASUK
        </button>

        <p style="text-align:center; margin-top:20px; font-size:13px">
          ${owner
            ? `Belum punya akun rental?
               <a href="#daftar-rental" class="action-link">Daftar Akun Rental</a>`
            : `Belum punya akun?
               <a href="#register" class="action-link">Daftar Sekarang</a>`}
        </p>

        <p class="muted" style="text-align:center; margin-top:30px; font-size:11px">
          VEHICLE RENTAL MANAGEMENT
        </p>

        <p class="muted" style="text-align:center; font-size:11px">
          © 2026 RentRide. All Rights Reserved.
        </p>

      </form>
    </section>`;
}



function registerPage() {
  return `
    <section class="page container">
      <form class="form-card register-card"
        onsubmit="registerAccount(event)">

        <div class="register-heading">
          <h2>Rent<span>Ride</span></h2>
          <h1>Buat Akun Baru</h1>
          <p class="muted">
            Daftarkan diri untuk mulai menyewa kendaraan.
          </p>
        </div>

        <div class="register-divider"></div>

        <h3 class="form-section-title">Informasi Pribadi</h3>

        <div class="form-group">
          <label>Nama Lengkap</label>
          <input
            type="text"
            id="registerName"
            placeholder="Masukkan nama lengkap"
            required
          >
        </div>

        <div class="form-group">
          <label>Nomor Telepon</label>
          <input
            type="tel"
            id="registerPhone"
            placeholder="Masukkan nomor telepon aktif"
            required
          >
        </div>

        <div class="form-group">
          <label>Email</label>
          <input
            type="email"
            id="registerEmail"
            placeholder="Masukkan alamat email"
            required
          >
        </div>

        <div class="register-divider"></div>

        <h3 class="form-section-title">Informasi Akun</h3>

        <div class="form-group">
          <label>Password</label>
          <input
            type="password"
            id="registerPassword"
            placeholder="Buat password"
            minlength="6"
            required
          >
        </div>

        <div class="form-group">
          <label>Konfirmasi Password</label>
          <input
            type="password"
            id="confirmPassword"
            placeholder="Masukkan ulang password"
            required
          >
        </div>

        <button type="submit" class="btn btn-primary">
          DAFTAR SEKARANG
        </button>

        <p class="register-login">
          Sudah punya akun?
          <a href="#login" class="action-link">Masuk</a>
        </p>

        <p class="register-footer">
          © 2026 RentRide. All Rights Reserved.
        </p>

      </form>
    </section>`;
}



function registerRentalPage() {
  return `
    <section class="page container">
      <form class="form-card register-card"
        onsubmit="registerRentalAccount(event)">

        <div class="register-heading">
          <h2>Rent<span>Ride</span></h2>
          <h1>Daftar Akun Rental</h1>
          <p class="muted">
            Daftarkan rental kamu untuk mulai mengelola penyewaan kendaraan.
          </p>
        </div>

        <div class="register-divider"></div>

        <h3 class="form-section-title">Informasi Pemilik Rental</h3>

        <div class="form-group">
          <label>Nama Pemilik</label>
          <input type="text" id="ownerName"
            placeholder="Masukkan nama pemilik" required>
        </div>

        <div class="form-group">
          <label>Nama Rental</label>
          <input type="text" id="rentalName"
            placeholder="Masukkan nama rental" required>
        </div>

        <div class="form-group">
          <label>Nomor Telepon</label>
          <input type="tel" id="ownerPhone"
            placeholder="Masukkan nomor telepon aktif" required>
        </div>

        <div class="form-group">
          <label>Email</label>
          <input type="email" id="ownerEmail"
            placeholder="Masukkan email rental" required>
        </div>

        <div class="register-divider"></div>

        <h3 class="form-section-title">Informasi Akun</h3>

        <div class="form-group">
          <label>Password</label>
          <input type="password" id="ownerPassword"
            placeholder="Buat password" minlength="6" required>
        </div>

        <div class="form-group">
          <label>Konfirmasi Password</label>
          <input type="password" id="ownerConfirmPassword"
            placeholder="Masukkan ulang password" required>
        </div>

        <button type="submit" class="btn btn-primary">
          DAFTAR AKUN RENTAL
        </button>

        <p class="register-login">
          Sudah punya akun rental?
          <a href="#login-pemilik" class="action-link">Masuk</a>
        </p>

        <p class="register-footer">
          © 2026 RentRide. All Rights Reserved.
        </p>

      </form>
    </section>`;
}


function registerAccount(event) {
  event.preventDefault();

  const name = document.getElementById("registerName").value;
  const phone = document.getElementById("registerPhone").value;
  const email = document.getElementById("registerEmail").value;
  const password = document.getElementById("registerPassword").value;
  const confirmPassword = document.getElementById("confirmPassword").value;

  if (password !== confirmPassword) {
    toast("Konfirmasi password tidak sesuai!");
    return;
  }

  if (password.length < 6) {
    toast("Password minimal 6 karakter!");
    return;
  }

  // Simulasi pendaftaran akun
  const account = {
    name: name,
    phone: phone,
    email: email
  };

  console.log("Data pendaftaran:", account);

  toast("Pendaftaran berhasil! Silakan login.");

  setTimeout(() => {
    go("login");
  }, 1200);
}



function registerRentalAccount(event) {
  event.preventDefault();

  const name = document.getElementById("ownerName").value;
  const rental = document.getElementById("rentalName").value;
  const phone = document.getElementById("ownerPhone").value;
  const email = document.getElementById("ownerEmail").value;
  const password = document.getElementById("ownerPassword").value;
  const confirmPassword = document.getElementById("ownerConfirmPassword").value;

  if (password !== confirmPassword) {
    toast("Konfirmasi password tidak sesuai!");
    return;
  }

  if (password.length < 6) {
    toast("Password minimal 6 karakter!");
    return;
  }

  const account = {
    name: name,
    rental: rental,
    phone: phone,
    email: email,
    role: "pemilik"
  };

  console.log("Data pendaftaran pemilik:", account);

  toast("Pendaftaran rental berhasil! Silakan login.");

  setTimeout(() => {
    go("login-pemilik");
  }, 1200);
}




function field(label, type, placeholder) {
  return `
    <div class="form-group">
      <label>${label}</label>
      <input type="${type}" placeholder="${placeholder}" required>
    </div>`;
}

function forgotPage() {
  return `
    <section class="page container">
      <form class="form-card" onsubmit="demoSubmit(event, 'Instruksi pemulihan dikirim (demo).')">
        <h2>Lupa Password</h2>
        <p class="muted">Masukkan email yang terdaftar untuk pemulihan akun.</p><br>
        ${field("Email", "email", "nama@email.com")}
        <button class="btn btn-primary">Kirim Instruksi</button>
      </form>
    </section>`;
}

function vehiclePage() {
  return `
    <section class="page container">
      <div class="page-heading">
        <h1>Daftar Kendaraan</h1>
        <p>Pilih kendaraan sesuai kebutuhan perjalananmu.</p>
      </div>
      <div class="toolbar">
        <input id="searchVehicle" placeholder="Cari nama kendaraan..." oninput="filterVehicles()">
        <select id="filterType" onchange="filterVehicles()">
          <option value="">Semua Jenis</option>
          <option>Mobil</option>
          <option>Motor</option>
        </select>
      </div>
      <div class="grid" id="vehicleGrid">
        ${vehicles.map(vehicleCard).join("")}
      </div>
    </section>`;
}

function filterVehicles() {
  const search = document.getElementById("searchVehicle").value.toLowerCase();
  const type = document.getElementById("filterType").value;
  const filtered = vehicles.filter(v =>
    v.name.toLowerCase().includes(search) &&
    (!type || v.type === type)
  );
  document.getElementById("vehicleGrid").innerHTML =
    filtered.length ? filtered.map(vehicleCard).join("") :
    `<div class="empty-state">Kendaraan tidak ditemukan.</div>`;
}

function detailPage(id) {
  const v = vehicles.find(item => item.id === Number(id));
  if (!v) return `<div class="page container">Kendaraan tidak ditemukan.</div>`;

  return `
    <section class="page container">
      <div class="card">
        <div class="vehicle-image" style="height:230px;font-size:100px">${v.icon}</div>
        <h1>${v.name}</h1>
        <p class="muted">${v.type} · ${v.seats} kursi</p>
        <p class="price">${money(v.price)} / hari</p>
        <p>Status: <span class="badge">${v.status}</span></p>
        <p style="margin:15px 0">
          Kendaraan dalam kondisi sesuai informasi yang diberikan pemilik rental.
        </p>
        <button class="btn btn-primary"
          onclick="go('sewa/${v.id}')"
          ${v.status !== "Tersedia" ? "disabled" : ""}>
          Sewa Kendaraan
        </button>
      </div>
    </section>`;
}

function rentalForm(id) {
  const v = vehicles.find(item => item.id === Number(id));
  if (!v) return `<div class="page container">Kendaraan tidak ditemukan.</div>`;

  return `
    <section class="page container">
      <form class="form-card" onsubmit="submitRental(event, ${v.id})">
        <h2>Form Penyewaan</h2>
        <p class="muted">${v.name} - ${money(v.price)} / hari</p><br>
        ${field("Nama Penyewa", "text", "Nama lengkap")}
        ${field("Nomor Telepon", "tel", "08xxxxxxxxxx")}
        ${field("Tanggal Pengambilan", "date", "")}
        ${field("Tanggal Pengembalian", "date", "")}
        <div class="form-group">
          <label>Catatan Tambahan</label>
          <textarea placeholder="Masukkan catatan jika ada"></textarea>
        </div>
        <button class="btn btn-primary">Ajukan Penyewaan</button>
      </form>
    </section>`;
}

function returnForm() {
  return `
    <section class="page container">
      <form class="form-card" onsubmit="demoSubmit(event, 'Data pengembalian berhasil dicatat (demo).')">
        <h2>Form Pengembalian Kendaraan</h2>
        <p class="muted">Lengkapi kondisi kendaraan saat dikembalikan.</p><br>
        <div class="form-group">
          <label>Kode Penyewaan</label>
          <input required placeholder="Contoh: RNT001">
        </div>
        <div class="form-group">
          <label>Kondisi Kendaraan</label>
          <select required>
            <option value="">Pilih kondisi</option>
            <option>Baik</option>
            <option>Rusak Ringan</option>
            <option>Rusak Berat</option>
          </select>
        </div>
        <div class="form-group">
          <label>Kelengkapan Kendaraan</label>
          <div class="checkbox-list">
            <label><input type="checkbox"> STNK</label>
            <label><input type="checkbox"> Kunci kendaraan</label>
            <label><input type="checkbox"> Helm (untuk motor)</label>
            <label><input type="checkbox"> Ban cadangan (untuk mobil)</label>
            <label><input type="checkbox"> Peralatan kendaraan</label>
          </div>
        </div>
        <div class="form-group">
          <label>Catatan Kerusakan</label>
          <textarea placeholder="Jelaskan jika terdapat kerusakan"></textarea>
        </div>
        <button class="btn btn-primary">Kirim Pengembalian</button>
      </form>
    </section>`;
}

function historyPage() {
  return `
    <section class="page container">
      <div class="page-heading">
        <h1>Riwayat Penyewaan</h1>
        <p>Daftar transaksi penyewaan kendaraan.</p>
      </div>
      ${myRentals().length
        ? table(["Kode", "Penyewa", "Kendaraan", "Status", "Biaya"], myRentals())
        : '<div class="empty-state">Belum ada riwayat penyewaan.</div>'}
      <br>
      <a class="btn btn-primary" href="#pengembalian">Form Pengembalian</a>
    </section>`;
}

function table(headers, rows) {
  return `
    <div class="table-wrap">
      <table>
        <thead><tr>${headers.map(h => `<th>${h}</th>`).join("")}</tr></thead>
        <tbody>
          ${rows.map(row =>
            `<tr>${row.map(cell => `<td>${cell}</td>`).join("")}</tr>`
          ).join("")}
        </tbody>
      </table>
    </div>`;
}

function dashboardPage() {
  return `
    <section class="page container">
      <div class="page-heading">
        <h1>Dashboard Pemilik Rental</h1>
        <p>Ringkasan aktivitas rental kendaraan.</p>
      </div>
      <div class="stats">
        <div class="stat-card">Total Kendaraan<strong>8</strong></div>
        <div class="stat-card">Tersedia<strong>4</strong></div>
        <div class="stat-card">Sedang Disewa<strong>2</strong></div>
        <div class="stat-card">Dalam Perawatan<strong>2</strong></div>
      </div>
      <div class="section-title">
        <h2>Transaksi Terbaru</h2>
      </div>
      ${table(["Kode", "Penyewa", "Kendaraan", "Status", "Biaya"],
        allRentals())}
      <br>
      <a href="#data-kendaraan" class="btn btn-primary">Kelola Kendaraan</a>
    </section>`;
}

function ownerMenu(title, description, content) {
  return `
    <section class="page container">
      <div class="page-heading">
        <h1>${title}</h1>
        <p>${description}</p>
      </div>
      ${content}
    </section>`;
}

function ownerVehiclesPage() {
  return ownerMenu("Data Kendaraan", "Kelola kendaraan yang dimiliki.",
    `<div style="margin-bottom:20px">
      <a href="#tambah-kendaraan" class="btn btn-primary">+ Tambah Kendaraan</a>
    </div>
    <div class="grid">${vehicles.map((vehicle, index) => `
  <div class="vehicle-card">
    <div class="vehicle-info">
      <h3>${vehicle.nama || vehicle.name}</h3>
      <p>Status: <strong>${vehicle.status}</strong></p>
    </div>

    <button class="btn-primary" onclick="go('ubah-kendaraan-${vehicle.id}')">
        Ubah
    </button>
  </div>
`).join("")}</div>`);
}


function ubahKendaraanPage(id) {
    const kendaraan = vehicles.find(v => String(v.id) === String(id));

    if (!kendaraan) {
        return `
            <div class="container">
                <h2>Kendaraan tidak ditemukan</h2>
                <button class="btn-primary" onclick="go('data-kendaraan')">
                    Kembali
                </button>
            </div>
        `;
    }

    return `
        <section class="container">
            <div class="form-card">
                <h2>Ubah Kendaraan</h2>
                <p>Perbarui informasi dan status kendaraan rental kamu.</p>

                <form onsubmit="simpanPerubahanKendaraan(event, '${kendaraan.id}')">

                    <div class="form-group">
                        <label>Nama Kendaraan</label>
                        <input
                            type="text"
                            id="editNama"
                            value="${kendaraan.name}"
                            required
                        >
                    </div>

                    <div class="form-group">
                        <label>Jenis Kendaraan</label>
                        <input
                            type="text"
                            id="editJenis"
                            value="${kendaraan.type}"
                            required
                        >
                    </div>

                    <div class="form-group">
                        <label>Harga Sewa per Hari</label>
                        <input
                            type="number"
                            id="editHarga"
                            min="0"
                            step="1000"
                            value="${kendaraan.price}"
                            required
                        >
                    </div>

                    <div class="form-group">
                        <label>Status Kendaraan</label>
                        <select id="editStatus" required>
                            <option value="Tersedia" ${kendaraan.status === "Tersedia" ? "selected" : ""}>
                                Tersedia
                            </option>
                            <option value="Disewa" ${kendaraan.status === "Disewa" ? "selected" : ""}>
                                Disewa
                            </option>
                            <option value="Perawatan" ${kendaraan.status === "Perawatan" ? "selected" : ""}>
                                Perawatan
                            </option>
                        </select>
                    </div>

                    <div class="form-actions">
                        <button type="button" class="btn-secondary"
                            onclick="go('data-kendaraan')">
                            Batal
                        </button>

                        <button type="submit" class="btn-primary">
                            Simpan Perubahan
                        </button>
                    </div>

                </form>
            </div>
        </section>
    `;
}


function simpanPerubahanKendaraan(event, id) {
    event.preventDefault();

    const kendaraan = vehicles.find(v => String(v.id) === String(id));

    if (!kendaraan) {
        toast("Kendaraan tidak ditemukan!");
        return;
    }

    kendaraan.name = document.getElementById("editNama").value;
    kendaraan.type = document.getElementById("editJenis").value;
    kendaraan.price = Number(document.getElementById("editHarga").value);
    kendaraan.status = document.getElementById("editStatus").value;

    toast("Data kendaraan berhasil diperbarui!");

    go("data-kendaraan");
}


function ubahStatusKendaraan(index) {
    const kendaraan = vehicles[index];

    if (!kendaraan) return;

    const statusBaru = prompt(
        `Ubah status kendaraan ${kendaraan.nama || kendaraan.name}:\n\n` +
        "1. Tersedia\n" +
        "2. Disewa\n" +
        "3. Perawatan\n\n" +
        "Masukkan pilihan (1-3):"
    );

    const pilihanStatus = {
        "1": "Tersedia",
        "2": "Disewa",
        "3": "Perawatan"
    };

    if (!pilihanStatus[statusBaru]) {
        if (statusBaru !== null) {
            toast("Pilihan status tidak valid!");
        }
        return;
    }

    kendaraan.status = pilihanStatus[statusBaru];

    toast("Status kendaraan berhasil diubah!");

    render();
}


function addVehiclePage() {
  return `
    <section class="page container">
      <form class="form-card" onsubmit="demoSubmit(event, 'Kendaraan berhasil ditambahkan (demo).')">
        <h2>Tambah Kendaraan</h2><br>
        ${field("Nama Kendaraan", "text", "Contoh: Toyota Avanza")}
        <div class="form-group">
          <label>Jenis Kendaraan</label>
          <select><option>Mobil</option><option>Motor</option></select>
        </div>
        <div class="form-group">
          <label>Harga Sewa per Hari</label>
          <input type="number" min="0" step="1000"
            placeholder="Contoh: 300000" required>
        </div>
        ${field("Jumlah Kursi", "number", "Contoh: 7")}
        <div class="form-group">
          <label>Status Kendaraan</label>
          <select><option>Tersedia</option><option>Perawatan</option></select>
        </div>
        <button class="btn btn-primary">Simpan Kendaraan</button>
      </form>
    </section>`;
}

function ownerDataPage(title, description, headers, rows) {
  return ownerMenu(title, description, table(headers, rows));
}

function settingsPage() {
  return `
    <section class="page container">
      <form class="form-card" onsubmit="demoSubmit(event, 'Pengaturan berhasil disimpan (demo).')">
        <h2>Pengaturan Akun</h2><br>
        ${field("Nama Pemilik", "text", "Nama pemilik rental")}
        ${field("Email", "email", "email@rental.com")}
        ${field("Nomor Telepon", "tel", "08xxxxxxxxxx")}
        <div class="form-group">
          <label>Alamat Rental</label>
          <textarea placeholder="Masukkan alamat rental"></textarea>
        </div>
        <button class="btn btn-primary">Simpan Perubahan</button>
      </form>
    </section>`;
}

function login(event, owner) {
  event.preventDefault();

  // Nomor telepon dipakai sebagai identitas akun penyewa
  const loginId = event.target.querySelector('input[type="text"]').value.trim();
  const phone = normalizePhone(loginId);

  if (!owner && !phone) {
    toast("Masukkan nomor telepon yang valid!");
    return;
  }

  // Menentukan jenis akun
  currentUser = owner
    ? { role: "pemilik" }
    : { role: "penyewa", phone: phone };

  // Menyimpan status login
  sessionStorage.setItem(
    "rentrideUser",
    JSON.stringify(currentUser)
  );

  toast("Login berhasil! Selamat datang di RentRide.");

  // Mengubah navbar
  updateNavbar();

  // Mengarahkan pengguna sesuai jenis akun
  setTimeout(() => {
    if (owner) {
      go("dashboard");
    } else {
      go("kendaraan");
    }
  }, 600);
}

function logout() {
  // Menghapus status login
  sessionStorage.removeItem("rentrideUser");

  currentUser = null;

  // Mengembalikan navbar seperti semula
  updateNavbar();

  // Kembali ke halaman beranda
  go("home");

  toast("Kamu berhasil keluar dari akun.");
}

function demoSubmit(event, message) {
  event.preventDefault();
  toast(message);
}

function render() {
    updateNavbar();

    if (location.hash.startsWith("#ubah-kendaraan-")) {
    const id = location.hash.replace("#ubah-kendaraan-", "");
    app.innerHTML = ubahKendaraanPage(id);
    return;
    }

    const route = location.hash.slice(1) || "home";
    const [page, id] = route.split("/");

  const routes = {
    "home": homePage,
    "pilih-peran": chooseRolePage,
    "login": () => loginPage(false),
    "login-pemilik": () => loginPage(true),
    "register": registerPage,
    "daftar-rental": registerRentalPage,
    "lupa-password": forgotPage,
    "kendaraan": vehiclePage,
    "riwayat": historyPage,
    "pengembalian": returnForm,
    "dashboard": dashboardPage,
    "data-kendaraan": ownerVehiclesPage,
    "tambah-kendaraan": addVehiclePage,
    "data-penyewa": () => ownerDataPage(
      "Data Penyewa", "Daftar penyewa yang terdaftar.",
      ["Nama", "Email", "Telepon"],
      [["Andi Saputra", "andi@email.com", "0812345678"],
       ["Budi Santoso", "budi@email.com", "0812345679"]]
    ),
    "data-penyewaan": () => ownerDataPage(
      "Data Penyewaan", "Daftar transaksi penyewaan.",
      ["Kode", "Penyewa", "Kendaraan", "Status", "Biaya"],
      allRentals()
    ),
    "data-pengembalian": () => ownerDataPage(
      "Data Pengembalian", "Catatan pengembalian kendaraan.",
      ["Kode", "Kendaraan", "Kondisi", "Status"],
      [["RNT001", "Toyota Avanza", "Baik", "Diterima"],
       ["RNT002", "Honda Brio", "Baik", "Diterima"]]
    ),
    "pendapatan": () => ownerDataPage(
      "Pendapatan", "Ringkasan pendapatan rental.",
      ["Tanggal", "Keterangan", "Jumlah"],
      [["01/11/2026", "Toyota Avanza", "Rp350.000"],
       ["02/11/2026", "Honda Brio", "Rp300.000"]]
    ),
    "pengaturan": settingsPage
  };

  if (page === "detail") {
    app.innerHTML = detailPage(id);
  } else if (page === "sewa") {
    app.innerHTML = rentalForm(id);
  } else {
    app.innerHTML = (routes[page] || homePage)();
  }
}

window.addEventListener("hashchange", render);
render();