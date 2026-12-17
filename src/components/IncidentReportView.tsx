import React from "react";

type IncidentCardData = {
  id: string;
  service: string;
  severity: "ERROR" | "CRITICAL" | "WARN";
  status: string;
  lines: string;
  uncertainty: string;
  summary: string;
  accent: string;
};

const INCIDENTS: IncidentCardData[] = [
  {
    id: "INC-001",
    service: "order-service",
    severity: "ERROR",
    status: "confirmed_incident",
    lines: "Lines 3, 4",
    uncertainty: "MODERATE UNCERTAINTY",
    summary: "Database connection pool exhausted + Query timeout after 5000ms",
    accent: "#EF4444",
  },
  {
    id: "INC-002",
    service: "api-gateway",
    severity: "CRITICAL",
    status: "confirmed_incident",
    lines: "Line 5",
    uncertainty: "MODERATE UNCERTAINTY",
    summary: "Upstream order-service returned 503 (kept separate: no trace_id)",
    accent: "#F97316",
  },
  {
    id: "INC-003",
    service: "billing-worker",
    severity: "WARN",
    status: "ambiguous_anomaly",
    lines: "Line 6",
    uncertainty: "HIGH UNCERTAINTY",
    summary: "Elevated response latency observed (820ms vs 120ms baseline)",
    accent: "#F59E0B",
  },
];

export const IncidentReportView: React.FC = () => {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: 20,
        width: "100%",
      }}
    >
      {INCIDENTS.map((inc) => (
        <div
          key={inc.id}
          style={{
            backgroundColor: "#0F172A",
            border: `2px solid ${inc.accent}`,
            borderRadius: 16,
            padding: "20px 26px",
            display: "flex",
            flexDirection: "column",
            gap: 8,
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <span style={{ color: "#F8FAFC", fontSize: 26, fontWeight: 700 }}>
              {inc.id} • {inc.service}
            </span>
            <span
              style={{
                color: inc.accent,
                fontSize: 18,
                fontWeight: 700,
                padding: "4px 12px",
                borderRadius: 8,
                backgroundColor: "rgba(15, 23, 42, 0.9)",
                border: `1px solid ${inc.accent}`,
              }}
            >
              {inc.severity} • {inc.uncertainty}
            </span>
          </div>
          <div style={{ color: "#CBD5E1", fontSize: 22 }}>{inc.summary}</div>
          <div style={{ color: "#94A3B8", fontSize: 18 }}>
            Status: {inc.status} | Evidence: {inc.lines}
          </div>
        </div>
      ))}
    </div>
  );
};
