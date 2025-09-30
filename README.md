# SecureAlgo — Sistem Rekomendasi Algoritma Keamanan

SecureAlgo adalah aplikasi web berbasis Flask yang merekomendasikan algoritma keamanan (terutama enkripsi) berdasarkan kebutuhan pengguna. Sistem menggunakan NLP sederhana (TF‑IDF + cosine similarity) pada korpus ringkasan publikasi/metadata algoritma untuk menemukan kecocokan paling relevan.

## Fitur Utama
- Rekomendasi cerdas berbasis TF‑IDF dan cosine similarity
- Pencegahan input ambigu: sistem tidak mengembalikan hasil jika input terlalu umum atau skor terlalu rendah
- Skor kecocokan pada setiap rekomendasi
- Detail algoritma: judul, tipe data, kelebihan, kekurangan
- Antarmuka modern dan konsisten (halaman Beranda, Tentang, Fitur, Hasil)
- Pintasan keyboard: Enter untuk submit, Shift+Enter untuk baris baru

## Arsitektur Singkat
- Backend: Flask (`app.py`)
- Template: Jinja2 (`templates/*.html`)
- Style: `static/style.css`
- Data: `dataset.json`
- Model cache: `model.pkl` (menyimpan `TfidfVectorizer` + matriks TF‑IDF)

Alur utama:
1. Pengguna memasukkan kebutuhan pada Beranda
2. Input dipreproses: normalisasi, tokenisasi, stopwords (EN+ID), stemming (Porter untuk token latin)
3. Vektorisasi TF‑IDF dan perhitungan cosine similarity
4. Hasil diurutkan dan disaring ambang batas (default 0.05), lalu ditampilkan top‑N (default 3)

## Struktur Proyek
```
recommendsystem/
├─ app.py
├─ dataset.json
├─ model.pkl                 # dibuat otomatis saat pertama kali jalan
├─ templates/
│  ├─ index.html             # Beranda + form pencarian
│  ├─ result.html            # Hasil rekomendasi / pesan tidak ada hasil
│  ├─ about.html             # Halaman Tentang
│  └─ features.html          # Halaman Fitur
├─ static/
│  ├─ style.css
│  └─ particles-config.json
└─ README.md
```

## Instalasi & Menjalankan (Windows)
1. Aktifkan virtualenv (opsional, direkomendasikan):
   ```powershell
   cd C:\Users\ASUS\Desktop\recommendsystem
   .\venv\Scripts\activate
   ```
2. Install dependencies minimal:
   ```powershell
   pip install flask scikit-learn nltk pandas
   ```
3. Unduh resource NLTK (otomatis dipanggil pada runtime). Jika ingin manual:
   ```python
   import nltk
   nltk.download('stopwords')
   nltk.download('punkt')
   ```
4. Jalankan aplikasi:
   ```powershell
   python app.py
   ```
5. Buka browser ke `http://127.0.0.1:5000`.

## Konfigurasi Penting
- Ambang batas kemiripan: `similarity_threshold = 0.05` di `app.py`
- Jumlah hasil teratas: `head(3)` di proses ranking
- Deteksi input ambigu: jika hasil preprocessing kosong atau jumlah token < 2, dianggap ambigu dan tidak menampilkan rekomendasi

## Dataset
`dataset.json` berisi daftar objek dengan atribut (contoh minimal):
```json
{
  "Judul": "...",
  "Abstrak": "...",
  "algoritma": "Nama Algoritma",
  "tipe_data": "Tipe Data",
  "kelebihan": "...",
  "kekurangan": "..."
}
```
Pada saat load, sistem membuat kolom `processed` dari gabungan `Judul + Abstrak + algoritma + tipe_data` yang dipreproses, lalu membangun TF‑IDF. Cache model disimpan ke `model.pkl` agar startup berikutnya lebih cepat.

## Preprocessing
Dilakukan di fungsi `preprocess` (`app.py`):
- Lowercasing dan pembersihan non‑alnum
- Tokenisasi (`nltk.word_tokenize`)
- Stopwords bahasa Inggris + Indonesia (`nltk.corpus.stopwords`)
- Stemming Porter untuk token huruf latin (menghindari stem yang tidak cocok pada kata Indonesia non‑latin)

Catatan: Jika resource NLTK belum tersedia, aplikasi akan mencoba mengunduh saat startup.

## Halaman & Endpoint
- `GET /` — Beranda (form input)
- `POST /` — Proses rekomendasi dan tampilkan `result.html`
- `GET /about` — Penjelasan proyek: tujuan, cara kerja, dataset, nilai
- `GET /features` — Daftar fitur dan nilai tambah aplikasi

## Interaksi Pengguna
- Enter: submit form
- Shift+Enter: baris baru di textarea
- Hasil menampilkan kartu algoritma dengan skor, tipe data, judul, serta toggle detail (kelebihan/kekurangan)
- Jika tidak ada rekomendasi: muncul pesan yang menyarankan input lebih spesifik

## Pengembangan
- Ubah threshold/aturan ambiguous sesuai kebutuhan domain
- Perluas preprocessing (mis. stemmer Bahasa Indonesia) jika dibutuhkan
- Tambahkan metrik lanjutan (BM25, embedding, reranking)
- Tambahkan ekspor hasil (CSV/JSON) pada tombol di `result.html`

## Troubleshooting
- Import warning `sklearn ... could not be resolved`: pastikan `scikit-learn` terpasang pada environment aktif
- NLTK error data tidak ditemukan: jalankan unduhan resource NLTK (lihat bagian Instalasi)
- Performa lambat pertama kali: pembuatan `model.pkl` membutuhkan waktu; berikutnya akan lebih cepat


[![Watch the video](https://img.youtube.com/vi/XYqdpOPZG1k/hqdefault.jpg)](https://youtu.be/XYqdpOPZG1k)
## Lisensi
Proyek ini untuk tujuan edukasi/demonstrasi. Sesuaikan lisensi sesuai kebutuhan Anda.
