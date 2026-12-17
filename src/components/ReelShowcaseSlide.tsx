import React from "react";
import {
    AbsoluteFill,
    Img,
    OffthreadVideo,
    getStaticFiles,
    interpolate,
    spring,
    staticFile,
    useCurrentFrame,
    useVideoConfig,
} from "remotion";
import { CodeSlide } from "../types";
import { computeMotionScaleFromProgress } from "../utils/captionHelpers";
import { BrandBadge } from "../utils/icons";
import { CodeTerminal } from "./CodeTerminal";
import { WorkflowCanvas } from "./WorkflowCanvas";

const VIDEO_EXTS = [".mp4", ".mov", ".webm"];
const DEFAULT_GRADIENT = "linear-gradient(155deg, #070B19 0%, #111827 55%, #1E1B4B 100%)";

function normalizeStaticPath(rawPath: string): string {
    return rawPath.trim().replace(/^\/+/, "").replace(/\\/g, "/");
}

function isVideoPath(path: string): boolean {
    const lower = path.toLowerCase();
    return VIDEO_EXTS.some((ext) => lower.endsWith(ext));
}

export const ReelShowcaseSlide: React.FC<{
    slide: CodeSlide;
    slideIndex: number;
    totalSlides: number;
    durationFrames: number;
    accentColor: string;
}> = ({ slide, slideIndex, totalSlides, durationFrames, accentColor }) => {
    const localFrame = useCurrentFrame();
    const { fps } = useVideoConfig();
    const staticFiles = getStaticFiles();

    const enterSpring = spring({
        frame: localFrame,
        fps,
        config: { damping: 16, stiffness: 140, mass: 0.8 },
    });

    const exitFrames = 6;
    const isLast = slideIndex === totalSlides - 1;
    const exitOpacity =
        !isLast && durationFrames > 24
            ? interpolate(
                  localFrame,
                  [durationFrames - exitFrames, durationFrames],
                  [1, 0],
                  { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
              )
            : 1;

    const scale = interpolate(enterSpring, [0, 1], [0.95, 1]);
    const opacity = Math.min(enterSpring, exitOpacity);

    const safeDuration = Math.max(1, durationFrames);
    const motionProgress = interpolate(localFrame, [0, safeDuration], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });
    const punchSpring = spring({
        frame: localFrame,
        fps,
        config: { damping: 12, stiffness: 220, mass: 0.6 },
    });
    const motionScale = computeMotionScaleFromProgress(
        slide.motion,
        motionProgress,
        punchSpring
    );

    const cleanMedia = slide.mediaSrc ? normalizeStaticPath(slide.mediaSrc) : "";
    const hasMediaFile =
        cleanMedia.length > 0 &&
        staticFiles.some((f) => normalizeStaticPath(f.name) === cleanMedia);

    const renderMediaFrame = () => {
        if (!cleanMedia) return null;

        return (
            <div
                style={{
                    width: "100%",
                    height: 540,
                    borderRadius: 26,
                    overflow: "hidden",
                    backgroundColor: "#090D16",
                    border: "1.5px solid rgba(255, 255, 255, 0.22)",
                    boxShadow: "0 28px 65px rgba(0, 0, 0, 0.55)",
                    display: "flex",
                    flexDirection: "column",
                }}
            >
                <div
                    style={{
                        height: 44,
                        padding: "0 18px",
                        backgroundColor: "rgba(15, 23, 42, 0.92)",
                        borderBottom: "1px solid rgba(255, 255, 255, 0.1)",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "space-between",
                    }}
                >
                    <div style={{ display: "flex", gap: 8 }}>
                        <span style={{ width: 11, height: 11, borderRadius: "50%", backgroundColor: "#EF4444" }} />
                        <span style={{ width: 11, height: 11, borderRadius: "50%", backgroundColor: "#F59E0B" }} />
                        <span style={{ width: 11, height: 11, borderRadius: "50%", backgroundColor: "#10B981" }} />
                    </div>
                    <span style={{ fontSize: 18, color: "#94A3B8", fontWeight: 700 }}>
                        {slide.title || slide.badge}
                    </span>
                </div>
                <div style={{ flex: 1, position: "relative", backgroundColor: "#020617", overflow: "hidden" }}>
                    {hasMediaFile ? (
                        isVideoPath(cleanMedia) ? (
                            <OffthreadVideo
                                src={staticFile(cleanMedia)}
                                muted
                                style={{
                                    width: "100%",
                                    height: "100%",
                                    objectFit: "cover",
                                    transform: `scale(${motionScale})`,
                                }}
                            />
                        ) : (
                            <Img
                                src={staticFile(cleanMedia)}
                                style={{
                                    width: "100%",
                                    height: "100%",
                                    objectFit: "cover",
                                    transform: `scale(${motionScale})`,
                                }}
                            />
                        )
                    ) : (
                        <div
                            style={{
                                width: "100%",
                                height: "100%",
                                display: "flex",
                                flexDirection: "column",
                                alignItems: "center",
                                justifyContent: "center",
                                padding: 32,
                                textAlign: "center",
                                gap: 12,
                            }}
                        >
                            <div style={{ fontSize: 34, fontWeight: 700, color: "#F8FAFC" }}>
                                {slide.title || slide.badge}
                            </div>
                            {slide.subtitle && (
                                <div style={{ fontSize: 24, color: "#CBD5E1", maxWidth: "85%" }}>
                                    {slide.subtitle}
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        );
    };

    const renderBody = () => {
        if (cleanMedia) {
            return renderMediaFrame();
        }
        if (slide.mode === "workflow" && slide.nodes && slide.nodes.length > 0) {
            return (
                <WorkflowCanvas
                    nodes={slide.nodes}
                    slideFrame={localFrame}
                    fps={fps}
                />
            );
        }
        if (slide.codeSnippet && slide.codeSnippet.trim().length > 0) {
            return (
                <CodeTerminal
                    codeTitle={slide.codeTitle}
                    codeSnippet={slide.codeSnippet}
                />
            );
        }

        return (
            <div
                style={{
                    width: "100%",
                    borderRadius: 28,
                    padding: "44px 36px",
                    backgroundColor: "rgba(15, 23, 42, 0.56)",
                    border: "1.5px solid rgba(255, 255, 255, 0.2)",
                    boxShadow: "0 28px 65px rgba(0, 0, 0, 0.45)",
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    textAlign: "center",
                    gap: 20,
                }}
            >
                <div
                    style={{
                        padding: "8px 20px",
                        borderRadius: 999,
                        backgroundColor: "rgba(255, 255, 255, 0.14)",
                        border: `1px solid ${accentColor}88`,
                        color: "#FFFFFF",
                        fontSize: 22,
                        fontWeight: 700,
                        letterSpacing: "0.06em",
                        textTransform: "uppercase",
                    }}
                >
                    {slide.badge}
                </div>

                {slide.logos && slide.logos.length > 0 && (
                    <div style={{ display: "flex", gap: 12, flexWrap: "wrap", justifyContent: "center" }}>
                        {slide.logos.map((slug) => (
                            <BrandBadge key={slug} slug={slug} />
                        ))}
                    </div>
                )}

                <div
                    style={{
                        fontSize: slideIndex === 0 ? 60 : 54,
                        fontWeight: 700,
                        lineHeight: 1.12,
                        color: "#FFFFFF",
                        letterSpacing: "-0.02em",
                    }}
                >
                    {slide.title || slide.badge}
                </div>

                {slide.subtitle && (
                    <div
                        style={{
                            fontSize: 30,
                            fontWeight: 500,
                            lineHeight: 1.35,
                            color: "#E2E8F0",
                            maxWidth: "92%",
                        }}
                    >
                        {slide.subtitle}
                    </div>
                )}
            </div>
        );
    };

    return (
        <AbsoluteFill
            style={{
                background: slide.bgGradient || DEFAULT_GRADIENT,
                opacity,
            }}
        >
            <AbsoluteFill
                style={{
                    background:
                        "radial-gradient(circle at 50% 28%, rgba(255,255,255,0.08), rgba(2,6,23,0.45) 75%)",
                }}
            />
            <div
                style={{
                    position: "absolute",
                    top: 230,
                    left: 52,
                    right: 52,
                    bottom: 860,
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "center",
                    alignItems: "center",
                    transform: `scale(${scale * (cleanMedia ? 1 : motionScale)})`,
                }}
            >
                {renderBody()}
            </div>
        </AbsoluteFill>
    );
};
