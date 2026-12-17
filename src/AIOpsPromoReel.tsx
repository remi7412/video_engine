import React, { useMemo } from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { whoosh } from "@remotion/sfx";
import { CodeTerminal } from "./components/CodeTerminal";
import { IncidentReportView } from "./components/IncidentReportView";
import { CaptionWord } from "./types";

export type AIOpsPromoReelProps = {
  captions: CaptionWord[];
};

const LOG_SNIPPET = `2026-12-16T02:01:02Z ERROR [order-service] DB pool exhausted
2026-12-16T02:01:05Z ERROR [order-service] Query timeout 5000ms
2026-12-16T02:01:09Z CRITICAL [api-gateway] Upstream 503
2026-12-16T02:05:30Z WARN [billing-worker] Latency 820ms`;

const TEST_SNIPPET = `$ python -m unittest discover -s tests -v
... (17 regression tests) ...
Ran 17 tests — OK`;

export const AIOpsPromoReel: React.FC<AIOpsPromoReelProps> = ({ captions }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const activeWords = useMemo(() => {
    const idx = captions.findIndex(
      (c) => frame >= c.startFrame && frame <= c.endFrame
    );
    if (idx === -1) return [];
    const start = Math.max(0, idx - 2);
    const end = Math.min(captions.length, start + 5);
    return captions.slice(start, end);
  }, [captions, frame]);

  const bars = Array.from({ length: 18 }, (_, i) => {
    const h = 18 + Math.abs(Math.sin((frame + i * 7) * 0.18)) * 56;
    return h;
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0F19", fontFamily: "Inter, sans-serif" }}>
      <Audio src={staticFile("video_01_reel_narration.mp3")} volume={1.0} />
      <Audio
        src={staticFile("bg_music.mp3")}
        loop
        volume={(f) => (f > durationInFrames - 45 ? 0.06 * ((durationInFrames - f) / 45) : 0.06)}
      />
      <Sequence from={300} durationInFrames={30}><Audio src={whoosh} volume={0.2} /></Sequence>
      <Sequence from={750} durationInFrames={30}><Audio src={whoosh} volume={0.2} /></Sequence>

      {/* Top 50%: Visual Demo */}
      <div
        style={{
          height: 960,
          padding: "60px 48px 36px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          gap: 24,
          borderBottom: "2px solid #1E293B",
        }}
      >
        <Sequence from={0} durationInFrames={300}>
          <div style={{ display: "flex", flexDirection: "column", gap: 24, width: "100%" }}>
            <div
              style={{
                alignSelf: "center",
                backgroundColor: "#000000",
                padding: "14px 28px",
                borderRadius: 14,
                textAlign: "center",
              }}
            >
              <div style={{ color: "#FFFFFF", fontSize: 44, fontWeight: 900 }}>
                Stop Grepping Logs
              </div>
              <div style={{ color: "#FACC15", fontSize: 44, fontWeight: 900 }}>
                At 2:00 AM
              </div>
            </div>
            <CodeTerminal codeTitle="synthetic_app.log" codeSnippet={LOG_SNIPPET} />
          </div>
        </Sequence>

        <Sequence from={300} durationInFrames={450}>
          <div style={{ width: "100%", transform: "scale(0.92)", transformOrigin: "center" }}>
            <IncidentReportView />
          </div>
        </Sequence>

        <Sequence from={750} durationInFrames={510}>
          <div style={{ display: "flex", flexDirection: "column", gap: 24, width: "100%" }}>
            <CodeTerminal codeTitle="unittest • test_agent.py" codeSnippet={TEST_SNIPPET} />
            <div
              style={{
                alignSelf: "center",
                padding: "12px 28px",
                borderRadius: 999,
                backgroundColor: "rgba(16, 185, 129, 0.16)",
                border: "2px solid #10B981",
                color: "#6EE7B7",
                fontSize: 28,
                fontWeight: 800,
              }}
            >
              OFFLINE • READ-ONLY • ZERO API CALLS
            </div>
          </div>
        </Sequence>
      </div>

      {/* Bottom 50%: Presenter / Brand + Waveform */}
      <div
        style={{
          height: 960,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 32,
          background: "radial-gradient(circle at center, #111827 0%, #0B0F19 75%)",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 10, height: 90 }}>
          {bars.map((h, i) => (
            <div
              key={i}
              style={{
                width: 10,
                height: h,
                borderRadius: 6,
                backgroundColor: "#38BDF8",
                opacity: 0.85,
              }}
            />
          ))}
        </div>
        <div style={{ textAlign: "center" }}>
          <div style={{ color: "#F8FAFC", fontSize: 42, fontWeight: 900 }}>
            Taskeen AIOps
          </div>
          <div style={{ color: "#94A3B8", fontSize: 26, marginTop: 8 }}>
            Full 10-Min Breakdown • @taskeen_aiops
          </div>
        </div>
      </div>

      {/* Mid-frame Split-Line Captions (matching reference reel) */}
      {activeWords.length > 0 && (
        <div
          style={{
            position: "absolute",
            top: 916,
            left: 40,
            right: 40,
            display: "flex",
            justifyContent: "center",
            flexWrap: "wrap",
            gap: "6px 12px",
            pointerEvents: "none",
          }}
        >
          {activeWords.map((w, idx) => {
            const isNow = frame >= w.startFrame && frame <= w.endFrame;
            return (
              <span
                key={`${w.startFrame}-${idx}`}
                style={{
                  fontSize: 42,
                  fontWeight: 900,
                  color: isNow ? "#FACC15" : "#FFFFFF",
                  textShadow: "0 3px 8px rgba(0,0,0,0.95), 0 0 4px #000",
                }}
              >
                {w.word}
              </span>
            );
          })}
        </div>
      )}
    </AbsoluteFill>
  );
};
