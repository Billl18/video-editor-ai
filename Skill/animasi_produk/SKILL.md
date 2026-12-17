---
name: animasi_produk
description: Skill pembuatan video motion graphics / animasi showcase produk dari foto produk, aset grafis, atau gambar hasil generate.
---

# Skill: Animasi & Showcase Produk

Gunakan skill ini saat user ingin membuat video promosi/animasi produk (dari 1 atau beberapa foto produk, mockup, atau aset visual). **Instruksi spesifik user selalu menjadi prioritas utama.**

## 1. Persiapan Aset & Staging
1. Jika aset produk masih memiliki latar belakang ramai dan user butuh visual bersih, bersihkan background dengan `rembg` atau generate backdrop studio/lifestyle pelengkap memakai **Nano Banana** (jaga ukuran gambar `< 2 MB`).
2. Gunakan kanvas sesuai platform target (`1080x1920` untuk Reels/TikTok/Shorts, `1080x1080` untuk feed, `1920x1080` untuk landscape).

## 2. Koreografi Motion & Tipografi
1. **Gerakan Produk yang Hidup:** Hindari gambar statis—terapkan kombinasi *smooth entrance* (`scale` + `ease_out_cubic`), *subtle floating/parallax* antar layer (latar belakang, bayangan lantai/drop-shadow bergerak terpisah dari produk), dan *slow push-in* kamera.
2. **Kinetic Typography & Callout Fitur:**
   - Tampilkan nama produk, 2–3 keunggulan singkat, atau garis callout yang menunjuk ke bagian produk dengan animasi bertahap (staggered reveal).
   - Pastikan tipografi kontras dan jauh dari tepi layar (Safe Zone).
3. **Pacing Multi-Slide / Multi-Angle:** Pisahkan menjadi beberapa beat berdurasi `1.5–3 detik` per fokus fitur, tutup dengan *end-card* / CTA yang bersih.

## 3. Audio, Render & QA
- Tambahkan SFX modern bersih (*whoosh* pergantian slide, *pop* saat badge/callout muncul, *riser* masuk ke hero shot) memakai `make_sfx_wavs()`.
- Tetap lint `index.html` bila memakai HyperFrames (`--lint-only`); jika `localhost` diblokir di sandbox (`ERR_BLOCKED_BY_ADMINISTRATOR`), render mulus dengan `FFmpegFrameWriter` + Pillow/OpenCV lalu cek `verify_video_integrity()` dan preview thumbnail sheet sebelum dikirim.
