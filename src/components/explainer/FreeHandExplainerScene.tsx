import React from "react";
import { Easing, interpolate } from "remotion";
import { ExplainerSceneConfig } from "../../types";
import { monoFont } from "../../utils/fonts";
import { BrandIconGlyph, getBrandIcon } from "../../utils/icons";
import {
    AnimatedTypewriterLines,
    ExplainerStage,
    PillBadge,
    smoothSpring,
} from "./ExplainerPrimitives";

export type FreeHandStageProps = {
    config: ExplainerSceneConfig;
    sceneFrame: number;
    durationFrames: number;
    fps: number;
    accentColor: string;
};

const FREEHAND_STAGE_HEIGHT = 820;

const WindowDots: React.FC<{ accentColor: string }> = ({ accentColor }) => (
    <div style={{ display: "flex", gap: 9, flexShrink: 0 }}>
        <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#EF4444" }} />
        <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#F59E0B" }} />
        <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: accentColor }} />
    </div>
);

const IconChip: React.FC<{ slug: string; fallbackColor: string; size?: number }> = ({
    slug,
    fallbackColor,
    size = 28,
}) => {
    const icon = getBrandIcon(slug);
    return (
        <div
            style={{
                width: size + 22,
                height: size + 22,
                borderRadius: 14,
                backgroundColor: "#172033",
                border: `1.5px solid ${fallbackColor}77`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                flexShrink: 0,
            }}
        >
            {icon ? (
                <BrandIconGlyph icon={icon} size={size} />
            ) : (
                <span style={{ color: fallbackColor, fontSize: size * 0.8, fontWeight: 700 }}>
                    #
                </span>
            )}
        </div>
    );
};

