import React from "react";
import { Easing, interpolate } from "remotion";
import { ExplainerCardItem, ExplainerSceneConfig } from "../../types";
import { monoFont } from "../../utils/fonts";
import { BrandIconGlyph, getBrandIcon } from "../../utils/icons";
import {
    AnimatedTypewriterLines,
    DiffCodeLines,
    ExplainerStage,
    PillBadge,
    smoothSpring,
} from "./ExplainerPrimitives";
import { DifyMcpExplainerScene, isDifyMcpPreset } from "./DifyMcpExplainerScene";
import { FreeHandExplainerScene, isFreeHandPreset } from "./FreeHandExplainerScene";

type StageProps = {
    config: ExplainerSceneConfig;
    sceneFrame: number;
    durationFrames: number;
    fps: number;
    accentColor: string;
};

const ORCA_STAGE_HEIGHT = 820;

const DEFAULT_AGENTS: ExplainerCardItem[] = [
    {
        id: "agent-01",
        label: "AGENT 01",
        title: "Claude Code",
        subtitle: "Retry Queue",
        branch: "wt/claude-code",
        accentColor: "#10B981",
        logo: "claude",
    },
    {
        id: "agent-02",
        label: "AGENT 02",
        title: "Codex",
        subtitle: "Circuit Breaker",
        branch: "wt/codex",
        accentColor: "#22D3EE",
        logo: "openai",
    },
    {
        id: "agent-03",
        label: "AGENT 03",
        title: "Agent 03",
        subtitle: "Token Bucket",
        branch: "wt/agent-03",
        accentColor: "#FACC15",
        logo: "github",
    },
];

const WindowDots: React.FC<{ accentColor: string }> = ({ accentColor }) => (
    <div style={{ display: "flex", gap: 9, flexShrink: 0 }}>
        <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#EF4444" }} />
        <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#F59E0B" }} />
        <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: accentColor }} />
    </div>
);

const AgentLogoCircle: React.FC<{ logo?: string; fallbackColor: string; size?: number }> = ({
    logo,
    fallbackColor,
    size = 30,
}) => {
    const icon = logo ? getBrandIcon(logo) : null;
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
                <span style={{ color: fallbackColor, fontSize: size * 0.78, fontWeight: 700 }}>⚡</span>
            )}
        </div>
    );
};

