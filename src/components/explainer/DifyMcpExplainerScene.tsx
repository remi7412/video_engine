import React from "react";
import { Easing, interpolate } from "remotion";
import { ExplainerSceneConfig } from "../../types";
import { monoFont } from "../../utils/fonts";
import { BrandIconGlyph, getBrandIcon } from "../../utils/icons";
import {
    ExplainerStage,
    PillBadge,
    smoothSpring,
} from "./ExplainerPrimitives";

export type DifyMcpStageProps = {
    config: ExplainerSceneConfig;
    sceneFrame: number;
    durationFrames: number;
    fps: number;
    accentColor: string;
};

const DIFY_STAGE_HEIGHT = 820;

const WindowDots: React.FC<{ accentColor: string }> = ({ accentColor }) => (
    <div style={{ display: "flex", gap: 9, flexShrink: 0 }}>
        <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#EF4444" }} />
        <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#F59E0B" }} />
        <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: accentColor }} />
    </div>
);

const IconTile: React.FC<{
    slug?: string;
    fallbackText: string;
    color: string;
    size?: number;
}> = ({ slug, fallbackText, color, size = 30 }) => {
    const icon = slug ? getBrandIcon(slug) : null;
    return (
        <div
            style={{
                width: size + 24,
                height: size + 24,
                borderRadius: 15,
                backgroundColor: "#141E33",
                border: `1.5px solid ${color}77`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                flexShrink: 0,
            }}
        >
            {icon ? (
                <BrandIconGlyph icon={icon} size={size} />
            ) : (
                <span style={{ color, fontSize: Math.round(size * 0.72), fontWeight: 800, fontFamily: monoFont }}>
                    {fallbackText}
                </span>
            )}
        </div>
    );
};

/* Scene 1: HOOK — AI Assistant Becomes an Automation Control Centre */
const DifyMcpHookStage: React.FC<DifyMcpStageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const topPop = smoothSpring(sceneFrame, fps, 2);
    const hubPop = smoothSpring(sceneFrame, fps, 8);
    const ctaPop = smoothSpring(sceneFrame, fps, 14);
    const pulse = 0.65 + 0.35 * Math.sin(sceneFrame * 0.16);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#22D3EE"
            height={DIFY_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#22D3EE" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "MCP Control Hub"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="DIFY 1.21.0"
                    color="#A5F3FC"
                    bg="rgba(34, 211, 238, 0.16)"
                    border="rgba(34, 211, 238, 0.5)"
                    fontSize={15}
                />
            }
        >
            {/* Compatible Client Entry Card */}
            <div
                style={{
                    opacity: topPop,
                    transform: `translateY(${interpolate(topPop, [0, 1], [16, 0])}px)`,
                    backgroundColor: "#0F172A",
                    border: "1.5px solid #22D3EE66",
                    borderRadius: 20,
                    padding: "20px 22px",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 14,
                }}
            >
                <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                    <IconTile slug="claude" fallbackText="AI" color="#22D3EE" size={32} />
                    <div>
                        <div style={{ fontSize: 15, fontFamily: monoFont, color: "#67E8F9", fontWeight: 700 }}>
                            COMPATIBLE ASSISTANT
                        </div>
                        <div style={{ fontSize: 28, fontWeight: 800, color: "#FFFFFF", lineHeight: 1.15 }}>
                            Claude Code • Codex • WorkBuddy
                        </div>
                    </div>
                </div>
            </div>

            {/* Active Control Link */}
            <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 12 }}>
                <div
                    style={{
                        padding: "9px 22px",
                        borderRadius: 999,
                        backgroundColor: "rgba(16, 185, 129, 0.18)",
                        border: "1.5px solid rgba(52, 211, 153, 0.65)",
                        color: "#6EE7B7",
                        fontSize: 18,
                        fontWeight: 800,
                        fontFamily: monoFont,
                        opacity: pulse,
                    }}
                >
                    ↓ BUILT-IN MCP SERVER ↓
                </div>
            </div>

            {/* Automation Control Centre Target */}
            <div
                style={{
                    opacity: hubPop,
                    transform: `scale(${interpolate(hubPop, [0, 1], [0.95, 1])})`,
                    backgroundColor: "#0E1629",
                    border: "2px solid #34D399",
                    borderRadius: 22,
                    padding: "22px 24px",
                }}
            >
                <div style={{ fontSize: 16, fontFamily: monoFont, color: "#6EE7B7", fontWeight: 700, marginBottom: 10 }}>
                    AUTOMATION CONTROL CENTRE
                </div>
                <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
                    {["Workflows", "Chatflows", "Agents", "Local Files"].map((tag) => (
                        <span
                            key={tag}
                            style={{
                                padding: "10px 18px",
                                borderRadius: 12,
                                backgroundColor: "#14233C",
                                border: "1px solid #34D39955",
                                color: "#FFFFFF",
                                fontSize: 22,
                                fontWeight: 700,
                            }}
                        >
                            {tag}
                        </span>
                    ))}
                </div>
            </div>

            {/* Hero Headline */}
            <div
                style={{
                    opacity: ctaPop,
                    transform: `scale(${interpolate(ctaPop, [0, 1], [0.95, 1])})`,
                    textAlign: "center",
                    backgroundColor: "rgba(15, 23, 42, 0.94)",
                    border: `1.5px solid ${accentColor}77`,
                    borderRadius: 20,
                    padding: "20px 18px",
                }}
            >
                <div style={{ fontSize: 34, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.12 }}>
                    {config.headline || "DIRECT DIFY WORKFLOW CONTROL."}
                </div>
            </div>
        </ExplainerStage>
    );
};

