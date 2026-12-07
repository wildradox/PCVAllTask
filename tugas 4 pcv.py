"""
4-model-warna.py
=========================================================
KONVERSI MODEL WARNA: RGB, CMYK, HSV, HSI
=========================================================
Semua rumus konversi ditulis MANUAL pakai numpy (tanpa
cv2.cvtColor / skimage.color / colorsys). cv2.imread hanya
dipakai untuk membaca file, matplotlib hanya untuk menampilkan.

Konvensi nilai:
    RGB  : 0-255 (uint8) pada input, dihitung dalam skala 0-1
    CMYK : C, M, Y, K  dalam 0-1
    HSV  : H dalam derajat 0-360, S dan V dalam 0-1
    HSI  : H dalam derajat 0-360, S dan I dalam 0-1

Skrip ini TIDAK butuh kamera. Kalau file gambar tidak ditemukan,
otomatis dipakai citra contoh buatan sendiri.

Cara pakai:
    pip install numpy opencv-python matplotlib
    python 4-model-warna.py
"""

import os
import cv2
import numpy as np
import matplotlib.pyplot as plt


# =========================================================
# 0. UTILITAS
# =========================================================
def baca_rgb(path_gambar):
    """Baca citra lalu balik urutan channel BGR -> RGB (manual, tanpa cvtColor)."""
    img_bgr = cv2.imread(path_gambar)
    if img_bgr is None:
        raise FileNotFoundError(f"Tidak bisa membaca file: {path_gambar}")
    return np.ascontiguousarray(img_bgr[:, :, ::-1])


def buat_citra_contoh(ukuran=256):
    """Citra warna buatan (gradasi + blok warna murni) kalau file gambar tidak ada."""
    img = np.zeros((ukuran, ukuran, 3), dtype=np.uint8)
    x = np.linspace(0, 255, ukuran)
    y = np.linspace(0, 255, ukuran)
    xx, yy = np.meshgrid(x, y)

    img[:, :, 0] = xx                # R naik ke kanan
    img[:, :, 1] = yy                # G naik ke bawah
    img[:, :, 2] = 255 - xx          # B turun ke kanan

    s = ukuran // 4
    img[0:s, 0:s] = (255, 0, 0)          # merah
    img[0:s, s:2*s] = (0, 255, 0)        # hijau
    img[0:s, 2*s:3*s] = (0, 0, 255)      # biru
    img[0:s, 3*s:4*s] = (255, 255, 0)    # kuning
    img[s:2*s, 0:s] = (255, 255, 255)    # putih
    img[s:2*s, s:2*s] = (128, 128, 128)  # abu-abu
    img[s:2*s, 2*s:3*s] = (0, 0, 0)      # hitam
    return img


def ke_skala_01(img_rgb):
    """Ubah uint8 0-255 menjadi float 0-1 dan kembalikan channel r, g, b."""
    f = img_rgb.astype(np.float64) / 255.0
    return f[:, :, 0], f[:, :, 1], f[:, :, 2]


def maks3(a, b, c):
    return np.maximum(np.maximum(a, b), c)


def min3(a, b, c):
    return np.minimum(np.minimum(a, b), c)


def bagi_aman(pembilang, penyebut):
    """Pembagian yang menghasilkan 0 (bukan error/NaN) jika penyebut = 0."""
    penyebut_aman = np.where(penyebut == 0, 1.0, penyebut)
    hasil = pembilang / penyebut_aman
    return np.where(penyebut == 0, 0.0, hasil)


# =========================================================
# 1. RGB <-> CMYK
# =========================================================
def rgb_ke_cmyk(img_rgb):
    """
        K = 1 - max(R, G, B)
        C = (1 - R - K) / (1 - K)
        M = (1 - G - K) / (1 - K)
        Y = (1 - B - K) / (1 - K)
    Jika K = 1 (hitam murni) maka C = M = Y = 0.
    """
    r, g, b = ke_skala_01(img_rgb)
    k = 1.0 - maks3(r, g, b)
    penyebut = 1.0 - k

    c = bagi_aman(1.0 - r - k, penyebut)
    m = bagi_aman(1.0 - g - k, penyebut)
    y = bagi_aman(1.0 - b - k, penyebut)
    return c, m, y, k


def cmyk_ke_rgb(c, m, y, k):
    """R = 255 * (1 - C) * (1 - K), dst."""
    r = 255.0 * (1.0 - c) * (1.0 - k)
    g = 255.0 * (1.0 - m) * (1.0 - k)
    b = 255.0 * (1.0 - y) * (1.0 - k)
    return np.clip(np.round(np.stack([r, g, b], axis=2)), 0, 255).astype(np.uint8)


