import React from "react";
import {
    AbsoluteFill,
    Audio,
    OffthreadVideo,
    Sequence,
    getStaticFiles,
    interpolate,
    spring,
    staticFile,
    useCurrentFrame,
    useVideoConfig,
} from "remotion";
import { whoosh } from "@remotion/sfx";
import { CaptionsOverlay } from "./components/CaptionsOverlay";
import { CodeTerminal } from "./components/CodeTerminal";
import { ReelShowcaseSlide } from "./components/ReelShowcaseSlide";
import { SceneTimeline } from "./components/SceneTimeline";
import { WorkflowCanvas } from "./components/WorkflowCanvas";
import { CaptionStyle, TechShortProps } from "./types";
import {
    computeBaseVideoTransform,
    computeMotionScaleFromProgress,
    resolveChannelBranding,
} from "./utils/captionHelpers";
import { headingFont } from "./utils/fonts";
import { BrandBadge } from "./utils/icons";
import { getTemplateTheme } from "./utils/templates";

function computeEnvelopeVolume(
    frame: number,
    durationInFrames: number,
    fps: number,
    baseVolume: number,
    fadeInSeconds: number,
    fadeOutSeconds: number
): number {
    const safeBase = Math.max(0, Math.min(1, baseVolume));
    const fadeInFrames = Math.max(0, Math.round(fadeInSeconds * fps));
    const fadeOutFrames = Math.max(0, Math.round(fadeOutSeconds * fps));

    let factor = 1;
    if (fadeInFrames > 0 && frame < fadeInFrames) {
        factor = Math.min(factor, frame / fadeInFrames);
    }
    if (fadeOutFrames > 0 && frame > durationInFrames - fadeOutFrames) {
        factor = Math.min(
            factor,
            Math.max(0, (durationInFrames - frame) / fadeOutFrames)
        );
    }
    return Math.max(0, Math.min(1, safeBase * factor));
}