/* Scene 1: PROBLEM — Overloaded AI-Agent Tools & Rules */
const ProblemOverloadStage: React.FC<FreeHandStageProps> = ({
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const loadPct = interpolate(sceneFrame, [4, Math.max(40, durationFrames - 20)], [28, 94], {
        easing: Easing.out(Easing.cubic),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });
    const cagePop = smoothSpring(sceneFrame, fps, 12);
    const lockFlash = 0.6 + 0.4 * Math.sin(sceneFrame * 0.22);

    const overloadBlocks = [
        { tag: "BLOAT", title: "Heavy Prompts", color: "#F87171" },
        { tag: "RIGID", title: "Fixed Workflows", color: "#FACC15" },
        { tag: "MAZE", title: "20+ Tool Wrappers", color: "#38BDF8" },
        { tag: "LIMIT", title: "Fixed Timeouts", color: "#FB923C" },
    ];

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#EF4444"
            height={FREEHAND_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#EF4444" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        Harness Overload
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="TOO MANY RULES"
                    color="#FECACA"
                    bg="rgba(239, 68, 68, 0.2)"
                    border="rgba(239, 68, 68, 0.6)"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* Prompt Bloat Meter */}
            <div
                style={{
                    backgroundColor: "#0E1629",
                    border: "1.5px solid #475569",
                    borderRadius: 18,
                    padding: "18px 22px",
                }}
            >
                <div
                    style={{
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                        fontSize: 22,
                        fontFamily: monoFont,
                        color: "#F1F5F9",
                        fontWeight: 700,
                        marginBottom: 12,
                    }}
                >
                    <span>CONTEXT OVERHEAD</span>
                    <span style={{ color: "#FCA5A5", fontSize: 26 }}>
                        {Math.round(loadPct)}%
                    </span>
                </div>
                <div style={{ height: 16, backgroundColor: "#1E293B", borderRadius: 999, overflow: "hidden" }}>
                    <div
                        style={{
                            height: "100%",
                            width: `${loadPct}%`,
                            borderRadius: 999,
                            background: "linear-gradient(90deg, #F59E0B, #EF4444)",
                        }}
                    />
                </div>
            </div>

            {/* 4 High-Contrast Overload Cards (2x2 Grid) */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
                {overloadBlocks.map((item, idx) => {
                    const pop = smoothSpring(sceneFrame, fps, 4 + idx * 5);
                    const floatY = Math.sin(sceneFrame * 0.11 + idx) * 2.5;
                    return (
                        <div
                            key={item.title}
                            style={{
                                opacity: pop,
                                transform: `translateY(${floatY}px) scale(${interpolate(pop, [0, 1], [0.9, 1])})`,
                                backgroundColor: "#0E1629",
                                border: `1.5px solid ${item.color}88`,
                                borderRadius: 18,
                                padding: "22px 20px",
                                display: "flex",
                                flexDirection: "column",
                                gap: 8,
                            }}
                        >
                            <span style={{ fontSize: 20, fontFamily: monoFont, fontWeight: 700, color: item.color }}>
                                {item.tag}
                            </span>
                            <span style={{ fontSize: 28, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.2 }}>
                                {item.title}
                            </span>
                        </div>
                    );
                })}
            </div>

            {/* Restricted Model Core Banner */}
            <div
                style={{
                    opacity: cagePop,
                    transform: `scale(${interpolate(cagePop, [0, 1], [0.95, 1])})`,
                    backgroundColor: "rgba(127, 29, 29, 0.34)",
                    border: "2px dashed #EF4444",
                    borderRadius: 20,
                    padding: "20px 22px",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 16,
                }}
            >
                <div>
                    <div style={{ fontSize: 30, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.18 }}>
                        FRONTIER MODEL CAGED
                    </div>
                    <div style={{ fontSize: 22, color: "#FECACA", marginTop: 6 }}>
                        Heavy scaffolding slows reasoning
                    </div>
                </div>
                <div
                    style={{
                        padding: "10px 16px",
                        borderRadius: 12,
                        backgroundColor: "#EF4444",
                        color: "#FFFFFF",
                        fontFamily: monoFont,
                        fontSize: 20,
                        fontWeight: 700,
                        opacity: lockFlash,
                        flexShrink: 0,
                    }}
                >
                    SLOWED
                </div>
            </div>
        </ExplainerStage>
    );
};

/* Scene 2: HOOK — Strip Everything Away, Leave One Bash Tool */
const SingleToolHookStage: React.FC<FreeHandStageProps> = ({
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const fadeOutOld = interpolate(sceneFrame, [0, 20], [0.95, 0.18], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });
    const terminalPop = smoothSpring(sceneFrame, fps, 8);
    const ringScale = 0.97 + 0.03 * Math.sin(sceneFrame * 0.16);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#22D3EE"
            height={FREEHAND_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#22D3EE" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        Strip The Maze
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="1 TOOL ONLY"
                    color="#67E8F9"
                    bg="rgba(34, 211, 238, 0.18)"
                    border="rgba(34, 211, 238, 0.55)"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* Fading Legacy Tool Chips */}
            <div style={{ display: "flex", justifyContent: "center", gap: 16, flexWrap: "wrap", opacity: fadeOutOld }}>
                {["prompts", "workflows", "20+ tools"].map((item) => (
                    <span
                        key={item}
                        style={{
                            padding: "8px 18px",
                            borderRadius: 999,
                            border: "1.5px solid #64748B",
                            color: "#CBD5E1",
                            fontFamily: monoFont,
                            fontSize: 22,
                            textDecoration: "line-through",
                        }}
                    >
                        {item}
                    </span>
                ))}
            </div>

            {/* Central Glowing Single Bash Terminal */}
            <div
                style={{
                    opacity: terminalPop,
                    transform: `scale(${interpolate(terminalPop, [0, 1], [0.9, 1]) * ringScale})`,
                    backgroundColor: "#050A18",
                    border: "2.5px solid #22D3EE",
                    borderRadius: 24,
                    padding: "28px 26px",
                    boxShadow: "0 0 42px rgba(34, 211, 238, 0.28)",
                    display: "flex",
                    flexDirection: "column",
                    gap: 20,
                }}
            >
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 14 }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                        <IconChip slug="gnubash" fallbackColor="#22D3EE" size={34} />
                        <div>
                            <div style={{ fontSize: 48, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.05 }}>
                                $ bash
                            </div>
                            <div style={{ fontSize: 22, fontFamily: monoFont, color: "#67E8F9", marginTop: 4 }}>
                                ONE SHELL TOOL ONLY
                            </div>
                        </div>
                    </div>
                    <PillBadge text="ACTIVE" color="#6EE7B7" fontSize={18} padding="6px 16px" />
                </div>

                <AnimatedTypewriterLines
                    sceneFrame={sceneFrame}
                    startFrame={12}
                    charsPerFrame={1.8}
                    fontSize={26}
                    lines={[
                        "> no tool wrappers",
                        "> no rigid rules",
                        "> model picks strategy",
                    ]}
                />
            </div>

            <div style={{ textAlign: "center", fontSize: 32, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.2 }}>
                DROP EVERYTHING. KEEP ONE TOOL.
            </div>
        </ExplainerStage>
    );
};

