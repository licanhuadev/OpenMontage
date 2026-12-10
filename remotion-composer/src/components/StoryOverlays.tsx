import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { loadSpaceGrotesk } from "../lib/localFonts";

const { fontFamily } = loadSpaceGrotesk(["500", "700"]);

const CREAM = "rgba(255, 250, 240, 0.92)";
const INK = "#4A3B52";

/**
 * Pause-and-answer overlay for kids' story videos: the question at the top,
 * a "Your turn!" badge and a ring timer that empties over the overlay's length.
 * Uses the overlay Sequence's own duration (passed in), never the composition's.
 */
export const CountdownOverlay: React.FC<{
  text: string;
  seconds: number;
  accentColor?: string;
}> = ({ text, seconds, accentColor = "#F08FA8" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const total = Math.max(1, Math.round(seconds * fps));
  const pop = spring({ frame, fps, config: { damping: 12, stiffness: 120 } });
  const out = interpolate(frame, [total - 10, total], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const remaining = interpolate(frame, [8, total - 8], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const secsLeft = Math.max(1, Math.ceil(remaining * (seconds - 0.5)));
  const R = 62;
  const C = 2 * Math.PI * R;
  const bob = Math.sin(frame / 7) * 4;

  return (
    <AbsoluteFill style={{ opacity: out, fontFamily }}>
      {/* soft darkening so the question reads */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(40,25,50,0.45) 0%, rgba(40,25,50,0) 32%)" }} />
      <div
        style={{
          position: "absolute", top: 48, left: "50%",
          transform: `translateX(-50%) scale(${0.85 + 0.15 * pop})`,
          background: CREAM, color: INK, borderRadius: 48, padding: "22px 54px",
          fontSize: 58, fontWeight: 700, textAlign: "center", maxWidth: 1500,
          boxShadow: "0 10px 40px rgba(60,30,60,0.25)", border: `6px solid ${accentColor}`,
        }}
      >
        {text}
      </div>
      <div style={{ position: "absolute", right: 70, bottom: 60, display: "flex", alignItems: "center", gap: 26, transform: `translateY(${bob}px) scale(${pop})` }}>
        <div style={{ background: accentColor, color: "white", fontSize: 50, fontWeight: 700, borderRadius: 40, padding: "14px 34px", boxShadow: "0 8px 26px rgba(0,0,0,0.2)" }}>
          Your turn! ✋
        </div>
        <svg width={160} height={160} viewBox="0 0 160 160">
          <circle cx={80} cy={80} r={74} fill={CREAM} />
          <circle cx={80} cy={80} r={R} fill="none" stroke="rgba(74,59,82,0.15)" strokeWidth={14} />
          <circle
            cx={80} cy={80} r={R} fill="none" stroke={accentColor} strokeWidth={14} strokeLinecap="round"
            strokeDasharray={C} strokeDashoffset={C * (1 - remaining)} transform="rotate(-90 80 80)"
          />
          <text x={80} y={98} textAnchor="middle" fontSize={54} fontWeight={700} fill={INK} fontFamily={fontFamily}>{secsLeft}</text>
        </svg>
      </div>
    </AbsoluteFill>
  );
};

const RAINBOW = ["#F27C7C", "#F6A65B", "#F2CF5B", "#7CC47C", "#6FB7E8", "#8C8CE8", "#C58CE0"];

/** Numbers that pop up one by one at normalized positions (e.g. above each bed). */
export const CountBadges: React.FC<{
  xs: number[];
  y: number;
  startDelaySeconds?: number;
  intervalSeconds?: number;
}> = ({ xs, y, startDelaySeconds = 0.8, intervalSeconds = 0.75 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ fontFamily }}>
      {xs.map((x, i) => {
        const start = Math.round((startDelaySeconds + i * intervalSeconds) * fps);
        const s = spring({ frame: frame - start, fps, config: { damping: 9, stiffness: 140 } });
        return (
          <div
            key={i}
            style={{
              position: "absolute", left: x * width - 48, top: y * height - 150,
              width: 96, height: 96, borderRadius: 48, background: RAINBOW[i % RAINBOW.length],
              color: "white", fontSize: 60, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center",
              transform: `scale(${s})`, opacity: s > 0.01 ? 1 : 0,
              boxShadow: "0 6px 20px rgba(0,0,0,0.25)", border: "5px solid white",
            }}
          >
            {i + 1}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** A row of name tags along the bottom that appear one after another. */
export const NameRow: React.FC<{ names: string[]; intervalSeconds?: number }> = ({ names, intervalSeconds = 0.5 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ fontFamily, justifyContent: "flex-end", alignItems: "center", paddingBottom: 50 }}>
      <div style={{ display: "flex", gap: 18 }}>
        {names.map((n, i) => {
          const s = spring({ frame: frame - Math.round((0.4 + i * intervalSeconds) * fps), fps, config: { damping: 12 } });
          return (
            <div key={n} style={{
              background: CREAM, color: INK, borderRadius: 30, padding: "10px 26px", fontSize: 40, fontWeight: 700,
              border: `5px solid ${RAINBOW[i % RAINBOW.length]}`, transform: `translateY(${(1 - s) * 60}px)`, opacity: s,
            }}>{n}</div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Big storybook title card overlay (title / The End). */
export const StoryTitle: React.FC<{ text: string; subtitle?: string; seconds: number }> = ({ text, subtitle, seconds }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const total = Math.round(seconds * fps);
  const s = spring({ frame, fps, config: { damping: 14 } });
  const out = interpolate(frame, [total - 15, total], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ fontFamily, justifyContent: "center", alignItems: "center", opacity: out }}>
      <div style={{ background: CREAM, color: INK, borderRadius: 60, padding: "36px 80px", textAlign: "center", transform: `scale(${0.8 + 0.2 * s})`, opacity: s, boxShadow: "0 14px 50px rgba(60,30,60,0.3)", border: "8px solid #F08FA8" }}>
        <div style={{ fontSize: 96, fontWeight: 700 }}>{text}</div>
        {subtitle ? <div style={{ fontSize: 44, fontWeight: 500, marginTop: 10 }}>{subtitle}</div> : null}
      </div>
    </AbsoluteFill>
  );
};
