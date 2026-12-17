# Video Editor AI Engine — Universal Workspace Guide

Repository ini adalah **Mesin Editing Video Headless (`HyperFrames + Python Compositor Fallback + FFmpeg`) + Kumpulan Skill Teknis Opsional (`Skill/`)** yang bisa dijalankan di **Gemini Web App, VPS, CI, atau PC lokal**.

> **Prinsip Fleksibilitas (`User Prompt Always Wins`)**:
> Repo ini bersifat **universal dan netral** (bukan khusus satu jenis konten atau rasio tertentu).
> Folder **`Skill/`** berisi panduan teknik opsional terbaik untuk mesin ini. Pengguna atau prompt tugas **bebas memakai, menggabungkan, memodifikasi, atau mengabaikan isi `Skill/`** sesuai kebutuhan di chat.

---

## 1. Setup & Aturan Lingkungan
1. Jalankan perintah terminal sebagai **single command terpisah** (tanpa `&&`, `;`, `if`, atau `bash -c`).
2. Setup mesin sekali memakai path repo:
   ```bash
   bash scripts/setup.sh
   ```
   *(Otomatis menyiapkan Node.js `v22.24.0` portabel di `.tools/`, menginstal `hyperframes` + `gsap`, dan menyalin `assets/gsap.min.js`.)*
3. Bila membutuhkan paket Python tambahan (`faster-whisper`, `rembg`, `mediapipe`, `opencv-python-headless`, `pillow`), instal dengan:
   ```bash
   pip install --user --no-cache-dir <nama_paket>
   ```
4. **Manajemen Disk `/tmp/`:** Simpan file antara, cache frame (`--frames-cache-dir /tmp/hf_frames`), audio sementara, mask segmentasi, dan asset temp di `/tmp/...`, lalu salin **hanya `.mp4` final** ke `output/`.

---

## 2. Daftar Skill Opsional (`Skill/`)
Setiap sub-folder di `Skill/` bersifat modular dan hanya dipakai bila relevan dengan permintaan tugas:
- **`Skill/clipper/SKILL.md`** — Pemotongan & pengemasan klip pendek dari video panjang (talkshow, interview, ceramah, vlog bicara, dsb.): jump-cut, face/subject tracking, 3-layer behind-subject, subtitle high-contrast, B-Roll, SFX.
- **`Skill/vlog_footage/SKILL.md`** — Editing rangkaian footage / vlog / dokumenter / recap: pacing visual, transisi, teks/callout, color grading ringan, musik latar + auto-ducking.
- **`Skill/animasi_produk/SKILL.md`** — Video motion graphics / showcase produk dari gambar/aset produk: staging, parallax/float/zoom produk, kinetic typography, SFX.

---

## 3. Kontrak `index.html` HyperFrames & Fallback Render
- Tetap bangun dan lint `index.html` (`python3 scripts/render_video.py <proj> --lint-only`):
  - `#stage` memakai `data-composition-id="main" data-start="0" data-duration="<detik>" data-width="<w>" data-height="<h>"`.
  - Semua elemen bertiming (`data-start` / `data-duration`) wajib memakai `class="clip"` dan `data-track-index`.
  - Setiap `<audio>` bertiming (`data-start`) **WAJIB** memiliki atribut `id` unik (tanpa `id`, audio bisa bisu dan gagal lint).
  - Salin `assets/gsap.min.js` ke folder proyek (`<script src="./assets/gsap.min.js"></script>`); jangan memakai path `../../node_modules/...`.
  - Kompres aset gambar **`< 2 MB`**, dan tambahkan query unik (mis. `?v=2`) jika satu gambar dipakai di dua slot berbeda.
- Jalankan render via:
  ```bash
  python3 scripts/render_video.py <proj> --out output/result.mp4 --fps 30
  ```
  *(Jangan kirim flag `--browser-path`; HyperFrames membaca browser dari env var `HYPERFRAMES_BROWSER_PATH`.)*
- **Aturan Pintas Anti-Blokir `localhost`:** Jika `hyperframes check` / `render` mengembalikan **`net::ERR_BLOCKED_BY_ADMINISTRATOR`** pada `http://127.0.0.1` atau `localhost` (exit code `2`), **jangan dicoba ulang**. Langsung alihkan ke compositor Python (**OpenCV + Pillow + NumPy -> FFmpeg**) menggunakan helper di `scripts/py_compositor_utils.py`.

---

## 4. Pipeline Python Anti-Korup (`scripts/py_compositor_utils.py`)
Saat memakai compositor Python:
- **Baca Sekuensial:** gunakan `iter_frames_sequential()` (`cap.read()` maju terus); hindari random seeking (`cap.set()`).
- **Tulis Video Aman:** gunakan `FFmpegFrameWriter` (`-g <fps> -bf 0`, tulis ke `*_tmp.mp4`, `stdin.flush()` -> `stdin.close()` -> `proc.wait()`, lalu atomic rename).
- **Verifikasi Frame:** jalankan `verify_video_integrity()` (`ffprobe -v error -count_frames`) sebelum menjalankan proses berat seperti `rembg`.
- **SFX Bebas NaN:** gunakan `safe_envelope()` / `make_sfx_wavs()` (`np.maximum(0.0, ...) ** p` + `np.nan_to_num()`).
- **Subtitle Bersih:** jalankan `dedupe_jumpcut_subtitles()` untuk menghapus duplikasi frasa berturut-turut di perbatasan jump-cut.
