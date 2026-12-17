import React from "react";
import { Img, interpolate, spring, staticFile } from "remotion";
import { SceneEffects } from "../types";
import { monoFont } from "../utils/fonts";

export const VisualImageScene: React.FC<{
    src?: string;
    missingAsset?: boolean;
    illustrative?: boolean;
    assetLabel?: string;
    title?: string;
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
    effects,
    sceneFrame,
    durationFrames,
    fps,
    accentColor = "#3B82F6",
    label = "AI Visual",
}) => {
    const safeDuration = Math.max(1, durationFrames);
    const progress = Math.min(1, Math.max(0, sceneFrame / safeDuration));

    const fitMode = effects?.fitMode ?? "contain";
    const kenBurns = effects?.kenBurns !== false;
    // Keep Ken Burns bounded inside safe margins so diagrams, logos, and borders do not clip
    const rawStart = effects?.zoomStart ?? 1.0;
    const rawEnd = effects?.zoomEnd ?? (kenBurns ? 1.04 : 1.0);
    const zoomStart = Math.max(0.95, Math.min(1.04, rawStart));
    const zoomEnd = Math.max(0.95, Math.min(1.05, rawEnd));
    const scale = interpolate(progress, [0, 1], [zoomStart, zoomEnd], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });

    const panX = Math.max(-0.5, Math.min(0.5, effects?.panX ?? 0));
    const panY = Math.max(-0.5, Math.min(0.5, effects?.panY ?? 0));
    const translateX = interpolate(progress, [0, 1], [0, panX * 16]);
    const translateY = interpolate(progress, [0, 1], [0, panY * 14]);

    const overlayPop = spring({
        frame: Math.max(0, sceneFrame - 6),
        fps,
        config: { damping: 16, stiffness: 140 },
    });

    const objectFit: React.CSSProperties["objectFit"] =
        fitMode === "cover" ? "cover" : fitMode === "fill" ? "fill" : "contain";

    if (missingAsset || !src) {
        return (
            <div
                style={{
                    height: 620,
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
                        backgroundColor: "rgba(245, 158, 11, 0.15)",
                        border: "1px solid rgba(245, 158, 11, 0.45)",
                        color: "#FBBF24",
                        fontSize: 20,
                        fontWeight: 700,
                    }}
                >
                    {label} • Asset Placeholder
                </div>
                <div style={{ fontSize: 30, fontWeight: 800, color: "#F8FAFC" }}>
                    {title || effects?.overlayText || "Visual Asset Unavailable"}
                </div>
                <div style={{ fontSize: 20, color: "#94A3B8", fontFamily: monoFont }}>
                    {src || "No source image path provided"}
                </div>
            </div>
        );
    }

    const highlight = effects?.highlightBox;

    const hasBottomOverlay = Boolean(effects?.overlayText || effects?.overlaySubtext);

    return (
        <div
            style={{
                position: "relative",
                height: 640,
                backgroundColor: "#080D1A",
                border: `1.5px solid ${accentColor}55`,
                borderRadius: 24,
                overflow: "hidden",
                boxShadow: "0 24px 60px rgba(0, 0, 0, 0.78)",
                padding: objectFit === "contain" ? 20 : 0,
                paddingBottom:
                    objectFit === "contain" && hasBottomOverlay ? 112 : objectFit === "contain" ? 20 : 0,
            }}
        >
            {/* Subtle ambient blurred backdrop when framed with contain safe margins */}
            {objectFit === "contain" && (
                <Img
                    src={staticFile(src)}
                    style={{
                        position: "absolute",
                        inset: 0,
                        width: "100%",
                        height: "100%",
                        objectFit: "cover",
                        filter: "blur(28px) brightness(0.28)",
                        transform: "scale(1.18)",
                        pointerEvents: "none",
                    }}
                />
            )}

            <div
                style={{
                    position: "relative",
                    width: "100%",
                    height: "100%",
                    borderRadius: objectFit === "contain" ? 16 : 0,
                    overflow: "hidden",
                }}
            >
                <Img
                    src={staticFile(src)}
                    style={{
                        width: "100%",
                        height: "100%",
                        objectFit,
                        transform: `scale(${scale}) translate(${translateX}px, ${translateY}px)`,
                        transformOrigin: "center center",
                    }}
                />
            </div>

            {illustrative && (
                <div
                    style={{
                        position: "absolute",
                        top: 14,
                        right: 14,
                        padding: "5px 12px",
                        borderRadius: 999,
                        backgroundColor: "rgba(15, 23, 42, 0.85)",
                        border: "1px solid rgba(245, 158, 11, 0.45)",
                        color: "#FCD34D",
                        fontSize: 15,
                        fontWeight: 700,
                        letterSpacing: "0.06em",
                        fontFamily: monoFont,
                        textTransform: "uppercase",
                    }}
                >
                    {assetLabel || "Illustrative Visual"}
                </div>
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
                        borderRadius: 14,
                        boxShadow: `0 0 0 9999px rgba(2, 6, 23, 0.45), 0 0 24px ${highlight.color || accentColor}`,
                        pointerEvents: "none",
                    }}
                >
                    {highlight.label && (
                        <div
                            style={{
                                position: "absolute",
                                top: -38,
                                left: 0,
                                backgroundColor: highlight.color || accentColor,
                                color: "#020617",
                                padding: "4px 12px",
                                borderRadius: 8,
                                fontSize: 18,
                                fontWeight: 800,
                                whiteSpace: "nowrap",
                            }}
                        >
                            {highlight.label}
                        </div>
                    )}
                </div>
            )}

            {(effects?.overlayText || effects?.overlaySubtext) && (
                <div
                    style={{
                        position: "absolute",
                        left: 20,
                        right: 20,
                        bottom: 20,
                        opacity: overlayPop,
                        transform: `translateY(${interpolate(overlayPop, [0, 1], [16, 0])}px)`,
                        backgroundColor: "rgba(5, 8, 22, 0.84)",
                        border: "1px solid rgba(255, 255, 255, 0.16)",
                        borderRadius: 16,
                        padding: "16px 20px",
                    }}
                >
                    {effects.overlayText && (
                        <div
                            style={{
                                fontSize: 28,
                                fontWeight: 800,
                                color: "#FFFFFF",
                                lineHeight: 1.2,
                            }}
                        >
                            {effects.overlayText}
                        </div>
                    )}
                    {effects.overlaySubtext && (
                        <div
                            style={{
                                marginTop: 6,
                                fontSize: 20,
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
    );
};
