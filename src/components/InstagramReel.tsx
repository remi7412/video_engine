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
import {
    AROUND_HEAD_CALLOUTS,
    AroundHeadCallout,
    FACT_FLUENCY_CAPTIONS,
    FACT_FLUENCY_DURATION_FRAMES,
    REEL_PHASE_BEATS,
    SKILL_TRACK_CHIPS,
} from "../data/factFluencyReel";
import {
    buildDynamicRowGroups,
    getActiveDynamicRowState,
    getDynamicHighlightColor,
    getDynamicTiltDegrees,
} from "../utils/captionHelpers";
import { displayFont, headingFont } from "../utils/fonts";

const FLOATING_GLYPHS = [
    { symbol: "×", x: 92, y: 185, size: 42, speed: 0.9, phase: 0.2, color: "#38BDF8" },
    { symbol: "÷", x: 965, y: 210, size: 40, speed: 1.1, phase: 1.7, color: "#F472B6" },
    { symbol: "+", x: 145, y: 365, size: 34, speed: 0.8, phase: 2.5, color: "#A3E635" },
    { symbol: "★", x: 930, y: 360, size: 32, speed: 1.0, phase: 3.8, color: "#FACC15" },
    { symbol: "=", x: 75, y: 1735, size: 36, speed: 0.7, phase: 0.9, color: "#C084FC" },
    { symbol: "%", x: 985, y: 1745, size: 34, speed: 1.05, phase: 4.1, color: "#2DD4BF" },
] as const;

const WAVE_HEIGHTS = [14, 24, 18, 30, 22, 28, 16, 26, 20] as const;

const CalloutIcon: React.FC<{
    icon: AroundHeadCallout["icon"];
    accentColor: string;
    localFrame: number;
    fps: number;
}> = ({ icon, accentColor, localFrame, fps }) => {
    const drawProgress = spring({
        frame: Math.max(0, localFrame - 4),
        fps,
        config: { damping: 16, stiffness: 150, mass: 0.7 },
    });

    if (icon === "check") {
        const dashOffset = interpolate(drawProgress, [0, 1], [32, 0]);
        return (
            <svg width={28} height={28} viewBox="0 0 28 28" fill="none">
                <circle cx={14} cy={14} r={12} fill={`${accentColor}26`} stroke={accentColor} strokeWidth={2} />
                <path
                    d="M8.5 14.5L12.2 18.2L19.8 10.5"
                    stroke={accentColor}
                    strokeWidth={2.8}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeDasharray={32}
                    strokeDashoffset={dashOffset}
                />
            </svg>
        );
    }

    if (icon === "multiply") {
        const rot = interpolate(drawProgress, [0, 1], [-45, 0]);
        return (
            <svg
                width={28}
                height={28}
                viewBox="0 0 28 28"
                fill="none"
                style={{ transform: `rotate(${rot}deg)` }}
            >
                <circle cx={14} cy={14} r={12} fill={`${accentColor}28`} stroke={accentColor} strokeWidth={2} />
                <path
                    d="M9.5 9.5L18.5 18.5M18.5 9.5L9.5 18.5"
                    stroke={accentColor}
                    strokeWidth={2.8}
                    strokeLinecap="round"
                />
            </svg>
        );
    }

    if (icon === "sparkles") {
        return (
            <svg width={28} height={28} viewBox="0 0 28 28" fill="none">
                <path
                    d="M14 3L16.4 10.6L24 13L16.4 15.4L14 23L11.6 15.4L4 13L11.6 10.6L14 3Z"
                    fill={accentColor}
                />
            </svg>
        );
    }

    return (
        <svg width={28} height={28} viewBox="0 0 28 28" fill="none">
            <rect x={3} y={5} width={22} height={18} rx={5} fill={`${accentColor}26`} stroke={accentColor} strokeWidth={2} />
            <path d="M8 12H20M8 16.5H15" stroke={accentColor} strokeWidth={2.4} strokeLinecap="round" />
        </svg>
    );
};

