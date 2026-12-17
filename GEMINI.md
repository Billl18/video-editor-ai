# Video Editor AI Engine (`HyperFrames + Portable Node 22 + FFmpeg`)

Mesin editing video headless berbasis **HyperFrames (`heygen-com/hyperframes`) + HTML/CSS/GSAP + FFmpeg**.

## 1. Setup & Perintah CLI
1. Jalankan sekali sebagai perintah tunggal (otomatis mengunduh Node.js `v22.24.0` portabel ke `.tools/` jika Node sistem `< 22.19`, lalu install `hyperframes` & `gsap`):
   ```bash
   bash scripts/setup.sh
   ```
2. Tulis komposisi HTML/CSS/JS di folder proyek (mis. `work/clip/index.html`) menggunakan kontrak HyperFrames (`data-composition-id`, `data-start`, `data-duration`, `data-width`, `data-height`, serta `window.__hf.seek(t)` untuk animasi GSAP/deterministik), lalu jalankan via 1 perintah tunggal:
   ```bash
   python3 scripts/render_video.py work/clip --out output/result.mp4 --fps 30
   ```
   *(Menjalankan `hyperframes lint` → `hyperframes check` → `hyperframes render` secara otomatis memakai Node 22 portabel.)*
