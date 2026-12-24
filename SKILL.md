---
name: boutique-viral-video-editor
description: >-
  Edit raw boutique, fashion, and apparel videos (unstitched/stitched suits, embroidery close-ups,
  dupatta drapes, bridal/casual drops) into viral 9:16 vertical Reels/TikToks/Shorts using
  video-use, HyperFrames, and Remotion. Produces the rendered MP4 plus a Creative Director Brief
  with 3 song/BPM options, SFX cues, timestamped trim/speed-ramp tips, captions, and hashtags.
  Triggers: edit boutique video, viral reel edit, apparel video editor, fashion reel, edit raw suit video.
---

# Boutique Viral Video Editor

End-to-end automated pipeline connecting **`video-use`** (ingest, analysis, cuts, grade, EDL) → **`hyperframes`** (fast HTML/CSS luxury overlays, light leaks, editorial theme) → **`remotion`** (frame-accurate 9:16 React composition, Ken Burns motion, kinetic typography, pricing/CTA cards, MP4 export) — **plus a mandatory Creative Director Brief** on every run.

> **Windows / Cross-Agent Paths**: All scripts use canonical forward-slash paths under `C:/Users/HP/.agents/skills/boutique-viral-video-editor/`. Verify any repo capability details in [repo-audit.md](references/repo-audit.md).

---

## 1. Pipeline Architecture

```text
Raw Video (.mp4/.mov)
   │
   ▼  Step 1: Analyze & Detect (video-use + FFmpeg glue)
scripts/analyze_raw_video.py
   • ffprobe specs (orientation, fps, duration, audio)
   • FFmpeg scene/cut detection + silence detection
   • Starter EDL JSON + hook candidate timestamps
   │
   ▼  Step 2: Prep, Reframe & Grade (video-use / FFmpeg)
scripts/prep_boutique_clip.py
   • Auto-reframe to 1080x1920 (9:16) with smart crop
   • True-to-life fashion color grade (zero oversaturation)
   • Optional speed-ramp (0.5x–0.7x drape slow-mo) + 30ms fades
   │
   ▼  Step 3: Style & Compose (HyperFrames + Remotion)
   • Option A (Primary — MP4 via React): templates/remotion/BoutiqueReel.tsx
   • Option B (Fast HTML Overlay / Standalone): templates/hyperframes/boutique-reel-overlay.html
     + boutique-editorial.css (18-token CONTRACT.md compliant)
   │
   ▼  Step 4: Render & Verify
npx remotion render BoutiqueReel out/boutique-reel.mp4
ffprobe verification (1080x1920, video+audio streams, duration)
   │
   ▼  Step 5: Mandatory Creative Director Brief
scripts/generate_creative_brief.py  +  tailored AI critique
   • 3 Song/Audio options (BPM, mood, exact beat-drop timestamp)
   • SFX map + raw video trim/slow-mo/stabilize/color tips
   • 2–3 high-converting captions + targeted hashtags
```

---

## 2. Step-by-Step Execution Spine

### Step 1 — Ingest & Analyze the Raw Video
Run the analyzer script on the user's raw video file:

```powershell
python "C:/Users/HP/.agents/skills/boutique-viral-video-editor/scripts/analyze_raw_video.py" `
  --input "path/to/raw-video.mp4" `
  --out-dir "edit"
```

Outputs created in `edit/`:
- `analysis.json` — resolution, fps, duration, aspect ratio, orientation, audio presence, detected scene cuts, silence segments, and suggested shot pacing windows.
- `edl.json` — starter `video-use`-compatible Edit Decision List with beat labels (`HOOK`, `DETAIL`, `DRAPE`, `REVEAL`, `OUTRO`).
- `contact_sheet.jpg` — visual keyframe grid (1 frame every ~1.5s) to pick the **single most striking frame** for the 0–3s hook.

*(Optional: If the raw clip contains spoken commentary/voiceover and `ELEVENLABS_API_KEY` is set, also run `video-use/helpers/transcribe.py` to cut filler words and dead air.)*