# =========================================================
# 2. RGB <-> HSV
# =========================================================
def rgb_ke_hsv(img_rgb):
    """
        V = max(R, G, B)
        S = (max - min) / max
        H = 60 * ((G-B)/delta mod 6)    jika max = R
          = 60 * ((B-R)/delta + 2)      jika max = G
          = 60 * ((R-G)/delta + 4)      jika max = B
    """
    r, g, b = ke_skala_01(img_rgb)
    mx = maks3(r, g, b)
    mn = min3(r, g, b)
    delta = mx - mn

    v = mx
    s = bagi_aman(delta, mx)

    d_aman = np.where(delta == 0, 1.0, delta)
    h = np.zeros_like(mx)

    mask_r = (delta > 0) & (mx == r)
    mask_g = (delta > 0) & (mx == g) & ~mask_r
    mask_b = (delta > 0) & (mx == b) & ~mask_r & ~mask_g

    h = np.where(mask_r, 60.0 * (((g - b) / d_aman) % 6.0), h)
    h = np.where(mask_g, 60.0 * ((b - r) / d_aman + 2.0), h)
    h = np.where(mask_b, 60.0 * ((r - g) / d_aman + 4.0), h)
    return h, s, v


def hsv_ke_rgb(h, s, v):
    c = v * s
    x = c * (1.0 - np.abs((h / 60.0) % 2.0 - 1.0))
    m = v - c

    r = np.zeros_like(h)
    g = np.zeros_like(h)
    b = np.zeros_like(h)

    sektor = np.floor(h / 60.0).astype(int) % 6
    tabel = [
        (c, x, 0), (x, c, 0), (0, c, x),
        (0, x, c), (x, 0, c), (c, 0, x),
    ]
    for idx, (rr, gg, bb) in enumerate(tabel):
        mask = sektor == idx
        r = np.where(mask, rr, r)
        g = np.where(mask, gg, g)
        b = np.where(mask, bb, b)

    hasil = 255.0 * np.stack([r + m, g + m, b + m], axis=2)
    return np.clip(np.round(hasil), 0, 255).astype(np.uint8)


# =========================================================
# 3. RGB <-> HSI
# =========================================================
def rgb_ke_hsi(img_rgb):
    """
        I = (R + G + B) / 3
        S = 1 - min(R,G,B) / I
        theta = arccos( 0.5*((R-G)+(R-B)) / sqrt((R-G)^2 + (R-B)(G-B)) )
        H = theta           jika B <= G
          = 360 - theta     jika B > G
    """
    r, g, b = ke_skala_01(img_rgb)

    i = (r + g + b) / 3.0
    mn = min3(r, g, b)
    s = 1.0 - bagi_aman(mn, i)
    s = np.where(i == 0, 0.0, s)

    pembilang = 0.5 * ((r - g) + (r - b))
    penyebut = np.sqrt((r - g) ** 2 + (r - b) * (g - b))
    cos_theta = np.clip(bagi_aman(pembilang, penyebut), -1.0, 1.0)
    theta = np.degrees(np.arccos(cos_theta))

    h = np.where(b > g, 360.0 - theta, theta)
    h = np.where(penyebut == 0, 0.0, h)   # abu-abu: hue tidak terdefinisi -> 0
    return h, s, i


def hsi_ke_rgb(h, s, i):
    """Konversi balik HSI -> RGB, dibagi 3 sektor (0-120, 120-240, 240-360 derajat)."""
    r = np.zeros_like(h)
    g = np.zeros_like(h)
    b = np.zeros_like(h)

    def faktor(hs):
        rad = np.radians(hs)
        return 1.0 + s * np.cos(rad) / np.cos(np.radians(60.0) - rad)

    m1 = h < 120
    m2 = (h >= 120) & (h < 240)
    m3 = h >= 240

    # Sektor 1 (RG): B terkecil
    b1 = i * (1.0 - s)
    r1 = i * faktor(h)
    g1 = 3.0 * i - (r1 + b1)

    # Sektor 2 (GB): R terkecil
    h2 = h - 120.0
    r2 = i * (1.0 - s)
    g2 = i * faktor(h2)
    b2 = 3.0 * i - (r2 + g2)

    # Sektor 3 (BR): G terkecil
    h3 = h - 240.0
    g3 = i * (1.0 - s)
    b3 = i * faktor(h3)
    r3 = 3.0 * i - (g3 + b3)

    r = np.where(m1, r1, np.where(m2, r2, r3))
    g = np.where(m1, g1, np.where(m2, g2, g3))
    b = np.where(m1, b1, np.where(m2, b2, b3))

    hasil = 255.0 * np.stack([r, g, b], axis=2)
    return np.clip(np.round(hasil), 0, 255).astype(np.uint8)