const AroundHeadCard: React.FC<{
    callout: AroundHeadCallout;
    frame: number;
    fps: number;
}> = ({ callout, frame, fps }) => {
    if (frame < callout.startFrame || frame > callout.endFrame) return null;

    const localFrame = frame - callout.startFrame;
    const total = Math.max(1, callout.endFrame - callout.startFrame);
    const enter = spring({
        frame: localFrame,
        fps,
        config: { damping: 12, stiffness: 210, mass: 0.65 },
    });
    const exit = interpolate(localFrame, [Math.max(0, total - 8), total], [1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });

    const floatY = Math.sin((frame + callout.top) / 14) * 5;
    const slideX = interpolate(enter, [0, 1], [callout.side === "left" ? -34 : 34, 0]);
    const scale = interpolate(enter, [0, 1], [0.78, 1]);
    const opacity = Math.min(enter, exit);
    const arrowBounce = Math.sin(frame / 6) * 6;

    return (
        <div
            style={{
                position: "absolute",
                top: callout.top,
                left: callout.side === "left" ? 32 : undefined,
                right: callout.side === "right" ? 32 : undefined,
                zIndex: 34,
                opacity,
                transform: `translate(${slideX}px, ${floatY}px) scale(${scale}) rotate(${callout.tiltDeg}deg)`,
                display: "flex",
                flexDirection: "column",
                alignItems: callout.side === "left" ? "flex-start" : "flex-end",
                gap: 8,
                pointerEvents: "none",
            }}
        >
            <div
                style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 8,
                    padding: "9px 14px",
                    borderRadius: 16,
                    backgroundColor: "rgba(9, 14, 32, 0.9)",
                    border: `2px solid ${callout.accentColor}`,
                    boxShadow: `0 12px 28px rgba(0, 0, 0, 0.55), 0 0 20px ${callout.accentColor}44`,
                    backdropFilter: "blur(8px)",
                }}
            >
                <CalloutIcon
                    icon={callout.icon}
                    accentColor={callout.accentColor}
                    localFrame={localFrame}
                    fps={fps}
                />
                <div style={{ display: "flex", flexDirection: "column", lineHeight: 1.08 }}>
                    <span
                        style={{
                            fontFamily: `${displayFont}, sans-serif`,
                            fontSize: 19,
                            fontWeight: 900,
                            color: "#FFFFFF",
                            letterSpacing: "-0.01em",
                            whiteSpace: "nowrap",
                        }}
                    >
                        {callout.label}
                    </span>
                    {callout.sublabel && (
                        <span
                            style={{
                                fontFamily: headingFont,
                                fontSize: 13,
                                fontWeight: 700,
                                color: callout.accentColor,
                                letterSpacing: "0.08em",
                                textTransform: "uppercase",
                                marginTop: 2,
                            }}
                        >
                            {callout.sublabel}
                        </span>
                    )}
                </div>
            </div>

            {callout.showArrowDown && (
                <svg
                    width={54}
                    height={54}
                    viewBox="0 0 54 54"
                    fill="none"
                    style={{
                        transform: `translateY(${arrowBounce}px)`,
                        marginRight: 16,
                    }}
                >
                    <path
                        d="M36 6C38 22 30 34 16 42"
                        stroke={callout.accentColor}
                        strokeWidth={4}
                        strokeLinecap="round"
                    />
                    <path
                        d="M15 31L14 43L26 42"
                        stroke={callout.accentColor}
                        strokeWidth={4}
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    />
                </svg>
            )}
        </div>
    );
};

