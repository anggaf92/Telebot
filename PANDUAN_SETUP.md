# 🤖 PANDUAN SETUP INVESTMENT SIGNAL BOT TELEGRAM
## Bot Otomatis Crypto + Saham US + IDX/IHSG

---

## ✅ FITUR BOT INI

| Fitur | Detail |
|---|---|
| 📊 Data Crypto | BTC, ETH, BNB, SOL, XRP, ADA, AVAX, DOT |
| 🇺🇸 Saham US | S&P500, NASDAQ, Dow Jones, NVDA, AAPL, MSFT, TSLA, AMZN |
| 🇮🇩 Saham IDX | IHSG, BBCA, BBRI, TLKM, ASII, BMRI, GOTO, BYAN |
| 🧠 Sentimen | Fear & Greed Index real-time |
| 🟢 Sinyal | BELI KUAT / BELI / TAHAN / HATI-HATI / JUAL |
| ⏰ Otomatis | Kirim 3x sehari: 07:00, 12:00, 21:00 WIB |
| 💬 Manual | /now /crypto /us /idx kapanpun Anda mau |

---

## 📋 LANGKAH 1 — BUAT BOT TELEGRAM (5 menit)

1. Buka Telegram, cari **@BotFather**
2. Kirim pesan: `/newbot`
3. Masukkan nama bot: contoh `Investment Signal Bot`
4. Masukkan username bot: contoh `investsignal_xxx_bot` (harus unik, diakhiri _bot)
5. BotFather akan memberi Anda **TOKEN** seperti:
   ```
   123456789:ABCdefGHIjklMNOpqrSTUvwxYZ
   ```
   ⚠️ **SIMPAN TOKEN INI — JANGAN DIBAGIKAN KE SIAPAPUN**

---

## 📋 LANGKAH 2 — BUAT GROUP TELEGRAM & DAPATKAN CHAT ID (5 menit)

1. Buka Telegram → Buat Group baru, beri nama misal `📈 Investment Signals`
2. Tambahkan bot Anda ke group tersebut
3. Kirim pesan apapun di group
4. Buka browser, akses URL ini (ganti TOKEN dengan token Anda):
   ```
   https://api.telegram.org/botTOKEN_ANDA/getUpdates
   ```
5. Cari bagian `"chat":{"id":` — angkanya adalah CHAT_ID Anda
   Contoh: `-1001234567890` (group ID selalu diawali minus)

---

## 📋 LANGKAH 3 — UPLOAD KE GITHUB (3 menit)

1. Daftar di **github.com** (gratis)
2. Buat repository baru: klik **New** → beri nama `investment-bot` → **Create repository**
3. Upload 3 file ini:
   - `bot.py`
   - `requirements.txt`
   - `Procfile`
4. Klik **Add file** → **Upload files** → drag & drop ketiga file → **Commit changes**

---

## 📋 LANGKAH 4 — DEPLOY DI RAILWAY (GRATIS) (5 menit)

1. Daftar di **railway.app** menggunakan akun GitHub Anda
2. Klik **New Project** → **Deploy from GitHub repo**
3. Pilih repository `investment-bot` yang baru dibuat
4. Railway akan otomatis mendeteksi Procfile
5. Klik tab **Variables** → **Add Variable** → masukkan:

   | Variable | Value |
   |---|---|
   | `TELEGRAM_TOKEN` | Token dari BotFather |
   | `CHAT_ID` | Chat ID group Telegram Anda |

6. Klik **Deploy** → tunggu 1-2 menit
7. Status akan berubah menjadi ✅ **Active**

---

## 📋 LANGKAH 5 — TEST BOT (1 menit)

Kirim perintah ini di group Telegram Anda:
```
/start   → Sambutan dan daftar perintah
/now     → Laporan lengkap sekarang
/crypto  → Update crypto saja
/us      → Update saham US saja
/idx     → Update IDX/IHSG saja
/help    → Panduan sinyal
```

---

## ⏰ JADWAL OTOMATIS

| Waktu WIB | Konten |
|---|---|
| 07:00 | 🌅 Morning Briefing — mulai hari dengan data lengkap |
| 12:00 | ☀️ Midday Update — cek kondisi siang hari |
| 21:00 | 🌙 Evening Summary — ringkasan penutupan pasar |

---

## 🟢 CARA MEMBACA SINYAL

```
🟢 BELI KUAT  = Naik lebih dari +3% dalam 24 jam
🟡 BELI       = Naik +1% sampai +3%  
⚪ TAHAN      = Sideways antara -1% sampai +1%
🟠 HATI-HATI  = Turun -1% sampai -3%
🔴 JUAL       = Turun lebih dari -3%
```

### Fear & Greed Index:
```
0-24  = 😱 EXTREME FEAR → Potensi beli (contrarian)
25-44 = 😰 FEAR         → Akumulasi hati-hati
45-55 = 😐 NEUTRAL      → Tunggu konfirmasi
56-75 = 😏 GREED        → Pertimbangkan ambil profit
76-100= 🤑 EXTREME GREED→ Kurangi posisi!
```

---

## 🔧 TROUBLESHOOTING

**Bot tidak merespons?**
→ Pastikan bot sudah ditambahkan ke group sebagai Admin

**Error di Railway?**
→ Cek tab Logs di Railway, pastikan TELEGRAM_TOKEN dan CHAT_ID sudah benar

**Data tidak muncul?**
→ API CoinGecko dan Yahoo Finance gratis tapi ada rate limit. Coba lagi dalam 1 menit.

---

## 💡 TIPS DARI KONSULTAN

1. **Jangan trading hanya berdasarkan sinyal bot ini** — gunakan sebagai referensi awal
2. **Kombinasikan dengan analisis fundamental** — cek berita terkini sebelum beli
3. **Fear & Greed < 25** = zona beli historis yang sangat baik
4. **Fear & Greed > 75** = waspada, pasar bisa koreksi kapanpun
5. **Selalu siapkan stop loss** sebelum masuk posisi

---

## ⚠️ DISCLAIMER

Bot ini menggunakan data publik gratis dari:
- CoinGecko API (crypto prices)
- Yahoo Finance (saham US & IDX)
- Alternative.me (Fear & Greed Index)

Ini BUKAN rekomendasi investasi profesional. Keputusan investasi sepenuhnya tanggung jawab Anda.

---

*Dibuat dengan ❤️ oleh Investment Signal Bot*