### Step 2 — Auto-Reframe, Trim & True-to-Life Grade
Prepare the vertical `1080x1920` base clip(s) while preserving accurate garment colors:

```powershell
python "C:/Users/HP/.agents/skills/boutique-viral-video-editor/scripts/prep_boutique_clip.py" `
  --input "path/to/raw-video.mp4" `
  --output "edit/base_9x16.mp4" `
  --grade true_luxury `
  --fps 30
```

Available `--grade` presets (defined in [boutique-style-guide.md](references/boutique-style-guide.md)):
- `true_luxury` *(default)* — gentle contrast lift, neutral white balance, subtle warmth (`saturation=1.06`), faithful maroon/ivory/pastel hues.
- `bridal_gold` — slightly warmer highlights for zardozi/tilla/gotapatti shimmer without reddening skin tones.
- `pastel_clean` — crisp bright neutral for lawn, cotton, and pastel summer drops.
- `raw_safe` — minimal exposure/contrast balance only (best for color-sensitive unstitched fabric listings).

Use `--slow-mo 0.6` on dupatta flip / twirl / drape segments, and `--start` / `--end` to extract tight `1.0s–2.2s` detail cuts.

### Step 3 — Build & Render (Remotion Primary / HyperFrames Overlay)

#### A. Remotion (`1080x1920`, 30/60fps MP4)
Copy `templates/remotion/BoutiqueReel.tsx` and `templates/remotion/boutiqueTheme.ts` into the project's `src/boutique/` folder (or the local `video-studio` project at `C:/Users/HP/.gemini/antigravity/scratch/video-studio`).
Configure `reelProps` (following `templates/remotion/sample-reel-props.json`) with:
- **`hookText`** — bold curiosity or luxury opener (e.g., *"Wait till you see the dupatta detail..."*).
- **`badgeText`** — subtle top pill (e.g., *"New Festive Drop"* or *"Limited Stock"*).
- **`shots[]`** — array of trimmed segments with `zoomStart`, `zoomEnd`, `panX`, `panY`, `caption`, and optional `speedHint`.
- **`infoChips[]`** — fabric, work/embroidery, sizes, price or *"DM for price"*.
- **`ctaTitle` / `ctaSubtitle` / `ctaAction`** — clean outro card (*"DM 'ORDER' to book"*, *"WhatsApp link in bio"*).

Render the final MP4:
```powershell
npx remotion render BoutiqueReel out/boutique-reel.mp4 --codec=h264 --crf=18
```