/* Scene 2: PROBLEM — Disconnected Agents and Backend Workflows */
const DifyMcpProblemStage: React.FC<DifyMcpStageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const leftPop = smoothSpring(sceneFrame, fps, 3);
    const gapPop = smoothSpring(sceneFrame, fps, 10);
    const rightPop = smoothSpring(sceneFrame, fps, 15);
    const warnPulse = 0.65 + 0.35 * Math.sin(sceneFrame * 0.22);

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#EF4444"
            height={DIFY_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#EF4444" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "Disconnected Silos"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="CUSTOM GLUE REQUIRED"
                    color="#FECACA"
                    bg="rgba(239, 68, 68, 0.16)"
                    border="rgba(239, 68, 68, 0.55)"
                    fontSize={14}
                />
            }
        >
            {/* Silo A */}
            <div
                style={{
                    opacity: leftPop,
                    transform: `translateX(${interpolate(leftPop, [0, 1], [-18, 0])}px)`,
                    backgroundColor: "#0F172A",
                    border: "1.5px solid #38BDF855",
                    borderRadius: 20,
                    padding: "22px 24px",
                    display: "flex",
                    alignItems: "center",
                    gap: 16,
                }}
            >
                <IconTile slug="gnubash" fallbackText="CLI" color="#38BDF8" size={32} />
                <div>
                    <div style={{ fontSize: 15, fontFamily: monoFont, color: "#7DD3FC", fontWeight: 700 }}>
                        SILO 01 • LOCAL ENVIRONMENT
                    </div>
                    <div style={{ fontSize: 29, fontWeight: 800, color: "#FFFFFF" }}>
                        Terminal AI Agents
                    </div>
                    <div style={{ fontSize: 20, color: "#94A3B8", marginTop: 4 }}>
                        Working inside local files & repositories
                    </div>
                </div>
            </div>

            {/* Broken Gap Banner */}
            <div
                style={{
                    opacity: gapPop * warnPulse,
                    transform: `scale(${interpolate(gapPop, [0, 1], [0.94, 1])})`,
                    backgroundColor: "rgba(127, 29, 29, 0.45)",
                    border: "2px dashed #F87171",
                    borderRadius: 18,
                    padding: "20px 22px",
                    textAlign: "center",
                }}
            >
                <div style={{ fontSize: 16, fontFamily: monoFont, color: "#FCA5A5", fontWeight: 800 }}>
                    ✕ DISCONNECTED EXECUTION GAP
                </div>
                <div style={{ fontSize: 28, fontWeight: 800, color: "#FFFFFF", marginTop: 6 }}>
                    Brittle Glue Scripts & Manual Handoffs
                </div>
            </div>

            {/* Silo B */}
            <div
                style={{
                    opacity: rightPop,
                    transform: `translateX(${interpolate(rightPop, [0, 1], [18, 0])}px)`,
                    backgroundColor: "#0F172A",
                    border: "1.5px solid #A78BFA55",
                    borderRadius: 20,
                    padding: "22px 24px",
                    display: "flex",
                    alignItems: "center",
                    gap: 16,
                }}
            >
                <IconTile slug="docker" fallbackText="DFY" color="#A78BFA" size={32} />
                <div>
                    <div style={{ fontSize: 15, fontFamily: monoFont, color: "#DDD6FE", fontWeight: 700 }}>
                        SILO 02 • AUTOMATION BACKEND
                    </div>
                    <div style={{ fontSize: 29, fontWeight: 800, color: "#FFFFFF" }}>
                        Dify Workflows & Agents
                    </div>
                    <div style={{ fontSize: 20, color: "#94A3B8", marginTop: 4 }}>
                        Locked behind custom REST wrappers & polling code
                    </div>
                </div>
            </div>
        </ExplainerStage>
    );
};

