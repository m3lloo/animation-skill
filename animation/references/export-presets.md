# Platform Export Presets

Check current platform specs when it matters; these are sensible defaults.

| Platform | Aspect | Resolution | FPS | Max length (typical) | Notes |
|---|---|---|---|---|---|
| TikTok | 9:16 | 1080×1920 | 30 | up to several minutes | Keep captions out of the bottom ~20% and right edge (UI overlays) |
| Instagram Reels | 9:16 | 1080×1920 | 30 | 90 s (check) | Keep key content in the central safe area |
| YouTube Shorts | 9:16 | 1080×1920 | 30 | 60 s–3 min (check) | Captions above bottom UI |
| YouTube (film) | 16:9 | 1920×1080 or 3840×2160 | 24 or 30 | any | Use 24 fps for a filmic feel |
| Cinema/festival | 16:9 or 2.39:1 | 1920×1080+ | 24 | any | Add 1–2 s of black head and tail |

Shared settings:
- Video H.264 (High profile), CRF 16–18, `yuv420p`, `-movflags +faststart`.
- Audio AAC 192 kbps, 48 kHz, stereo.
- Loudness about -14 LUFS integrated, true peak ≤ -1 dBTP.
- Vertical safe zone: keep captions and faces inside roughly the middle 60% vertically, with at least 6% side margins.
- Export a thumbnail (a strong still from the best shot, no captions covering faces).
- Deliver the SRT alongside the MP4 for upload-side captions.
