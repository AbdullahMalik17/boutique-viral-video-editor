import React from "react";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont as loadDisplayFont } from "@remotion/google-fonts/PlayfairDisplay";
import { loadFont as loadBodyFont } from "@remotion/google-fonts/Inter";
import {
  BOUTIQUE_CANVAS,
  BOUTIQUE_COLORS,
  GRADE_CSS_FILTERS,
  type BoutiqueReelProps,
  type BoutiqueShot,
} from "./boutiqueTheme";

const { fontFamily: DISPLAY_FONT } = loadDisplayFont();
const { fontFamily: BODY_FONT } = loadBodyFont();

const resolveMediaSrc = (src: string) =>
  src.startsWith("http://") || src.startsWith("https://")
    ? src
    : staticFile(src);

const KenBurnsShot: React.FC<{
  shot: BoutiqueShot;
  durationInFrames: number;
  gradeFilter: string;
  fadeFrames: number;
}> = ({ shot, durationInFrames, gradeFilter, fadeFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const scale = interpolate(
    frame,
    [0, Math.max(1, durationInFrames - 1)],
    [shot.zoomStart ?? 1.0, shot.zoomEnd ?? 1.07],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  const tx = interpolate(
    frame,
    [0, Math.max(1, durationInFrames - 1)],
    [0, shot.panX ?? 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  const ty = interpolate(
    frame,
    [0, Math.max(1, durationInFrames - 1)],
    [0, shot.panY ?? 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  const opacity = interpolate(
    frame,
    [0, fadeFrames, Math.max(fadeFrames + 1, durationInFrames - fadeFrames), durationInFrames],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  const startFrom = Math.round((shot.startFromSec ?? 0) * fps);

  return (
    <AbsoluteFill style={{ opacity, overflow: "hidden", backgroundColor: BOUTIQUE_COLORS.bg }}>
      <OffthreadVideo
        src={resolveMediaSrc(shot.src)}
        startFrom={startFrom}
        playbackRate={shot.playbackRate ?? 1}
        muted
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          filter: gradeFilter,
          transform: `scale(${scale}) translate(${tx}px, ${ty}px)`,
          transformOrigin: "center center",
        }}
      />
      {shot.label ? (
        <div
          style={{
            position: "absolute",
            top: BOUTIQUE_CANVAS.safeTop + 16,
            right: BOUTIQUE_CANVAS.safeRight,
            padding: "10px 22px",
            borderRadius: 999,
            backgroundColor: BOUTIQUE_COLORS.surface,
            border: `1px solid ${BOUTIQUE_COLORS.border}`,
            backdropFilter: "blur(12px)",
            color: BOUTIQUE_COLORS.goldLight,
            fontFamily: BODY_FONT,
            fontSize: 22,
            fontWeight: 600,
            letterSpacing: "0.12em",
            textTransform: "uppercase",
          }}
        >
          {shot.label}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

export const BoutiqueReel: React.FC<BoutiqueReelProps> = ({
  collectionTag,
  hookText,
  infoChips,
  ctaEyebrow,
  ctaTitle,
  ctaAction,
  ctaSubtext,
  grade,
  shots,
  musicSrc,
  musicVolume = 0.72,
  lightLeakAccent = true,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const fadeFrames = Math.max(6, Math.round(0.28 * fps));
  const hookEndFrame = Math.round(3.0 * fps);
  const outroDurationFrames = Math.round(3.2 * fps);
  const outroStartFrame = Math.max(hookEndFrame + 1, durationInFrames - outroDurationFrames);
  const gradeFilter = GRADE_CSS_FILTERS[grade];

  // Subtle top/bottom hook animation
  const hookIn = spring({ frame, fps, config: { damping: 16, stiffness: 120 } });
  const hookOut = interpolate(frame, [hookEndFrame - 14, hookEndFrame], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const hookOpacity = Math.min(hookIn, hookOut);
  const hookY = interpolate(hookIn, [0, 1], [34, 0]);

  // Subtle warm light-leak flare on the 0:03 beat-drop transition
  const leakOpacity = lightLeakAccent
    ? interpolate(frame, [hookEndFrame - 10, hookEndFrame, hookEndFrame + 14], [0, 0.34, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 0;

  // Outro CTA spring
  const ctaSpring = spring({
    frame: Math.max(0, frame - outroStartFrame),
    fps,
    config: { damping: 15, stiffness: 110 },
  });
  const ctaOpacity = interpolate(frame, [outroStartFrame - 8, outroStartFrame + 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Compute sequential shot start offsets
  let cursor = 0;
  const scheduledShots = shots.map((shot) => {
    const durFrames = Math.max(15, Math.round(shot.durationSec * fps));
    const start = cursor;
    cursor += durFrames;
    return { shot, start, durFrames };
  });

  // Audio fade-in / fade-out envelope
  const resolvedMusicVolume = (f: number) => {
    const fadeIn = Math.min(1, Math.max(0, f / Math.round(0.75 * fps)));
    const fadeOut = Math.min(1, Math.max(0, (durationInFrames - f) / Math.round(1.6 * fps)));
    return musicVolume * fadeIn * fadeOut;
  };

  return (
    <AbsoluteFill style={{ backgroundColor: BOUTIQUE_COLORS.bg }}>
      {musicSrc ? (
        <Audio src={resolveMediaSrc(musicSrc)} volume={resolvedMusicVolume} />
      ) : null}

      {/* Shot Sequence */}
      {scheduledShots.map(({ shot, start, durFrames }) => (
        <Sequence key={shot.id} from={start} durationInFrames={durFrames}>
          <KenBurnsShot
            shot={shot}
            durationInFrames={durFrames}
            gradeFilter={gradeFilter}
            fadeFrames={fadeFrames}
          />
        </Sequence>
      ))}

      {/* Soft Gradient Scrims for Legibility */}
      <AbsoluteFill
        style={{
          pointerEvents: "none",
          background:
            "linear-gradient(180deg, rgba(15,13,12,0.58) 0%, rgba(15,13,12,0) 28%, rgba(15,13,12,0) 64%, rgba(15,13,12,0.72) 100%)",
        }}
      />

      {/* Warm Light-Leak Beat-Drop Accent */}
      {leakOpacity > 0.005 ? (
        <AbsoluteFill
          style={{
            pointerEvents: "none",
            opacity: leakOpacity,
            background:
              "radial-gradient(circle at 25% 35%, rgba(235, 198, 134, 0.85) 0%, rgba(200, 120, 72, 0.25) 45%, rgba(0,0,0,0) 75%)",
            mixBlendMode: "screen",
          }}
        />
      ) : null}

      {/* 0–3s Viral Hook Overlay (Safe Zone) */}
      {hookOpacity > 0.01 ? (
        <div
          style={{
            position: "absolute",
            top: BOUTIQUE_CANVAS.safeTop,
            left: BOUTIQUE_CANVAS.safeLeft,
            right: BOUTIQUE_CANVAS.safeRight,
            opacity: hookOpacity,
            transform: `translateY(${hookY}px)`,
          }}
        >
          <div
            style={{
              display: "inline-block",
              padding: "12px 24px",
              borderRadius: 999,
              backgroundColor: BOUTIQUE_COLORS.surface,
              border: `1px solid ${BOUTIQUE_COLORS.border}`,
              backdropFilter: "blur(12px)",
              color: BOUTIQUE_COLORS.goldLight,
              fontFamily: BODY_FONT,
              fontSize: 24,
              fontWeight: 600,
              letterSpacing: "0.16em",
              textTransform: "uppercase",
              marginBottom: 24,
            }}
          >
            {collectionTag}
          </div>
          <div
            style={{
              fontFamily: DISPLAY_FONT,
              fontSize: 72,
              lineHeight: 1.08,
              fontWeight: 600,
              color: BOUTIQUE_COLORS.fg,
              textShadow: "0 8px 32px rgba(0,0,0,0.52)",
              maxWidth: 820,
            }}
          >
            {hookText}
          </div>
        </div>
      ) : null}

      {/* Dynamic Info Chips (Fabric / Work / Sizes / Urgency) */}
      {frame >= hookEndFrame && frame < outroStartFrame && infoChips.length > 0 ? (
        <div
          style={{
            position: "absolute",
            bottom: BOUTIQUE_CANVAS.safeBottom,
            left: BOUTIQUE_CANVAS.safeLeft,
            right: BOUTIQUE_CANVAS.safeRight,
            display: "flex",
            flexWrap: "wrap",
            gap: 14,
          }}
        >
          {infoChips.map((chip, idx) => {
            const chipIn = spring({
              frame: Math.max(0, frame - (hookEndFrame + idx * 7)),
              fps,
              config: { damping: 16, stiffness: 130 },
            });
            const chipOut = interpolate(
              frame,
              [outroStartFrame - 12, outroStartFrame],
              [1, 0],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
            );
            return (
              <div
                key={chip}
                style={{
                  opacity: Math.min(chipIn, chipOut),
                  transform: `translateY(${interpolate(chipIn, [0, 1], [18, 0])}px)`,
                  padding: "14px 26px",
                  borderRadius: 999,
                  backgroundColor: BOUTIQUE_COLORS.surface,
                  border: `1px solid ${BOUTIQUE_COLORS.border}`,
                  backdropFilter: "blur(12px)",
                  fontFamily: BODY_FONT,
                  fontSize: 27,
                  fontWeight: 500,
                  color: BOUTIQUE_COLORS.fg,
                }}
              >
                {chip}
              </div>
            );
          })}
        </div>
      ) : null}

      {/* Clean Animated CTA Outro Card */}
      {ctaOpacity > 0.01 ? (
        <AbsoluteFill
          style={{
            opacity: ctaOpacity,
            backgroundColor: "rgba(15, 13, 12, 0.52)",
            backdropFilter: "blur(8px)",
            paddingTop: BOUTIQUE_CANVAS.safeTop,
            paddingBottom: BOUTIQUE_CANVAS.safeBottom,
            paddingLeft: BOUTIQUE_CANVAS.safeLeft,
            paddingRight: BOUTIQUE_CANVAS.safeRight,
            justifyContent: "center",
            alignItems: "center",
          }}
        >
          <div
            style={{
              width: "100%",
              borderRadius: 30,
              padding: "58px 44px",
              backgroundColor: BOUTIQUE_COLORS.surfaceStrong,
              border: `1px solid ${BOUTIQUE_COLORS.border}`,
              textAlign: "center",
              transform: `scale(${interpolate(ctaSpring, [0, 1], [0.93, 1])}) translateY(${interpolate(
                ctaSpring,
                [0, 1],
                [26, 0],
              )}px)`,
            }}
          >
            <div
              style={{
                fontFamily: BODY_FONT,
                fontSize: 24,
                fontWeight: 600,
                letterSpacing: "0.18em",
                textTransform: "uppercase",
                color: BOUTIQUE_COLORS.goldLight,
                marginBottom: 18,
              }}
            >
              {ctaEyebrow}
            </div>
            <div
              style={{
                fontFamily: DISPLAY_FONT,
                fontSize: 60,
                lineHeight: 1.12,
                fontWeight: 600,
                color: BOUTIQUE_COLORS.fg,
                marginBottom: 20,
              }}
            >
              {ctaTitle}
            </div>
            {ctaSubtext ? (
              <div
                style={{
                  fontFamily: BODY_FONT,
                  fontSize: 27,
                  color: BOUTIQUE_COLORS.muted,
                  marginBottom: 30,
                }}
              >
                {ctaSubtext}
              </div>
            ) : null}
            <div
              style={{
                display: "inline-block",
                padding: "20px 44px",
                borderRadius: 999,
                background: `linear-gradient(135deg, ${BOUTIQUE_COLORS.gold}, ${BOUTIQUE_COLORS.goldLight})`,
                color: "#161210",
                fontFamily: BODY_FONT,
                fontSize: 30,
                fontWeight: 700,
                letterSpacing: "0.03em",
              }}
            >
              {ctaAction}
            </div>
          </div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