/* Scene 3: MCP BRIDGE — Compatible Clients Connect to Dify 1.21.0 */
const DifyMcpBridgeStage: React.FC<DifyMcpStageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const bridgePop = smoothSpring(sceneFrame, fps, 14);
    const beamProgress = interpolate(sceneFrame, [8, Math.max(26, Math.floor(durationFrames * 0.55))], [0, 1], {
        easing: Easing.out(Easing.cubic),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });

    const clients = [
        { name: "Claude Code", role: "Terminal Coding Agent", slug: "claude", color: "#10B981" },
        { name: "Codex", role: "OpenAI CLI Agent", slug: "openai", color: "#22D3EE" },
        { name: "WorkBuddy", role: "Compatible MCP Client", slug: "github", color: "#FACC15" },
    ];

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#22D3EE"
            height={DIFY_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#22D3EE" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "Dify 1.21.0 MCP Bridge"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="COMPATIBLE CLIENTS"
                    color="#A5F3FC"
                    bg="rgba(34, 211, 238, 0.16)"
                    border="rgba(34, 211, 238, 0.5)"
                    fontSize={14}
                />
            }
        >
            {/* Three Compatible Clients */}
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                {clients.map((client, idx) => {
                    const p = smoothSpring(sceneFrame, fps, 3 + idx * 5);
                    return (
                        <div
                            key={client.name}
                            style={{
                                opacity: p,
                                transform: `translateY(${interpolate(p, [0, 1], [14, 0])}px)`,
                                backgroundColor: "#0F172A",
                                border: `1.5px solid ${client.color}66`,
                                borderRadius: 18,
                                padding: "14px 18px",
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "space-between",
                                gap: 12,
                            }}
                        >
                            <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                                <IconTile slug={client.slug} fallbackText="MCP" color={client.color} size={28} />
                                <div>
                                    <div style={{ fontSize: 26, fontWeight: 800, color: "#FFFFFF" }}>
                                        {client.name}
                                    </div>
                                    <div style={{ fontSize: 18, color: "#94A3B8" }}>{client.role}</div>
                                </div>
                            </div>
                            <PillBadge
                                text="MCP CLIENT"
                                color={client.color}
                                bg={`${client.color}1E`}
                                border={`${client.color}66`}
                                fontSize={14}
                            />
                        </div>
                    );
                })}
            </div>

            {/* Progress Connector */}
            <div style={{ padding: "0 12px" }}>
                <div style={{ height: 6, borderRadius: 999, backgroundColor: "#1E293B", overflow: "hidden" }}>
                    <div
                        style={{
                            width: `${Math.round(beamProgress * 100)}%`,
                            height: "100%",
                            background: "linear-gradient(90deg, #10B981 0%, #22D3EE 100%)",
                        }}
                    />
                </div>
            </div>

            {/* Built-in MCP Server Target */}
            <div
                style={{
                    opacity: bridgePop,
                    transform: `scale(${interpolate(bridgePop, [0, 1], [0.96, 1])})`,
                    backgroundColor: "#0E1629",
                    border: "2px solid #22D3EE",
                    borderRadius: 20,
                    padding: "18px 22px",
                    textAlign: "center",
                }}
            >
                <div style={{ fontSize: 28, fontWeight: 800, color: "#FFFFFF" }}>
                    Dify 1.21.0 Built-In MCP Server
                </div>
                <div style={{ fontSize: 19, color: "#A5F3FC", marginTop: 6 }}>
                    Standard MCP bridge — no custom glue required
                </div>
            </div>
        </ExplainerStage>
    );
};

