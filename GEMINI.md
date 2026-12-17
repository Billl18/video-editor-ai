# Video Editor AI Engine (`Remotion + FFmpeg`)

Mesin editing video headless berbasis **Remotion (React + `@remotion/transitions`) + `<OffthreadVideo>`** untuk menggabungkan footage video/foto, transisi, teks overlay, audio BGM, dan animasi produk menjadi `.mp4`.

## 1. Setup & Perintah CLI
1. Install dependensi sekali:
   ```bash
   bash scripts/setup.sh
   ```
2. Tulis timeline ke `work/timeline.json`, lalu render via 1 perintah tunggal:
   ```bash
   python3 scripts/render_video.py work/timeline.json --out output/result.mp4
   ```

## 2. Format `timeline.json`
- `width`, `height`, `fps` (contoh `1080×1920` 9:16 atau `1920×1080` 16:9, `30` fps).
- `bgm`: `{ "src": "work/music.mp3", "volume": 0.25 }` *(opsional)*.
- `scenes`: array adegan:
  - `type: "footage"` (`src`, `trimBeforeSec`, `playbackRate`, `fit`, `volume`, `kenBurns`, `overlayText`)
  - `type: "image"` (`src`, `kenBurns`, `fit`, `overlayText`)
  - `type: "product"` (`title`, `subtitle`, `badge`, `imageSrc`, `bgColor`, `accentColor`, `animation`: `"spring-pop" | "slide-up" | "float"`)
  - `type: "title"` (`headline`, `subheadline`, `bgColor`, `textColor`, `accentColor`)
  - `transition`: `{ "type": "fade" | "slide" | "wipe" | "flip" | "clockWipe" | "none", "direction": "from-left" | "from-right" | "from-top" | "from-bottom", "durationSec": 0.5 }`
