#!/usr/bin/env python3
"""Generate a structured Creative Director Brief markdown file from analysis.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Boutique Creative Director Brief.")
    parser.add_argument("--analysis", required=True, help="Path to edit/analysis.json")
    parser.add_argument("--collection", default="New Festive Drop", help="Collection or campaign name")
    parser.add_argument("--garment", default="Embroidered 3-Piece Suit", help="Garment description")
    parser.add_argument("--cta", default="DM 'ORDER' to book or tap WhatsApp link in bio", help="Primary CTA")
    parser.add_argument("--output", default="edit/CREATIVE_BRIEF.md", help="Output markdown path")
    args = parser.parse_args()

    analysis_path = Path(args.analysis)
    if not analysis_path.exists():
        print(f"ERROR: analysis.json not found: {analysis_path}", file=sys.stderr)
        return 1

    data = json.loads(analysis_path.read_text(encoding="utf-8"))
    meta = data.get("metadata", {})
    cuts = data.get("sceneCutsSec", [])
    silences = data.get("silences", [])
    recs = data.get("recommendations", {})
    dur = float(meta.get("durationSec", 15.0))
    fps = float(meta.get("fps", 30.0))

    slow_note = (
        f"Native `{fps}fps` supports silky `0.5x–0.65x` slow-mo on dupatta flips and twirls."
        if recs.get("slowMoReady")
        else f"Source is `{fps}fps` — keep slow-mo subtle (`0.75x–0.85x`) or enable optical flow/frame blending."
    )
    reframe_note = (
        "Auto-reframe required (`1080x1920` 9:16 crop) via `prep_boutique_clip.py`."
        if recs.get("needsVerticalReframe")
        else "Already vertical 9:16 — preserve center framing for garment silhouette."
    )
    cuts_text = ", ".join(f"`{c}s`" for c in cuts[:8]) if cuts else "None detected (continuous take — apply 1.2s–2.2s punch-in cuts)."
    silence_text = (
        ", ".join(f"`{s['start']}s–{s['end']}s`" for s in silences[:5])
        if silences
        else "No major dead-air silences detected."
    )

    brief = f"""# Creative Director Brief — {args.collection}

**Garment:** {args.garment}  
**Raw Footage:** `{Path(meta.get("file", "raw.mp4")).name}` ({meta.get("width")}×{meta.get("height")} @ {fps}fps, {dur:.2f}s, audio={meta.get("hasAudio")})

---

## 1. Song & Audio Recommendations (3 Options)

| Option | Vibe / Style | BPM | Mood | Beat Drop Placement |
|---|---|---|---|---|
| **1. Luxury Aesthetic Instrumental** | Soft cello + warm piano swell or minimalist oud/harp | **86 BPM** | Editorial, timeless, high-ticket | **`0:03.0`** — cut from embroidery hook straight into full suit reveal |
| **2. Trending Desi / Sufi / Qawwali-LoFi Remix** | Slowed + reverb Sufi vocal with subtle dholki/tabla pulse | **96 BPM** | Cultural elegance, high replay value | **`0:03.0–0:03.5`** — slow-mo dupatta flip / drape shimmer |
| **3. Upbeat Modern Pop / Transition Beat** | Crisp snap/clap fashion reel groove with bass swell | **116 BPM** | Energetic, fast-scroll stopper | **`0:02.5`** — punchy `1.1s` detail cuts on neckline, sleeves & border |

### Sound Design Map (Keep to 4–6 Intentional Cues)
- **`0:00.0`**: Soft fabric rustle / airy shimmer swell (under the opening hook text).
- **`0:02.8`**: Gentle low whoosh leading into the beat-drop reveal (`~120ms` pre-cut attack).
- **`0:05.0–0:10.0`**: Subtle muted tick/chime when fabric/work/size info chips appear.
- **`Outro`**: Warm soft chime as the CTA card springs in.
- Target master loudness: **`-14 LUFS`**, true peak **`≤ -1.0 dBTP`**.

---

## 2. Actionable Raw Video Edits & Shooting Tips

- **Framing:** {reframe_note}
- **Slow-Motion:** {slow_note}
- **Detected Scene Cuts:** {cuts_text}
- **Dead-Air / Silence Windows:** {silence_text}
- **Color Grading:** Apply `true_luxury` (or `raw_safe` for exact unstitched color matching) — avoid `saturation > 1.08` so maroon/ivory/pastel hues stay faithful.
- **Recommended Hook Cut:** Open at the single sharpest shimmer/embroidery frame (inspect `contact_sheet.jpg`). Replace slow intros with *"Wait till you see the dupatta detail..."* or *"New Festive Drop — Handcrafted to perfection"*.
- **Tips for Your Next Shoot:**
  1. Shoot near a window at a **45° angle** so tilla/zardozi catches specular sparkle without flat overhead glare.
  2. Lock **AE/AF** on the garment so brightness never pulses when hands move.
  3. Record at **60fps** and grab 4 essential 3-second shots: full silhouette, dupatta flip, macro neckline, border/pallu pan.

---

## 3. Viral Packaging

### Caption Variations
1. **Luxury Teaser:**  
   > Obsessed with the craftsmanship on this {args.garment}. ✨ Subtle shimmer, timeless drape, and true-to-life shade. {args.cta}.
2. **Curiosity / Engagement:**  
   > Wait for the detail reveal at 0:03... 🤍 Would you style this for a daytime event or an evening dholki? Comment your pick!
3. **Direct Conversion:**  
   > **{args.collection}** is officially live! Featuring our {args.garment} — limited pieces available. {args.cta}.

### Targeted Hashtags
`#BoutiqueStyle` `#PakistaniFashion` `#FestiveCollection` `#LuxuryPret` `#EmbroideredSuit` `#UnstitchedCollection` `#DesiBoutique` `#WeddingWear` `#EthnicElegance` `#OOTDDesi` `#ReelsFashion` `#NewDrop`
"""

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(brief, encoding="utf-8")
    print(f"Generated Creative Brief: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
