import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

const NODES = [
  { id: "log", label: "Synthetic Log", sub: "synthetic_app.log", color: "#94A3B8" },
  { id: "parser", label: "Parser", sub: "ISO-8601 + Stack Trace", color: "#38BDF8" },
  { id: "grouper", label: "60s Grouper", sub: "Same-Service / trace_id", color: "#A78BFA" },
  { id: "analyzer", label: "Rule Analyzer", sub: "Offline Deterministic", color: "#F59E0B" },
  { id: "report", label: "JSON & MD Report", sub: "Human Verification", color: "#10B981" },
];

export const AIOpsPipeline: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div
      style={{
        width: "100%",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 36,
      }}
    >
      <div
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: 12,
          padding: "10px 24px",
          borderRadius: 999,
          backgroundColor: "rgba(239, 68, 68, 0.14)",
          border: "1px solid #EF4444",
          color: "#FCA5A5",
          fontSize: 22,
          fontWeight: 700,
          letterSpacing: 1.2,
        }}
      >
        <span>READ-ONLY</span>
        <span>•</span>
        <span>OFFLINE DETERMINISTIC</span>
        <span>•</span>
        <span>ZERO AUTO-REMEDIATION</span>
      </div>

      <svg width={1660} height={280} viewBox="0 0 1660 280">
        {NODES.map((node, idx) => {
          const x = 40 + idx * 330;
          const y = 60;
          const appear = spring({
            frame: Math.max(0, frame - idx * 8),
            fps,
            config: { damping: 16, stiffness: 120 },
          });
          const opacity = interpolate(appear, [0, 1], [0, 1]);
          const translateY = interpolate(appear, [0, 1], [24, 0]);

          return (
            <g
              key={node.id}
              transform={`translate(${x}, ${y + translateY})`}
              opacity={opacity}
            >
              <rect
                width={260}
                height={150}
                rx={18}
                fill="#0F172A"
                stroke={node.color}
                strokeWidth={2.5}
              />
              <text
                x={130}
                y={64}
                textAnchor="middle"
                fill="#F8FAFC"
                fontSize={24}
                fontWeight={700}
              >
                {node.label}
              </text>
              <text
                x={130}
                y={104}
                textAnchor="middle"
                fill={node.color}
                fontSize={17}
                fontWeight={600}
              >
                {node.sub}
              </text>
              {idx < NODES.length - 1 && (
                <line
                  x1={260}
                  y1={75}
                  x2={330}
                  y2={75}
                  stroke="#38BDF8"
                  strokeWidth={3}
                  strokeDasharray="8 6"
                />
              )}
            </g>
          );
        })}
      </svg>
    </div>
  );
};
