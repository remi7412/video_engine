import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from "remotion";
import { whoosh } from "@remotion/sfx";
import { AIOpsPipeline } from "./components/AIOpsPipeline";
import { CodeTerminal } from "./components/CodeTerminal";
import { IncidentReportView } from "./components/IncidentReportView";
import { LandscapeCaptions } from "./components/LandscapeCaptions";
import { CaptionWord } from "./types";

export type LongFormScene = {
  id: string;
  title: string;
  startFrame: number;
  endFrame: number;
};

export type AIOpsLongFormProps = {
  title: string;
  audioFileName?: string;
  bgMusicFileName?: string;
  bgMusicVolume?: number;
  scenes: LongFormScene[];
  captions: CaptionWord[];
};

function computeMusicVolume(
  frame: number,
  durationInFrames: number,
  fps: number,
  baseVolume: number
): number {
  const fadeInFrames = Math.round(1.5 * fps);
  const fadeOutFrames = Math.round(2.0 * fps);
  let factor = 1;
  if (fadeInFrames > 0 && frame < fadeInFrames) {
    factor = frame / fadeInFrames;
  } else if (fadeOutFrames > 0 && frame > durationInFrames - fadeOutFrames) {
    factor = Math.max(0, (durationInFrames - frame) / fadeOutFrames);
  }
  return Math.max(0, Math.min(1, baseVolume * factor));
}

const SAMPLE_LOG = `2026-12-16T02:00:01Z INFO [api-gateway] Health check passed (latency=12ms)
2026-12-16T02:01:02Z ERROR [order-service] Database connection pool exhausted (active=50/50)
2026-12-16T02:01:05Z ERROR [order-service] Query timeout after 5000ms on orders_table
2026-12-16T02:01:09Z CRITICAL [api-gateway] Upstream order-service returned 503 Service Unavailable
2026-12-16T02:05:30Z WARN [billing-worker] Elevated response latency observed (820ms vs 120ms baseline)
THIS_IS_A_MALFORMED_LOG_LINE_WITHOUT_TIMESTAMP`;

const PARSER_SNIPPET = `LOG_PATTERN = re.compile(
    r"^(?P<ts>\\d{4}-\\d{2}-\\d{2}[T ]\\d{2}:\\d{2}:\\d{2}(?:\\.\\d+)?(?:Z|[+-]\\d{2}:\\d{2})?)\\s+"
    r"(?P<level>INFO|WARN|WARNING|ERROR|CRITICAL|FATAL|ALERT)\\s+"
    r"\\[(?P<service>[^\\]]+)\\]\\s+(?P<msg>.+)$"
)`;

const TEST_OUTPUT = `$ python -m unittest discover -s prototypes/aiops-incident-agent/tests -v
test_normal_events_only ... ok
test_clear_incident_grouping_and_evidence ... ok
test_ambiguous_incident_flags_high_uncertainty ... ok
test_malformed_logs_handled_gracefully ... ok
test_json_and_markdown_report_generation ... ok
... (12 regression tests) ... ok
Ran 17 tests — OK`;

const SceneFrame: React.FC<{
  badge: string;
  heading: string;
  children: React.ReactNode;
}> = ({ badge, heading, children }) => (
  <AbsoluteFill
    style={{
      backgroundColor: "#0B0F19",
      padding: "56px 90px 140px",
      display: "flex",
      flexDirection: "column",
      gap: 28,
      fontFamily: "Inter, sans-serif",
    }}
  >
    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
      <span
        style={{
          color: "#38BDF8",
          fontSize: 20,
          fontWeight: 700,
          letterSpacing: 1.5,
          textTransform: "uppercase",
        }}
      >
        {badge}
      </span>
      <span style={{ color: "#94A3B8", fontSize: 18 }}>Taskeen AIOps • Offline Demo</span>
    </div>
    <h1 style={{ margin: 0, color: "#F8FAFC", fontSize: 44, fontWeight: 800 }}>
      {heading}
    </h1>
    <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center" }}>
      {children}
    </div>
  </AbsoluteFill>
);

