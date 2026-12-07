# Student Daily Assistant

Aplikasi web produktivitas mahasiswa berbasis Python, Streamlit, Supabase, dan OpenAI API. Desain baby blue–putih dan responsif untuk browser ponsel, tablet, serta laptop.

## Fitur MVP
- Registrasi dan login email/password melalui Supabase Auth
- Dashboard ringkasan
- CRUD jadwal kuliah
- To-do list dan status tugas
- Catatan pemasukan/pengeluaran
- Catatan kuliah
- AI Assistant yang membaca konteks jadwal, tugas, transaksi, dan catatan milik akun yang sedang login

## 1. Persiapan
Install:
- Python 3.10 atau lebih baru
- Visual Studio Code
- Ekstensi Python di VS Code

Buat project Supabase di https://supabase.com/ lalu:
1. Buka SQL Editor.
2. Salin seluruh isi `database.sql`, lalu jalankan.
3. Buka Project Settings > API.
4. Salin Project URL dan anon/public key.
5. Untuk percobaan awal, buka Authentication > Providers > Email. Kamu dapat mengaktifkan/nonaktifkan konfirmasi email sesuai kebutuhan. Untuk penggunaan publik, sebaiknya konfirmasi email tetap aktif.

Buat OpenAI API key melalui https://platform.openai.com/api-keys. Penggunaan API dapat dikenakan biaya terpisah dari langganan ChatGPT.

## 2. Konfigurasi rahasia
Di VS Code, buat file `.streamlit/secrets.toml` (jangan unggah file ini ke GitHub):

```toml
SUPABASE_URL = "https://PROJECT_ID.supabase.co"
SUPABASE_ANON_KEY = "SUPABASE_ANON_KEY_KAMU"
OPENAI_API_KEY = "OPENAI_API_KEY_KAMU"
OPENAI_MODEL = "gpt-4.1-mini"
```

Jangan pernah memasukkan service_role key Supabase atau API key OpenAI ke kode frontend, repositori publik, atau membagikannya kepada orang lain.

## 3. Jalankan di VS Code
Buka folder project, lalu buka terminal VS Code.

Windows:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Jika PowerShell memblokir aktivasi environment, jalankan:
```powershell
.venv\Scripts\activate.bat
```
atau gunakan terminal Command Prompt.

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Browser akan membuka alamat lokal, biasanya http://localhost:8501.

## 4. Akses dari HP dalam jaringan Wi-Fi yang sama
Jalankan:
```bash
streamlit run app.py --server.address 0.0.0.0
```
Buka `http://IP-LOKAL-LAPTOP:8501` dari HP yang berada di Wi-Fi yang sama. Ini hanya untuk pengujian lokal; untuk akses dari mana saja, deploy ke hosting.

## 5. Deploy agar bisa diakses dari mana saja
1. Buat repository GitHub dan push source code (pastikan `.streamlit/secrets.toml` tidak ikut terunggah).
2. Buka https://share.streamlit.io/ dan hubungkan repository.
3. Pilih `app.py` sebagai main file.
4. Di pengaturan Secrets aplikasi Streamlit Cloud, masukkan isi konfigurasi TOML yang sama seperti `.streamlit/secrets.toml`.
5. Deploy. Setelah itu aplikasi bisa dibuka dari browser di ponsel, tablet, dan komputer.

## Catatan keamanan dan batasan MVP
- Tabel menggunakan Row Level Security (RLS). Jalankan `database.sql` sebelum mendaftar akun.
- Gunakan Supabase anon/public key saja di aplikasi. RLS wajib aktif; jangan gunakan service_role key.
- AI hanya membaca data dan memberi saran. AI belum mengubah jadwal/tugas/transaksi secara otomatis.
- Riwayat chat disimpan sementara di session aplikasi, bukan sebagai arsip permanen.
- Fitur pengingat push notification, edit data jadwal/transaksi/catatan, unggah PDF, dan sinkronisasi kalender belum termasuk versi awal.
- Sebelum digunakan banyak orang, tambahkan validasi lebih lanjut, kebijakan privasi, pembatasan penggunaan AI, dan pengujian keamanan.
