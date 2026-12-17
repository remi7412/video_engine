import React from "react";
import { interpolate, spring } from "remotion";
import { WorkflowNode } from "../types";
import { monoFont } from "../utils/fonts";
import { BrandIconGlyph, getBrandIcon } from "../utils/icons";

export const WorkflowCanvas: React.FC<{
    nodes: WorkflowNode[];
    slideFrame: number;
    fps: number;
}> = ({ nodes, slideFrame, fps }) => {
    return (
        <div
            style={{
                backgroundColor: "#080D1A",
                backgroundImage:
                    "radial-gradient(#1E293B 1.5px, transparent 1.5px)",
                backgroundSize: "24px 24px",
                border: "1px solid #1E293B",
                borderRadius: 24,
                padding: "30px 28px",
                boxShadow: "0 24px 60px rgba(0, 0, 0, 0.75)",
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
            }}
        >
            {nodes.map((node, i) => {
                const nodeDelay = i * 12;
                const pop = spring({
                    frame: Math.max(0, slideFrame - nodeDelay),
                    fps,
                    config: { damping: 14, stiffness: 150 },
                });
                const isSwitchOn = node.switchOn !== false && slideFrame >= nodeDelay + 8;
                const icon = node.logo ? getBrandIcon(node.logo) : null;
                const pulseProgress = ((slideFrame - nodeDelay) % 30) / 30;

                return (
                    <React.Fragment key={`${node.title}-${i}`}>
                        <div
                            style={{
                                width: "100%",
                                transform: `scale(${interpolate(pop, [0, 1], [0.9, 1])})`,
                                opacity: pop,
                                backgroundColor: "#0F172A",
                                border: isSwitchOn
                                    ? "1.5px solid #10B981"
                                    : "1.5px solid #334155",
                                borderRadius: 18,
                                padding: "18px 22px",
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "space-between",
                                boxShadow: isSwitchOn
                                    ? "0 8px 24px rgba(16, 185, 129, 0.18)"
                                    : "none",
                            }}
                        >
                            <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                                <div
                                    style={{
                                        width: 52,
                                        height: 52,
                                        borderRadius: 14,
                                        backgroundColor: "#1E293B",
                                        display: "flex",
                                        alignItems: "center",
                                        justifyContent: "center",
                                    }}
                                >
                                    {icon ? (
                                        <BrandIconGlyph icon={icon} size={28} />
                                    ) : (
                                        <span
                                            style={{
                                                color: "#22D3EE",
                                                fontSize: 24,
                                                fontWeight: 800,
                                            }}
                                        >
                                            ⚡
                                        </span>
                                    )}
                                </div>

                                <div>
                                    <div
                                        style={{
                                            fontSize: 28,
                                            fontWeight: 800,
                                            color: "#FFFFFF",
                                        }}
                                    >
                                        {node.title}
                                    </div>
                                    <div
                                        style={{
                                            fontSize: 21,
                                            color: "#94A3B8",
                                            fontFamily: monoFont,
                                        }}
                                    >
                                        {node.subtitle}
                                    </div>
                                </div>
                            </div>

                            <div
                                style={{
                                    width: 68,
                                    height: 36,
                                    borderRadius: 999,
                                    backgroundColor: isSwitchOn ? "#10B981" : "#334155",
                                    padding: 4,
                                    display: "flex",
                                    alignItems: "center",
                                    justifyContent: isSwitchOn ? "flex-end" : "flex-start",
                                }}
                            >
                                <div
                                    style={{
                                        width: 28,
                                        height: 28,
                                        borderRadius: "50%",
                                        backgroundColor: "#FFFFFF",
                                        boxShadow: "0 2px 6px rgba(0,0,0,0.4)",
                                    }}
                                />
                            </div>
                        </div>

                        {i < nodes.length - 1 && (
                            <div
                                style={{
                                    position: "relative",
                                    width: 4,
                                    height: 36,
                                    backgroundColor: "#334155",
                                    margin: "2px 0",
                                }}
                            >
                                {slideFrame >= nodeDelay && (
                                    <div
                                        style={{
                                            position: "absolute",
                                            left: -5,
                                            top: `${pulseProgress * 26}px`,
                                            width: 14,
                                            height: 14,
                                            borderRadius: "50%",
                                            backgroundColor: "#22D3EE",
                                            boxShadow: "0 0 12px #22D3EE",
                                        }}
                                    />
                                )}
                            </div>
                        )}
                    </React.Fragment>
                );
            })}
        </div>
    );
};