export const AIOpsLongForm: React.FC<AIOpsLongFormProps> = ({
  audioFileName = "video_01_narration.mp3",
  bgMusicFileName = "bg_music.mp3",
  bgMusicVolume = 0.06,
  scenes,
  captions,
}) => {
  const { durationInFrames, fps } = useVideoConfig();
  const getScene = (idx: number) => scenes[idx] || { startFrame: 0, endFrame: 299 };

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0F19" }}>
      {audioFileName ? (
        <Audio src={staticFile(audioFileName)} volume={1.0} />
      ) : null}
      {bgMusicFileName ? (
        <Audio
          src={staticFile(bgMusicFileName)}
          loop
          volume={(f) => computeMusicVolume(f, durationInFrames, fps, bgMusicVolume)}
        />
      ) : null}
      {scenes.slice(1).map((sc) => (
        <Sequence key={`sfx-${sc.id}`} from={sc.startFrame} durationInFrames={45}>
          <Audio src={whoosh} volume={0.2} />
        </Sequence>
      ))}
      <Sequence
        from={getScene(0).startFrame}
        durationInFrames={getScene(0).endFrame - getScene(0).startFrame + 1}
      >
        <SceneFrame badge="01 • Hook" heading="Automated Local Log Investigation">
          <div style={{ width: "100%" }}>
            <CodeTerminal codeTitle="samples/synthetic_app.log" codeSnippet={SAMPLE_LOG} />
          </div>
        </SceneFrame>
      </Sequence>

      <Sequence
        from={getScene(1).startFrame}
        durationInFrames={getScene(1).endFrame - getScene(1).startFrame + 1}
      >
        <SceneFrame badge="02 • Architecture & Safety" heading="Deterministic Pipeline (No Auto-Remediation)">
          <AIOpsPipeline />
        </SceneFrame>
      </Sequence>

      <Sequence
        from={getScene(2).startFrame}
        durationInFrames={getScene(2).endFrame - getScene(2).startFrame + 1}
      >
        <SceneFrame badge="03 • Log Parsing" heading="ISO-8601 UTC Normalization & Stack Traces">
          <div style={{ width: "100%" }}>
            <CodeTerminal codeTitle="agent.py • LOG_PATTERN" codeSnippet={PARSER_SNIPPET} />
          </div>
        </SceneFrame>
      </Sequence>

      <Sequence
        from={getScene(3).startFrame}
        durationInFrames={getScene(3).endFrame - getScene(3).startFrame + 1}
      >
        <SceneFrame badge="04 • Grouping & 60s Limit" heading="Same-Service Window & Explicit trace_id">
          <IncidentReportView />
        </SceneFrame>
      </Sequence>

      <Sequence
        from={getScene(4).startFrame}
        durationInFrames={getScene(4).endFrame - getScene(4).startFrame + 1}
      >
        <SceneFrame badge="05 • Live Terminal Demo" heading="Observed Facts vs. Inferred Causes">
          <IncidentReportView />
        </SceneFrame>
      </Sequence>

      <Sequence
        from={getScene(5).startFrame}
        durationInFrames={getScene(5).endFrame - getScene(5).startFrame + 1}
      >
        <SceneFrame badge="06 • Regression Tests" heading="17 Automated Edge-Case Tests">
          <div style={{ width: "100%" }}>
            <CodeTerminal codeTitle="unittest • test_agent.py" codeSnippet={TEST_OUTPUT} />
          </div>
        </SceneFrame>
      </Sequence>

      <Sequence
        from={getScene(6).startFrame}
        durationInFrames={getScene(6).endFrame - getScene(6).startFrame + 1}
      >
        <SceneFrame badge="07 • Honest Limits" heading="Keyword Rules ≠ LLM Reasoning">
          <div
            style={{
              padding: "36px 48px",
              borderRadius: 20,
              backgroundColor: "#0F172A",
              border: "2px solid #38BDF8",
              color: "#E2E8F0",
              fontSize: 28,
              lineHeight: 1.6,
            }}
          >
            <div>• Observed Facts are always cited by exact source line number.</div>
            <div>• Inferred Causes carry explicit Moderate or High Uncertainty.</div>
            <div>• Next Episode: Optional httpx LLM enrichment with the same guardrails.</div>
          </div>
        </SceneFrame>
      </Sequence>

      <LandscapeCaptions captions={captions} />
    </AbsoluteFill>
  );
};