/* Scene 1: HOOK — Large Prompt + 3 Agent Cards + Kinetic Headline */
const ParallelHookStage: React.FC<StageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const cards = config.cards?.length ? config.cards : DEFAULT_AGENTS;
    const promptPop = smoothSpring(sceneFrame, fps, 2);
    const headlinePop = smoothSpring(sceneFrame, fps, 14);
    const lineSweep = interpolate(sceneFrame, [14, 34], [0, 100], {
        easing: Easing.out(Easing.cubic),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={ORCA_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "Parallel AI Coding"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="1 PROMPT • 3 AGENTS"
                    color="#67E8F9"
                    bg="rgba(34, 211, 238, 0.18)"
                    border="rgba(34, 211, 238, 0.55)"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* Central Coding Task Prompt */}
            <div
                style={{
                    opacity: promptPop,
                    transform: `translateY(${interpolate(promptPop, [0, 1], [-16, 0])}px)`,
                    backgroundColor: "#0E1629",
                    border: `2px solid ${accentColor}99`,
                    borderRadius: 20,
                    padding: "20px 24px",
                    boxShadow: `0 10px 30px ${accentColor}26`,
                }}
            >
                <div style={{ fontSize: 20, fontFamily: monoFont, fontWeight: 700, color: "#6EE7B7", marginBottom: 6 }}>
                    USER PROMPT
                </div>
                <div style={{ fontSize: 30, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.22 }}>
                    {config.promptText || '"Build rate-limiter + unit tests"'}
                </div>
            </div>

            {/* Three Mobile-Readable AI Agent Cards */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 16 }}>
                {cards.slice(0, 3).map((card, idx) => {
                    const pop = smoothSpring(sceneFrame, fps, 6 + idx * 5);
                    const color = card.accentColor || accentColor;
                    return (
                        <div
                            key={card.id}
                            style={{
                                opacity: pop,
                                transform: `translateY(${interpolate(pop, [0, 1], [24, 0])}px) scale(${interpolate(pop, [0, 1], [0.92, 1])})`,
                                backgroundColor: "#0E1629",
                                border: `2px solid ${color}99`,
                                borderRadius: 20,
                                padding: "24px 16px",
                                display: "flex",
                                flexDirection: "column",
                                alignItems: "center",
                                textAlign: "center",
                                gap: 14,
                                boxShadow: `0 12px 28px ${color}24`,
                            }}
                        >
                            <AgentLogoCircle logo={card.logo} fallbackColor={color} size={34} />
                            <PillBadge
                                text={card.label}
                                color={color}
                                bg={`${color}22`}
                                border={`${color}77`}
                                fontSize={18}
                                padding="6px 14px"
                            />
                            <div style={{ fontSize: 26, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.15 }}>
                                {card.title}
                            </div>
                            <div style={{ fontSize: 20, fontFamily: monoFont, fontWeight: 700, color: "#E2E8F0" }}>
                                {card.statusText || "ACTIVE"}
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Kinetic Headline */}
            <div
                style={{
                    opacity: headlinePop,
                    transform: `scale(${interpolate(headlinePop, [0, 1], [0.94, 1])})`,
                    textAlign: "center",
                    paddingBottom: 6,
                }}
            >
                <div style={{ fontSize: 40, fontWeight: 700, color: "#FFFFFF", letterSpacing: "-0.02em" }}>
                    {config.headline || "ONE PROMPT. THREE AI AGENTS."}
                </div>
                <div
                    style={{
                        height: 8,
                        width: `${lineSweep}%`,
                        maxWidth: 520,
                        margin: "12px auto 0",
                        borderRadius: 999,
                        background: "linear-gradient(90deg, #10B981, #22D3EE, #FACC15)",
                    }}
                />
            </div>
        </ExplainerStage>
    );
};

/* Scene 2: THE IDEA — Full-Width Parallel Approach Rows (Mobile-First) */
const BranchSplitStage: React.FC<StageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const cards = config.cards?.length ? config.cards : DEFAULT_AGENTS;
    const topPop = smoothSpring(sceneFrame, fps, 0);

    const shortTitles = ["Retry Queue", "Circuit Breaker", "Token Bucket"];
    const shortBranches = ["feat/retry-queue", "feat/circuit-breaker", "feat/token-bucket"];

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={ORCA_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "The Parallel Idea"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge text="3 BRANCHES" color="#6EE7B7" fontSize={18} padding="6px 16px" />
            }
        >
            {/* Single Task Source */}
            <div
                style={{
                    opacity: topPop,
                    backgroundColor: "#0E1629",
                    border: "2px solid #38BDF8",
                    borderRadius: 18,
                    padding: "16px 22px",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 14,
                }}
            >
                <span style={{ fontSize: 20, fontFamily: monoFont, fontWeight: 700, color: "#67E8F9" }}>
                    SHARED TASK
                </span>
                <span style={{ fontSize: 26, fontWeight: 700, color: "#FFFFFF" }}>
                    1 Prompt -&gt; 3 Approaches
                </span>
            </div>

            {/* 3 Spacious Full-Width Approach Rows */}
            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
                {cards.slice(0, 3).map((card, idx) => {
                    const pop = smoothSpring(sceneFrame, fps, 8 + idx * 8);
                    const color = card.accentColor || accentColor;
                    const progressPct = interpolate(
                        sceneFrame,
                        [18 + idx * 6, Math.max(52, durationFrames - 18)],
                        [22, 92 - idx * 7],
                        {
                            easing: Easing.out(Easing.quad),
                            extrapolateLeft: "clamp",
                            extrapolateRight: "clamp",
                        }
                    );
                    const branchLabel = (card.branch || shortBranches[idx]).replace(/^branch:\s*/i, "");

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
                                flexDirection: "column",
                                gap: 12,
                            }}
                        >
                            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
                                <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                                    <AgentLogoCircle logo={card.logo} fallbackColor={color} size={28} />
                                    <div>
                                        <div style={{ fontSize: 20, fontFamily: monoFont, fontWeight: 700, color }}>
                                            {card.label}
                                        </div>
                                        <div style={{ fontSize: 28, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.15 }}>
                                            {shortTitles[idx] || card.title}
                                        </div>
                                    </div>
                                </div>
                                <PillBadge
                                    text={branchLabel}
                                    color="#F8FAFC"
                                    bg="#172033"
                                    border={`${color}88`}
                                    fontSize={20}
                                    padding="8px 16px"
                                />
                            </div>
                            <div style={{ height: 12, backgroundColor: "#1E293B", borderRadius: 999, overflow: "hidden" }}>
                                <div style={{ height: "100%", width: `${progressPct}%`, backgroundColor: color, borderRadius: 999 }} />
                            </div>
                        </div>
                    );
                })}
            </div>

            <div style={{ textAlign: "center", fontSize: 22, fontFamily: monoFont, fontWeight: 700, color: "#E2E8F0" }}>
                3 independent solutions in parallel
            </div>
        </ExplainerStage>
    );
};