#### B. HyperFrames (Fast HTML/CSS Overlay & Editorial Blocks)
Use `templates/hyperframes/boutique-editorial.css` (compliant with HyperFrames' 18-token `CONTRACT.md`) and `templates/hyperframes/boutique-reel-overlay.html` for rapid HTML-native previews, kinetic overlays, or catalog blocks:
```powershell
npx hyperframes add organic-light-leak-overlay
npx hyperframes add lt-mask-reveal
npx hyperframes preview
npx hyperframes render
```

### Step 4 — Mandatory Viral Editing Rules
Every edit **must** satisfy all four pillars (full specs in [boutique-style-guide.md](references/boutique-style-guide.md)):
1. **0–3s Hook**: Open immediately on the strongest visual frame (shimmer, embroidery close-up, full reveal, or rapid drape motion) with bold luxury hook text + soft dark scrim/frosted pill. Never start on a blank wall or slow fade from black.
2. **Pacing & Retention Cuts**: Remove dead air, shaky frames, and awkward pauses. Aim for `1.0s–2.2s` B-roll detail cuts; slower `0.5x–0.7x` movement on graceful fabric drapes. Use subtle Ken Burns (`1.0 → 1.08` zoom) on embroidery, neckline, sleeves, and border details.
3. **High-End Fashion Aesthetic**: True-to-life color grading (`saturation <= 1.08`), editorial serif display + clean sans-serif body pairing, soft drop shadows / frosted glass pills (`backdropFilter: blur(12px)`). Use match cuts, gentle cross-dissolves, or subtle light-leak overlays — never cheesy spin/checkerboard transitions.
4. **Conversion & Safe Zones**: Dynamic info chips (fabric, embroidery work, sizes, price/DM cue, limited stock) + animated CTA outro card. **All text must stay inside the universal safe zone**: top `>= 180px`, bottom `>= 360px`, left `>= 64px`, right `>= 140px` on a `1080x1920` canvas so Instagram Reels, TikTok, and YouTube Shorts UI never covers copy.

*(If the boutique video uses Urdu Nastaliq text alongside English, follow the `urdu-english-video-audio` skill: `Noto Nastaliq Urdu`, `dir="rtl"`, `lineHeight: 2.0`, never `split("")` characters.)*

### Step 5 — Mandatory Creative Director Brief
After generating code/video, **always** run or author the Creative Brief using `scripts/generate_creative_brief.py` and [creative-director-playbook.md](references/creative-director-playbook.md):

```powershell
python "C:/Users/HP/.agents/skills/boutique-viral-video-editor/scripts/generate_creative_brief.py" `
  --analysis "edit/analysis.json" `
  --collection "Festive Luxury Lawn" `
  --garment "3-Piece Embroidered Suit" `
  --output "edit/CREATIVE_BRIEF.md"
```

Fill in concrete, video-specific details:
1. **3 Song & Audio Options**: *Luxury/Aesthetic Instrumental*, *Trending Desi/Sufi/Qawwali-LoFi Remix*, and *Upbeat Modern Pop/Transition Beat* — each with **exact BPM**, mood, and **exact beat-drop timestamp** (e.g., full reveal or dupatta flip at `0:03.0`).
2. **Sound Design Map**: Subtle whoosh on transitions, crisp fabric rustle/shimmer accent, soft click/chime on badge & CTA pop-ins (capped to ~4–8 intentional SFX so it never sounds cheap).
3. **Actionable Raw Video Critique**: Specific timestamps to trim, slow down (`0.5x–0.7x`), speed up, stabilize, or color-correct + 2 better hook alternatives + future shooting tips (angle, lighting for zari/tilla shimmer, camera glide).
4. **Viral Packaging**: 2–3 high-converting caption variations + targeted boutique buyer hashtags.

---

## 3. Anti-Slop Guardrails

- ❌ **Never** oversaturate fabric colors (`saturation > 1.12`) — buyers return outfits when maroon looks bright red or ivory looks yellow. ✅ Use `true_luxury` or `raw_safe`.
- ❌ **Never** use CSS `transition` or `@keyframes` inside Remotion components. ✅ Drive every animation with `useCurrentFrame()` + `interpolate()` / `spring()`.
- ❌ **Never** place text or pricing in the bottom `360px` or right `140px` of a `1080x1920` frame. ✅ Respect the universal Reels/TikTok/Shorts safe zone.
- ❌ **Never** dump 15+ stock whooshes into a 15s reel. ✅ Tie ~4–8 subtle SFX strictly to visible cuts, reveals, and card entries.
- ❌ **Never** skip the Creative Brief or output generic advice without referencing actual timestamps from `analysis.json`.

---

## 4. Pre-Delivery Verification Gate

1. Confirm `edit/analysis.json`, `edit/edl.json`, and `edit/CREATIVE_BRIEF.md` exist and reference real timestamps from the raw video.
2. Confirm the rendered output passes `ffprobe`:
   ```powershell
   ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration -of default=noprint_wrappers=1 out/boutique-reel.mp4
   ```
   Expected: `1080x1920`, `h264`, valid duration, and non-silent audio stream if music/VO is attached.
3. Verify no text/badge overlaps the Reels/TikTok/Shorts UI overlays (top `180px`, bottom `360px`, right `140px`).
4. Confirm the Creative Brief contains: 3 song options with BPM + beat drop, SFX cues, specific timestamped raw-video improvements, and 2–3 captions + hashtags.
