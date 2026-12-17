---
name: vlog_footage
description: Skill editing rangkaian video footage, vlog, cinematic recap, atau dokumenter pendek dalam rasio 9:16, 16:9, maupun 1:1.
---

# Skill: Vlog & Footage Editor

Gunakan skill ini saat user menggabungkan atau memoles klip footage/vlog menjadi satu video utuh yang mengalir enak ditonton. **Instruksi spesifik user (rasio, musik, durasi, gaya teks) selalu menjadi prioritas utama.**

## 1. Struktur Alur & Pacing Footage
1. Gunakan resolusi/rasio sesuai kebutuhan footage atau permintaan user (`1920x1080`, `1080x1920`, atau `1080x1080`); jangan memaksa crop wajah jika footage berupa pemandangan, aksi, atau produk B-Roll.
2. Susun urutan klip sesuai alur cerita (Hook visual kuat di `0–2.5 detik` pertama -> Build-up -> Climax/Highlight -> Penutup), potong awal/akhir klip yang goyang atau kosong.
3. Jaga ritme cut bervariasi mengikuti beat musik atau energi visual.

## 2. Transisi, Teks & Grading Ringan
1. **Transisi:** Gunakan cut bersih, *cross-dissolve* halus, atau *slide/whip* singkat (`0.18–0.35s` dengan easing `ease_in_out_cubic`), hindari transisi berlebihan yang menutupi footage.
2. **Teks / Judul Kontekstual:** Tambah lower-third, label lokasi/waktu, atau narasi singkat bersih dalam Safe Zone (beri kontras shadow/pill halus agar terbaca di berbagai warna footage).
3. **Color & Vignette:** Terapkan penyesuaian kontras/saturasi ringan yang seragam antar-klip plus vignette tipis untuk fokus visual.
4. **Audio Mixing:** Jika ada vokal/ambience footage dan musik latar, turunkan volume musik saat ada ucapan (*auto-ducking*) dan sinkronkan SFX transisi halus via `make_sfx_wavs()`.

## 3. Keamanan Pipeline
- Simpan seluruh potongan sementara dan cache di `/tmp/`.
- Baca video dengan `iter_frames_sequential()`, tulis via `FFmpegFrameWriter` (`-g <fps> -bf 0`), dan verifikasi hasil akhir dengan `verify_video_integrity()` serta thumbnail sheet visual sebelum dikirim.
