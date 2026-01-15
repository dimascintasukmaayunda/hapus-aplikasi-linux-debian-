# 🗑️ Linux App Uninstaller

Aplikasi GUI Python untuk menghapus aplikasi di Linux (AntiX/Debian) secara permanen dan membersihkan sisa-sisa file.

![Python](https://img.shields.io/badge/python-3.6+-blue.svg)
![Tkinter](https://img.shields.io/badge/tkinter-GUI-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 📋 Fitur

- **📦 Daftar Aplikasi** - Menampilkan semua aplikasi yang terinstall
- **🔍 Pencarian** - Cari aplikasi dengan kotak pencarian dan tombol icon
- **🔴 Tombol Hapus Merah** - Hapus aplikasi dengan warna merah yang mencolok
- **🔥 Hapus + Bersihkan** - Hapus aplikasi beserta file konfigurasi dan cache
- **🧹 Pembersihan Otomatis** - Bersihkan file sisa (config, cache, logs, user data)
- **📊 Info Ukuran** - Tampilkan ukuran paket dan file yang akan dihapus
- **⚠️ Peringatan Sistem** - Peringatkan jika paket sistem kritis
- **📈 Progress Bar** - Lacak proses penghapusan
- **🔄 Auto-Refresh** - Daftar otomatis diperbarui setelah penghapusan

## 🚀 Instalasi

### Langkah 1: Install Dependensi

```bash
# Install python3-tk (GUI framework)
sudo apt-get update
sudo apt-get install -y python3-tk

# Opsional: Install bleachbit untuk pembersihan lanjutan
sudo apt-get install -y bleachbit
```

### Langkah 2: Clone/Download

Salin semua file ke folder yang diinginkan:

```
/home/AYUNDA/Documents/hapus aplikasi/
├── uninstaller_gui.py    # Aplikasi utama
├── package_manager.py    # Modul manajemen paket
├── file_cleaner.py       # Modul pembersihan file
├── setup.sh              # Script setup
├── requirements.txt      # Dependensi
├── README.md             # Dokumentasi
└── PLAN.md               # Rencana proyek
```

### Langkah 3: Setup (Opsional)

Jalankan script setup untuk membuat desktop entry:

```bash
cd /home/AYUNDA/Documents/hapus aplikasi
chmod +x setup.sh
./setup.sh
```

## 🎮 Penggunaan

### Menjalankan Aplikasi

```bash
# Dari terminal
cd /home/AYUNDA/Documents/hapus aplikasi
sudo python3 uninstaller_gui.py

# Atau jika sudah buat desktop entry
# Klik dua kali "AppUninstaller.desktop" di desktop
```

### Cara Menggunakan

1. **Cari Aplikasi** - Ketik nama aplikasi di kotak pencarian atau klik tombol 🔎 Cari
2. **Pilih Aplikasi** - Klik pada aplikasi yang ingin dihapus dari daftar
3. **Lihat Detail** - Informasi lengkap akan muncul di panel kanan
4. **Hapus Aplikasi**:
   - 🔴 **Hapus Aplikasi** - Hapus paket saja, pertahankan konfigurasi
   - 🔥 **Hapus + Bersihkan** - Hapus paket + semua file sisa (rekomendasi)
5. **Konfirmasi** - Konfirmasi tindakan pada dialog yang muncul

## 📖 Penjelasan Fitur

### Tipe Penghapusan

| Tombol | Efek | File yang Dihapus |
|--------|------|-------------------|
| Hapus Aplikasi | Hanya hapus paket | File paket saja |
| Hapus + Bersihkan | Hapus + bersihkan sisa | Paket + config + cache + logs |

### File yang Dbersihkan

Saat menggunakan "Hapus + Bersihkan", aplikasi akan menghapus:

```
📁 Konfigurasi:
   /etc/<package>*
   ~/.config/<package>*

📁 Cache:
   /var/cache/<package>*
   ~/.cache/<package>*

📁 Log:
   /var/log/<package>*

📁 Data User:
   ~/.local/share/<package>*
   ~/Documents/<package>*
```

## ⚠️ Peringatan

1. **Akses Root Diperlukan** - Aplikasi memerlukan `sudo` untuk menghapus paket
2. **Paket Sistem Kritis** - Aplikasi akan memperingatkan jika mencoba menghapus paket penting
3. **Tindakan Irreversibel** - Penghapusan dengan opsi purge tidak dapat dibatalkan
4. **Backup Disarankan** - Selalu backup data penting sebelum menghapus aplikasi

## 📦 Paket Sistem Kritis (Dilarang Dihapus)

Paket berikut akan menampilkan peringatan jika mencoba dihapus:

- `linux-image`, `linux-headers` - Kernel Linux
- `grub` - Boot loader
- `systemd`, `init` - Sistem inisialisasi
- `apt`, `dpkg` - Package manager
- `bash`, `coreutils` - Command line utilities
- `python3` - Python interpreter

## 🛠️ Troubleshooting

### GUI tidak muncul

```bash
# Pastikan python3-tk terinstall
sudo apt-get install python3-tk

# Cek display
echo $DISPLAY

# Jika menggunakan SSH, gunakan X11 forwarding
ssh -X user@host
```

### Error "Permission denied"

```bash
# Jalankan dengan sudo
sudo python3 uninstaller_gui.py
```

### Aplikasi lemot

```bash
# Refresh daftar paket
# Klik tombol "Refresh" di pojok kanan bawah
```

## 📊 Struktur Proyek

```
/home/AYUNDA/Documents/hapus aplikasi/
├── uninstaller_gui.py      # Main GUI application
│   ├── AppUninstallerGUI   # Main class
│   ├── create_widgets()    # Create UI components
│   ├── load_packages()     # Load installed packages
│   ├── remove_package()    # Remove single package
│   └── purge_package()     # Remove + clean residuals
│
├── package_manager.py      # Package management
│   ├── PackageInfo         # Data class
│   ├── PackageManager      # Main class
│   ├── get_installed_packages()
│   ├── remove_package()
│   └── is_system_critical()
│
├── file_cleaner.py         # File cleanup
│   ├── FileInfo            # Data class
│   ├── FileCleaner         # Main class
│   ├── find_config_files()
│   ├── find_cache_files()
│   └── clean_package_residuals()
│
├── setup.sh               # Installation script
├── requirements.txt       # Dependencies
├── README.md             # Documentation
└── PLAN.md               # Project plan
```

## 🤝 Kontribusi

Silakan buat issue atau pull request untuk:

- Bug reports
- Feature requests
- Code improvements
- Translation improvements

## 📝 Lisensi

MIT License - Bebas digunakan dan dimodifikasi.

## 👨‍💻 Author

Dibuat dengan ❤️ untuk komunitas Linux.

---

**Catatan**: Aplikasi ini dirancang untuk AntiX dan distribusi Linux berbasis Debian lainnya. Gunakan dengan bijak!

