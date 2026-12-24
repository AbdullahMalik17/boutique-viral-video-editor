# Boutique Fashion Visual Style Guide

## 1. Universal 9:16 Safe Zones (`1080 x 1920`)
Instagram Reels, TikTok, and YouTube Shorts overlap buttons, captions, and headers. Keep **all** hook text, badges, pricing, and CTA cards strictly inside the safe box:

- **Top margin**: `>= 180px` (clears Reels/TikTok status bar & search pill)
- **Bottom margin**: `>= 360px` (clears username, caption, audio marquee)
- **Left margin**: `>= 64px`
- **Right margin**: `>= 140px` (clears Like, Comment, Share, Save rail)
- **Usable safe box**: `x: 64 → 940` (`876px` wide), `y: 180 → 1560` (`1380px` tall)

---

## 2. True-to-Life Color Grading Presets (FFmpeg)
Fabric accuracy is critical for boutique conversions — never oversaturate.

| Preset | Best For | FFmpeg Filter Chain |
|---|---|---|
| `true_luxury` *(default)* | Festive, silk, organza, velvet, bridal | `eq=contrast=1.06:brightness=0.015:saturation=1.06:gamma=1.02,colorbalance=rs=0.02:gs=0.005:bs=-0.02:rh=0.02:bh=-0.015,unsharp=3:3:0.35:3:3:0.0` |
| `bridal_gold` | Zardozi, tilla, gota, maroon/gold lehengas | `eq=contrast=1.08:brightness=0.01:saturation=1.07:gamma=1.01,colorbalance=rs=0.03:gs=0.01:bs=-0.03:rh=0.035:gh=0.01:bh=-0.025,unsharp=3:3:0.4:3:3:0.0` |
| `pastel_clean` | Summer lawn, cotton, ivory/mint/blush suits | `eq=contrast=1.04:brightness=0.025:saturation=1.03:gamma=1.03,colorbalance=rs=0.005:gs=0.005:bs=0.0:rh=0.01:bh=0.005,unsharp=3:3:0.3:3:3:0.0` |
| `raw_safe` | Exact color-matching unstitched listings | `eq=contrast=1.03:brightness=0.01:saturation=1.00:gamma=1.01` |

---

## 3. Luxury Typography Pairing
- **Display / Hook**: `Playfair Display` or `Cormorant Garamond` (serif, `600–700` weight, tight tracking `-0.01em` for editorial elegance).
- **UI / Info Pills / CTA**: `Inter` or `Plus Jakarta Sans` (clean sans-serif, `500–600` weight, letter-spacing `0.06em` on uppercase micro-labels).
- **Urdu / Bilingual Drops**: `Noto Nastaliq Urdu` (`dir="rtl"`, `lineHeight: 2.0`, never `letterSpacing` or `textTransform: uppercase`, never split characters).
- **Legibility**: Always pair text with either a soft frosted dark pill (`rgba(15, 13, 12, 0.56)` + `backdropFilter: blur(12px)` + `1px solid rgba(255, 240, 210, 0.25)`) or a subtle top/bottom linear gradient scrim so busy floral prints never swallow text.

---

## 4. Pacing & Shot Grammar (12s–22s Viral Reel)
| Time | Beat | Visual | Shot Length | Motion |
|---|---|---|---|---|
| `0.0s–2.5s` | **HOOK** | Shimmer close-up, dramatic dupatta flip, or bold reveal | `1.5s–2.5s` | Fast punch-in (`1.0 → 1.08`) + hook text |
| `2.5s–6.5s` | **REVEAL** | Full outfit silhouette / walking drape | `1.8s–2.2s` | Smooth slow-mo (`0.6x`) + beat drop at `~3.0s` |
| `6.5s–12.0s` | **DETAILS** | Embroidery, neckline, sleeves, border, dupatta pallu | `1.0s–1.6s` | Subtle Ken Burns pan/zoom + info pills |
| `12.0s–15.0s` | **CTA OUTRO** | Clean hero frame dimmed slightly behind CTA card | `2.5s–3.5s` | Gentle fade/spring up + order cue |

---

## 5. High-Converting Hook Templates
- *"Wait till you see the dupatta detail..."*
- *"The shade everyone keeps asking for."*
- *"Handcrafted to perfection — New Festive Drop"*
- *"POV: You just found your Eid/Mehndi outfit."*
- *"Unstitched elegance, finished with intricate zardozi."*
- *"Only a few pieces left in this shade."*
