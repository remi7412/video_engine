import React from "react";
import { Loop, OffthreadVideo, interpolate, spring, staticFile } from "remotion";
import { SceneEffects } from "../types";
import { monoFont } from "../utils/fonts";

export const ScreenRecordingScene: React.FC<{
    src?: string;
    missingAsset?: boolean;
    illustrative?: boolean;
    assetLabel?: string;
    title?: string;
    trimStartSeconds?: number;
    trimEndSeconds?: number;
    muteSourceAudio?: boolean;
    sourceAudioVolume?: number;
    effects?: SceneEffects;
    sceneFrame: number;
    durationFrames: number;
    fps: number;
    accentColor?: string;
    label?: string;
}> = ({
    src,
    missingAsset,
    illustrative,
    assetLabel,
    title,
    trimStartSeconds = 0,
    trimEndSeconds,
    muteSourceAudio = true,
    sourceAudioVolume = 0.6,
    effects,
    sceneFrame,
    durationFrames,
    fps,
    accentColor = "#10B981",
    label = "Screen Recording",
}) => {
        const safeDuration = Math.max(1, durationFrames);
        const progress = Math.min(1, Math.max(0, sceneFrame / safeDuration));

        const fitMode = effects?.fitMode ?? "reframe";
        const zoomStart = effects?.zoomStart ?? 1.0;
        const zoomEnd = effects?.zoomEnd ?? 1.04;
        const zoom = interpolate(progress, [0, 1], [zoomStart, zoomEnd], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
        });

        const panX = Math.max(-1, Math.min(1, effects?.panX ?? 0));
        const panY = Math.max(-1, Math.min(1, effects?.panY ?? 0));
        const objectPosition = `${50 + panX * 40}% ${50 + panY * 40}%`;

        const trimBeforeFrames = Math.max(0, Math.round(trimStartSeconds * fps));
        const trimDurationFrames =
            trimEndSeconds !== undefined && trimEndSeconds > trimStartSeconds
                ? Math.max(1, Math.round((trimEndSeconds - trimStartSeconds) * fps))
                : undefined;

        if (missingAsset || !src) {
            return (
                <div
                    style={{
                        height: 640,
                        backgroundColor: "#0B1120",
                        border: "1.5px dashed #475569",
                        borderRadius: 24,
                        display: "flex",
                        flexDirection: "column",
                        alignItems: "center",
                        justifyContent: "center",
                        gap: 14,
                        padding: 32,
                        textAlign: "center",
                    }}
                >
                    <div
                        style={{
                            padding: "6px 16px",
                            borderRadius: 999,
                            backgroundColor: "rgba(239, 68, 68, 0.14)",
                            border: "1px solid rgba(239, 68, 68, 0.45)",
                            color: "#F87171",
                            fontSize: 20,
                            fontWeight: 700,
                        }}
                    >
                        {label} • Missing Footage
                    </div>
                    <div style={{ fontSize: 30, fontWeight: 800, color: "#F8FAFC" }}>
                        {title || "Recording File Unavailable"}
                    </div>
                    <div style={{ fontSize: 20, color: "#94A3B8", fontFamily: monoFont }}>
                        {src || "No video path configured"}
                    </div>
                </div>
            );
        }

        const videoSrc = staticFile(src);
        const resolvedVolume = muteSourceAudio ? 0 : sourceAudioVolume;
        const highlight = effects?.highlightBox;
        const cursor = effects?.cursor;

        const highlightPop = highlight
            ? spring({
                frame: Math.max(0, sceneFrame - 8),
                fps,
                config: { damping: 14, stiffness: 150 },
            })
            : 0;

        let cursorX = 50;
        let cursorY = 50;
        let clickPulse = 0;
        if (cursor) {
            const moveProgress = interpolate(
                sceneFrame,
                [4, Math.max(18, Math.round(safeDuration * 0.6))],
                [0, 1],
                { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
            );
            cursorX = interpolate(moveProgress, [0, 1], [cursor.fromX, cursor.toX]);
            cursorY = interpolate(moveProgress, [0, 1], [cursor.fromY, cursor.toY]);
            const clickAt = cursor.clickFrameOffset ?? Math.round(safeDuration * 0.62);
            if (sceneFrame >= clickAt && sceneFrame <= clickAt + 18) {
                clickPulse = interpolate(sceneFrame, [clickAt, clickAt + 18], [0, 1]);
            }
        }

        const foregroundObjectFit: React.CSSProperties["objectFit"] =
            fitMode === "contain"
                ? "contain"
                : fitMode === "fill"
                    ? "fill"
                    : "cover";

        const videoElements = (
            <>
                {fitMode === "reframe" && (
                    <div
                        aria-hidden="true"
                        style={{
                            position: "absolute",
                            inset: 0,
                            background:
                                "radial-gradient(ellipse at center, rgba(30, 41, 59, 0.72) 0%, #020617 72%)",
                        }}
                    />
                )}

                <OffthreadVideo
                    src={videoSrc}
                    trimBefore={trimBeforeFrames}
                    durationInFrames={trimDurationFrames}
                    muted={muteSourceAudio}
                    volume={resolvedVolume}
                    style={{
                        position: "relative",
                        width: "100%",
                        height: "100%",
                        objectFit: fitMode === "reframe" ? "contain" : foregroundObjectFit,
                        objectPosition,
                        transform: `scale(${zoom})`,
                        transformOrigin: objectPosition,
                    }}
                />
            </>
        );

        const shouldLoopClip =
            trimDurationFrames !== undefined && trimDurationFrames < durationFrames;

        return (
            <div
                style={{
                    backgroundColor: "#080D1A",
                    border: `1.5px solid ${accentColor}55`,
                    borderRadius: 24,
                    overflow: "hidden",
                    boxShadow: "0 24px 60px rgba(0, 0, 0, 0.8)",
                }}
            >
                {/* Compact Window Top Bar */}
                <div
                    style={{
                        backgroundColor: "#0F172A",
                        padding: "12px 22px",
                        borderBottom: "1px solid #1E293B",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "space-between",
                    }}
                >
                    <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                        <span
                            style={{
                                width: 11,
                                height: 11,
                                borderRadius: "50%",
                                backgroundColor: "#EF4444",
                            }}
                        />
                        <span
                            style={{
                                width: 11,
                                height: 11,
                                borderRadius: "50%",
                                backgroundColor: accentColor,
                            }}
                        />
                        <span
                            style={{
                                fontSize: 20,
                                fontWeight: 700,
                                color: "#E2E8F0",
                            }}
                        >
                            {title || label}
                        </span>
                    </div>
                    <span style={{ fontSize: 17, color: illustrative ? "#FCD34D" : "#94A3B8", fontFamily: monoFont }}>
                        {illustrative ? `${assetLabel || "ILLUSTRATIVE"} • ` : ""}
                        {fitMode.toUpperCase()}
                    </span>
                </div>

                {/* Video Stage */}
                <div
                    style={{
                        position: "relative",
                        height: 610,
                        backgroundColor: "#020617",
                        overflow: "hidden",
                        padding: fitMode === "reframe" || fitMode === "contain" ? 10 : 0,
                    }}
                >
                    {shouldLoopClip ? (
                        <Loop durationInFrames={trimDurationFrames} layout="none">
                            {videoElements}
                        </Loop>
                    ) : (
                        videoElements
                    )}

                    {highlight && (
                        <div
                            style={{
                                position: "absolute",
                                left: `${highlight.x}%`,
                                top: `${highlight.y}%`,
                                width: `${highlight.width}%`,
                                height: `${highlight.height}%`,
                                border: `3px solid ${highlight.color || accentColor}`,
                                borderRadius: 12,
                                opacity: highlightPop,
                                transform: `scale(${interpolate(highlightPop, [0, 1], [0.94, 1])})`,
                                boxShadow: `0 0 0 9999px rgba(2, 6, 23, 0.35), 0 0 22px ${highlight.color || accentColor}`,
                                pointerEvents: "none",
                            }}
                        >
                            {highlight.label && (
                                <div
                                    style={{
                                        position: "absolute",
                                        top: -36,
                                        left: 0,
                                        backgroundColor: highlight.color || accentColor,
                                        color: "#020617",
                                        padding: "3px 12px",
                                        borderRadius: 8,
                                        fontSize: 17,
                                        fontWeight: 800,
                                        whiteSpace: "nowrap",
                                    }}
                                >
                                    {highlight.label}
                                </div>
                            )}
                        </div>
                    )}

                    {cursor && (
                        <div
                            style={{
                                position: "absolute",
                                left: `${cursorX}%`,
                                top: `${cursorY}%`,
                                transform: "translate(-4px, -4px)",
                                pointerEvents: "none",
                            }}
                        >
                            {clickPulse > 0 && (
                                <div
                                    style={{
                                        position: "absolute",
                                        left: -14,
                                        top: -14,
                                        width: 36,
                                        height: 36,
                                        borderRadius: "50%",
                                        border: `3px solid ${accentColor}`,
                                        opacity: 1 - clickPulse,
                                        transform: `scale(${1 + clickPulse * 1.1})`,
                                    }}
                                />
                            )}
                            <svg width={34} height={34} viewBox="0 0 24 24">
                                <path
                                    d="M4 2L20 11L13 13.5L16.5 20.5L13.8 21.8L10.3 14.8L5.5 19.5V2Z"
                                    fill="#FFFFFF"
                                    stroke="#020617"
                                    strokeWidth={1.8}
                                />
                            </svg>
                        </div>
                    )}

                    {(effects?.overlayText || effects?.overlaySubtext) && (
                        <div
                            style={{
                                position: "absolute",
                                left: 18,
                                right: 18,
                                bottom: 16,
                                backgroundColor: "rgba(5, 8, 22, 0.85)",
                                border: "1px solid rgba(255, 255, 255, 0.14)",
                                borderRadius: 14,
                                padding: "12px 16px",
                            }}
                        >
                            {effects.overlayText && (
                                <div
                                    style={{
                                        fontSize: 25,
                                        fontWeight: 800,
                                        color: "#FFFFFF",
                                    }}
                                >
                                    {effects.overlayText}
                                </div>
                            )}
                            {effects.overlaySubtext && (
                                <div
                                    style={{
                                        marginTop: 4,
                                        fontSize: 18,
                                        fontFamily: monoFont,
                                        color: "#CBD5E1",
                                    }}
                                >
                                    {effects.overlaySubtext}
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        );
    };
