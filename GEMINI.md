# Video Editor AI Engine (`HyperFrames + Python Compositor Fallback + FFmpeg`)

Mesin editing video headless berbasis **HyperFrames (`heygen-com/hyperframes`) + HTML/CSS/GSAP + FFmpeg**, dilengkapi modul compositor Python anti-korup (`scripts/py_compositor_utils.py`) sebagai fallback instan bila Chrome headless memblokir `localhost`.

## 1. Setup & Aturan Lingkungan (WAJIB)
1. Jalankan perintah terminal sebagai **single command terpisah** (tanpa `&&`, `;`, `if`, atau `bash -c`).
2. Setup mesin sekali pakai path absolut repo:
   ```bash
   bash /path/ke/video-editor-ai/scripts/setup.sh
   ```
   *(Otomatis menyiapkan Node.js `v22.24.0` di `.tools/`, menginstal `hyperframes` + `gsap`, dan menyalin `assets/gsap.min.js`.)*
3. Bila perlu dependensi Python tambahan (`faster-whisper`, `rembg`, `mediapipe`, `opencv-python-headless`, `pillow`), instal dengan:
   ```bash
   pip install --user --no-cache-dir faster-whisper rembg
   ```
4. **Manajemen Disk `/tmp/`:** Taruh semua file antara, cache frame (`--frames-cache-dir /tmp/hf_frames`), potongan `bg_video.mp4`, mask `rembg`, dan WAV SFX di `/tmp/...` lalu salin **hanya `.mp4` final** ke folder `output/`.

## 2. Kontrak `index.html` HyperFrames (0 Error Lint)
Tetap bangun dan lint `index.html` (`python3 scripts/render_video.py <proj> --lint-only`) agar standar timeline terjaga:
- `#stage` memakai `data-composition-id="main" data-start="0" data-duration="<detik>" data-width="1080" data-height="1920"`.
- Semua elemen bertiming (`data-start` / `data-duration`) wajib memakai `class="clip"` dan `data-track-index`.
- Setiap `<audio>` bertiming (`data-start`) **WAJIB** memiliki atribut `id` unik; jika tidak, audio bisa bisu dan gagal lint.
- Salin `assets/gsap.min.js` ke folder proyek (`<script src="./assets/gsap.min.js"></script>`); **dilarang** memakai path `../../node_modules/...`.
- Kompres aset gambar B-Roll **`< 2 MB`**, dan tambahkan query unik (mis. `?v=2`) jika satu gambar dipakai di dua slot berbeda.

## 3. Aturan Render & Jalur Cepat Anti-Blokir `localhost`
- Jalankan `python3 scripts/render_video.py <proj> --out output/result.mp4 --fps 30` (jangan kirim flag `--browser-path`; HyperFrames membaca browser dari env `HYPERFRAMES_BROWSER_PATH`).
- **ATURAN PINTAS:** Jika `hyperframes check` / `render` mengembalikan **`net::ERR_BLOCKED_BY_ADMINISTRATOR`** pada `http://127.0.0.1` atau `localhost` (exit code `2`), **JANGAN dicoba ulang**. Langsung beralih ke jalur **Python Compositor (`OpenCV + Pillow + NumPy -> FFmpeg`)** memakai `scripts/py_compositor_utils.py`.

## 4. Pipeline Video & Audio Anti-Korup (`scripts/py_compositor_utils.py`)
Saat menjalankan compositor Python:
- **Baca Sekuensial:** gunakan `iter_frames_sequential()` (`cap.read()` maju terus); **hindari random seeking (`cap.set()`)** agar tidak hang/timeout.
- **Tulis Video Aman:** gunakan `FFmpegFrameWriter` (`-g 30 -bf 0`, tulis ke `*_tmp.mp4`, `stdin.flush()` -> `stdin.close()` -> `proc.wait()`, lalu atomic rename).
- **Wajib Verifikasi:** jalankan `verify_video_integrity(bg_path, expected_frames=..., fps=30)` (`ffprobe -v error -count_frames`) **sebelum** menjalankan segmentasi `rembg`.
- **SFX Bebas NaN:** gunakan `safe_envelope()` / `make_sfx_wavs()` (bungkus sinus dengan `np.maximum(0.0, ...) ** p` + `np.nan_to_num()`).
- **Subtitle Bersih:** jalankan `dedupe_jumpcut_subtitles()` untuk menghapus duplikasi frasa berturut-turut di perbatasan segmen jump-cut sebelum dirender.