/* Scene 3: MEET ORCA — Simplified Mobile-First IDE Hub + Large Terminal */
const OrcaWorkspaceStage: React.FC<StageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const cards = config.cards?.length ? config.cards : DEFAULT_AGENTS;
    const tabsPop = smoothSpring(sceneFrame, fps, 4);
    const termPop = smoothSpring(sceneFrame, fps, 10);
    const activeTabIdx = Math.min(2, Math.floor(sceneFrame / Math.max(45, Math.floor(durationFrames / 3))));

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={ORCA_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 25, fontWeight: 700 }}>
                        {config.headline || "MEET ORCA"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="CONCEPTUAL IDE"
                    color="#FDE68A"
                    bg="rgba(245, 158, 11, 0.18)"
                    border="rgba(245, 158, 11, 0.55)"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* 3 Clear Agent Workspace Tabs (Replaces cramped sidebar) */}
            <div style={{ opacity: tabsPop, display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 14 }}>
                {cards.slice(0, 3).map((card, i) => {
                    const color = card.accentColor || accentColor;
                    const isFocused = i === activeTabIdx;
                    return (
                        <div
                            key={card.id}
                            style={{
                                backgroundColor: isFocused ? "#14223B" : "#0E1629",
                                border: `2px solid ${isFocused ? color : `${color}55`}`,
                                borderRadius: 18,
                                padding: "16px 16px",
                                display: "flex",
                                flexDirection: "column",
                                gap: 6,
                                boxShadow: isFocused ? `0 8px 24px ${color}26` : "none",
                            }}
                        >
                            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                                <AgentLogoCircle logo={card.logo} fallbackColor={color} size={22} />
                                <span style={{ fontSize: 24, fontWeight: 700, color: "#FFFFFF" }}>
                                    {card.title}
                                </span>
                            </div>
                            <div style={{ fontSize: 20, fontFamily: monoFont, fontWeight: 700, color }}>
                                {card.branch}
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Large Readable Orca Terminal */}
            <div
                style={{
                    opacity: termPop,
                    transform: `translateY(${interpolate(termPop, [0, 1], [14, 0])}px)`,
                    flex: 1,
                    backgroundColor: "#050A18",
                    border: "2px solid #334155",
                    borderRadius: 22,
                    padding: "24px 26px",
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "space-between",
                    gap: 16,
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span style={{ fontSize: 21, fontFamily: monoFont, fontWeight: 700, color: "#BAE6FD" }}>
                        ORCA AGENT TERMINAL
                    </span>
                    <PillBadge text="3 ISOLATED" color="#6EE7B7" fontSize={18} padding="6px 14px" />
                </div>

                <AnimatedTypewriterLines
                    sceneFrame={sceneFrame}
                    startFrame={14}
                    charsPerFrame={1.6}
                    fontSize={25}
                    lines={[
                        "$ orca spawn rate-limiter",
                        "[claude]  editing retry.ts",
                        "[codex]   editing breaker.ts",
                        "[agent-3] running tests...",
                    ]}
                />
            </div>

            <div
                style={{
                    backgroundColor: "#0E1629",
                    border: "1.5px solid #334155",
                    borderRadius: 16,
                    padding: "14px 18px",
                    textAlign: "center",
                    fontSize: 21,
                    fontFamily: monoFont,
                    fontWeight: 700,
                    color: "#FFFFFF",
                }}
            >
                OPEN-SOURCE IDE • MULTI-AGENT HUB
            </div>
        </ExplainerStage>
    );
};

/* Scene 4: GIT WORKTREES — Clean Main Branch + 3 Spacious Worktree Cards */
const GitWorktreesStage: React.FC<StageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const cards = config.cards?.length ? config.cards : DEFAULT_AGENTS;
    const mainPop = smoothSpring(sceneFrame, fps, 0);
    const branchDraw = interpolate(sceneFrame, [10, 42], [140, 0], {
        easing: Easing.out(Easing.cubic),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });
    const shortFiles = [
        "retry.ts + retry.test.ts",
        "circuit.ts + circuit.test.ts",
        "bucket.ts + bucket.test.ts",
    ];

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={ORCA_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "Git Worktree Isolation"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="NO AUTO-MERGE"
                    color="#FDE68A"
                    bg="rgba(245, 158, 11, 0.18)"
                    border="rgba(245, 158, 11, 0.55)"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* Main Branch Anchor */}
            <div
                style={{
                    opacity: mainPop,
                    backgroundColor: "#0E1629",
                    border: "2px solid #64748B",
                    borderRadius: 18,
                    padding: "16px 20px",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 12,
                }}
            >
                <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                    <AgentLogoCircle logo="git" fallbackColor="#F97316" size={26} />
                    <div>
                        <div style={{ fontSize: 26, fontWeight: 700, color: "#FFFFFF" }}>main branch</div>
                        <div style={{ fontSize: 20, color: "#E2E8F0", marginTop: 2 }}>
                            Protected • Untouched
                        </div>
                    </div>
                </div>
                <PillBadge
                    text="CLEAN BASE"
                    color="#F8FAFC"
                    bg="#1E293B"
                    border="#64748B"
                    fontSize={18}
                    padding="6px 14px"
                />
            </div>

            {/* 3 Large Isolated Worktree Rows */}
            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
                {cards.slice(0, 3).map((card, idx) => {
                    const rowPop = smoothSpring(sceneFrame, fps, 10 + idx * 9);
                    const color = card.accentColor || accentColor;
                    return (
                        <div key={card.id} style={{ display: "flex", alignItems: "center", gap: 12 }}>
                            <svg width="44" height="60" viewBox="0 0 44 60" style={{ flexShrink: 0 }}>
                                <path
                                    d="M 8 0 L 8 30 Q 8 36 16 36 L 42 36"
                                    fill="none"
                                    stroke={color}
                                    strokeWidth={4}
                                    strokeDasharray="140"
                                    strokeDashoffset={branchDraw}
                                    strokeLinecap="round"
                                />
                                <circle cx="38" cy="36" r="5" fill={color} opacity={rowPop} />
                            </svg>

                            <div
                                style={{
                                    flex: 1,
                                    opacity: rowPop,
                                    transform: `translateX(${interpolate(rowPop, [0, 1], [22, 0])}px)`,
                                    backgroundColor: "#0E1629",
                                    border: `2px solid ${color}88`,
                                    borderRadius: 18,
                                    padding: "16px 20px",
                                    display: "flex",
                                    alignItems: "center",
                                    justifyContent: "space-between",
                                    gap: 14,
                                }}
                            >
                                <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                                    <AgentLogoCircle logo={card.logo} fallbackColor={color} size={26} />
                                    <div>
                                        <div style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
                                            <span style={{ fontSize: 25, fontWeight: 700, color: "#FFFFFF" }}>
                                                {card.label}
                                            </span>
                                            <span style={{ fontSize: 21, fontFamily: monoFont, fontWeight: 700, color }}>
                                                {card.branch}
                                            </span>
                                        </div>
                                        <div style={{ fontSize: 20, fontFamily: monoFont, color: "#E2E8F0", marginTop: 4 }}>
                                            {shortFiles[idx] || card.subtitle}
                                        </div>
                                    </div>
                                </div>

                                <div style={{ fontSize: 24, fontFamily: monoFont, fontWeight: 700, color: "#6EE7B7", flexShrink: 0 }}>
                                    {card.diffSummary || "+38 / -6"}
                                </div>
                            </div>
                        </div>
                    );
                })}
            </div>

            <div
                style={{
                    backgroundColor: "#0E1629",
                    border: "1.5px solid #475569",
                    borderRadius: 16,
                    padding: "14px 18px",
                    textAlign: "center",
                    fontSize: 21,
                    fontFamily: monoFont,
                    fontWeight: 700,
                    color: "#FFFFFF",
                }}
            >
                Separate folders • Zero conflicts
            </div>
        </ExplainerStage>
    );
};

/* Scene 5: REVIEW & CHOOSE — Highlight One Big Code Diff At A Time */
const DiffReviewStage: React.FC<StageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const steps = config.keywords?.length ? config.keywords : ["COMPARE", "REVIEW", "CHOOSE", "SHIP"];
    const stepSize = Math.max(1, Math.floor((durationFrames - 18) / steps.length));
    const activeStepIdx = Math.min(steps.length - 1, Math.floor(sceneFrame / stepSize));

    // Focus one code diff at a time: Agent 02 -> Agent 03 -> Agent 01 (Selected)
    const phase1End = Math.round(durationFrames * 0.28);
    const phase2End = Math.round(durationFrames * 0.56);
    const activeIdx = sceneFrame < phase1End ? 1 : sceneFrame < phase2End ? 2 : 0;
    const isFinalSelected = sceneFrame >= phase2End;

    const focusItems = [
        {
            id: "diff-1",
            label: "AGENT 01",
            title: "Claude Code",
            summary: "+42 / -8 • Clean tests",
            snippet: "+ retryWithJitter(fn, 3)\n+ return withTimeout(fn(), 2500);",
            accent: "#10B981",
            logo: "claude",
            selected: true,
        },
        {
            id: "diff-2",
            label: "AGENT 02",
            title: "Codex",
            summary: "+31 / -4 • Missing edge test",
            snippet: "- if (err === 429) return null;\n+ throw new LimitError();",
            accent: "#22D3EE",
            logo: "openai",
            selected: false,
        },
        {
            id: "diff-3",
            label: "AGENT 03",
            title: "Agent 03",
            summary: "+27 / -6 • Single-node only",
            snippet: "+ tokens = Math.min(cap, refill);\n- delete cache[key];",
            accent: "#FACC15",
            logo: "github",
            selected: false,
        },
    ];

    const focused = focusItems[activeIdx];
    const cardPop = smoothSpring(sceneFrame, fps, 4);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={ORCA_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        Compare Code Diffs
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text={isFinalSelected ? "BEST CHOSEN" : "REVIEWING"}
                    color="#6EE7B7"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* Kinetic Action Strip: COMPARE -> REVIEW -> CHOOSE -> SHIP */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12 }}>
                {steps.slice(0, 4).map((word, idx) => {
                    const isReached = idx <= activeStepIdx;
                    const isCurrent = idx === activeStepIdx;
                    return (
                        <div
                            key={word}
                            style={{
                                textAlign: "center",
                                padding: "12px 8px",
                                borderRadius: 14,
                                backgroundColor: isCurrent
                                    ? "rgba(16, 185, 129, 0.25)"
                                    : isReached
                                      ? "#0E1629"
                                      : "#090F1D",
                                border: `2px solid ${isCurrent ? "#10B981" : isReached ? "#475569" : "#1E293B"}`,
                                color: isCurrent ? "#6EE7B7" : isReached ? "#FFFFFF" : "#94A3B8",
                                fontSize: 21,
                                fontWeight: 700,
                                letterSpacing: "0.04em",
                            }}
                        >
                            {word}
                        </div>
                    );
                })}
            </div>

            {/* Single Focused Large Code Diff Card */}
            <div
                style={{
                    opacity: cardPop,
                    flex: 1,
                    backgroundColor: isFinalSelected ? "#091E1A" : "#0E1629",
                    border: `2.5px solid ${focused.accent}`,
                    borderRadius: 22,
                    padding: "24px 26px",
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "space-between",
                    gap: 18,
                    boxShadow: `0 12px 34px ${focused.accent}28`,
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                        <AgentLogoCircle logo={focused.logo} fallbackColor={focused.accent} size={30} />
                        <div>
                            <div style={{ fontSize: 20, fontFamily: monoFont, fontWeight: 700, color: focused.accent }}>
                                {focused.label}
                            </div>
                            <div style={{ fontSize: 32, fontWeight: 700, color: "#FFFFFF" }}>
                                {focused.title}
                            </div>
                        </div>
                    </div>
                    <PillBadge
                        text={isFinalSelected ? "✓ SELECTED" : "DIFF"}
                        color={isFinalSelected ? "#6EE7B7" : focused.accent}
                        bg={`${focused.accent}22`}
                        border={focused.accent}
                        fontSize={20}
                        padding="8px 18px"
                    />
                </div>

                {/* Large Mobile-Readable Code Block */}
                <div
                    style={{
                        backgroundColor: "#050A18",
                        border: "1.5px solid #334155",
                        borderRadius: 16,
                        padding: "20px 18px",
                    }}
                >
                    <DiffCodeLines snippet={focused.snippet} fontSize={25} />
                </div>

                <div style={{ fontSize: 22, fontFamily: monoFont, fontWeight: 700, color: "#F1F5F9" }}>
                    {focused.summary}
                </div>
            </div>

            {/* Compact 3-Agent Selector Indicator */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12 }}>
                {focusItems.map((item, idx) => {
                    const isFocused = idx === activeIdx;
                    return (
                        <div
                            key={item.id}
                            style={{
                                textAlign: "center",
                                padding: "12px 10px",
                                borderRadius: 14,
                                backgroundColor: isFocused ? "#14223B" : "#0E1629",
                                border: `2px solid ${isFocused ? item.accent : "#334155"}`,
                                fontSize: 20,
                                fontWeight: 700,
                                color: isFocused ? "#FFFFFF" : "#CBD5E1",
                            }}
                        >
                            {item.title} {isFinalSelected && item.selected ? "✓" : ""}
                        </div>
                    );
                })}
            </div>
        </ExplainerStage>
    );
};

