---
name: clipper
description: Skill pemotongan & pengemasan klip pendek (podcast, interview, ceramah, talking-head, vlog bicara, dsb.) ke rasio target (default 9:16 1080x1920 atau sesuai instruksi).
---

# Skill: Video Clipper

Gunakan skill ini saat user meminta mengubah video berdurasi panjang/mentah menjadi klip pendek berretensi tinggi. **Instruksi spesifik user (rasio, warna, gaya subtitle, atau durasi) selalu mengalahkan default di bawah.**

## 1. Analisis Audio, Jump-Cut & Kebersihan Subtitle
1. Ekstrak audio ke `/tmp/` lalu transkrip lengkap dengan word-level timestamps (`faster-whisper`).
2. Pilih segmen paling padat/bernilai, lalu potong jeda hening panjang (`> 0.35s`) atau filler yang mengganggu tanpa memotong suku kata awal/akhir.
3. Bersihkan duplikasi frasa di perbatasan jump-cut memakai `dedupe_jumpcut_subtitles()` dari `scripts/py_compositor_utils.py`.
4. Gaya subtitle default (kecuali user minta lain): maksimal **3 kata** per frasa, 1 warna solid (`#FFFFFF`), ukuran besar, kontras tinggi (drop-shadow tebal + stroke/pill gelap tipis) agar tetap terbaca di atas pakaian atau latar terang.

## 2. Tracking Subjek / Pembicara (`16:9` -> `9:16` bila vertikal)
1. **Multi-Subjek / Multi-Pembicara:** DILARANG langsung mengambil indeks wajah pertama (`faces[0]`) dari detektor. Ambil sampel visual per shot dan verifikasi lewat gambar (`read_file`) untuk memastikan koordinat `cx` mengunci orang yang sedang aktif berbicara.
2. Haluskan perpindahan crop horizontal memakai `smooth_cx_track()` agar transisi kamera mulus.

## 3. Depth 3-Layer, Safe Zone & Dinamika Visual
1. Pastikan video sumber/bg dibaca sekuensial (`iter_frames_sequential`), ditulis via `FFmpegFrameWriter` (`-g 30 -bf 0`), dan diverifikasi `verify_video_integrity()` sebelum menjalankan `rembg`.
2. **Safe Zone Vertikal (9:16):** Jaga hook judul (`0–3s`), teks highlight, dan subtitle berada di dalam rentang aman **`top >= 200px`** dan **`bottom <= 1560px`**.
3. **Efek 3-Layer (muncul di belakang subjek):**
   - Layer bawah: video background; Layer tengah: teks/ilustrasi besar; Layer atas: cutout subjek (`rembg`).
   - Posisikan teks besar belakang subjek di **ketinggian bahu/leher atau melebar di sisi kiri–kanan**, bukan tertutup bagian atas kepala/rambut.
4. **Zoom, Vignette, B-Roll & SFX:**
   - Punch zoom halus (`1.0x -> 1.12x` dengan easing) di kata kunci.
   - Vignette radial menguat halus saat momen dramatis/penekanan.
   - Tambahkan ilustrasi/B-Roll (mis. via **Nano Banana**, kompres `< 2 MB`) setiap `4–6 detik` di poin penting jika cocok dengan tema.
   - Mix SFX ringan (`make_sfx_wavs()` bebas `NaN`: *whoosh*, *pop*, *riser*) dengan vokal utama.