# =========================================================
# 4. TABEL CONTOH WARNA MURNI (berguna untuk laporan)
# =========================================================
def cetak_tabel_contoh():
    contoh = [
        ("Merah",   (255, 0, 0)),
        ("Hijau",   (0, 255, 0)),
        ("Biru",    (0, 0, 255)),
        ("Kuning",  (255, 255, 0)),
        ("Putih",   (255, 255, 255)),
        ("Hitam",   (0, 0, 0)),
        ("Abu-abu", (128, 128, 128)),
        ("Oranye",  (255, 128, 0)),
    ]
    img = np.array([[w] for _, w in contoh], dtype=np.uint8)  # bentuk (N, 1, 3)

    c, m, y, k = rgb_ke_cmyk(img)
    hv, sv, vv = rgb_ke_hsv(img)
    hi, si, ii = rgb_ke_hsi(img)

    print("\n" + "=" * 100)
    print(f"{'Warna':<9}{'RGB':<16}{'CMYK (C,M,Y,K)':<28}{'HSV (H,S,V)':<24}{'HSI (H,S,I)'}")
    print("=" * 100)
    for n, (nama, rgb) in enumerate(contoh):
        cmyk_txt = f"({c[n,0]:.2f}, {m[n,0]:.2f}, {y[n,0]:.2f}, {k[n,0]:.2f})"
        hsv_txt = f"({hv[n,0]:.0f}, {sv[n,0]:.2f}, {vv[n,0]:.2f})"
        hsi_txt = f"({hi[n,0]:.0f}, {si[n,0]:.2f}, {ii[n,0]:.2f})"
        print(f"{nama:<9}{str(rgb):<16}{cmyk_txt:<28}{hsv_txt:<24}{hsi_txt}")


# =========================================================
# 5. VISUALISASI
# =========================================================
def tampilkan_channel(img_rgb, judul_model, channel, nama_channel, hue_index=None):
    """
    Satu figure: citra asli + tiap channel model warna.
    hue_index = posisi channel Hue (0-360) supaya diberi colormap 'hsv'.
    """
    n = len(channel)
    fig, ax = plt.subplots(1, n + 1, figsize=(3.5 * (n + 1), 3.8))

    ax[0].imshow(img_rgb)
    ax[0].set_title("Asli (RGB)")
    ax[0].axis("off")

    for k in range(n):
        if k == hue_index:
            ax[k + 1].imshow(channel[k], cmap="hsv", vmin=0, vmax=360)
        else:
            ax[k + 1].imshow(channel[k], cmap="gray", vmin=0, vmax=1)
        ax[k + 1].set_title(f"{judul_model}: {nama_channel[k]}")
        ax[k + 1].axis("off")

    plt.tight_layout()
    plt.show()


def tampilkan_channel_rgb(img_rgb):
    r = img_rgb[:, :, 0].astype(np.float64) / 255.0
    g = img_rgb[:, :, 1].astype(np.float64) / 255.0
    b = img_rgb[:, :, 2].astype(np.float64) / 255.0
    tampilkan_channel(img_rgb, "RGB", [r, g, b], ["R", "G", "B"])


# =========================================================
# PROGRAM UTAMA
# =========================================================
if __name__ == "__main__":
    # -----------------------------------------------------
    # UBAH PATH INI SESUAI FILE GAMBAR ANDA
    # -----------------------------------------------------
    PATH_GAMBAR = "gambar_terang.jpg"

    if os.path.exists(PATH_GAMBAR):
        img_rgb = baca_rgb(PATH_GAMBAR)
        print(f"Citra dibaca: {PATH_GAMBAR}  shape={img_rgb.shape}")
    else:
        img_rgb = buat_citra_contoh()
        print(f"[INFO] {PATH_GAMBAR} tidak ditemukan -> memakai citra contoh buatan.")

    # ---------- Konversi ke semua model warna ----------
    c, m, y, k = rgb_ke_cmyk(img_rgb)
    h_hsv, s_hsv, v_hsv = rgb_ke_hsv(img_rgb)
    h_hsi, s_hsi, i_hsi = rgb_ke_hsi(img_rgb)

    # ---------- Tabel warna murni ----------
    cetak_tabel_contoh()

    # ---------- Uji konversi balik (harus kembali ke citra asli) ----------
    print("\nUji konversi balik (selisih maksimum terhadap citra RGB asli):")
    selisih_cmyk = np.abs(cmyk_ke_rgb(c, m, y, k).astype(int) - img_rgb.astype(int)).max()
    selisih_hsv = np.abs(hsv_ke_rgb(h_hsv, s_hsv, v_hsv).astype(int) - img_rgb.astype(int)).max()
    selisih_hsi = np.abs(hsi_ke_rgb(h_hsi, s_hsi, i_hsi).astype(int) - img_rgb.astype(int)).max()
    print(f"  CMYK -> RGB : {selisih_cmyk}")
    print(f"  HSV  -> RGB : {selisih_hsv}")
    print(f"  HSI  -> RGB : {selisih_hsi}")
    print("  (0 atau 1 berarti konversi benar; 1 muncul karena pembulatan)")

    # ---------- Tampilkan ----------
    tampilkan_channel_rgb(img_rgb)
    tampilkan_channel(img_rgb, "CMYK", [c, m, y, k], ["C", "M", "Y", "K"])
    tampilkan_channel(img_rgb, "HSV", [h_hsv, s_hsv, v_hsv], ["H", "S", "V"], hue_index=0)
    tampilkan_channel(img_rgb, "HSI", [h_hsi, s_hsi, i_hsi], ["H", "S", "I"], hue_index=0)

    print("\nSelesai.")