export const TechShort: React.FC<TechShortProps> = ({
    hookTitle,
    channelName = "Taskeen AIOps",
    channelHandle = "@taskeen_aiops",
    channelTagline = "BUILD AI SYSTEMS THAT WORK",
    template,
    styleMode = "default",
    captionStyle,
    captionPositionMode = "dynamic",
    captionY,
    captionBackdrop,
    audioFileName,
    baseVideo,
    baseVideoScale = 1.0,
    baseVideoOffsetY = 0,
    keepBaseAudio = true,
    bgMusic,
    bgMusicFileName,
    enableBgMusic = true,
    bgMusicVolume,
    audioConfig,
    sfxEvents,
    captionConfig,
    slides,
    scenes,
    captions,
    sentenceCaptions,
}) => {
    const frame = useCurrentFrame();
    const { fps, durationInFrames } = useVideoConfig();
    const theme = getTemplateTheme(template);

    const progress = interpolate(frame, [0, durationInFrames], [0, 100], {
        extrapolateRight: "clamp",
    });

    const isSceneMode = Boolean(scenes && scenes.length > 0);
    const activeScene = isSceneMode
        ? scenes!.find((s) => frame >= s.startFrame && frame <= s.endFrame) ||
          scenes![scenes!.length - 1]
        : undefined;

    const activeSlide = !isSceneMode
        ? slides.find((s) => frame >= s.startFrame && frame <= s.endFrame) ||
          slides[slides.length - 1]
        : undefined;

    const slideLocalFrame = Math.max(0, frame - (activeSlide?.startFrame || 0));
    const slideProgress = spring({
        frame: slideLocalFrame,
        fps,
        config: { damping: 14, stiffness: 120 },
    });

    const staticFiles = getStaticFiles();
    const normalizeAssetPath = (p: string) => p.replace(/^\/+/, "");
    const rawBgMusic =
        bgMusic !== undefined
            ? bgMusic
            : bgMusicFileName === undefined
              ? "bg_music.mp3"
              : bgMusicFileName;
    const isReelShowcase = styleMode === "reelShowcase";
    const resolvedCaptionStyle: CaptionStyle =
        captionStyle ?? captionConfig?.style ?? "stacked";
    const defaultBgmVolume = bgMusicVolume ?? (isReelShowcase ? 0.12 : 0.08);
    const targetBgMusic =
        enableBgMusic !== false &&
        typeof rawBgMusic === "string" &&
        rawBgMusic.trim() !== ""
            ? rawBgMusic.trim()
            : null;
    const hasBgMusic =
        targetBgMusic !== null &&
        staticFiles.some(
            (f) => normalizeAssetPath(f.name) === normalizeAssetPath(targetBgMusic)
        );
    const resolvedAudioSrc = audioFileName ? staticFile(audioFileName) : null;
    const cleanBaseVideo =
        typeof baseVideo === "string" && baseVideo.trim() !== ""
            ? normalizeAssetPath(baseVideo.trim())
            : null;
    const hasBaseVideo =
        cleanBaseVideo !== null &&
        staticFiles.some(
            (f) => normalizeAssetPath(f.name) === cleanBaseVideo
        );
    const validSfxEvents = (sfxEvents ?? []).filter((ev) => {
        if (!ev || typeof ev.file !== "string" || !ev.file.trim()) return false;
        const cleanSfx = normalizeAssetPath(ev.file.trim());
        return staticFiles.some((f) => normalizeAssetPath(f.name) === cleanSfx);
    });

    const voiceBaseVolume = audioConfig?.voiceVolume ?? 1.0;
    const voiceFadeIn = audioConfig?.voiceFadeInSeconds ?? 0;
    const voiceFadeOut = audioConfig?.voiceFadeOutSeconds ?? 0;
    const musicBaseVolume = audioConfig?.bgMusicVolume ?? defaultBgmVolume;
    const musicFadeIn = audioConfig?.bgMusicFadeInSeconds ?? 0.5;
    const musicFadeOut = audioConfig?.bgMusicFadeOutSeconds ?? 1.0;
    const enableSfx = audioConfig?.enableSfx !== false;

    const resolvedBranding = resolveChannelBranding({
        channelName,
        channelHandle,
        channelTagline,
    });
    const resolvedChannelName = resolvedBranding.channelName;
    const resolvedChannelHandle = resolvedBranding.channelHandle;
    const resolvedTagline = resolvedBranding.channelTagline;
    const hasBranding = Boolean(
        resolvedChannelName || resolvedChannelHandle || resolvedTagline
    );

    const activeBadge =
        activeScene?.badge || activeSlide?.badge || "AI & Automation";
    const activeLogos = activeScene?.logos ?? activeSlide?.logos ?? [];
    const captionPosition = captionConfig?.position ?? "bottom";

    const captionNode = (
        <CaptionsOverlay
            captions={captions}
            sentenceCaptions={sentenceCaptions}
            captionConfig={captionConfig}
            captionStyle={resolvedCaptionStyle}
            captionPositionMode={captionPositionMode}
            captionY={captionY}
            captionBackdrop={captionBackdrop}
            frame={frame}
            fps={fps}
        />
    );

    const audioNodes = (
        <>
            {resolvedAudioSrc && (
                <Audio
                    src={resolvedAudioSrc}
                    volume={(f) =>
                        computeEnvelopeVolume(
                            f,
                            durationInFrames,
                            fps,
                            voiceBaseVolume,
                            voiceFadeIn,
                            voiceFadeOut
                        )
                    }
                />
            )}
            {hasBgMusic && targetBgMusic && (
                <Audio
                    src={staticFile(targetBgMusic)}
                    volume={(f) =>
                        computeEnvelopeVolume(
                            f,
                            durationInFrames,
                            fps,
                            musicBaseVolume,
                            musicFadeIn,
                            musicFadeOut
                        )
                    }
                    loop
                    loopVolumeCurveBehavior="extend"
                />
            )}
            {validSfxEvents.map((ev, idx) => {
                const cleanSfx = normalizeAssetPath(ev.file.trim());
                const fromFrame = Math.max(0, Math.round(ev.atSecond * fps));
                const sfxVol = Math.max(0, Math.min(1, ev.volume ?? 0.35));
                return (
                    <Sequence key={`sfx-ev-${idx}-${cleanSfx}`} from={fromFrame}>
                        <Audio src={staticFile(cleanSfx)} volume={sfxVol} />
                    </Sequence>
                );
            })}
        </>
    );

    if (isReelShowcase && !isSceneMode) {
        const baseSlideDuration = activeSlide
            ? Math.max(1, activeSlide.endFrame - activeSlide.startFrame + 1)
            : 1;
        const baseLocalFrame = Math.max(0, frame - (activeSlide?.startFrame || 0));
        const baseMotionProgress = interpolate(
            baseLocalFrame,
            [0, baseSlideDuration],
            [0, 1],
            { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        );
        const basePunchSpring = spring({
            frame: baseLocalFrame,
            fps,
            config: { damping: 12, stiffness: 220, mass: 0.6 },
        });
        const baseMotionScale = computeMotionScaleFromProgress(
            activeSlide?.motion,
            baseMotionProgress,
            basePunchSpring
        );

        return (
            <AbsoluteFill
                style={{
                    backgroundColor: theme.backgroundColor,
                    color: "#FFFFFF",
                    fontFamily: headingFont,
                }}
            >
                {audioNodes}

                {hasBaseVideo && cleanBaseVideo ? (
                    <>
                        <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#000000" }}>
                            <OffthreadVideo
                                src={staticFile(cleanBaseVideo)}
                                muted={!keepBaseAudio}
                                volume={keepBaseAudio ? voiceBaseVolume : 0}
                                style={{
                                    width: "100%",
                                    height: "100%",
                                    objectFit: "cover",
                                    transform: computeBaseVideoTransform(
                                        baseVideoScale,
                                        baseVideoOffsetY,
                                        baseMotionScale
                                    ),
                                }}
                            />
                        </AbsoluteFill>
                        {activeSlide?.badge && (
                            <div
                                style={{
                                    position: "absolute",
                                    top: 205,
                                    left: 48,
                                    right: 48,
                                    display: "flex",
                                    justifyContent: "center",
                                    zIndex: 24,
                                    pointerEvents: "none",
                                }}
                            >
                                <div
                                    style={{
                                        backgroundColor: "rgba(15, 23, 42, 0.84)",
                                        border: `1.5px solid ${theme.accentColor}`,
                                        color: "#F8FAFC",
                                        padding: "8px 20px",
                                        borderRadius: 999,
                                        fontSize: 21,
                                        fontWeight: 700,
                                        letterSpacing: "0.06em",
                                        textTransform: "uppercase",
                                        boxShadow: "0 8px 24px rgba(0, 0, 0, 0.4)",
                                    }}
                                >
                                    {activeSlide.badge}
                                </div>
                            </div>
                        )}
                    </>
                ) : (
                    slides.map((slide, idx) => {
                        const duration = Math.max(1, slide.endFrame - slide.startFrame + 1);
                        return (
                            <Sequence
                                key={`reel-slide-${idx}`}
                                from={slide.startFrame}
                                durationInFrames={duration}
                            >
                                <ReelShowcaseSlide
                                    slide={slide}
                                    slideIndex={idx}
                                    totalSlides={slides.length}
                                    durationFrames={duration}
                                    accentColor={theme.accentColor}
                                />
                            </Sequence>
                        );
                    })
                )}

                {/* Top Progress Bar */}
                <div
                    style={{
                        position: "absolute",
                        top: 0,
                        left: 0,
                        height: 10,
                        width: `${progress}%`,
                        background: theme.progressGradient,
                        zIndex: 25,
                    }}
                />

                {/* Persistent Top Hook Pill */}
                <div
                    style={{
                        position: "absolute",
                        top: 110,
                        left: 48,
                        right: 48,
                        display: "flex",
                        justifyContent: "center",
                        zIndex: 25,
                        pointerEvents: "none",
                    }}
                >
                    <div
                        style={{
                            backgroundColor: "#FFFFFF",
                            color: "#0F172A",
                            padding: "14px 28px",
                            borderRadius: 999,
                            boxShadow: "0 12px 32px rgba(0, 0, 0, 0.35)",
                            fontSize: 32,
                            fontWeight: 700,
                            lineHeight: 1.2,
                            textAlign: "center",
                            maxWidth: "94%",
                        }}
                    >
                        {hookTitle}
                    </div>
                </div>

                {/* Captions (absolute pill / dynamic-row or bottom stacked) */}
                {resolvedCaptionStyle === "pill" || resolvedCaptionStyle === "dynamic-row" ? (
                    captionNode
                ) : (
                    <div
                        style={{
                            position: "absolute",
                            left: 44,
                            right: 44,
                            bottom: 240,
                            zIndex: 25,
                        }}
                    >
                        {captionNode}
                    </div>
                )}

                {/* Bottom Channel Branding */}
                {hasBranding && (
                    <div
                        style={{
                            position: "absolute",
                            bottom: 130,
                            left: 0,
                            right: 0,
                            display: "flex",
                            flexDirection: "column",
                            alignItems: "center",
                            gap: 4,
                            zIndex: 25,
                            pointerEvents: "none",
                        }}
                    >
                        {(resolvedChannelName || resolvedChannelHandle) && (
                            <div
                                style={{
                                    color: "#E2E8F0",
                                    fontSize: 24,
                                    fontWeight: 700,
                                    letterSpacing: "0.04em",
                                    textShadow: "0 2px 10px rgba(0,0,0,0.6)",
                                }}
                            >
                                {resolvedChannelName && resolvedChannelHandle
                                    ? `${resolvedChannelName} • ${resolvedChannelHandle}`
                                    : resolvedChannelName || resolvedChannelHandle}
                            </div>
                        )}
                        {resolvedTagline && (
                            <div
                                style={{
                                    color: "#CBD5E1",
                                    fontSize: 16,
                                    fontWeight: 700,
                                    letterSpacing: "0.14em",
                                    textTransform: "uppercase",
                                    textShadow: "0 2px 10px rgba(0,0,0,0.6)",
                                }}
                            >
                                {resolvedTagline}
                            </div>
                        )}
                    </div>
                )}
            </AbsoluteFill>
        );
    }

    return (
        <AbsoluteFill
            style={{
                backgroundColor: theme.backgroundColor,
                color: "#FFFFFF",
                fontFamily: headingFont,
                padding: "64px 50px",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
            }}
        >
            {/* Voiceover + Optional Background Music with Fade Envelope */}
            {audioNodes}

            {/* Legacy Slide Whoosh SFX */}
            {!isSceneMode &&
                enableSfx &&
                slides.map((s, idx) => (
                    <Sequence
                        key={`sfx-${idx}`}
                        from={s.startFrame}
                        durationInFrames={25}
                    >
                        <Audio src={whoosh} volume={0.28} />
                    </Sequence>
                ))}

            {/* Top Progress Bar */}
            <div
                style={{
                    position: "absolute",
                    top: 0,
                    left: 0,
                    height: 10,
                    width: `${progress}%`,
                    background: theme.progressGradient,
                }}
            />

            {/* HEADER: Badge + Hook Title + Brand Logos */}
            <div style={{ marginTop: 10 }}>
                <div
                    style={{
                        display: "inline-block",
                        padding: "8px 20px",
                        borderRadius: 999,
                        backgroundColor: theme.badgeBg,
                        border: `1px solid ${theme.badgeBorder}`,
                        color: theme.badgeText,
                        fontSize: 23,
                        fontWeight: 700,
                        letterSpacing: "0.06em",
                        textTransform: "uppercase",
                        marginBottom: 16,
                    }}
                >
                    {activeBadge}
                </div>

                <h1
                    style={{
                        fontSize: 54,
                        fontWeight: 700,
                        lineHeight: 1.12,
                        margin: 0,
                        letterSpacing: "-0.02em",
                        color: "#FFFFFF",
                    }}
                >
                    {hookTitle}
                </h1>

                {activeLogos.length > 0 && (
                    <div
                        style={{
                            display: "flex",
                            flexWrap: "wrap",
                            gap: 12,
                            marginTop: 18,
                        }}
                    >
                        {activeLogos.map((logoSlug) => (
                            <BrandBadge key={logoSlug} slug={logoSlug} />
                        ))}
                    </div>
                )}

                {captionPosition === "top" && captionNode}
            </div>

            {/* CENTER: Scene Timeline OR Legacy Code/Workflow Slide */}
            {isSceneMode ? (
                <SceneTimeline
                    scenes={scenes!}
                    theme={theme}
                    enableSfx={enableSfx}
                />
            ) : (
                activeSlide && (
                    <div
                        style={{
                            transform: `translateY(${interpolate(slideProgress, [0, 1], [18, 0])}px)`,
                            opacity: slideProgress,
                        }}
                    >
                        {activeSlide.mode === "workflow" && activeSlide.nodes ? (
                            <WorkflowCanvas
                                nodes={activeSlide.nodes}
                                slideFrame={slideLocalFrame}
                                fps={fps}
                            />
                        ) : (
                            <CodeTerminal
                                codeTitle={activeSlide.codeTitle}
                                codeSnippet={activeSlide.codeSnippet}
                            />
                        )}
                    </div>
                )
            )}

            {captionPosition === "middle" && captionNode}

            {/* BOTTOM: Captions (when bottom) + Channel Branding */}
            <div
                style={{
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    marginBottom: 150,
                    justifyContent: "flex-end",
                    width: "100%",
                }}
            >
                {captionPosition === "bottom" && captionNode}

                {hasBranding && (
                    <div
                        style={{
                            marginTop: 10,
                            display: "flex",
                            flexDirection: "column",
                            alignItems: "center",
                            gap: 4,
                        }}
                    >
                        {(resolvedChannelName || resolvedChannelHandle) && (
                            <div
                                style={{
                                    color: "#94A3B8",
                                    fontSize: 24,
                                    fontWeight: 700,
                                    letterSpacing: "0.04em",
                                }}
                            >
                                {resolvedChannelName && resolvedChannelHandle
                                    ? `${resolvedChannelName} • ${resolvedChannelHandle}`
                                    : resolvedChannelName || resolvedChannelHandle}
                            </div>
                        )}
                        {resolvedTagline && (
                            <div
                                style={{
                                    color: "#64748B",
                                    fontSize: 16,
                                    fontWeight: 700,
                                    letterSpacing: "0.14em",
                                    textTransform: "uppercase",
                                }}
                            >
                                {resolvedTagline}
                            </div>
                        )}
                    </div>
                )}
            </div>
        </AbsoluteFill>
    );
};
