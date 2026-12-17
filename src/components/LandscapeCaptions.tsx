import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import { CaptionWord } from "../types";

const MAX_WORDS_PER_LINE = 10;
const MAX_LINE_CHARS = 58;
const PAUSE_GAP_FRAMES = 18;

type CaptionLine = {
  words: CaptionWord[];
  startFrame: number;
  endFrame: number;
};

function buildLandscapeLines(captions: CaptionWord[]): CaptionLine[] {
  const lines: CaptionLine[] = [];
  let buf: CaptionWord[] = [];
  let chars = 0;

  const flush = () => {
    if (!buf.length) return;
    lines.push({
      words: buf,
      startFrame: buf[0].startFrame,
      endFrame: buf[buf.length - 1].endFrame,
    });
    buf = [];
    chars = 0;
  };

  for (const w of captions) {
    const text = w.word.trim();
    if (!text) continue;
    // Filter standalone punctuation-only display tokens (+, -, ., =) without altering words.json
    if (/^[+\-.=]+$/.test(text)) continue;
    const prev = buf[buf.length - 1];
    const gap = prev ? w.startFrame - prev.endFrame : 0;
    const nextChars = chars + (buf.length ? 1 : 0) + text.length;

    if (
      buf.length >= MAX_WORDS_PER_LINE ||
      (buf.length > 0 && gap > PAUSE_GAP_FRAMES) ||
      (buf.length > 0 && nextChars > MAX_LINE_CHARS)
    ) {
      flush();
    }

    buf.push(w);
    chars += (buf.length > 1 ? 1 : 0) + text.length;
  }
  flush();
  return lines;
}

export const LandscapeCaptions: React.FC<{ captions: CaptionWord[] }> = ({
  captions,
}) => {
  const frame = useCurrentFrame();
  const lines = useMemo(() => buildLandscapeLines(captions), [captions]);

  const activeLine = lines.find(
    (l) => frame >= l.startFrame && frame <= l.endFrame
  );
  if (!activeLine) return null;

  return (
    <div
      style={{
        position: "absolute",
        bottom: 140,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          maxWidth: 1440,
          padding: "14px 28px",
          borderRadius: 14,
          backgroundColor: "rgba(11, 15, 25, 0.88)",
          border: "1px solid rgba(56, 189, 248, 0.35)",
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "8px 12px",
        }}
      >
        {activeLine.words.map((w, idx) => {
          const isCurrent = frame >= w.startFrame && frame <= w.endFrame;
          return (
            <span
              key={`${w.startFrame}-${idx}`}
              style={{
                fontSize: 36,
                fontWeight: isCurrent ? 800 : 600,
                color: isCurrent ? "#38BDF8" : "#F8FAFC",
              }}
            >
              {w.word}
            </span>
          );
        })}
      </div>
    </div>
  );
};