/* Scene 4: EXECUTION — Discover Apps + Trigger Workflows, Chatflows, Agents */
const DifyMcpExecutionStage: React.FC<DifyMcpStageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const headerBannerPop = smoothSpring(sceneFrame, fps, 2);
    const modes = [
        {
            tag: "01 • WORKFLOW",
            title: "Automated Pipelines",
            sub: "Run structured multi-step jobs on demand",
            color: "#10B981",
        },
        {
            tag: "02 • CHATFLOW",
            title: "Conversational Flows",
            sub: "Execute stateful prompt & retrieval logic",
            color: "#22D3EE",
        },
        {
            tag: "03 • AGENT",
            title: "Tool-Using Agents",
            sub: "Launch bounded reasoning & action tasks",
            color: "#A78BFA",
        },
    ];

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#10B981"
            height={DIFY_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#10B981" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "Workspace Execution"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="APP DISCOVERY"
                    color="#6EE7B7"
                    bg="rgba(16, 185, 129, 0.16)"
                    border="rgba(16, 185, 129, 0.5)"
                    fontSize={14}
                />
            }
        >
            {/* Discovery Header Strip */}
            <div
                style={{
                    opacity: headerBannerPop,
                    backgroundColor: "#142238",
                    border: "1.5px solid #38BDF866",
                    borderRadius: 16,
                    padding: "14px 18px",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                }}
            >
                <span style={{ fontSize: 22, fontWeight: 800, color: "#FFFFFF" }}>
                    Discover & Trigger Dify Apps
                </span>
                <span style={{ fontSize: 16, fontFamily: monoFont, color: "#7DD3FC", fontWeight: 700 }}>
                    MCP TOOLS
                </span>
            </div>

            {/* Execution Target Cards */}
            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
                {modes.map((m, idx) => {
                    const p = smoothSpring(sceneFrame, fps, 6 + idx * 7);
                    return (
                        <div
                            key={m.tag}
                            style={{
                                opacity: p,
                                transform: `translateY(${interpolate(p, [0, 1], [16, 0])}px)`,
                                backgroundColor: "#0F172A",
                                border: `1.5px solid ${m.color}77`,
                                borderRadius: 20,
                                padding: "18px 20px",
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "space-between",
                                gap: 12,
                            }}
                        >
                            <div>
                                <div style={{ fontSize: 15, fontFamily: monoFont, fontWeight: 800, color: m.color }}>
                                    {m.tag}
                                </div>
                                <div style={{ fontSize: 28, fontWeight: 800, color: "#FFFFFF", marginTop: 3 }}>
                                    {m.title}
                                </div>
                                <div style={{ fontSize: 19, color: "#94A3B8", marginTop: 4 }}>
                                    {m.sub}
                                </div>
                            </div>
                            <PillBadge
                                text="TRIGGER"
                                color={m.color}
                                bg={`${m.color}1E`}
                                border={`${m.color}66`}
                                fontSize={14}
                            />
                        </div>
                    );
                })}
            </div>

            <div style={{ textAlign: "center", fontSize: 18, fontFamily: monoFont, color: "#CBD5E1" }}>
                Requires MCP-compatible client support
            </div>
        </ExplainerStage>
    );
};

