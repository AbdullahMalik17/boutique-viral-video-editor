# boutique-viral-video-editor

Reusable, cross-agent **Skill** for editing raw boutique, fashion, and apparel videos into viral `9:16` vertical Reels, TikToks, and Shorts (`1080×1920`, `30/60fps`).

Integrates three pipelines into one automated workflow:
- **[`video-use`](https://github.com/AbdullahMalik17/video-use)** — ingest, analysis, scene/cut detection, true-to-life color grading, and EDL.
- **[`hyperframes`](https://github.com/AbdullahMalik17/hyperframes)** — 18-token luxury editorial theme pack and fast HTML/GSAP overlays.
- **[`remotion`](https://github.com/AbdullahMalik17/remotion)** — frame-accurate React composition, Ken Burns motion, info chips, light-leak accents, safe-zone CTA outro, and MP4 export.

Every run also generates a **Creative Director Brief** with 3 song/BPM options (plus beat-drop placement), SFX cues, timestamped raw-video improvements, captions, and targeted hashtags.

## Structure

```text
boutique-viral-video-editor/
├── SKILL.md
├── references/
│   ├── repo-audit.md
│   ├── boutique-style-guide.md
│   └── creative-director-playbook.md
├── scripts/
│   ├── analyze_raw_video.py
│   ├── prep_boutique_clip.py
│   └── generate_creative_brief.py
└── templates/
    ├── remotion/
    │   ├── BoutiqueReel.tsx
    │   ├── boutiqueTheme.ts
    │   └── sample-reel-props.json
    └── hyperframes/
        ├── boutique-editorial.css
        └── boutique-reel-overlay.html
```

## Quick Start

```powershell
# 1. Analyze raw footage (metadata, scene cuts, silences, contact_sheet.jpg, starter edl.json)
python scripts/analyze_raw_video.py --input "raw-suit-video.mp4" --out-dir "edit"

# 2. Reframe to 1080x1920 (9:16) with true-to-life luxury color grade
python scripts/prep_boutique_clip.py --input "raw-suit-video.mp4" --output "edit/base_9x16.mp4" --grade true_luxury --fps 30

# 3. Generate the Creative Director Brief
python scripts/generate_creative_brief.py --analysis "edit/analysis.json" --collection "Festive Drop" --garment "3-Piece Embroidered Suit" --output "edit/CREATIVE_BRIEF.md"
```

## Install as an Agent Skill

Copy or symlink this folder into your agent's skills directory (for example `~/.agents/skills/boutique-viral-video-editor`, `~/.copilot/skills/`, or `.agents/skills/` inside a project) and prompt:

> *"Use `boutique-viral-video-editor` to edit `raw-suit-video.mp4` into a viral 9:16 reel, render the MP4 with Remotion, and give me the Creative Brief."*
