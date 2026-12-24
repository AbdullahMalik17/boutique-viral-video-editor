# Repository Audit & Integration Map

Audit conducted across all three source repositories to ground the `boutique-viral-video-editor` pipeline in actual code and identify gaps filled by this skill's `scripts/` and `templates/`.

---

## 1. `AbdullahMalik17/video-use`
- **Role in Pipeline**: Raw video ingestion, transcription (when speech exists), Edit Decision List (`edl.json`), color grading, per-segment concat render, and self-evaluation.
- **Actual Code Structure**:
  - `SKILL.md` — workflow rules (30ms audio fades at cuts, subtitles burned LAST, per-segment extract→concat, `project.md` session memory, loudnorm `-14 LUFS` two-pass).
  - `pyproject.toml` — Python `>=3.10` (`requests`, `librosa`, `matplotlib`, `pillow`, `numpy`; optional `manim`).
  - `helpers/transcribe.py` & `helpers/transcribe_batch.py` — ElevenLabs Scribe word-level verbatim transcription.
  - `helpers/pack_transcripts.py` — condenses transcripts into `takes_packed.md` (~12KB context).
  - `helpers/timeline_view.py` — generates filmstrip + waveform + word-label PNG composite for decision points.
  - `helpers/grade.py` — FFmpeg color grading helper presets.
  - `helpers/render.py` — EDL-driven per-segment extract → concat → overlay composite → subtitle burn.
- **Identified Gaps for Boutique Apparel Reels**:
  1. No **silent B-roll scene/cut detector** (most boutique reels have fabric/embroidery footage with music, not speech). → **Solved by** `scripts/analyze_raw_video.py` (FFmpeg `select='gt(scene,0.28)'` + `silencedetect` + contact sheet).
  2. `render.py` defaults to `1080p` landscape unless overridden. → **Solved by** `scripts/prep_boutique_clip.py` (auto-reframe & smart crop to `1080x1920` 9:16 vertical).
  3. No **true-to-life fashion/fabric grade preset** (generic warm/punchy grades can distort maroon/ivory/pastel garment hues). → **Solved by** `true_luxury`, `bridal_gold`, `pastel_clean`, and `raw_safe` presets in `prep_boutique_clip.py`.
  4. No **Creative Director Brief generator** for music BPM, beat-drop placement, captions, and hashtags. → **Solved by** `scripts/generate_creative_brief.py`.

---

## 2. `AbdullahMalik17/hyperframes`
- **Role in Pipeline**: HTML-native AI video composition engine, luxury editorial theme tokens, fast browser preview, and ready-made visual/transition blocks.
- **Actual Code Structure**:
  - Monorepo (Apache 2.0, Node `>=22.19`, `bun`).
  - Key packages: `@hyperframes/core`, `@hyperframes/engine`, `@hyperframes/producer`, `@hyperframes/cli`, `@hyperframes/player`, `@hyperframes/shader-transitions`, `@hyperframes/studio`, `@hyperframes/aws-lambda`.
  - Theme contract (`themes/CONTRACT.md`): **18 global CSS tokens** (`--bg`, `--fg`, `--muted`, `--surface`, `--border`, `--brand`, `--accent`, `--accent-2`, `--font-display`, `--font-body`, `--font-mono`, `--radius`, `--space-1/2/3`, `--dur-beat`, `--ease-standard`, `--ease-emphasis`).
  - Fashion-relevant catalog blocks in `registry/blocks/`:
    - Transitions & light: `organic-light-leak-overlay`, `light-leak`, `editorial-flash-overlay`, `flash-through-white`, `transitions-light`, `transitions-blur`.
    - Motion & pacing: `beat-freeze-cut`, `camera-dolly-zoom`, `cinematic-zoom`.
    - Overlays & cards: `lt-mask-reveal`, `lt-dark-card`, `glass-hero`, `ios26-liquid-glass`, `liquid-glass-notification`.
    - Social CTAs: `instagram-follow`, `tiktok-follow`.
- **Identified Gaps for Boutique Apparel Reels**:
  1. Ships generic `bold.css`, `editorial.css`, and `neutral.css` themes without a luxury boutique fashion palette. → **Solved by** `templates/hyperframes/boutique-editorial.css` (full 18-token `CONTRACT.md` compliant).
  2. No out-of-the-box `1080x1920` boutique apparel overlay composition with safe-zone guides. → **Solved by** `templates/hyperframes/boutique-reel-overlay.html`.

---

## 3. `AbdullahMalik17/remotion`
- **Role in Pipeline**: Primary React-based programmatic video renderer for frame-accurate `1080x1920` MP4 exports (30/60fps), Ken Burns zooms/pans, kinetic typography, info chips, and animated CTA cards.
- **Actual Code Structure**:
  - Full Remotion monorepo (`packages/core`, `packages/cli`, `packages/media`, `packages/media-utils`, `packages/google-fonts`, `packages/transitions`, `packages/motion-blur`, `packages/effects`, `packages/captions`, `packages/layout-utils`, `packages/shapes`, `packages/noise`, `packages/renderer`).
  - Local project detected: `C:\Users\HP\.gemini\antigravity\scratch\video-studio` (`remotion@4.0.550`, `@remotion/cli`, `@remotion/google-fonts`, `@remotion/media`, React `19.3.1`, TypeScript `5.9.3`).
- **Identified Gaps for Boutique Apparel Reels**:
  1. No prebuilt vertical boutique reel template with hook, dynamic zoom/pan shots, fabric/price pills, light-leak dissolves, and safe-zone CTA outro. → **Solved by** `templates/remotion/BoutiqueReel.tsx`, `templates/remotion/boutiqueTheme.ts`, and `templates/remotion/sample-reel-props.json`.

---

## 4. End-to-End Glue Flow

| Stage | Primary Tool | Skill Glue File | Output |
|---|---|---|---|
| 1. Ingest & analyze | `video-use` + FFmpeg | `scripts/analyze_raw_video.py` | `edit/analysis.json`, `edit/edl.json`, `edit/contact_sheet.jpg` |
| 2. Reframe & color grade | `video-use` / FFmpeg | `scripts/prep_boutique_clip.py` | `edit/base_9x16.mp4` (`1080x1920`, true-to-life grade) |
| 3. HTML overlay & theme | `hyperframes` | `templates/hyperframes/boutique-editorial.css` + `boutique-reel-overlay.html` | Previewable HTML overlay / transparent or composited clip |
| 4. Final 9:16 MP4 render | `remotion` | `templates/remotion/BoutiqueReel.tsx` + `boutiqueTheme.ts` | `out/boutique-reel.mp4` (`1080x1920`, H.264) |
| 5. Creative brief | Creative Director | `scripts/generate_creative_brief.py` | `edit/CREATIVE_BRIEF.md` |
