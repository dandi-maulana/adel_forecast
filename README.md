
---

# 📈 Adel Forecast - Sistem Peramalan Cerdas

**Adel Forecast** adalah aplikasi web berbasis Flask yang dirancang untuk meramalkan jumlah pengunjung (atau data deret waktu lainnya) menggunakan algoritma **Facebook Prophet** yang dioptimalkan dengan **Slime Mould Algorithm (SMA)**.

Aplikasi ini memiliki antarmuka modern (desain ala Gojek) dan mendukung dua metode input data: Import Excel otomatis atau Input Manual via Database (CRUD).

🔗 **Repository:** [https://github.com/dandi-maulana/adel_forecast.git](https://github.com/dandi-maulana/adel_forecast.git)

---

## ✨ Fitur Utama

* **Dual Mode Data Source:**
* 📂 **Excel Mode:** Membaca langsung dari file `adel.xlsx`.
* 🗄️ **Database Mode:** Input, Edit, dan Hapus data langsung dari aplikasi web.


* **Optimasi Cerdas:** Menggunakan *Slime Mould Algorithm* untuk mencari parameter terbaik (Hyperparameter Tuning) bagi Prophet.
* **Visualisasi Interaktif:** Grafik tren, musiman mingguan, dan tahunan menggunakan Chart.js.
* **Manajemen Riwayat:** Menyimpan hasil pengujian (RMSE & MAPE) untuk perbandingan.
* **User Interface Modern:** Desain responsif dan bersih.

---

## 🛠️ Teknologi yang Digunakan

* **Backend:** Python (Flask, Pandas, Numpy, Scikit-learn)
* **Algorithm:** Facebook Prophet, Slime Mould Algorithm (Custom Implementation)
* **Frontend:** HTML5, CSS3, Bootstrap 5, Chart.js, SweetAlert2
* **Database:** SQLite (Built-in)

---

## ⚙️ Prasyarat Instalasi (Wajib Baca)

Aplikasi ini menggunakan library **Prophet**.

1. **Rekomendasi Utama:** Gunakan **Anaconda/Miniconda** (Paling stabil untuk instalasi Prophet).
2. **Alternatif:** Gunakan **PIP** (Standard Python), namun pastikan Python versi 3.8 - 3.12 sudah terinstall.

---

## 🚀 Panduan Instalasi (Langkah demi Langkah)

Pilih salah satu metode di bawah ini sesuai sistem operasi dan tools yang Anda miliki.

### A. Menggunakan Conda (Linux/Ubuntu/Mint) - *Recommended*

1. **Clone Repository:**
```bash
git clone https://github.com/dandi-maulana/adel_forecast.git
cd adel_forecast

```


2. **Buat Environment:**
```bash
conda create -n adel_env python=3.10
conda activate adel_env

```


3. **Install Library:**
```bash
conda install -c conda-forge prophet openpyxl pandas flask scikit-learn

```


4. **Jalankan Aplikasi:**
```bash
python app.py

```



### B. Menggunakan Conda (Windows) - *Recommended*

1. **Buka Anaconda Prompt**.
2. **Clone Repository:**
```cmd
git clone https://github.com/dandi-maulana/adel_forecast.git
cd adel_forecast

```


3. **Buat Environment:**
```cmd
conda create -n adel_env python=3.10
conda activate adel_env

```


4. **Install Library:**
```cmd
conda install -c conda-forge prophet openpyxl pandas flask scikit-learn

```


5. **Jalankan Aplikasi:**
```cmd
python app.py

```



### C. Menggunakan PIP (Tanpa Anaconda)

Jika Anda tidak memiliki Anaconda, Anda bisa menggunakan `pip` bawaan Python. Disarankan menggunakan *Virtual Environment* agar tidak mengganggu sistem.

**1. Clone & Masuk ke Folder:**

```bash
git clone https://github.com/dandi-maulana/adel_forecast.git
cd adel_forecast

```

**2. Buat Virtual Environment:**

* **Windows:**
```cmd
python -m venv venv
venv\Scripts\activate

```


* **Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate

```



**3. Install Library:**

```bash
pip install prophet pandas flask scikit-learn openpyxl

```

*(Catatan: Jika instalasi Prophet gagal di Windows via pip, pastikan Anda telah menginstall "C++ Build Tools" atau beralih menggunakan cara Conda)*.

**4. Jalankan Aplikasi:**

```bash
python app.py

```

---

## 🖥️ Cara Menggunakan Aplikasi

Setelah menjalankan perintah `python app.py`, Anda akan melihat pesan seperti ini di terminal:
`Running on http://127.0.0.1:5000`

Buka browser (Chrome/Firefox) dan kunjungi alamat: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

### 1. Memilih Sumber Data

Di menu **Dashboard (Panel Kiri)**, terdapat toggle "SUMBER DATA":

* **Database Input (OFF):** Menggunakan data yang Anda input manual di menu "Input Data".
* **File Excel (ON):** Menggunakan data dari file `adel.xlsx` yang ada di folder proyek.

### 2. Input Data Manual

Jika memilih mode Database:

1. Klik menu **Input Data** di navbar atas.
2. Isi **Tanggal** dan **Jumlah Pengunjung**.
3. Klik **Simpan Data**.
4. Data bisa diedit atau dihapus melalui tabel di sebelah kanan.

### 3. Menjalankan Peramalan

Di menu **Dashboard**:

1. Tentukan **SMA Settings** (Opsional):
* *Populasi & Iterasi:* Default adalah 5. Semakin tinggi nilainya, semakin akurat hasilnya, namun prosesnya akan **semakin lama**.


2. Klik tombol:
* **Run Baseline:** Menjalankan Prophet dengan pengaturan standar (Cepat).
* **Run Optimasi SMA:** Menjalankan Prophet + Tuning parameter otomatis (Lebih lambat, hasil lebih presisi).


3. Tunggu hingga proses *loading* selesai. Hasil grafik dan nilai Error (RMSE/MAPE) akan muncul.

---

## ❓ Troubleshooting (Masalah Umum)

**Q: Muncul error `ModuleNotFoundError: No module named 'prophet'`?**
A: Library belum terinstall. Ulangi langkah instalasi.

* Via Conda: `conda install -c conda-forge prophet`
* Via Pip: `pip install prophet`

**Q: Muncul error `File adel.xlsx tidak ditemukan`?**
A: Jika Anda memilih mode Excel, pastikan file `adel.xlsx` ada di dalam folder `adel_forecast`. Format kolom harus: `Date` dan `First.Time.Visits`.

**Q: Kenapa proses Optimasi SMA sangat lama?**
A: Algoritma SMA melatih ulang model berkali-kali.

* Solusi: Turunkan nilai **Populasi** dan **Iterasi** di dashboard (misal: Pop=3, Iter=2) jika spesifikasi komputer terbatas.

**Q: Grafik tidak muncul atau error di terminal `Importing plotly failed`?**
A: Abaikan error `plotly` di terminal. Grafik di aplikasi ini menggunakan **Chart.js** yang berjalan di browser, jadi tidak memerlukan plotly di backend.

---
