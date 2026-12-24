export type GradePresetKey =
  | "true_luxury"
  | "bridal_gold"
  | "pastel_clean"
  | "raw_safe";

export type BoutiqueShot = {
  readonly id: string;
  readonly src: string;
  readonly startFromSec?: number;
  readonly durationSec: number;
  readonly zoomStart?: number;
  readonly zoomEnd?: number;
  readonly panX?: number;
  readonly panY?: number;
  readonly label?: string;
  readonly playbackRate?: number;
};

export type BoutiqueReelProps = {
  readonly collectionTag: string;
  readonly hookText: string;
  readonly infoChips: readonly string[];
  readonly ctaEyebrow: string;
  readonly ctaTitle: string;
  readonly ctaAction: string;
  readonly ctaSubtext?: string;
  readonly grade: GradePresetKey;
  readonly shots: readonly BoutiqueShot[];
  readonly musicSrc?: string;
  readonly musicVolume?: number;
  readonly lightLeakAccent?: boolean;
};

export const BOUTIQUE_CANVAS = {
  width: 1080,
  height: 1920,
  fps: 30,
  // Universal Reels / TikTok / Shorts safe zones
  safeTop: 180,
  safeBottom: 360,
  safeLeft: 64,
  safeRight: 140,
} as const;

export const BOUTIQUE_COLORS = {
  bg: "#0F0D0C",
  fg: "#FAF5EE",
  muted: "#CBBFAF",
  surface: "rgba(20, 17, 15, 0.60)",
  surfaceStrong: "rgba(18, 15, 13, 0.84)",
  border: "rgba(242, 224, 189, 0.30)",
  gold: "#C8A26A",
  goldLight: "#E7C996",
  burgundy: "#7A2D3A",
} as const;

export const GRADE_CSS_FILTERS: Record<GradePresetKey, string> = {
  true_luxury: "contrast(1.06) brightness(1.015) saturate(1.06)",
  bridal_gold: "contrast(1.08) brightness(1.01) saturate(1.07) sepia(0.06)",
  pastel_clean: "contrast(1.04) brightness(1.03) saturate(1.03)",
  raw_safe: "contrast(1.03) brightness(1.01) saturate(1.0)",
};
