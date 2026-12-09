# Forum Diskusi UAP — Aplikasi Flask yang Dijalankan dengan Docker

Sistem informasi berbasis web **Forum Diskusi multi-tema** yang dikemas dan
dijalankan menggunakan **Docker**. Project ini dibuat untuk memenuhi UAP
Praktikum Cloud Computing.

## Anggota Kelompok

| No | Nama | NPM |
|----|------|-----|
| 1 | (isi nama) | (isi NPM) |
| 2 | (isi nama) | (isi NPM) |
| 3 | (isi nama) | (isi NPM) |
| 4 | (isi nama) | (isi NPM) |
| 5 | (isi nama) | (isi NPM) |

## Gambaran Aplikasi

Forum diskusi tempat pengguna dapat membuat thread pada kategori tertentu,
membalas thread, serta melampirkan gambar/dokumen. Data disimpan di SQLite.

Fitur utama:
- Registrasi dan login pengguna
- Kategori, thread, dan balasan
- Upload lampiran (gambar dan dokumen)
- Tampilan gambar lampiran langsung di halaman thread

## Teknologi

- Python 3.10 + Flask
- Flask-SQLAlchemy, Flask-Login
- Gunicorn (WSGI server)
- SQLite
- Docker & Docker Compose

## Struktur Project

```
forum-uap/
├── app.py                 # entry point + factory aplikasi
├── auth.py                # blueprint autentikasi
├── forum.py               # blueprint forum (thread, post, upload)
├── models.py              # model database
├── config.py              # konfigurasi (DB & folder upload)
├── extensions.py          # inisialisasi db & login manager
├── requirements.txt       # dependency Python
├── static/                # CSS/aset statis
├── templates/             # template HTML (Jinja2)
├── seed/                  # data awal (forum.db + uploads) untuk demo
├── docker/
│   └── entrypoint.sh      # seed otomatis + jalankan gunicorn
├── Dockerfile
├── compose.yaml
├── .dockerignore
└── README.md
```

## Prasyarat

- Docker
- Docker Compose v2 (`docker compose`)

## Menjalankan dengan Docker Compose (disarankan)

```bash
docker compose up --build -d
```

Buka browser: **http://localhost:8080**

Melihat log:

```bash
docker compose logs -f
```

Menghentikan container:

```bash
docker compose down
```

Menghentikan sekaligus menghapus volume data (reset data):

```bash
docker compose down -v
```

## Build & Run Manual (tanpa Compose)

```bash
docker build -t forum-uap:latest .
docker run -d --name forum-uap -p 8080:8080 forum-uap:latest
```

Buka **http://localhost:8080**.

## Akun Demo

Semua akun memakai password **`password123`**.

| Username | Email |
|----------|-------|
| user8691 | user8691@mail.com |
| budi | budi@mail.com |
| sinta | sinta@mail.com |
| rudi | rudi@mail.com |
| dewi | dewi@mail.com |

Akun baru juga bisa dibuat lewat menu **Daftar**.

## Konfigurasi (Environment Variable)

| Variabel | Default | Keterangan |
|----------|---------|------------|
| `SECRET_KEY` | `ganti-dengan-secret-key-acak` | Kunci Flask untuk session |
| `DATABASE_URL` | `sqlite:////app/forum.db` | Lokasi database SQLite |
| `UPLOAD_FOLDER` | `/app/uploads` | Folder penyimpanan lampiran |
| `DB_PATH` | `/app/forum.db` | Dipakai entrypoint untuk cek/seed DB |
| `SEED_DIR` | `/app/seed` | Folder data awal untuk seeding |
| `PORT` | `8080` | Port aplikasi |

Pada `compose.yaml`, database dan uploads diarahkan ke volume `/data`
(`forum_data`) supaya data tetap ada saat container dijalankan ulang.

## Cara Kerja Docker

1. **Dockerfile**
   - Base image `python:3.10-slim`.
   - Install dependency dari `requirements.txt`.
   - Copy seluruh source code ke `/app`.
   - Entry point `docker/entrypoint.sh`, lalu jalankan
     `gunicorn -b 0.0.0.0:8080 app:app`.
2. **entrypoint.sh**
   - Jika database belum ada, salin `seed/forum.db` ke lokasi database.
   - Jika folder uploads belum ada, salin `seed/uploads`.
   - Lalu menjalankan proses utama (gunicorn).
3. **compose.yaml**
   - Build image `forum-uap:latest`.
   - Map port `8080:8080`.
   - Mount volume `forum_data` ke `/data`.
   - Healthcheck ke `http://127.0.0.1:8080/`.

## Data & Persistensi

- Data (database + uploads) disimpan di volume Docker `forum_data`.
- Saat pertama kali dijalankan, data seed (`seed/forum.db` + `seed/uploads`)
  otomatis disalin ke volume sehingga aplikasi langsung berisi contoh data.
- Untuk mereset ke data awal: `docker compose down -v` lalu
  `docker compose up --build -d`.

## Troubleshooting

- **Port 8080 sudah dipakai**: ubah bagian `ports` di `compose.yaml`
  menjadi `"8081:8080"`, lalu akses http://localhost:8081.
- **Container langsung berhenti**: lihat log dengan `docker compose logs`.
- **Data ingin di-reset**: `docker compose down -v`.