/* Scene 5: FILE EXCHANGE — Pass Local Files In & Retrieve Outputs */
const DifyMcpFilesStage: React.FC<DifyMcpStageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const inPop = smoothSpring(sceneFrame, fps, 3);
    const hubPop = smoothSpring(sceneFrame, fps, 10);
    const outPop = smoothSpring(sceneFrame, fps, 18);
    const transferPct = interpolate(sceneFrame, [8, Math.max(30, Math.floor(durationFrames * 0.65))], [0, 100], {
        easing: Easing.out(Easing.cubic),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#38BDF8"
            height={DIFY_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#38BDF8" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "File Input & Output"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="BIDIRECTIONAL"
                    color="#BAE6FD"
                    bg="rgba(56, 189, 248, 0.16)"
                    border="rgba(56, 189, 248, 0.5)"
                    fontSize={14}
                />
            }
        >
            {/* Input File Card */}
            <div
                style={{
                    opacity: inPop,
                    transform: `translateY(${interpolate(inPop, [0, 1], [14, 0])}px)`,
                    backgroundColor: "#0F172A",
                    border: "1.5px solid #38BDF866",
                    borderRadius: 20,
                    padding: "18px 22px",
                }}
            >
                <div style={{ fontSize: 15, fontFamily: monoFont, fontWeight: 800, color: "#7DD3FC" }}>
                    STEP 1 • LOCAL FILE PASSED IN
                </div>
                <div style={{ fontSize: 28, fontWeight: 800, color: "#FFFFFF", marginTop: 4 }}>
                    dataset_q4.csv → Dify Workflow
                </div>
                <div style={{ fontSize: 19, color: "#94A3B8", marginTop: 4 }}>
                    Uploaded from agent workspace directly into run input
                </div>
            </div>

            {/* Center Processing Bar */}
            <div
                style={{
                    opacity: hubPop,
                    backgroundColor: "#0E1629",
                    border: "1.5px solid #A78BFA77",
                    borderRadius: 18,
                    padding: "18px 22px",
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
                    <span style={{ fontSize: 24, fontWeight: 800, color: "#FFFFFF" }}>
                        Dify Execution Pipeline
                    </span>
                    <span style={{ fontSize: 18, fontFamily: monoFont, color: "#DDD6FE", fontWeight: 800 }}>
                        {Math.round(transferPct)}%
                    </span>
                </div>
                <div style={{ height: 10, borderRadius: 999, backgroundColor: "#1E293B", overflow: "hidden" }}>
                    <div
                        style={{
                            width: `${Math.round(transferPct)}%`,
                            height: "100%",
                            background: "linear-gradient(90deg, #38BDF8 0%, #34D399 100%)",
                        }}
                    />
                </div>
            </div>

            {/* Output File Card */}
            <div
                style={{
                    opacity: outPop,
                    transform: `translateY(${interpolate(outPop, [0, 1], [14, 0])}px)`,
                    backgroundColor: "#0E221F",
                    border: "2px solid #34D399",
                    borderRadius: 20,
                    padding: "18px 22px",
                }}
            >
                <div style={{ fontSize: 15, fontFamily: monoFont, fontWeight: 800, color: "#6EE7B7" }}>
                    STEP 2 • GENERATED OUTPUT RETRIEVED
                </div>
                <div style={{ fontSize: 28, fontWeight: 800, color: "#FFFFFF", marginTop: 4 }}>
                    summary_report.md ← Back Locally
                </div>
                <div style={{ fontSize: 19, color: "#A7F3D0", marginTop: 4 }}>
                    Agent collects artifacts cleanly without manual downloads
                </div>
            </div>
        </ExplainerStage>
    );
};

/* Scene 6: ASYNC LIFECYCLE — Running, Polling, Completed or Cancelled */
const DifyMcpAsyncJobsStage: React.FC<DifyMcpStageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const progress = interpolate(sceneFrame, [4, Math.max(30, Math.floor(durationFrames * 0.72))], [0.15, 1], {
        easing: Easing.out(Easing.cubic),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    });

    const states = [
        { label: "RUNNING", sub: "Job queued & executing", color: "#38BDF8", threshold: 0.1 },
        { label: "POLLING", sub: "Client checks live progress", color: "#FACC15", threshold: 0.35 },
        { label: "COMPLETED", sub: "Result returned cleanly", color: "#10B981", threshold: 0.65 },
        { label: "CANCELLED", sub: "Client aborts safely anytime", color: "#F87171", threshold: 0.65 },
    ];

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#FACC15"
            height={DIFY_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#FACC15" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "Async Task Lifecycle"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="POLL OR CANCEL"
                    color="#FEF08A"
                    bg="rgba(250, 204, 21, 0.16)"
                    border="rgba(250, 204, 21, 0.5)"
                    fontSize={14}
                />
            }
        >
            {/* Status Track */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
                {states.map((st, idx) => {
                    const active = progress >= st.threshold;
                    const p = smoothSpring(sceneFrame, fps, 3 + idx * 5);
                    return (
                        <div
                            key={st.label}
                            style={{
                                opacity: p,
                                transform: `scale(${interpolate(p, [0, 1], [0.95, 1])})`,
                                backgroundColor: active ? "#111C33" : "#0B1221",
                                border: `2px solid ${active ? st.color : "#1E293B"}`,
                                borderRadius: 18,
                                padding: "18px 18px",
                            }}
                        >
                            <PillBadge
                                text={st.label}
                                color={st.color}
                                bg={`${st.color}20`}
                                border={`${st.color}77`}
                                fontSize={16}
                                padding="6px 14px"
                            />
                            <div style={{ fontSize: 21, fontWeight: 700, color: "#FFFFFF", marginTop: 12, lineHeight: 1.25 }}>
                                {st.sub}
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Live Poll Bar */}
            <div
                style={{
                    backgroundColor: "#0F172A",
                    border: "1.5px solid #334155",
                    borderRadius: 20,
                    padding: "20px 22px",
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
                    <span style={{ fontSize: 24, fontWeight: 800, color: "#FFFFFF" }}>
                        Non-Blocking Task Monitor
                    </span>
                    <span style={{ fontSize: 18, fontFamily: monoFont, color: "#34D399", fontWeight: 800 }}>
                        {progress >= 0.7 ? "DONE / SAFE STOP" : "POLLING..."}
                    </span>
                </div>
                <div style={{ height: 12, borderRadius: 999, backgroundColor: "#1E293B", overflow: "hidden", marginBottom: 12 }}>
                    <div
                        style={{
                            width: `${Math.round(progress * 100)}%`,
                            height: "100%",
                            background: "linear-gradient(90deg, #38BDF8 0%, #FACC15 55%, #10B981 100%)",
                        }}
                    />
                </div>
                <div style={{ fontSize: 19, color: "#CBD5E1" }}>
                    Agents can wait cleanly, inspect status, or cancel stale jobs
                </div>
            </div>
        </ExplainerStage>
    );
};

/* Scene 7: GUARDRAILS — Authentication & Per-Run Tool Call Limits */
const DifyMcpGuardrailsStage: React.FC<DifyMcpStageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
}) => {
    const authPop = smoothSpring(sceneFrame, fps, 3);
    const capPop = smoothSpring(sceneFrame, fps, 10);
    const rulePop = smoothSpring(sceneFrame, fps, 18);
    const capCalls = Math.min(3, 1 + Math.floor(interpolate(sceneFrame, [8, Math.max(28, Math.floor(durationFrames * 0.55))], [0, 2.9], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
    })));

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor="#F59E0B"
            height={DIFY_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor="#F59E0B" />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "Auth & Tool Guardrails"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="STRICT LIMITS"
                    color="#FDE68A"
                    bg="rgba(245, 158, 11, 0.16)"
                    border="rgba(245, 158, 11, 0.55)"
                    fontSize={14}
                />
            }
        >
            {/* Card 1: Auth */}
            <div
                style={{
                    opacity: authPop,
                    transform: `translateY(${interpolate(authPop, [0, 1], [14, 0])}px)`,
                    backgroundColor: "#0F172A",
                    border: "1.5px solid #38BDF866",
                    borderRadius: 20,
                    padding: "20px 22px",
                }}
            >
                <div style={{ fontSize: 15, fontFamily: monoFont, fontWeight: 800, color: "#7DD3FC" }}>
                    GUARDRAIL 01 • AUTHENTICATION
                </div>
                <div style={{ fontSize: 28, fontWeight: 800, color: "#FFFFFF", marginTop: 4 }}>
                    Fail-Closed Credential Checks
                </div>
                <div style={{ fontSize: 19, color: "#CBD5E1", marginTop: 4 }}>
                    MCP does not grant open permissions — tokens are required
                </div>
            </div>

            {/* Card 2: Per-Run Tool Caps */}
            <div
                style={{
                    opacity: capPop,
                    transform: `translateY(${interpolate(capPop, [0, 1], [14, 0])}px)`,
                    backgroundColor: "#0F172A",
                    border: "2px solid #F59E0B88",
                    borderRadius: 20,
                    padding: "20px 22px",
                }}
            >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span style={{ fontSize: 15, fontFamily: monoFont, fontWeight: 800, color: "#FCD34D" }}>
                        GUARDRAIL 02 • AGENT NODE CAPS
                    </span>
                    <PillBadge
                        text={`CALLS ${capCalls} / 3 MAX`}
                        color="#FEF3C7"
                        bg="rgba(245, 158, 11, 0.22)"
                        border="#F59E0B"
                        fontSize={15}
                    />
                </div>
                <div style={{ fontSize: 28, fontWeight: 800, color: "#FFFFFF", marginTop: 6 }}>
                    Per-Run Tool Call Limits
                </div>
                <div style={{ fontSize: 19, color: "#CBD5E1", marginTop: 4 }}>
                    Caps individual tools inside Agent nodes so loops stay bounded
                </div>
            </div>

            {/* Summary Boundary */}
            <div
                style={{
                    opacity: rulePop,
                    backgroundColor: "rgba(16, 185, 129, 0.14)",
                    border: "1.5px solid #34D39966",
                    borderRadius: 18,
                    padding: "16px 20px",
                    textAlign: "center",
                    fontSize: 22,
                    fontWeight: 800,
                    color: "#6EE7B7",
                }}
            >
                AUTOMATION POWER + EXPLICIT BOUNDARIES
            </div>
        </ExplainerStage>
    );
};

/* Scene 8: TASKEEN AIOPS CLOSING SCREEN */
const DifyMcpOutroStage: React.FC<DifyMcpStageProps> = ({
    config,
    sceneFrame,
    durationFrames,
    fps,
    accentColor,
}) => {
    const cardsPop = smoothSpring(sceneFrame, fps, 3);
    const ctaPop = smoothSpring(sceneFrame, fps, 12);

    const pillars = [
        { title: "BUILT-IN MCP", sub: "Standard client bridge", color: "#22D3EE" },
        { title: "FILE HANDOFF", sub: "Local input & output", color: "#38BDF8" },
        { title: "POLL & CANCEL", sub: "Async task control", color: "#FACC15" },
        { title: "TOOL CAPS", sub: "Per-run safety limits", color: "#10B981" },
    ];

    return (
        <ExplainerStage
            sceneFrame={sceneFrame}
            durationFrames={durationFrames}
            accentColor={accentColor}
            height={DIFY_STAGE_HEIGHT}
            headerLeft={
                <>
                    <WindowDots accentColor={accentColor} />
                    <span style={{ color: "#FFFFFF", fontSize: 24, fontWeight: 700 }}>
                        {config.kicker || "Architecture Recap"}
                    </span>
                </>
            }
            headerRight={
                <PillBadge
                    text="TASKEEN AIOPS"
                    color="#6EE7B7"
                    bg="rgba(16, 185, 129, 0.16)"
                    border="rgba(16, 185, 129, 0.5)"
                    fontSize={14}
                />
            }
        >
            {/* 2x2 Clear Pillar Grid */}
            <div
                style={{
                    opacity: cardsPop,
                    transform: `translateY(${interpolate(cardsPop, [0, 1], [14, 0])}px)`,
                    display: "grid",
                    gridTemplateColumns: "1fr 1fr",
                    gap: 14,
                }}
            >
                {pillars.map((item) => (
                    <div
                        key={item.title}
                        style={{
                            backgroundColor: "#0F172A",
                            border: `1.5px solid ${item.color}66`,
                            borderRadius: 18,
                            padding: "18px 18px",
                        }}
                    >
                        <div style={{ fontSize: 20, fontFamily: monoFont, fontWeight: 900, color: item.color }}>
                            {item.title}
                        </div>
                        <div style={{ fontSize: 21, fontWeight: 700, color: "#FFFFFF", marginTop: 8 }}>
                            {item.sub}
                        </div>
                    </div>
                ))}
            </div>

            {/* Branded CTA Outro */}
            <div
                style={{
                    opacity: ctaPop,
                    transform: `translateY(${interpolate(ctaPop, [0, 1], [16, 0])}px)`,
                    backgroundColor: "#0E1629",
                    border: `2.5px solid ${accentColor}`,
                    borderRadius: 22,
                    padding: "24px 24px",
                    textAlign: "center",
                    boxShadow: `0 12px 32px ${accentColor}28`,
                }}
            >
                <div style={{ fontSize: 32, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.15 }}>
                    BUILD AI SYSTEMS THAT WORK.
                </div>
                <div style={{ fontSize: 24, fontWeight: 700, color: "#6EE7B7", marginTop: 10 }}>
                    {config.ctaText || "Follow for practical AI workflows & engineering."}
                </div>
                <div style={{ fontSize: 21, fontFamily: monoFont, color: "#CBD5E1", marginTop: 10 }}>
                    Taskeen AIOps • @taskeen_aiops
                </div>
            </div>
        </ExplainerStage>
    );
};

export const DIFY_MCP_PRESETS = new Set([
    "dify_mcp_hook",
    "dify_mcp_problem",
    "dify_mcp_bridge",
    "dify_mcp_execution",
    "dify_mcp_files",
    "dify_mcp_async_jobs",
    "dify_mcp_guardrails",
    "dify_mcp_outro",
]);

export function isDifyMcpPreset(preset: string | undefined): boolean {
    return Boolean(preset && DIFY_MCP_PRESETS.has(preset));
}

export const DifyMcpExplainerScene: React.FC<DifyMcpStageProps> = (props) => {
    switch (props.config.preset) {
        case "dify_mcp_hook":
            return <DifyMcpHookStage {...props} />;
        case "dify_mcp_problem":
            return <DifyMcpProblemStage {...props} />;
        case "dify_mcp_bridge":
            return <DifyMcpBridgeStage {...props} />;
        case "dify_mcp_execution":
            return <DifyMcpExecutionStage {...props} />;
        case "dify_mcp_files":
            return <DifyMcpFilesStage {...props} />;
        case "dify_mcp_async_jobs":
            return <DifyMcpAsyncJobsStage {...props} />;
        case "dify_mcp_guardrails":
            return <DifyMcpGuardrailsStage {...props} />;
        case "dify_mcp_outro":
            return <DifyMcpOutroStage {...props} />;
        default:
            return null;
    }
};
