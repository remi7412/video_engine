import React from "react";
import { Easing, interpolate, spring } from "remotion";
import { monoFont } from "../../utils/fonts";

const PARTICLES = [
    { x: 10, y: 18, r: 2.4, speed: 0.7, phase: 0 },
    { x: 24, y: 74, r: 1.8, speed: 0.9, phase: 1.4 },
    { x: 42, y: 28, r: 2.2, speed: 0.6, phase: 2.3 },
    { x: 63, y: 82, r: 2.6, speed: 0.8, phase: 0.8 },
    { x: 78, y: 22, r: 2.0, speed: 1.0, phase: 3.1 },
    { x: 90, y: 64, r: 2.3, speed: 0.75, phase: 1.9 },
];

export const STAGE_HEIGHT = 640;

export function clampProgress(value: number): number {
    return Math.max(0, Math.min(1, value));
}

export function smoothSpring(frame: number, fps: number, delay = 0): number {
    return clampProgress(
        spring({
            frame: Math.max(0, frame - delay),
            fps,
            config: { damping: 20, stiffness: 200 },
        })
    );
}

export const ExplainerStage: React.FC<{
    sceneFrame: number;
    durationFrames: number;
    accentColor: string;
    headerLeft: React.ReactNode;
    headerRight?: React.ReactNode;
    height?: number;
    children: React.ReactNode;
}> = ({
    sceneFrame,
    durationFrames,
    accentColor,
    headerLeft,
    headerRight,
    height = STAGE_HEIGHT,
    children,
}) => {
    const safeDur = Math.max(1, durationFrames);
    const cameraScale = interpolate(sceneFrame, [0, safeDur], [1.0, 1.018], {
        easing: Easing.inOut(Easing.sin),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });

    return (
        <div
            style={{
                position: "relative",
                height,
                width: "100%",
                backgroundColor: "#070C18",
                border: `1.5px solid ${accentColor}55`,
                borderRadius: 24,
                overflow: "hidden",
                boxShadow: "0 20px 50px rgba(0, 0, 0, 0.75)",
                display: "flex",
                flexDirection: "column",
            }}
        >
            {/* Lightweight radial highlight + dot grid (no CSS blur) */}
            <div
                style={{
                    position: "absolute",
                    inset: 0,
                    background: `radial-gradient(circle at 50% 18%, ${accentColor}1E 0%, rgba(7, 12, 24, 0) 64%)`,
                    pointerEvents: "none",
                }}
            />
            <div
                style={{
                    position: "absolute",
                    inset: 0,
                    backgroundImage: "radial-gradient(#1E293B 1.2px, transparent 1.2px)",
                    backgroundSize: "24px 24px",
                    opacity: 0.65,
                    pointerEvents: "none",
                }}
            />

            {/* Subtle drifting SVG particles */}
            <svg
                width="100%"
                height="100%"
                viewBox="0 0 100 100"
                preserveAspectRatio="none"
                style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
            >
                {PARTICLES.map((p, idx) => {
                    const offset = ((sceneFrame * p.speed * 0.18 + p.phase * 10) % 16) - 8;
                    const alpha = 0.22 + 0.18 * Math.sin(sceneFrame * 0.08 + p.phase);
                    return (
                        <circle
                            key={idx}
                            cx={p.x}
                            cy={p.y - offset}
                            r={p.r * 0.28}
                            fill={accentColor}
                            opacity={Math.max(0.08, Math.min(0.45, alpha))}
                        />
                    );
                })}
            </svg>

            {/* Stage Top Chrome */}
            <div
                style={{
                    position: "relative",
                    zIndex: 2,
                    backgroundColor: "rgba(15, 23, 42, 0.92)",
                    borderBottom: "1px solid #1E293B",
                    padding: "12px 20px",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 12,
                }}
            >
                <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    {headerLeft}
                </div>
                {headerRight && <div>{headerRight}</div>}
            </div>

            {/* Animated Scene Stage Body */}
            <div
                style={{
                    position: "relative",
                    zIndex: 2,
                    flex: 1,
                    padding: "20px 22px",
                    transform: `scale(${cameraScale})`,
                    transformOrigin: "center center",
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "space-between",
                }}
            >
                {children}
            </div>
        </div>
    );
};

export const PillBadge: React.FC<{
    text: string;
    color?: string;
    bg?: string;
    border?: string;
    fontSize?: number;
    padding?: string;
}> = ({
    text,
    color = "#34D399",
    bg = "rgba(16, 185, 129, 0.14)",
    border = "rgba(16, 185, 129, 0.45)",
    fontSize = 14,
    padding = "4px 12px",
}) => (
    <span
        style={{
            display: "inline-block",
            padding,
            borderRadius: 999,
            backgroundColor: bg,
            border: `1px solid ${border}`,
            color,
            fontSize,
            fontWeight: 700,
            fontFamily: monoFont,
            letterSpacing: "0.05em",
            textTransform: "uppercase",
            whiteSpace: "nowrap",
        }}
    >
        {text}
    </span>
);

export const AnimatedTypewriterLines: React.FC<{
    lines: string[];
    sceneFrame: number;
    startFrame?: number;
    charsPerFrame?: number;
    fontSize?: number;
}> = ({
    lines,
    sceneFrame,
    startFrame = 10,
    charsPerFrame = 1.6,
    fontSize = 18,
}) => {
    const fullText = lines.join("\n");
    const elapsed = Math.max(0, sceneFrame - startFrame);
    const visibleCount = Math.min(fullText.length, Math.floor(elapsed * charsPerFrame));
    const shown = fullText.slice(0, visibleCount);
    const showCursor = visibleCount < fullText.length || Math.floor(sceneFrame / 12) % 2 === 0;

    return (
        <pre
            style={{
                margin: 0,
                fontFamily: monoFont,
                fontSize,
                lineHeight: 1.42,
                color: "#E2E8F0",
                whiteSpace: "pre-wrap",
                wordBreak: "break-word",
            }}
        >
            {shown}
            <span style={{ opacity: showCursor ? 1 : 0, color: "#22D3EE" }}>▌</span>
        </pre>
    );
};

export const DiffCodeLines: React.FC<{
    snippet: string;
    fontSize?: number;
}> = ({ snippet, fontSize = 16 }) => {
    const lines = snippet.split("\n");
    return (
        <div
            style={{
                fontFamily: monoFont,
                fontSize,
                lineHeight: 1.38,
                display: "flex",
                flexDirection: "column",
                gap: 2,
            }}
        >
            {lines.map((line, i) => {
                const isAdd = line.startsWith("+");
                const isDel = line.startsWith("-");
                const color = isAdd ? "#34D399" : isDel ? "#F87171" : "#CBD5E1";
                const bg = isAdd
                    ? "rgba(16, 185, 129, 0.12)"
                    : isDel
                      ? "rgba(239, 68, 68, 0.12)"
                      : "transparent";
                return (
                    <div
                        key={i}
                        style={{
                            color,
                            backgroundColor: bg,
                            padding: "1px 6px",
                            borderRadius: 4,
                            whiteSpace: "pre",
                            overflow: "hidden",
                            textOverflow: "ellipsis",
                        }}
                    >
                        {line}
                    </div>
                );
            })}
        </div>
    );
};