/* Scene 3: FREEHAND ARCHITECTURE — 3 Core Components (Conceptual) */
const ThreeComponentsStage: React.FC<FreeHandStageProps> = ({
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const mobileCards = [
        {
            id: "fh-tool",
            label: "01 • TOOL",
            title: "One Bash Tool",
            subtitle: "Custom shell commands & timeouts",
            accentColor: "#22D3EE",
            logo: "gnubash",
        },
        {
            id: "fh-context",
            label: "02 • MEMORY",
            title: "Editable Context File",
            subtitle: "Model edits & prunes history",
            accentColor: "#A78BFA",
            logo: "github",
        },
        {
            id: "fh-meter",
            label: "03 • METER",
            title: "Tokens • Time • Cost",
            subtitle: "Live telemetry every turn",
            accentColor: "#34D399",
            logo: "microsoft",
        },
    ];

    const flowPop = smoothSpring(sceneFrame, fps, 24);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={FREEHAND_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        FREEHAND
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="ALPHA • CONCEPTUAL"
                    color="#FDE68A"
                    bg="rgba(245, 158, 11, 0.18)"
                    border="rgba(245, 158, 11, 0.55)"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* Minimal Prompt Strip */}
            <div
                style={{
                    backgroundColor: "#0E1629",
                    border: "1.5px solid #475569",
                    borderRadius: 16,
                    padding: "14px 20px",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 12,
                }}
            >
                <span style={{ fontSize: 21, fontFamily: monoFont, fontWeight: 700, color: "#BAE6FD" }}>
                    ~200-WORD PROMPT + 3 PARTS
                </span>
                <PillBadge
                    text="EXPERIMENTAL"
                    color="#FDE68A"
                    bg="rgba(245,158,11,0.16)"
                    border="rgba(245,158,11,0.5)"
                    fontSize={18}
                    padding="6px 14px"
                />
            </div>

            {/* 3 Large Mobile-Readable Component Cards */}
            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
                {mobileCards.map((card, idx) => {
                    const pop = smoothSpring(sceneFrame, fps, 6 + idx * 8);
                    const color = card.accentColor;
                    return (
                        <div
                            key={card.id}
                            style={{
                                opacity: pop,
                                transform: `translateX(${interpolate(pop, [0, 1], [24, 0])}px)`,
                                backgroundColor: "#0E1629",
                                border: `2px solid ${color}99`,
                                borderRadius: 20,
                                padding: "18px 22px",
                                display: "flex",
                                alignItems: "center",
                                gap: 18,
                                boxShadow: `0 8px 24px ${color}22`,
                            }}
                        >
                            <IconChip slug={card.logo} fallbackColor={color} size={30} />
                            <div style={{ flex: 1 }}>
                                <div style={{ fontSize: 20, fontFamily: monoFont, color, fontWeight: 700 }}>
                                    {card.label}
                                </div>
                                <div style={{ fontSize: 30, fontWeight: 700, color: "#FFFFFF", marginTop: 2, lineHeight: 1.15 }}>
                                    {card.title}
                                </div>
                                <div style={{ fontSize: 22, color: "#E2E8F0", marginTop: 4 }}>
                                    {card.subtitle}
                                </div>
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Clean Loop Strip */}
            <div
                style={{
                    opacity: flowPop,
                    backgroundColor: "#0E1629",
                    border: "1.5px solid #3B82F688",
                    borderRadius: 16,
                    padding: "14px 18px",
                    textAlign: "center",
                    fontSize: 21,
                    fontFamily: monoFont,
                    fontWeight: 700,
                    color: "#FFFFFF",
                }}
            >
                PROMPT -&gt; BASH -&gt; CONTEXT -&gt; METER
            </div>
        </ExplainerStage>
    );
};

/* Scene 4: SELF-MANAGED LOOP — Shell Strategy + Context Pruning + Live Meter */
const SelfManagedLoopStage: React.FC<FreeHandStageProps> = ({
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const safeDur = Math.max(60, durationFrames);
    const mid = Math.round(safeDur * 0.52);
    const contextPct =
        sceneFrame < mid
            ? interpolate(sceneFrame, [0, mid], [46, 84], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
            : interpolate(sceneFrame, [mid, safeDur - 12], [84, 31], {
                  easing: Easing.out(Easing.cubic),
                  extrapolateLeft: "clamp",
                  extrapolateRight: "clamp",
              });

    const tokensK = (18.4 - interpolate(sceneFrame, [mid, safeDur - 10], [0, 12.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })).toFixed(1);
    const elapsedSec = interpolate(sceneFrame, [0, safeDur], [1.2, 14.8], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }).toFixed(1);
    const estCost = (0.01 + interpolate(sceneFrame, [0, safeDur], [0, 0.03], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })).toFixed(2);
    const isPruned = sceneFrame >= mid;
    const meterPop = smoothSpring(sceneFrame, fps, 6);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#10B981"
            height={FREEHAND_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#10B981" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        Self-Managed Loop
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text={isPruned ? "CONTEXT PRUNED" : "RUNNING BASH"}
                    color="#6EE7B7"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* Animated Shell Strategy Terminal */}
            <div
                style={{
                    backgroundColor: "#050A18",
                    border: "1.5px solid #334155",
                    borderRadius: 20,
                    padding: "20px 22px",
                    display: "flex",
                    flexDirection: "column",
                    gap: 14,
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: 20, fontFamily: monoFont, fontWeight: 700, color: "#67E8F9" }}>
                    <span>AGENT SHELL</span>
                    <span>CUSTOM TIMEOUTS</span>
                </div>
                <AnimatedTypewriterLines
                    sceneFrame={sceneFrame}
                    startFrame={6}
                    charsPerFrame={1.7}
                    fontSize={24}
                    lines={[
                        '$ rg -n "auth" src/',
                        "$ python3 verify.py --t=90",
                        "$ prune transcript.json",
                    ]}
                />
            </div>

            {/* Animated Context Memory Visualization */}
            <div
                style={{
                    backgroundColor: "#0E1629",
                    border: `2px solid ${isPruned ? "#10B981" : "#38BDF8"}`,
                    borderRadius: 20,
                    padding: "20px 22px",
                    display: "flex",
                    flexDirection: "column",
                    gap: 14,
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span style={{ fontSize: 24, fontFamily: monoFont, color: "#FFFFFF", fontWeight: 700 }}>
                        CONTEXT MEMORY
                    </span>
                    <span style={{ fontSize: 26, fontFamily: monoFont, color: isPruned ? "#6EE7B7" : "#67E8F9", fontWeight: 700 }}>
                        {Math.round(contextPct)}% USED
                    </span>
                </div>

                {/* Large Memory Blocks */}
                <div style={{ display: "grid", gridTemplateColumns: "repeat(6, 1fr)", gap: 10 }}>
                    {[0, 1, 2, 3, 4, 5].map((blockIdx) => {
                        const kept = !isPruned || blockIdx < 2 || blockIdx === 5;
                        return (
                            <div
                                key={blockIdx}
                                style={{
                                    height: 30,
                                    borderRadius: 8,
                                    backgroundColor: kept
                                        ? blockIdx === 5
                                            ? "#10B981"
                                            : "#3B82F6"
                                        : "#1E293B",
                                    border: `1.5px solid ${kept ? "#93C5FD" : "#475569"}`,
                                    opacity: kept ? 1 : 0.35,
                                }}
                            />
                        );
                    })}
                </div>

                <div style={{ fontSize: 22, color: "#F1F5F9", fontWeight: 700 }}>
                    {isPruned
                        ? "✓ Model dropped old shell logs"
                        : "Saving outputs to transcript.json..."}
                </div>
            </div>

            {/* Large Token / Time / Cost Meter Strip */}
            <div
                style={{
                    opacity: meterPop,
                    display: "grid",
                    gridTemplateColumns: "repeat(3, 1fr)",
                    gap: 14,
                }}
            >
                {[
                    { label: "TOKENS", value: `${tokensK}k`, color: "#C4B5FD" },
                    { label: "TIME", value: `${elapsedSec}s`, color: "#67E8F9" },
                    { label: "EST. COST", value: `$${estCost}`, color: "#6EE7B7" },
                ].map((m) => (
                    <div
                        key={m.label}
                        style={{
                            backgroundColor: "#0E1629",
                            border: `1.5px solid ${m.color}88`,
                            borderRadius: 16,
                            padding: "16px 14px",
                            textAlign: "center",
                        }}
                    >
                        <div style={{ fontSize: 20, fontFamily: monoFont, color: "#E2E8F0", fontWeight: 700 }}>
                            {m.label}
                        </div>
                        <div style={{ fontSize: 36, fontFamily: monoFont, fontWeight: 700, color: m.color, marginTop: 4 }}>
                            {m.value}
                        </div>
                    </div>
                ))}
            </div>
        </ExplainerStage>
    );
};

/* Scene 5: BENCHMARK RESULTS — Carefully Qualified Scope */
const BenchmarkQualifiedStage: React.FC<FreeHandStageProps> = ({
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const bar1 = interpolate(sceneFrame, [8, 38], [0, 72], {
        easing: Easing.out(Easing.cubic),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });
    const bar2 = interpolate(sceneFrame, [14, 44], [0, 88], {
        easing: Easing.out(Easing.cubic),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });
    const costBarBase = interpolate(sceneFrame, [18, 46], [0, 92], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const costBarFree = interpolate(sceneFrame, [22, 50], [0, 47], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const notePop = smoothSpring(sceneFrame, fps, 18);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={FREEHAND_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        Benchmarks
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="TESTED SETTINGS"
                    color="#BAE6FD"
                    bg="rgba(59,130,246,0.22)"
                    border="rgba(59,130,246,0.6)"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            <div
                style={{
                    backgroundColor: "#0E1629",
                    border: "1.5px solid #475569",
                    borderRadius: 16,
                    padding: "14px 20px",
                    fontSize: 21,
                    fontFamily: monoFont,
                    fontWeight: 700,
                    color: "#BAE6FD",
                    textAlign: "center",
                }}
            >
                FRONTIER MODELS • arXiv:2612.02442
            </div>

            {/* Score Comparison Card */}
            <div
                style={{
                    backgroundColor: "#0E1629",
                    border: "2px solid #3B82F688",
                    borderRadius: 20,
                    padding: "22px 24px",
                    display: "flex",
                    flexDirection: "column",
                    gap: 16,
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
                    <span style={{ fontSize: 28, fontWeight: 700, color: "#FFFFFF" }}>
                        Eval Score
                    </span>
                    <PillBadge
                        text="+5.1 AVG PTS"
                        color="#93C5FD"
                        bg="rgba(59,130,246,0.2)"
                        border="rgba(59,130,246,0.55)"
                        fontSize={20}
                        padding="6px 16px"
                    />
                </div>

                <div>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 22, fontFamily: monoFont, color: "#CBD5E1", marginBottom: 6 }}>
                        <span>First-Party Harnesses</span>
                        <span>Baseline</span>
                    </div>
                    <div style={{ height: 18, backgroundColor: "#1E293B", borderRadius: 999 }}>
                        <div style={{ height: "100%", width: `${bar1}%`, backgroundColor: "#64748B", borderRadius: 999 }} />
                    </div>
                </div>

                <div>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 22, fontFamily: monoFont, color: "#67E8F9", fontWeight: 700, marginBottom: 6 }}>
                        <span>FreeHand</span>
                        <span>11/11 evals</span>
                    </div>
                    <div style={{ height: 18, backgroundColor: "#1E293B", borderRadius: 999 }}>
                        <div style={{ height: "100%", width: `${bar2}%`, background: "linear-gradient(90deg, #3B82F6, #22D3EE)", borderRadius: 999 }} />
                    </div>
                </div>
            </div>

            {/* Estimated Cost Comparison Card */}
            <div
                style={{
                    backgroundColor: "#0E1629",
                    border: "2px solid #10B98188",
                    borderRadius: 20,
                    padding: "22px 24px",
                    display: "flex",
                    flexDirection: "column",
                    gap: 16,
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
                    <span style={{ fontSize: 28, fontWeight: 700, color: "#FFFFFF" }}>
                        Est. API Cost
                    </span>
                    <PillBadge text="-49% EST." color="#6EE7B7" fontSize={20} padding="6px 16px" />
                </div>

                <div style={{ display: "grid", gridTemplateColumns: "185px 1fr", gap: "14px 16px", alignItems: "center" }}>
                    <span style={{ fontSize: 22, fontFamily: monoFont, color: "#CBD5E1" }}>First-Party</span>
                    <div style={{ height: 18, backgroundColor: "#1E293B", borderRadius: 999 }}>
                        <div style={{ height: "100%", width: `${costBarBase}%`, backgroundColor: "#F59E0B", borderRadius: 999 }} />
                    </div>
                    <span style={{ fontSize: 22, fontFamily: monoFont, color: "#6EE7B7", fontWeight: 700 }}>FreeHand</span>
                    <div style={{ height: 18, backgroundColor: "#1E293B", borderRadius: 999 }}>
                        <div style={{ height: "100%", width: `${costBarFree}%`, backgroundColor: "#10B981", borderRadius: 999 }} />
                    </div>
                </div>
            </div>

            <div
                style={{
                    opacity: notePop,
                    textAlign: "center",
                    fontSize: 21,
                    fontFamily: monoFont,
                    fontWeight: 700,
                    color: "#E2E8F0",
                }}
            >
                *Tested frontier settings only — not universal
            </div>
        </ExplainerStage>
    );
};

/* Scene 6: LIMITATIONS & SECURITY — Missing Sandbox Prominent */
const LimitationsSecurityStage: React.FC<FreeHandStageProps> = ({
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const pulse = 0.65 + 0.35 * Math.sin(sceneFrame * 0.25);
    const alertPop = smoothSpring(sceneFrame, fps, 2);
    const card1Pop = smoothSpring(sceneFrame, fps, 10);
    const card2Pop = smoothSpring(sceneFrame, fps, 18);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#EF4444"
            height={FREEHAND_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#EF4444" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        Limits & Risks
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="SECURITY ALERT"
                    color="#FFFFFF"
                    bg="#DC2626"
                    border="#F87171"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* Prominent Missing Sandbox Alert */}
            <div
                style={{
                    opacity: alertPop,
                    transform: `scale(${interpolate(alertPop, [0, 1], [0.95, 1])})`,
                    backgroundColor: "rgba(127, 29, 29, 0.56)",
                    border: "3px solid #EF4444",
                    borderRadius: 22,
                    padding: "22px 24px",
                    boxShadow: `0 0 34px rgba(239, 68, 68, ${0.32 * pulse})`,
                    display: "flex",
                    flexDirection: "column",
                    gap: 12,
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
                    <span style={{ fontSize: 30, fontWeight: 700, color: "#FFFFFF" }}>
                        ⚠ NO BUILT-IN SANDBOX
                    </span>
                    <span
                        style={{
                            padding: "6px 14px",
                            borderRadius: 10,
                            backgroundColor: "#EF4444",
                            color: "#FFFFFF",
                            fontSize: 19,
                            fontFamily: monoFont,
                            fontWeight: 700,
                            opacity: pulse,
                            flexShrink: 0,
                        }}
                    >
                        HOST RISK
                    </span>
                </div>
                <div style={{ fontSize: 23, color: "#FEE2E2", lineHeight: 1.32, fontWeight: 700 }}>
                    Runs directly on host! Use Docker or a VM.
                </div>
            </div>

            {/* Limitation 1: Weaker Models */}
            <div
                style={{
                    opacity: card1Pop,
                    transform: `translateX(${interpolate(card1Pop, [0, 1], [-18, 0])}px)`,
                    backgroundColor: "#0E1629",
                    border: "2px solid #F59E0B99",
                    borderRadius: 20,
                    padding: "20px 22px",
                    display: "flex",
                    alignItems: "center",
                    gap: 18,
                }}
            >
                <IconChip slug="openai" fallbackColor="#F59E0B" size={30} />
                <div>
                    <div style={{ fontSize: 26, fontWeight: 700, color: "#FDE68A" }}>
                        Weaker Models
                    </div>
                    <div style={{ fontSize: 22, color: "#F1F5F9", marginTop: 4 }}>
                        Perform better in structured harnesses
                    </div>
                </div>
            </div>

            {/* Limitation 2: Windows vs WSL2 */}
            <div
                style={{
                    opacity: card2Pop,
                    transform: `translateX(${interpolate(card2Pop, [0, 1], [18, 0])}px)`,
                    backgroundColor: "#0E1629",
                    border: "2px solid #38BDF899",
                    borderRadius: 20,
                    padding: "20px 22px",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 16,
                }}
            >
                <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
                    <IconChip slug="windows" fallbackColor="#38BDF8" size={30} />
                    <div>
                        <div style={{ fontSize: 26, fontWeight: 700, color: "#FFFFFF" }}>
                            No Native Windows Yet
                        </div>
                        <div style={{ fontSize: 22, color: "#F1F5F9", marginTop: 4 }}>
                            Use Linux, macOS, or WSL2
                        </div>
                    </div>
                </div>
                <PillBadge text="WSL2 OK" color="#6EE7B7" fontSize={19} padding="8px 16px" />
            </div>
        </ExplainerStage>
    );
};

/* Scene 7: LESSON & TASKEEN AIOPS CTA */
const LessonCtaStage: React.FC<FreeHandStageProps> = ({
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const leftPop = smoothSpring(sceneFrame, fps, 4);
    const rightPop = smoothSpring(sceneFrame, fps, 12);
    const eqPop = smoothSpring(sceneFrame, fps, 20);
    const ctaPop = smoothSpring(sceneFrame, fps, 28);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={FREEHAND_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        Key Takeaway
                    </span>
                </>
            }
            headerRight={
                <PillBadge text="AI SYSTEMS" color="#6EE7B7" fontSize={18} padding="6px 16px" />
            }
        >
            {/* Two Spacious Pillars: Freedom + Isolation */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
                <div
                    style={{
                        opacity: leftPop,
                        transform: `translateY(${interpolate(leftPop, [0, 1], [18, 0])}px)`,
                        backgroundColor: "#0E1629",
                        border: "2px solid #22D3EE99",
                        borderRadius: 20,
                        padding: "22px 20px",
                    }}
                >
                    <PillBadge
                        text="01 • FREEDOM"
                        color="#67E8F9"
                        bg="rgba(34,211,238,0.18)"
                        border="rgba(34,211,238,0.55)"
                        fontSize={19}
                        padding="6px 14px"
                    />
                    <div style={{ fontSize: 29, fontWeight: 700, color: "#FFFFFF", marginTop: 14, lineHeight: 1.15 }}>
                        Minimal Harness
                    </div>
                    <div style={{ fontSize: 22, color: "#E2E8F0", marginTop: 8, lineHeight: 1.3 }}>
                        For strong frontier models
                    </div>
                </div>

                <div
                    style={{
                        opacity: rightPop,
                        transform: `translateY(${interpolate(rightPop, [0, 1], [18, 0])}px)`,
                        backgroundColor: "#0E1629",
                        border: "2px solid #10B98199",
                        borderRadius: 20,
                        padding: "22px 20px",
                    }}
                >
                    <PillBadge text="02 • ISOLATION" color="#6EE7B7" fontSize={19} padding="6px 14px" />
                    <div style={{ fontSize: 29, fontWeight: 700, color: "#FFFFFF", marginTop: 14, lineHeight: 1.15 }}>
                        Strict Sandbox
                    </div>
                    <div style={{ fontSize: 22, color: "#E2E8F0", marginTop: 8, lineHeight: 1.3 }}>
                        Docker, VM, or WSL2 isolation
                    </div>
                </div>
            </div>

            {/* Takeaway Equation */}
            <div
                style={{
                    opacity: eqPop,
                    transform: `scale(${interpolate(eqPop, [0, 1], [0.95, 1])})`,
                    backgroundColor: "rgba(59, 130, 246, 0.2)",
                    border: "2px solid #60A5FA",
                    borderRadius: 18,
                    padding: "18px 20px",
                    textAlign: "center",
                    fontSize: 25,
                    fontFamily: monoFont,
                    fontWeight: 700,
                    color: "#FFFFFF",
                }}
            >
                FREEDOM + ISOLATION = RELIABLE
            </div>

            {/* Taskeen AIOps CTA Card */}
            <div
                style={{
                    opacity: ctaPop,
                    transform: `translateY(${interpolate(ctaPop, [0, 1], [14, 0])}px)`,
                    backgroundColor: "#0E1629",
                    border: `2.5px solid ${accentColor}`,
                    borderRadius: 22,
                    padding: "24px 22px",
                    textAlign: "center",
                    boxShadow: `0 10px 32px ${accentColor}33`,
                }}
            >
                <div style={{ fontSize: 32, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.15 }}>
                    FOLLOW TASKEEN AIOPS
                </div>
                <div style={{ fontSize: 23, fontFamily: monoFont, color: "#93C5FD", marginTop: 8 }}>
                    Practical AI Systems • @taskeen_aiops
                </div>
            </div>
        </ExplainerStage>
    );
};

export const isFreeHandPreset = (preset: ExplainerSceneConfig["preset"]): boolean =>
    preset.startsWith("freehand_");

export const FreeHandExplainerScene: React.FC<FreeHandStageProps> = (props) => {
    const renderProps: FreeHandStageProps = {
        ...props,
        sceneFrame: Math.max(0, props.sceneFrame),
    };

    switch (props.config.preset) {
        case "freehand_problem_overload":
            return <ProblemOverloadStage {...renderProps} />;
        case "freehand_single_tool_hook":
            return <SingleToolHookStage {...renderProps} />;
        case "freehand_three_components":
            return <ThreeComponentsStage {...renderProps} />;
        case "freehand_self_managed_loop":
            return <SelfManagedLoopStage {...renderProps} />;
        case "freehand_benchmark_qualified":
            return <BenchmarkQualifiedStage {...renderProps} />;
        case "freehand_limitations_security":
            return <LimitationsSecurityStage {...renderProps} />;
        case "freehand_lesson_cta":
            return <LessonCtaStage {...renderProps} />;
        default: {
            const _exhaustive: never = props.config.preset as never;
            return _exhaustive;
        }
    }
};
