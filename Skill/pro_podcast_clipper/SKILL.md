---
name: pro_podcast_clipper
description: Skill editing klip pendek vertikal gaya Pro Podcast Clipper (9:16, 1080x1920, 30fps) memakai HyperFrames + GSAP atau fallback cepat Python Compositor (OpenCV + Pillow + NumPy -> FFmpeg).
---

# Skill: Pro Podcast Clipper (9:16, 1080x1920, 30fps)

Gunakan skill ini saat mengedit video podcast/interview/monolog landscape (`16:9`) menjadi klip vertikal berretensi tinggi (`9:16`).

## 1. Alur Eksekusi & Efisiensi Sandbox
1. Baca `GEMINI.md` terlebih dahulu. Jalankan perintah terminal satu per satu (tanpa `&&`, `;`, `if`, `bash -c`).
2. Gunakan `/tmp/clip_work/` untuk seluruh file sementara (audio `.wav`, `bg_video.mp4`, cache `rembg`, `hf_frames`), dan salin hanya `.mp4` final ke `output/`.
3. Tetap susun `index.html` sesuai kontrak HyperFrames (`class="clip"`, `./assets/gsap.min.js`, `id` unik pada `<audio>`, B-Roll `< 2 MB`, query `?v=2` bila gambar sama dipakai ulang), lalu uji lint (`python3 scripts/render_video.py <proj> --lint-only`).
4. Saat menjalankan `render_video.py`: jika muncul `net::ERR_BLOCKED_BY_ADMINISTRATOR` pada `127.0.0.1` / `localhost` (exit code `2`), **langsung alihkan ke Python Compositor** (`scripts/py_compositor_utils.py`) tanpa retry.

## 2. Transkrip, Jump-Cut, & Kebersihan Subtitle
1. Ekstrak audio mono `16 kHz` ke `/tmp/` dan transkrip dengan `faster-whisper` (word timestamps).
2. Buang jeda hening panjang (`> 0.35s`) atau filler yang tidak bermakna dengan jump-cut rapat, tanpa memotong suku kata awal/akhir.
3. **Wajib bersihkan duplikasi perbatasan segmen:** panggil `dedupe_jumpcut_subtitles()` agar frasa identik tidak muncul dua kali di sambungan jump-cut.
4. **Aturan Tampilan Subtitle:**
   - Maksimal **3 kata** per frasa, animasi masuk halus (`pop`/`fade` ringan).
   - **1 warna solid (`#FFFFFF`)** saja.
   - Ukuran besar, font tebal, dan **kontras tinggi** (drop-shadow tebal + stroke gelap / pill gelap tipis transparan) agar tetap terbaca tajam di atas kemeja putih atau latar terang.

## 3. Face Tracking 16:9 -> 9:16 (Single & Multi-Pembicara)
1. **Multi-Pembicara (WAJIB):** Jika di dalam frame terdapat lebih dari 1 orang, **DILARANG** langsung mengambil indeks wajah ke-0 dari detektor (`faces[0]`). Ambil sampel frame visual di tiap shot terlebih dahulu dan verifikasi lewat `read_file` / posisi pembicara aktif untuk mengunci koordinat horizontal (`cx`) orang yang sedang berbicara.
2. Haluskan pergerakan `cx` menggunakan `smooth_cx_track()` agar pan `16:9 -> 9:16` terasa sinematik dan bebas jitter.

## 4. Pipeline Anti-Korup 3-Layer & Safe Zone TikTok/Reels
1. **Encode & Verifikasi `bg_video.mp4`:**
   - Baca video sumber secara **sekuensial** dengan `iter_frames_sequential()` (jangan pernah random seek `cap.set()`).
   - Tulis `bg_video.mp4` memakai `FFmpegFrameWriter` (`-g 30 -bf 0`, write temp -> `flush` -> `close` -> `wait` -> rename).
   - Jalankan `verify_video_integrity()` (`ffprobe -v error -count_frames`) sebelum melakukan segmentasi `rembg`.
2. **TikTok / Reels Safe Zone (WAJIB):**
   - Seluruh judul **Hook (0–3s)**, teks raksasa, dan subtitle penting wajib berada dalam zona aman vertikal: **`top >= 200px`** dan **`bottom <= 1560px`**.
3. **Susunan 3-Layer (Efek Muncul dari Belakang Badan):**
   - Layer 1 (bawah): `bg_video` `1080x1920`.
   - Layer 2 (tengah): teks highlight raksasa & ilustrasi yang masuk dari belakang tubuh.
   - Layer 3 (atas): cutout foreground pembicara (`rembg`).
   - **Penempatan teks belakang badan:** posisikan di **ketinggian bahu/leher atau melebar ke sisi kiri–kanan tubuh**, JANGAN tepat di belakang puncak kepala/rambut supaya kata tidak tertutup.

## 5. Dinamika Visual, Nano Banana B-Roll, & Audio Mixing
1. **Punch Zoom & Vignette:**
   - Gunakan `ease_out_cubic` / `ease_in_out_cubic` (`1.0x -> 1.10x–1.15x`) pada kata atau kalimat highlight.
   - Tambahkan **radial vignette** gelap yang menguat halus saat momen dramatis / punchline.
2. **Ilustrasi Nano Banana:**
   - Generate ilustrasi visual / B-Roll bergaya editorial bersih lewat **Nano Banana** setiap **4–6 detik** untuk poin cerita kunci (kompres `< 2 MB`), animasikan masuk secara dinamis (panel/slide/di belakang bahu, bukan sekadar stiker kecil di pojok).
3. **SFX & Mixing:**
   - Bangkitkan SFX memakai `make_sfx_wavs()` (atau `safe_envelope()` agar bebas `NaN`) untuk *whoosh*, *pop*, dan *riser* ringan, lalu mix bersama vokal utama dengan level seimbang agar tidak menenggelamkan suara pembicara.
4. **QA Visual Akhir:**
   - Sebelum menyerahkan hasil, buat thumbnail sheet beberapa frame dari `.mp4` final lewat `ffmpeg` dan inspeksi via `read_file` untuk memastikan Safe Zone, posisi teks di bahu/sisi badan, ketajaman subtitle, dan sinkronisasi audio aman.
