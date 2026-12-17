import React from "react";
import { monoFont } from "../utils/fonts";

export const CodeTerminal: React.FC<{
    codeTitle?: string;
    codeSnippet?: string;
}> = ({ codeTitle, codeSnippet }) => {
    return (
        <div
            style={{
                backgroundColor: "#0B1120",
                border: "1px solid #1E293B",
                borderRadius: 22,
                boxShadow: "0 20px 50px rgba(0, 0, 0, 0.7)",
                overflow: "hidden",
            }}
        >
            <div
                style={{
                    backgroundColor: "#0F172A",
                    padding: "14px 24px",
                    borderBottom: "1px solid #1E293B",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                }}
            >
                <div style={{ display: "flex", gap: 9 }}>
                    <span
                        style={{
                            width: 13,
                            height: 13,
                            borderRadius: "50%",
                            backgroundColor: "#EF4444",
                        }}
                    />
                    <span
                        style={{
                            width: 13,
                            height: 13,
                            borderRadius: "50%",
                            backgroundColor: "#F59E0B",
                        }}
                    />
                    <span
                        style={{
                            width: 13,
                            height: 13,
                            borderRadius: "50%",
                            backgroundColor: "#10B981",
                        }}
                    />
                </div>
                <span style={{ color: "#94A3B8", fontSize: 22, fontFamily: monoFont }}>
                    {codeTitle || "terminal"}
                </span>
            </div>

            <pre
                style={{
                    margin: 0,
                    padding: "26px 26px",
                    fontSize: 29,
                    lineHeight: 1.5,
                    fontFamily: monoFont,
                    color: "#F1F5F9",
                    whiteSpace: "pre-wrap",
                    wordBreak: "break-word",
                }}
            >
                {codeSnippet}
            </pre>
        </div>
    );
};
