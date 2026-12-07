# PCV-Tasks — Pengolahan Citra Digital

Kumpulan program Python untuk tugas **Pengolahan Citra Digital**, dari operasi dasar citra, transformasi intensitas, ekualisasi histogram, filter spasial, konversi model warna, sampai operasi morfologi — semuanya dihitung manual memakai **NumPy**, tanpa mengandalkan fungsi jadi dari OpenCV untuk proses intinya.

---

## 📋 Daftar Isi

* [Ringkasan Tugas](#-ringkasan-tugas)
* [Teknologi yang Digunakan](#-teknologi-yang-digunakan)
* [Struktur Folder](#-struktur-folder)
* [Instalasi](#-instalasi)
* [Persiapan File Gambar](#-persiapan-file-gambar)
* [Tugas 1 — Statistik & Patch Citra](#-tugas-1--statistik--patch-citra)
* [Tugas 2 — Transformasi Intensitas & Ekualisasi Histogram](#-tugas-2--transformasi-intensitas--ekualisasi-histogram)
* [Tugas 3 — Filter Spasial](#-tugas-3--filter-spasial)
* [Tugas 4 — Konversi Model Warna](#-tugas-4--konversi-model-warna)
* [Tugas 5 — Operasi Morfologi](#-tugas-5--operasi-morfologi)
* [Catatan](#-catatan)
* [Lisensi](#-lisensi)

---

## 📖 Ringkasan Tugas

| Tugas | File | Fokus |
|---|---|---|
| 1 | `tugas 1 pcv.py` | Baca citra, statistik piksel, patch 8×8, rasio kompresi, konversi warna |
| 2 | `tugas 2 pcv.py` | Transformasi intensitas (negatif, log, power-law, contrast stretching) & ekualisasi histogram manual |
| 3 | `tugas 3 pcv.py` | Konvolusi 2D manual: smoothing, sharpening, edge detection, median filter |
| 4 | `tugas 4 pcv.py` | Konversi model warna RGB ↔ CMYK, HSV, HSI |
| 5 | `tugas 5 pcv.py` | Operasi morfologi: erosi, dilasi, opening, closing |

Aturan yang dipegang di Tugas 2 sampai 5: **dilarang** memakai fungsi bawaan OpenCV/NumPy/package lain untuk proses citranya (`cv2.equalizeHist`, `cv2.LUT`, `cv2.filter2D`, `cv2.GaussianBlur`, `cv2.Sobel`, `cv2.cvtColor`, `cv2.erode`, `cv2.dilate`, `cv2.morphologyEx`, `np.histogram`, dsb). Semua histogram, LUT, konvolusi, konversi warna, dan operasi morfologi dihitung sendiri lewat operasi array NumPy. `cv2.imread`/`cv2.imwrite`/`matplotlib` hanya dipakai untuk baca, simpan & tampilkan, bukan untuk memproses.

---

## 🛠 Teknologi yang Digunakan

* **Python 3**
* **NumPy** — array & operasi matematika citra
* **OpenCV** — baca/tulis file gambar saja
* **Matplotlib** — visualisasi citra & histogram

---

## 📁 Struktur Folder

```text
pcv-tasks/
│
├── tugas 1 pcv.py
├── tugas 2 pcv.py
├── tugas 3 pcv.py
├── tugas 4 pcv.py
├── tugas 5 pcv.py
├── README.md
│
├── gambar_terang.JPG
├── gambar_gelap.JPG
├── gambar_kontras_rendah.JPG
│
├── HASIL TUGAS 4.png
└── HASIL TUGAS 5.png
```

File hasil (`hasil_*.png`) dibuat otomatis oleh Tugas 1, 2, 3, dan 5 di folder yang sama saat script dijalankan.

---

## 💻 Instalasi

```bash
pip install numpy opencv-python matplotlib
```

Cek instalasi:

```bash
pip list
```

Pastikan `numpy`, `opencv-python`, dan `matplotlib` muncul di daftar.

---

## 🖼 Persiapan File Gambar

Siapkan tiga gambar dengan nama berikut, taruh di folder yang sama dengan script:

| File | Fungsi |
|---|---|
| `gambar_terang.JPG` | Citra dengan kondisi terang |
| `gambar_gelap.JPG` | Citra dengan kondisi gelap |
| `gambar_kontras_rendah.JPG` | Citra dengan kontras rendah |

Kalau nama file gambar kamu berbeda, ubah variabel `PATH_TERANG`/`PATH_GAMBAR` di bagian atas tiap script sesuai nama file kamu.

---

## 🔹 Tugas 1 — Statistik & Patch Citra

Jalankan:

```bash
python "tugas 1 pcv.py"
```

Mencakup:

1. **Uji lingkungan** — baca & tampilkan satu foto, konversi BGR→RGB untuk ditampilkan lewat Matplotlib.
2. **Statistik citra** — `shape`, `dtype`, min, max, mean dari tiga citra (terang, gelap, kontras rendah).
3. **Patch 8×8** — mengambil potongan 8×8 piksel dari titik paling gelap dan paling terang (dicari lewat citra grayscale).
4. **Rasio kompresi** — membandingkan ukuran data mentah (`tinggi × lebar × channel × byte`) dengan ukuran file di disk.
5. **Bonus**: menu konversi warna (grayscale, red/blue/green/yellow-scale), hasil disimpan sebagai `.png` — contoh: `gambar_terang_grayscale.png`.

| Asli | Grayscale |
|---|---|
| ![asli](gambar_terang.JPG) | ![grayscale](gambar_terang_grayscale.png) |

<details>
<summary>Contoh output terminal</summary>

```text
Citra   : gambar_terang.JPG
  shape : (720, 1280, 3)
  dtype : uint8
  min   : 0
  max   : 255
  mean  : 142.37

Ukuran data mentah     : 2,764,800 byte
Ukuran file di disk    : 345,600 byte
Rasio kompresi         : 8.00 : 1
```

</details>

---

## 🔹 Tugas 2 — Transformasi Intensitas & Ekualisasi Histogram

Jalankan:

```bash
python "tugas 2 pcv.py"
```

Semua histogram, PDF, CDF, dan LUT dihitung manual (loop per level intensitas 0–255), tanpa `np.histogram`/`np.bincount`/`cv2.equalizeHist`/`cv2.LUT`.

**Fungsi utama:**

| Fungsi | Kegunaan |
|---|---|
| `baca_grayscale_manual()` | Konversi ke grayscale manual: `0.299R + 0.587G + 0.114B` |
| `transformasi_negatif()` | `s = (L-1) - r`, membalik gelap↔terang |
| `transformasi_log()` | `s = c·log(1+r)`, memperjelas detail area gelap |
| `transformasi_power_law()` | Gamma correction: `s = c·r^γ` (γ<1 lebih terang, γ>1 lebih gelap) |
| `peregangan_kontras()` | Contrast stretching piecewise-linear 2 titik kontrol |
| `hitung_histogram_manual()` | Hitung kemunculan tiap level intensitas |
| `hitung_pdf()` / `hitung_cdf_manual()` | Probability & cumulative distribution function |
| `ekualisasi_histogram_manual()` | Histogram → PDF → CDF → LUT → terapkan ke citra |

**Hasil yang disimpan:** `hasil_negatif.png`, `hasil_log.png`, `hasil_ekualisasi.png`

### Contoh hasil

| Asli | Negatif | Log |
|---|---|---|
| ![asli](gambar_kontras_rendah.JPG) | ![negatif](hasil_negatif.png) | ![log](hasil_log.png) |

| Sebelum Ekualisasi | Sesudah Ekualisasi |
|---|---|
| ![sebelum](gambar_kontras_rendah.JPG) | ![sesudah](hasil_ekualisasi.png) |

> Gambar di atas otomatis muncul setelah kamu menjalankan `tugas 2 pcv.py` dan file `hasil_*.png` sudah ada di folder yang sama dengan README ini.

---

## 🔹 Tugas 3 — Filter Spasial

Jalankan:

```bash
python "tugas 3 pcv.py"
```

Inti tugas ini adalah **konvolusi 2D manual** (`konvolusi_2d()`): kernel digeser piksel demi piksel di atas citra (dengan zero-padding manual), dikalikan elemen-per-elemen, lalu dijumlahkan — tanpa `cv2.filter2D`.

**Filter yang didemonstrasikan:**

| Kategori | Filter | Fungsi |
|---|---|---|
| Smoothing | Mean filter | `buat_kernel_mean()` |
| Smoothing | Gaussian filter | `buat_kernel_gaussian()` |
| Smoothing (non-linear) | Median filter | `filter_median_manual()` — pakai median tetangga, bukan konvolusi, cocok untuk noise salt & pepper |
| Sharpening | Kernel penajaman 3×3 | `buat_kernel_sharpen()` |
| Edge Detection | Sobel X, Sobel Y, magnitude | `deteksi_tepi_sobel()` |
| Edge Detection | Laplacian | `buat_kernel_laplacian()` |

**Hasil yang disimpan:** `hasil_mean.png`, `hasil_gaussian.png`, `hasil_median.png`, `hasil_sharpen.png`, `hasil_sobel_magnitude.png`, `hasil_laplacian.png`

### Contoh hasil

**Smoothing:**

| Asli | Mean 3×3 | Gaussian 5×5 | Median 3×3 |
|---|---|---|---|
| ![asli](gambar_terang.JPG) | ![mean](hasil_mean.png) | ![gaussian](hasil_gaussian.png) | ![median](hasil_median.png) |

**Sharpening:**

| Asli | Sharpening |
|---|---|
| ![asli](gambar_terang.JPG) | ![sharpen](hasil_sharpen.png) |

**Edge Detection:**

| Sobel Magnitude | Laplacian |
|---|---|
| ![sobel](hasil_sobel_magnitude.png) | ![laplacian](hasil_laplacian.png) |

---

## 🔹 Tugas 4 — Konversi Model Warna

Jalankan:

```bash
python "tugas 4 pcv.py"
```

Semua rumus konversi ditulis manual dengan NumPy (tanpa `cv2.cvtColor`, `skimage.color`, atau `colorsys`). Tiap model punya konversi **dari RGB** dan **kembali ke RGB**, supaya hasilnya bisa diuji.

**Konvensi nilai:**

| Model | Rentang nilai |
|---|---|
| RGB | 0–255 (`uint8`) pada input, dihitung dalam skala 0–1 |
| CMYK | C, M, Y, K dalam 0–1 |
| HSV | H dalam derajat 0–360, S dan V dalam 0–1 |
| HSI | H dalam derajat 0–360, S dan I dalam 0–1 |

**Rumus utama:**

| Model | Rumus |
|---|---|
| CMYK | `K = 1 − max(R,G,B)`, `C = (1 − R − K)/(1 − K)`, dst. untuk M dan Y |
| HSV | `V = max`, `S = (max − min)/max`, `H` dihitung per sektor tergantung channel yang paling besar |
| HSI | `I = (R+G+B)/3`, `S = 1 − min/I`, `H = θ` jika `B ≤ G`, selain itu `360° − θ` |

**Fungsi utama:**

| Fungsi | Kegunaan |
|---|---|
| `rgb_ke_cmyk()` / `cmyk_ke_rgb()` | RGB ↔ CMYK |
| `rgb_ke_hsv()` / `hsv_ke_rgb()` | RGB ↔ HSV |
| `rgb_ke_hsi()` / `hsi_ke_rgb()` | RGB ↔ HSI (konversi balik dibagi 3 sektor hue) |
| `bagi_aman()` | Pembagian yang menghasilkan 0 (bukan NaN) saat penyebut 0, misalnya pada piksel hitam/abu-abu |
| `cetak_tabel_contoh()` | Mencetak tabel nilai warna murni di terminal (berguna untuk laporan) |
| `tampilkan_channel()` | Menampilkan citra asli + tiap channel model warna |

Kalau file gambar tidak ditemukan, script otomatis memakai citra contoh buatan sendiri (gradasi + blok warna murni), jadi tidak butuh kamera maupun file tambahan.

**Contoh nilai warna murni** (hasil `cetak_tabel_contoh()`):

| Warna | RGB | CMYK (C, M, Y, K) | HSV (H, S, V) | HSI (H, S, I) |
|---|---|---|---|---|
| Merah | (255, 0, 0) | (0.00, 1.00, 1.00, 0.00) | (0, 1.00, 1.00) | (0, 1.00, 0.33) |
| Hijau | (0, 255, 0) | (1.00, 0.00, 1.00, 0.00) | (120, 1.00, 1.00) | (120, 1.00, 0.33) |
| Biru | (0, 0, 255) | (1.00, 1.00, 0.00, 0.00) | (240, 1.00, 1.00) | (240, 1.00, 0.33) |
| Kuning | (255, 255, 0) | (0.00, 0.00, 1.00, 0.00) | (60, 1.00, 1.00) | (60, 1.00, 0.67) |
| Putih | (255, 255, 255) | (0.00, 0.00, 0.00, 0.00) | (0, 0.00, 1.00) | (0, 0.00, 1.00) |
| Hitam | (0, 0, 0) | (0.00, 0.00, 0.00, 1.00) | (0, 0.00, 0.00) | (0, 0.00, 0.00) |
| Abu-abu | (128, 128, 128) | (0.00, 0.00, 0.00, 0.50) | (0, 0.00, 0.50) | (0, 0.00, 0.50) |
| Oranye | (255, 128, 0) | (0.00, 0.50, 1.00, 0.00) | (30, 1.00, 1.00) | (30, 1.00, 0.50) |

**Uji konversi balik:** script menghitung selisih maksimum antara citra asli dan hasil RGB → model warna → RGB. Nilai **0 atau 1** (1 muncul karena pembulatan) berarti konversinya benar.

### Hasil

![Hasil Tugas 4](HASIL%20TUGAS%204.png)

**Cara membaca hasil:**

* **Channel S (HSV & HSI) gelap** — foto berawan warnanya pucat (hijau kelabu), jadi saturasinya rendah.
* **Channel K (CMYK) terang di area pohon** — karena `K = 1 − max(R,G,B)`, area gelap punya K tinggi, sedangkan langit yang terang punya K rendah.
* **Langit berwarna merah di channel Hue** — langit hampir putih/abu-abu sehingga hue-nya tidak terdefinisi; script memberi nilai 0, yang pada colormap `hsv` tampil sebagai merah.

---

## 🔹 Tugas 5 — Operasi Morfologi

Jalankan:

```bash
python "tugas 5 pcv.py"
```

Operasi morfologi pada citra biner ditulis manual dengan NumPy (tanpa `cv2.erode`, `cv2.dilate`, `cv2.morphologyEx`, `cv2.threshold`). Alurnya: foto → grayscale manual → biner (threshold) → keempat operasi dengan structuring element (SE) persegi.

| Operasi | Cara kerja | Efek |
|---|---|---|
| **Erosi** | Piksel tetap putih hanya jika **seluruh** area SE di sekitarnya putih | Objek putih menyusut, noise putih kecil hilang |
| **Dilasi** | Piksel jadi putih jika **minimal satu** piksel di bawah SE putih | Objek putih membesar, lubang kecil tertutup |
| **Opening** | Erosi lalu dilasi | Membuang noise putih kecil, objek besar relatif tetap |
| **Closing** | Dilasi lalu erosi | Menutup lubang hitam kecil, objek besar relatif tetap |

**Pengaturan** (bagian atas file, bisa diubah):

```python
PATH_GAMBAR = "gambar_terang.JPG"   # foto yang dipakai
AMBANG = 127                        # piksel > AMBANG dianggap objek (putih)
UKURAN_SE = 5                       # ukuran SE persegi (ganjil: 3, 5, 7, ...)
```

**Fungsi utama:**

| Fungsi | Kegunaan |
|---|---|
| `baca_grayscale_manual()` | Baca citra & ubah ke grayscale manual |
| `binerkan()` | Threshold: `True` (objek) jika intensitas > ambang |
| `buat_se_persegi()` | Membuat structuring element persegi |
| `erosi()` / `dilasi()` | Operasi dasar (geser citra per elemen SE, lalu AND / OR) |
| `opening()` / `closing()` | Gabungan erosi–dilasi dan dilasi–erosi |

**Hasil yang disimpan:** `hasil_biner.png`, `hasil_erosi.png`, `hasil_dilasi.png`, `hasil_opening.png`, `hasil_closing.png`

### Hasil

![Hasil Tugas 5](HASIL%20TUGAS%205.png)

**Cara membaca hasil:** objek = **putih = bagian yang terang** (langit dan jalan), sedangkan pohon yang gelap menjadi latar (hitam).

* **Erosi** — area putih menyusut sehingga pohon tampak menebal.
* **Dilasi** — area putih membesar dan celah kecil antar ranting tertutup putih.
* **Opening** — bintik putih kecil yang terisolasi hilang, area putih besar hampir tidak berubah.
* **Closing** — bintik hitam kecil di dalam area putih (langit dan jalan) tertutup, area besar tetap utuh.

---

## ⚠️ Catatan

1. Pastikan nama file gambar di tiap script (`PATH_TERANG`, `PATH_GAMBAR`, dll) sesuai dengan file gambar kamu. Nama file di GitHub bersifat *case-sensitive*: `.JPG` dan `.jpg` dianggap berbeda.
2. OpenCV membaca gambar dalam urutan channel **BGR**, bukan RGB — konversi ke grayscale di Tugas 2, 3, dan 5 dilakukan manual dengan rumus luminance, bukan `cv2.cvtColor`; di Tugas 4, channel dibalik manual lewat slicing array.
3. Nilai piksel `uint8` berada di rentang **0–255**; fungsi transformasi melakukan `clip` ke rentang ini sebelum dikonversi ke `uint8`.
4. Tugas 2 & 3 memproses citra secara **grayscale** (2D), Tugas 4 memakai citra **berwarna** (3 channel), dan Tugas 5 memakai citra **biner** (hanya `True`/`False`).
5. Untuk citra berukuran besar, konvolusi manual (loop piksel per piksel) di Tugas 3 bisa terasa lambat — ini wajar karena tujuannya menunjukkan mekanisme konvolusi, bukan performa.
6. Gambar hasil (`hasil_*.png`) dibuat otomatis di folder yang sama saat script dijalankan; commit/upload file-file ini kalau ingin README menampilkan hasil secara langsung di GitHub.
7. Gambar `HASIL TUGAS 4.png` dan `HASIL TUGAS 5.png` harus berada di folder yang sama dengan `README.md`. Karena nama file mengandung spasi, di README ditulis sebagai `HASIL%20TUGAS%204.png`.

---

## 📄 Lisensi

Proyek ini dibuat untuk keperluan pembelajaran.