export const InstagramReel: React.FC = () => {
    const frame = useCurrentFrame();
    const { fps, durationInFrames } = useVideoConfig();
    const staticFiles = getStaticFiles();

    const hasFile = (name: string) =>
        staticFiles.some((f) => f.name.replace(/^\/+/, "") === name);

    const progressPct = interpolate(frame, [0, durationInFrames], [0, 100], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });

    const activePhase =
        REEL_PHASE_BEATS.find((p) => frame >= p.startFrame && frame <= p.endFrame) ??
        REEL_PHASE_BEATS[REEL_PHASE_BEATS.length - 1];
    const phaseLocalFrame = Math.max(0, frame - activePhase.startFrame);
    const phaseSpring = spring({
        frame: phaseLocalFrame,
        fps,
        config: { damping: 14, stiffness: 180, mass: 0.65 },
    });

    // Dynamic captions above head
    const captionGroups = React.useMemo(
        () => buildDynamicRowGroups(FACT_FLUENCY_CAPTIONS),
        []
    );
    const captionState = getActiveDynamicRowState(captionGroups, frame);
    const groupEnter = captionState
        ? spring({
              frame: Math.max(0, frame - captionState.group.startFrame),
              fps,
              config: { damping: 14, stiffness: 200, mass: 0.6 },
          })
        : 1;

    // Video frame motion: gentle zoom on hook, whip-punch on cut at frame 235, subtle pulse on topic beats
    const hookZoom =
        frame < 235
            ? interpolate(frame, [0, 234], [1.0, 1.045], {
                  extrapolateLeft: "clamp",
                  extrapolateRight: "clamp",
              })
            : 1.0;

    const cutBeat = [235, 379, 524, 663].find((b) => frame >= b && frame < b + 16);
    const beatPunch =
        cutBeat !== undefined
            ? interpolate(
                  spring({
                      frame: frame - cutBeat,
                      fps,
                      config: { damping: 11, stiffness: 230, mass: 0.55 },
                  }),
                  [0, 1],
                  [cutBeat === 235 ? 1.09 : 1.045, 1.0]
              )
            : 1.0;
    const videoScale = hookZoom * beatPunch;

    // Flash transition right at the cut to laptop demo (frame 235)
    const cutFlashOpacity =
        frame >= 235 && frame <= 243
            ? interpolate(frame, [235, 243], [0.42, 0], {
                  extrapolateLeft: "clamp",
                  extrapolateRight: "clamp",
              })
            : 0;

    // Animated aura background positions
    const orb1X = 180 + Math.sin(frame / 42) * 70;
    const orb1Y = 250 + Math.cos(frame / 50) * 50;
    const orb2X = 880 + Math.cos(frame / 48) * 65;
    const orb2Y = 1680 + Math.sin(frame / 38) * 45;

    const borderAngle = (frame * 2.2) % 360;
    const haloRotate = (frame * 0.65) % 360;

    // Bottom widget state
    const isHookPhase = frame < 235;
    const isStep1Phase = frame >= 235 && frame < 379;
    const isSkillsPhase = frame >= 379 && frame < 663;
    const isHabitPhase = frame >= 663;

    const activeSkillPhase: 1 | 2 = frame < 524 ? 1 : 2;
    const visibleSkills = SKILL_TRACK_CHIPS.filter((s) => s.phase === activeSkillPhase);

    const habitEnter = isHabitPhase
        ? spring({
              frame: frame - 663,
              fps,
              config: { damping: 14, stiffness: 170, mass: 0.7 },
          })
        : 0;
    const habitRingPct = isHabitPhase
        ? interpolate(frame, [668, 748], [0, 0.88], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
          })
        : 0;

    const step1Enter = isStep1Phase
        ? spring({
              frame: frame - 235,
              fps,
              config: { damping: 14, stiffness: 180, mass: 0.7 },
          })
        : 0;

    return (
        <AbsoluteFill
            style={{
                background:
                    "linear-gradient(162deg, #060A17 0%, #0F172A 46%, #1B1545 100%)",
                overflow: "hidden",
                fontFamily: headingFont,
                color: "#FFFFFF",
            }}
        >
            {/* Audio Layer: Subtle BG Music + Transition SFX (teacher voice comes from OffthreadVideo) */}
            {hasFile("bg_music.mp3") && (
                <Audio
                    src={staticFile("bg_music.mp3")}
                    volume={(f) => {
                        const fadeIn = Math.min(1, f / 18);
                        const fadeOut = Math.min(1, Math.max(0, (durationInFrames - f) / 24));
                        return 0.055 * fadeIn * fadeOut;
                    }}
                    loop
                    loopVolumeCurveBehavior="extend"
                />
            )}

            <Sequence from={3}>
                <Audio src={whoosh} volume={0.18} />
            </Sequence>
            <Sequence from={235}>
                <Audio src={whoosh} volume={0.22} />
            </Sequence>
            {hasFile("sfx/pop.wav") && (
                <>
                    <Sequence from={112}>
                        <Audio src={staticFile("sfx/pop.wav")} volume={0.16} />
                    </Sequence>
                    <Sequence from={379}>
                        <Audio src={staticFile("sfx/pop.wav")} volume={0.18} />
                    </Sequence>
                    <Sequence from={524}>
                        <Audio src={staticFile("sfx/pop.wav")} volume={0.18} />
                    </Sequence>
                    <Sequence from={663}>
                        <Audio src={staticFile("sfx/pop.wav")} volume={0.2} />
                    </Sequence>
                </>
            )}

            {/* Animated Radial Aurora Glows */}
            <div
                style={{
                    position: "absolute",
                    left: orb1X - 280,
                    top: orb1Y - 280,
                    width: 560,
                    height: 560,
                    borderRadius: "50%",
                    background:
                        "radial-gradient(circle, rgba(56, 189, 248, 0.24) 0%, rgba(56, 189, 248, 0) 70%)",
                    pointerEvents: "none",
                }}
            />
            <div
                style={{
                    position: "absolute",
                    left: orb2X - 300,
                    top: orb2Y - 300,
                    width: 600,
                    height: 600,
                    borderRadius: "50%",
                    background:
                        "radial-gradient(circle, rgba(168, 85, 247, 0.24) 0%, rgba(168, 85, 247, 0) 70%)",
                    pointerEvents: "none",
                }}
            />

            {/* Floating Animated Math Symbols */}
            {FLOATING_GLYPHS.map((g, i) => {
                const dy = Math.sin(frame / (22 * g.speed) + g.phase) * 14;
                const rot = Math.sin(frame / 30 + g.phase) * 12;
                return (
                    <div
                        key={`glyph-${i}`}
                        style={{
                            position: "absolute",
                            left: g.x,
                            top: g.y + dy,
                            fontSize: g.size,
                            fontWeight: 900,
                            color: g.color,
                            opacity: 0.22,
                            transform: `rotate(${rot}deg)`,
                            pointerEvents: "none",
                        }}
                    >
                        {g.symbol}
                    </div>
                );
            })}

            {/* Subtle Rotating Halo Ring Framing the Head Top Zone */}
            {isHookPhase && (
                <svg
                    width={640}
                    height={640}
                    viewBox="0 0 640 640"
                    style={{
                        position: "absolute",
                        left: 220,
                        top: 230,
                        transform: `rotate(${haloRotate}deg)`,
                        opacity: 0.34,
                        pointerEvents: "none",
                    }}
                >
                    <circle
                        cx={320}
                        cy={320}
                        r={295}
                        fill="none"
                        stroke="url(#haloGrad)"
                        strokeWidth={3}
                        strokeDasharray="18 14"
                    />
                    <defs>
                        <linearGradient id="haloGrad" x1="0" y1="0" x2="1" y2="1">
                            <stop offset="0%" stopColor="#38BDF8" />
                            <stop offset="50%" stopColor="#FACC15" />
                            <stop offset="100%" stopColor="#F472B6" />
                        </linearGradient>
                    </defs>
                </svg>
            )}

            {/* Top Instagram Progress Bar */}
            <div
                style={{
                    position: "absolute",
                    top: 0,
                    left: 0,
                    width: `${progressPct}%`,
                    height: 8,
                    background: "linear-gradient(90deg, #38BDF8, #A3E635, #FACC15, #F472B6)",
                    zIndex: 50,
                }}
            />

            {/* Top Dynamic Phase Pill */}
            <div
                style={{
                    position: "absolute",
                    top: 98,
                    left: 40,
                    right: 40,
                    display: "flex",
                    justifyContent: "center",
                    zIndex: 40,
                    pointerEvents: "none",
                }}
            >
                <div
                    style={{
                        display: "flex",
                        alignItems: "center",
                        gap: 12,
                        padding: "12px 26px",
                        borderRadius: 999,
                        backgroundColor: "rgba(15, 23, 42, 0.88)",
                        border: `2px solid ${activePhase.accentColor}`,
                        boxShadow: `0 10px 28px rgba(0, 0, 0, 0.48), 0 0 22px ${activePhase.accentColor}38`,
                        transform: `scale(${interpolate(phaseSpring, [0, 1], [0.88, 1])})`,
                    }}
                >
                    <span
                        style={{
                            width: 12,
                            height: 12,
                            borderRadius: "50%",
                            backgroundColor: activePhase.accentColor,
                            boxShadow: `0 0 12px ${activePhase.accentColor}`,
                            transform: `scale(${1 + 0.22 * Math.sin(frame / 5)})`,
                        }}
                    />
                    <span
                        style={{
                            fontSize: 24,
                            fontWeight: 700,
                            letterSpacing: "0.06em",
                            color: "#F8FAFC",
                            textTransform: "uppercase",
                        }}
                    >
                        {activePhase.badge}
                    </span>
                </div>
            </div>

            {/* NEW ANIMATED CAPTIONS ABOVE HEAD (y = 195..410px) */}
            {captionState && (
                <div
                    style={{
                        position: "absolute",
                        top: 295,
                        left: 28,
                        right: 28,
                        transform: `translateY(-50%) scale(${interpolate(groupEnter, [0, 1], [0.9, 1])})`,
                        display: "flex",
                        justifyContent: "center",
                        alignItems: "center",
                        zIndex: 42,
                        pointerEvents: "none",
                    }}
                >
                    <div
                        style={{
                            display: "flex",
                            flexDirection: "row",
                            flexWrap: "wrap",
                            justifyContent: "center",
                            alignItems: "center",
                            gap: "12px 22px",
                            padding: "16px 32px",
                            borderRadius: 26,
                            backgroundColor: "rgba(6, 10, 24, 0.78)",
                            border: "1.5px solid rgba(255, 255, 255, 0.14)",
                            boxShadow: "0 18px 42px rgba(0, 0, 0, 0.55)",
                            maxWidth: "96%",
                        }}
                    >
                        {captionState.group.words.map((word, idx) => {
                            const isActive = idx === captionState.activeWordIndex;
                            const globalIdx = captionState.group.globalStartIndex + idx;
                            const pillBg = getDynamicHighlightColor(globalIdx);
                            const tiltDeg = getDynamicTiltDegrees(globalIdx);
                            const wordSpring = spring({
                                frame: Math.max(0, frame - word.startFrame),
                                fps,
                                config: { damping: 11, stiffness: 250, mass: 0.45 },
                            });
                            const wordScale = interpolate(
                                wordSpring,
                                [0, 1],
                                [0.86, isActive ? 1.07 : 1.0]
                            );

                            return (
                                <span
                                    key={`${word.startFrame}-${idx}`}
                                    style={{
                                        display: "inline-block",
                                        padding: isActive ? "6px 16px" : "4px 6px",
                                        borderRadius: 14,
                                        backgroundColor: isActive ? pillBg : "transparent",
                                        color: isActive ? "#050816" : "#FFFFFF",
                                        fontFamily: `${displayFont}, "Montserrat", sans-serif`,
                                        fontSize: 52,
                                        fontWeight: 900,
                                        lineHeight: 1.12,
                                        letterSpacing: "-0.02em",
                                        textTransform: "uppercase",
                                        whiteSpace: "nowrap",
                                        transform: isActive
                                            ? `scale(${wordScale}) rotate(${tiltDeg}deg)`
                                            : `scale(${wordScale})`,
                                        boxShadow: isActive
                                            ? `0 10px 26px rgba(0, 0, 0, 0.45), 0 0 18px ${pillBg}66`
                                            : "none",
                                        textShadow: isActive
                                            ? "none"
                                            : "0 4px 14px rgba(0, 0, 0, 0.95), 0 0 4px rgba(0, 0, 0, 0.9)",
                                    }}
                                >
                                    {word.word.toUpperCase()}
                                </span>
                            );
                        })}
                    </div>
                </div>
            )}

            {/* Main Cleaned Video Frame (Positioned cleanly below above-head captions) */}
            <div
                style={{
                    position: "absolute",
                    top: 430,
                    left: 24,
                    width: 1032,
                    height: 1232,
                    borderRadius: 34,
                    padding: 4,
                    background: `linear-gradient(${borderAngle}deg, #38BDF8, #A855F7, #FACC15, #2DD4BF)`,
                    boxShadow: "0 28px 70px rgba(0, 0, 0, 0.65)",
                    zIndex: 20,
                }}
            >
                <div
                    style={{
                        width: "100%",
                        height: "100%",
                        borderRadius: 30,
                        overflow: "hidden",
                        backgroundColor: "#020617",
                        position: "relative",
                    }}
                >
                    <OffthreadVideo
                        src={staticFile("ig_fact_fluency_clean.mp4")}
                        volume={1.0}
                        style={{
                            width: "100%",
                            height: "100%",
                            objectFit: "cover",
                            transform: `scale(${videoScale})`,
                            transformOrigin: "center 32%",
                        }}
                    />

                    {/* Subtle top-edge vignette blend */}
                    <div
                        style={{
                            position: "absolute",
                            inset: 0,
                            background:
                                "linear-gradient(180deg, rgba(6,10,23,0.22) 0%, rgba(0,0,0,0) 14%, rgba(0,0,0,0) 86%, rgba(6,10,23,0.28) 100%)",
                            pointerEvents: "none",
                        }}
                    />

                    {/* Whip Flash on Transition to Laptop Demo */}
                    {cutFlashOpacity > 0 && (
                        <div
                            style={{
                                position: "absolute",
                                inset: 0,
                                backgroundColor: "#FFFFFF",
                                opacity: cutFlashOpacity,
                                pointerEvents: "none",
                            }}
                        />
                    )}
                </div>
            </div>

            {/* AROUND-HEAD KINETIC CAPTION CALLOUTS (Frames 0..234) */}
            {AROUND_HEAD_CALLOUTS.map((callout) => (
                <AroundHeadCard key={callout.id} callout={callout} frame={frame} fps={fps} />
            ))}

            {/* Bottom Motion Graphics Dock (y = 1682..1828px, safe above IG bottom overlay) */}
            <div
                style={{
                    position: "absolute",
                    top: 1686,
                    left: 36,
                    right: 36,
                    height: 132,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    zIndex: 35,
                    pointerEvents: "none",
                }}
            >
                {isHookPhase && (
                    <div
                        style={{
                            display: "flex",
                            alignItems: "center",
                            gap: 20,
                            padding: "18px 30px",
                            borderRadius: 24,
                            backgroundColor: "rgba(15, 23, 42, 0.88)",
                            border: "1.5px solid rgba(56, 189, 248, 0.45)",
                            boxShadow: "0 14px 36px rgba(0, 0, 0, 0.45)",
                        }}
                    >
                        <div style={{ display: "flex", alignItems: "center", gap: 6, height: 36 }}>
                            {WAVE_HEIGHTS.map((baseH, idx) => {
                                const h =
                                    10 +
                                    Math.abs(Math.sin(frame / 4 + idx * 0.7)) * baseH;
                                return (
                                    <span
                                        key={`bar-${idx}`}
                                        style={{
                                            width: 6,
                                            height: h,
                                            borderRadius: 99,
                                            backgroundColor: idx % 2 === 0 ? "#38BDF8" : "#FACC15",
                                        }}
                                    />
                                );
                            })}
                        </div>
                        <div style={{ display: "flex", flexDirection: "column" }}>
                            <span
                                style={{
                                    fontFamily: `${displayFont}, sans-serif`,
                                    fontSize: 26,
                                    fontWeight: 900,
                                    color: "#FFFFFF",
                                    letterSpacing: "0.01em",
                                }}
                            >
                                FACT FLUENCY LAB
                            </span>
                            <span style={{ fontSize: 18, color: "#94A3B8", fontWeight: 700 }}>
                                Built for kids ready after XtraMath
                            </span>
                        </div>
                    </div>
                )}

                {isStep1Phase && (
                    <div
                        style={{
                            display: "flex",
                            alignItems: "center",
                            gap: 18,
                            padding: "18px 28px",
                            borderRadius: 24,
                            backgroundColor: "rgba(15, 23, 42, 0.9)",
                            border: "1.5px solid rgba(34, 197, 94, 0.55)",
                            boxShadow: "0 14px 36px rgba(0, 0, 0, 0.48)",
                            transform: `scale(${interpolate(step1Enter, [0, 1], [0.9, 1])})`,
                            opacity: step1Enter,
                        }}
                    >
                        <div
                            style={{
                                padding: "10px 18px",
                                borderRadius: 14,
                                backgroundColor: "rgba(34, 197, 94, 0.18)",
                                border: "1.5px solid #22C55E",
                                fontSize: 23,
                                fontWeight: 700,
                                color: "#DCFCE7",
                            }}
                        >
                            1. Student PIN
                        </div>
                        <svg width={44} height={24} viewBox="0 0 44 24" fill="none">
                            <path
                                d="M4 12H36M29 5L37 12L29 19"
                                stroke="#4ADE80"
                                strokeWidth={3}
                                strokeLinecap="round"
                                strokeLinejoin="round"
                            />
                        </svg>
                        <div
                            style={{
                                padding: "10px 18px",
                                borderRadius: 14,
                                backgroundColor:
                                    frame >= 323
                                        ? "rgba(250, 204, 21, 0.24)"
                                        : "rgba(255, 255, 255, 0.08)",
                                border:
                                    frame >= 323
                                        ? "1.5px solid #FACC15"
                                        : "1.5px solid rgba(255,255,255,0.2)",
                                fontSize: 23,
                                fontWeight: 700,
                                color: frame >= 323 ? "#FEF08A" : "#CBD5E1",
                            }}
                        >
                            2. Initial Assessment
                        </div>
                    </div>
                )}

                {isSkillsPhase && (
                    <div
                        style={{
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "center",
                            gap: 14,
                            width: "100%",
                        }}
                    >
                        {visibleSkills.map((chip) => {
                            const isLit = frame >= chip.startFrame;
                            const pop = isLit
                                ? spring({
                                      frame: frame - chip.startFrame,
                                      fps,
                                      config: { damping: 12, stiffness: 220, mass: 0.5 },
                                  })
                                : 0;
                            return (
                                <div
                                    key={chip.id}
                                    style={{
                                        display: "flex",
                                        alignItems: "center",
                                        gap: 10,
                                        padding: "16px 20px",
                                        borderRadius: 20,
                                        backgroundColor: isLit
                                            ? chip.color
                                            : "rgba(15, 23, 42, 0.85)",
                                        border: `2px solid ${chip.color}`,
                                        color: isLit ? "#050816" : "#E2E8F0",
                                        transform: `scale(${isLit ? interpolate(pop, [0, 1], [0.9, 1.06]) : 0.96})`,
                                        boxShadow: isLit
                                            ? `0 12px 28px ${chip.color}55`
                                            : "none",
                                    }}
                                >
                                    <span style={{ fontSize: 28, fontWeight: 900 }}>
                                        {chip.symbol}
                                    </span>
                                    <span
                                        style={{
                                            fontFamily: `${displayFont}, sans-serif`,
                                            fontSize: 21,
                                            fontWeight: 900,
                                            whiteSpace: "nowrap",
                                        }}
                                    >
                                        {chip.label}
                                    </span>
                                </div>
                            );
                        })}
                    </div>
                )}

                {isHabitPhase && (
                    <div
                        style={{
                            display: "flex",
                            alignItems: "center",
                            gap: 22,
                            padding: "16px 28px",
                            borderRadius: 26,
                            backgroundColor: "rgba(15, 23, 42, 0.92)",
                            border: "2px solid #EC4899",
                            boxShadow: "0 14px 38px rgba(236, 72, 153, 0.35)",
                            transform: `scale(${interpolate(habitEnter, [0, 1], [0.88, 1])})`,
                            opacity: habitEnter,
                        }}
                    >
                        <svg width={62} height={62} viewBox="0 0 62 62">
                            <circle
                                cx={31}
                                cy={31}
                                r={24}
                                fill="none"
                                stroke="rgba(255,255,255,0.16)"
                                strokeWidth={6}
                            />
                            <circle
                                cx={31}
                                cy={31}
                                r={24}
                                fill="none"
                                stroke="#FACC15"
                                strokeWidth={6}
                                strokeLinecap="round"
                                strokeDasharray={151}
                                strokeDashoffset={151 * (1 - habitRingPct)}
                                transform="rotate(-90 31 31)"
                            />
                            <text
                                x={31}
                                y={37}
                                textAnchor="middle"
                                fill="#FFFFFF"
                                fontSize={18}
                                fontWeight={900}
                            >
                                15m
                            </text>
                        </svg>
                        <div style={{ display: "flex", flexDirection: "column" }}>
                            <span
                                style={{
                                    fontFamily: `${displayFont}, sans-serif`,
                                    fontSize: 26,
                                    fontWeight: 900,
                                    color: "#FFFFFF",
                                }}
                            >
                                10–15 MIN DAILY PRACTICE
                            </span>
                            <span style={{ fontSize: 18, fontWeight: 700, color: "#F9A8D4" }}>
                                Save this for your 3rd–5th class!
                            </span>
                        </div>
                    </div>
                )}
            </div>
        </AbsoluteFill>
    );
};

export const INSTAGRAM_REEL_DURATION = FACT_FLUENCY_DURATION_FRAMES;
