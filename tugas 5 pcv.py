"""
5-morphology.py
=========================================================
OPERASI MORFOLOGI: EROSI, DILASI, OPENING, CLOSING
=========================================================
Semua operasi ditulis MANUAL pakai numpy (tanpa cv2.erode,
cv2.dilate, cv2.morphologyEx, cv2.threshold, cv2.cvtColor).
cv2.imread / cv2.imwrite / matplotlib hanya untuk BACA,
SIMPAN & TAMPILKAN.

    Erosi   : objek (putih) menyusut, noise putih kecil hilang
    Dilasi  : objek membesar, lubang kecil tertutup
    Opening : erosi lalu dilasi
    Closing : dilasi lalu erosi

Cara pakai:
    pip install numpy opencv-python matplotlib
    python 5-morphology.py
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt


# =========================================================
# PENGATURAN (ubah sesuai kebutuhan)
# =========================================================
PATH_GAMBAR = "gambar_terang.JPG"
AMBANG = 127      # piksel > AMBANG dianggap objek (putih)
UKURAN_SE = 5     # ukuran structuring element persegi (ganjil: 3, 5, 7, ...)


# =========================================================
# 1. BACA & BINERKAN
# =========================================================
def baca_grayscale_manual(path_gambar):
    """Baca citra lalu ubah ke grayscale manual: 0.299R + 0.587G + 0.114B."""
    img_bgr = cv2.imread(path_gambar)
    if img_bgr is None:
        raise FileNotFoundError(f"Tidak bisa membaca file: {path_gambar}")

    b = img_bgr[:, :, 0].astype(np.float64)
    g = img_bgr[:, :, 1].astype(np.float64)
    r = img_bgr[:, :, 2].astype(np.float64)

    gray = 0.299 * r + 0.587 * g + 0.114 * b
    return np.clip(gray, 0, 255).astype(np.uint8)


def binerkan(img_gray, ambang):
    """Citra biner (bool): True (objek) jika intensitas > ambang."""
    return img_gray > ambang


# =========================================================
# 2. OPERASI MORFOLOGI MANUAL
# =========================================================
def buat_se_persegi(ukuran):
    """Structuring element persegi, semua elemen bernilai True."""
    return np.ones((ukuran, ukuran), dtype=bool)


def _geser(img, dy, dx, nilai_pad, pad):
    """Citra digeser: hasil[i, j] = img[i+dy, j+dx]; di luar tepi diisi nilai_pad."""
    tinggi, lebar = img.shape
    padded = np.full((tinggi + 2 * pad, lebar + 2 * pad), nilai_pad, dtype=bool)
    padded[pad:pad + tinggi, pad:pad + lebar] = img
    return padded[pad + dy:pad + dy + tinggi, pad + dx:pad + dx + lebar]


def erosi(img, se):
    """Erosi: piksel True hanya jika SEMUA piksel di bawah SE bernilai True."""
    cy, cx = se.shape[0] // 2, se.shape[1] // 2
    pad = max(cy, cx)

    hasil = np.ones(img.shape, dtype=bool)
    for a in range(se.shape[0]):
        for b in range(se.shape[1]):
            if se[a, b]:
                hasil &= _geser(img, a - cy, b - cx, True, pad)
    return hasil


def dilasi(img, se):
    """Dilasi: piksel True jika MINIMAL SATU piksel di bawah SE bernilai True."""
    cy, cx = se.shape[0] // 2, se.shape[1] // 2
    pad = max(cy, cx)

    hasil = np.zeros(img.shape, dtype=bool)
    for a in range(se.shape[0]):
        for b in range(se.shape[1]):
            if se[a, b]:
                hasil |= _geser(img, -(a - cy), -(b - cx), False, pad)
    return hasil


def opening(img, se):
    """Opening = erosi lalu dilasi."""
    return dilasi(erosi(img, se), se)


def closing(img, se):
    """Closing = dilasi lalu erosi."""
    return erosi(dilasi(img, se), se)


# =========================================================
# PROGRAM UTAMA
# =========================================================
if __name__ == "__main__":
    gray = baca_grayscale_manual(PATH_GAMBAR)
    print(f"Citra dibaca: {PATH_GAMBAR}  shape={gray.shape}")

    biner = binerkan(gray, AMBANG)
    se = buat_se_persegi(UKURAN_SE)

    img_erosi = erosi(biner, se)
    img_dilasi = dilasi(biner, se)
    img_opening = opening(biner, se)
    img_closing = closing(biner, se)

    # Jumlah piksel objek -> bukti erosi mengecil, dilasi membesar
    print(f"\nSE persegi {UKURAN_SE}x{UKURAN_SE}, ambang = {AMBANG}")
    print(f"{'Citra':<12}{'Piksel objek':>14}")
    for nama, img in [("Biner", biner), ("Erosi", img_erosi), ("Dilasi", img_dilasi),
                      ("Opening", img_opening), ("Closing", img_closing)]:
        print(f"{nama:<12}{int(np.sum(img)):>14,}")

    # Tampilkan: 1 figure, 6 panel
    daftar = [gray / 255.0, biner, img_erosi, img_dilasi, img_opening, img_closing]
    judul = ["Grayscale", f"Biner (ambang {AMBANG})", f"Erosi {UKURAN_SE}x{UKURAN_SE}",
             f"Dilasi {UKURAN_SE}x{UKURAN_SE}", f"Opening {UKURAN_SE}x{UKURAN_SE}",
             f"Closing {UKURAN_SE}x{UKURAN_SE}"]

    fig, ax = plt.subplots(2, 3, figsize=(12, 8))
    for k, a in enumerate(ax.reshape(-1)):
        a.imshow(daftar[k], cmap="gray", vmin=0, vmax=1)
        a.set_title(judul[k])
        a.axis("off")
    plt.tight_layout()
    plt.show()

    # Simpan hasil
    simpan = lambda x: x.astype(np.uint8) * 255
    cv2.imwrite("hasil_biner.png", simpan(biner))
    cv2.imwrite("hasil_erosi.png", simpan(img_erosi))
    cv2.imwrite("hasil_dilasi.png", simpan(img_dilasi))
    cv2.imwrite("hasil_opening.png", simpan(img_opening))
    cv2.imwrite("hasil_closing.png", simpan(img_closing))
    print("\n[OK] Hasil disimpan: hasil_biner/erosi/dilasi/opening/closing.png")
    print("\nSelesai.")
