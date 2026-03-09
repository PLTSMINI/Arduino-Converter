# 🔧 Arduino Code Converter — Web App

Web app untuk konversi file `.ino` → `.bin` / `.hex` secara otomatis.  
Mendukung: **Arduino Uno/Nano/Mega/Pro Mini**, **ESP8266/NodeMCU/Wemos**, **ESP32/S3/C3**

---

## 🚀 CARA DEPLOY KE RAILWAY (GRATIS)

### Langkah 1 — Siapkan Akun GitHub
1. Buka [github.com](https://github.com) → daftar/login
2. Klik **"New repository"**
3. Nama repo: `arduino-converter`
4. Set ke **Public**
5. Klik **"Create repository"**

### Langkah 2 — Upload File ke GitHub
Cara termudah lewat browser:
1. Di halaman repo yang baru dibuat, klik **"uploading an existing file"**
2. Drag & drop SEMUA file dari folder ini ke browser:
   - `app.py`
   - `requirements.txt`
   - `Dockerfile`
   - `railway.toml`
   - `.gitignore`
   - folder `templates/` → di dalamnya ada `index.html`
3. Klik **"Commit changes"**

> **Penting:** Folder `templates` harus ada dengan file `index.html` di dalamnya!

### Langkah 3 — Deploy ke Railway
1. Buka [railway.app](https://railway.app) → login dengan akun GitHub
2. Klik **"New Project"**
3. Pilih **"Deploy from GitHub repo"**
4. Pilih repo `arduino-converter`
5. Railway otomatis detect `Dockerfile` dan mulai build
6. Tunggu build selesai (~5-10 menit, karena install arduino cores)
7. Setelah selesai, klik **"Generate Domain"** untuk dapat URL publik

### Langkah 4 — Selesai! 🎉
Web kamu siap diakses di URL seperti: `https://arduino-converter-xxxx.railway.app`

---

## 📦 Struktur File

```
arduino-converter/
├── app.py              ← Backend Flask (logika kompilasi)
├── requirements.txt    ← Dependency Python
├── Dockerfile          ← Config container (arduino-cli + cores)
├── railway.toml        ← Config Railway deploy
├── .gitignore
└── templates/
    └── index.html      ← UI web app
```

---

## ⚙️ Board yang Didukung

| Kategori | Board |
|----------|-------|
| 🔵 AVR | Uno, Nano, Nano Old Bootloader, Mega 2560, Mega 1280, Pro Mini 5V, Pro Mini 3.3V, Leonardo, Micro |
| 🟢 ESP8266 | ESP8266 Generic, NodeMCU v2, Wemos D1 Mini |
| 🟣 ESP32 | ESP32 Dev Module, ESP32-S2, ESP32-S3, ESP32-C3 |

---

## 🔒 Keamanan
- File `.ino` yang diupload **tidak disimpan** — langsung dikompilasi dan dihapus
- Timeout kompilasi: 120 detik
- Ukuran file max: 5MB

---

## 💡 Jalankan Lokal (Opsional)

Kalau mau coba di PC sendiri dulu:

```bash
# Install arduino-cli dulu:
# Windows: https://arduino.github.io/arduino-cli/latest/installation/
# Linux/Mac: curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | sh

# Install board cores:
arduino-cli config init
arduino-cli config set board_manager.additional_urls \
  "https://arduino.esp8266.com/stable/package_esp8266com_index.json,\
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json"
arduino-cli core update-index
arduino-cli core install arduino:avr
arduino-cli core install esp8266:esp8266
arduino-cli core install esp32:esp32

# Jalankan Flask:
pip install flask werkzeug gunicorn
python app.py
# Buka: http://localhost:5000
```

---

## ❓ FAQ

**Q: Build Railway gagal?**  
A: Pastikan semua file sudah terupload, terutama folder `templates/index.html`

**Q: Kompilasi error "board not found"?**  
A: Tunggu Railway selesai install cores dulu (bisa 5-10 menit pertama kali)

**Q: File output apa yang dihasilkan?**  
A: AVR → `.hex` + `.elf` (dalam zip), ESP8266/ESP32 → `.bin`

**Q: Gratis sampai kapan?**  
A: Railway gratis $5 credit/bulan. Web sederhana ini biasanya cukup untuk penggunaan ringan.