/* Scene 6: FINAL MESSAGE — Large Checklist + Warning + Branded CTA */
const HumanReviewOutroStage: React.FC<StageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const check1 = smoothSpring(sceneFrame, fps, 4);
    const check2 = smoothSpring(sceneFrame, fps, 14);
    const warnPop = smoothSpring(sceneFrame, fps, 22);
    const ctaPop = smoothSpring(sceneFrame, fps, 30);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={ORCA_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "Final Production Gate"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="HUMAN REVIEW"
                    color="#FDE68A"
                    bg="rgba(234, 179, 8, 0.18)"
                    border="rgba(234, 179, 8, 0.55)"
                    fontSize={18}
                    padding="6px 16px"
                />
            }
        >
            {/* Review & Test Checkmarks */}
            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
                {[
                    { title: "Human Code Review", sub: "Check logic & security", pop: check1 },
                    { title: "Run Full Tests", sub: "Verify before merging", pop: check2 },
                ].map((item) => (
                    <div
                        key={item.title}
                        style={{
                            opacity: item.pop,
                            transform: `translateX(${interpolate(item.pop, [0, 1], [-20, 0])}px)`,
                            backgroundColor: "#0E1629",
                            border: "2px solid #10B98188",
                            borderRadius: 20,
                            padding: "18px 22px",
                            display: "flex",
                            alignItems: "center",
                            gap: 18,
                        }}
                    >
                        <div
                            style={{
                                width: 48,
                                height: 48,
                                borderRadius: "50%",
                                backgroundColor: "rgba(16, 185, 129, 0.2)",
                                border: "2.5px solid #10B981",
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "center",
                                color: "#6EE7B7",
                                fontSize: 26,
                                fontWeight: 700,
                                flexShrink: 0,
                            }}
                        >
                            ✓
                        </div>
                        <div>
                            <div style={{ fontSize: 28, fontWeight: 700, color: "#FFFFFF" }}>{item.title}</div>
                            <div style={{ fontSize: 21, fontFamily: monoFont, color: "#E2E8F0", marginTop: 2 }}>
                                {item.sub}
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            {/* Warning Banner */}
            <div
                style={{
                    opacity: warnPop,
                    transform: `scale(${interpolate(warnPop, [0, 1], [0.95, 1])})`,
                    backgroundColor: "rgba(245, 158, 11, 0.18)",
                    border: "2.5px solid #F59E0B",
                    borderRadius: 20,
                    padding: "22px 24px",
                    textAlign: "center",
                }}
            >
                <div style={{ fontSize: 20, fontFamily: monoFont, fontWeight: 700, color: "#FDE68A", marginBottom: 6 }}>
                    ⚠ PRODUCTION RULE
                </div>
                <div style={{ fontSize: 32, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.15 }}>
                    {config.warningText || "AI CODE NEEDS HUMAN REVIEW."}
                </div>
            </div>

            {/* Branded CTA Outro */}
            <div
                style={{
                    opacity: ctaPop,
                    transform: `translateY(${interpolate(ctaPop, [0, 1], [14, 0])}px)`,
                    backgroundColor: "#0E1629",
                    border: `2.5px solid ${accentColor}`,
                    borderRadius: 22,
                    padding: "22px 24px",
                    textAlign: "center",
                    boxShadow: `0 10px 30px ${accentColor}26`,
                }}
            >
                <div style={{ fontSize: 27, fontWeight: 700, color: "#6EE7B7" }}>
                    {config.ctaText || "FOLLOW FOR PRACTICAL AI SYSTEMS."}
                </div>
                <div style={{ fontSize: 22, fontFamily: monoFont, color: "#FFFFFF", marginTop: 8 }}>
                    Taskeen AIOps • @taskeen_aiops
                </div>
            </div>
        </ExplainerStage>
    );
};

export const ParallelAgentsExplainerScene: React.FC<StageProps> = (props) => {
    if (isFreeHandPreset(props.config.preset)) {
        return <FreeHandExplainerScene {...props} />;
    }
    if (isDifyMcpPreset(props.config.preset)) {
        return <DifyMcpExplainerScene {...props} />;
    }

    switch (props.config.preset) {
        case "parallel_hook":
            return <ParallelHookStage {...props} />;
        case "branch_split":
            return <BranchSplitStage {...props} />;
        case "orca_workspace":
            return <OrcaWorkspaceStage {...props} />;
        case "git_worktrees":
            return <GitWorktreesStage {...props} />;
        case "diff_review":
            return <DiffReviewStage {...props} />;
        case "human_review_outro":
            return <HumanReviewOutroStage {...props} />;
        default:
            return null;
    }
};
