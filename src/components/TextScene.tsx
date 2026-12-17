import React from "react";
import { interpolate, spring } from "remotion";
import { monoFont } from "../utils/fonts";

export const TextScene: React.FC<{
    title?: string;
    subtitle?: string;
    bulletPoints?: string[];
    sceneFrame: number;
    fps: number;
    accentColor?: string;
}> = ({
    title,
    subtitle,
    bulletPoints = [],
    sceneFrame,
    fps,
    accentColor = "#3B82F6",
}) => {
    return (
        <div
            style={{
                backgroundColor: "#0B1120",
                border: `1.5px solid ${accentColor}55`,
                borderRadius: 24,
                padding: "36px 32px",
                boxShadow: "0 24px 60px rgba(0, 0, 0, 0.72)",
                display: "flex",
                flexDirection: "column",
                gap: 20,
            }}
        >
            {title && (
                <div
                    style={{
                        fontSize: 38,
                        fontWeight: 800,
                        lineHeight: 1.18,
                        color: "#F8FAFC",
                    }}
                >
                    {title}
                </div>
            )}

            {subtitle && (
                <div
                    style={{
                        fontSize: 24,
                        fontFamily: monoFont,
                        color: "#94A3B8",
                        lineHeight: 1.4,
                    }}
                >
                    {subtitle}
                </div>
            )}

            {bulletPoints.length > 0 && (
                <div
                    style={{
                        display: "flex",
                        flexDirection: "column",
                        gap: 14,
                        marginTop: 6,
                    }}
                >
                    {bulletPoints.map((point, idx) => {
                        const pop = spring({
                            frame: Math.max(0, sceneFrame - idx * 8),
                            fps,
                            config: { damping: 14, stiffness: 150 },
                        });
                        return (
                            <div
                                key={`${idx}-${point}`}
                                style={{
                                    opacity: pop,
                                    transform: `translateX(${interpolate(pop, [0, 1], [-18, 0])}px)`,
                                    display: "flex",
                                    alignItems: "center",
                                    gap: 14,
                                    backgroundColor: "#0F172A",
                                    border: "1px solid #1E293B",
                                    borderRadius: 14,
                                    padding: "14px 18px",
                                }}
                            >
                                <span
                                    style={{
                                        width: 12,
                                        height: 12,
                                        borderRadius: "50%",
                                        backgroundColor: accentColor,
                                        flexShrink: 0,
                                    }}
                                />
                                <span
                                    style={{
                                        fontSize: 26,
                                        fontWeight: 700,
                                        color: "#E2E8F0",
                                        lineHeight: 1.3,
                                    }}
                                >
                                    {point}
                                </span>
                            </div>
                        );
                    })}
                </div>
            )}
        </div>
    );
};
