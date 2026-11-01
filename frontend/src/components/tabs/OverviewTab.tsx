"use client";
import { AnnotatedReading, Machine, DiagnosisResult } from "@/lib/api";

interface Props {
  machine: Machine;
  annotatedReadings?: Record<string, AnnotatedReading>;
  healthScore?: number;
  logText?: string;
  filename?: string;
  diagnosis?: DiagnosisResult | null;
}

function formatParamName(key: string): string {
  return key
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

function statusColor(status: string) {
  const s = (status || "").toUpperCase();
  if (s === "CRITICAL") return "#ef4444";
  if (s === "WARNING") return "#f59e0b";
  return "#22c55e";
}

export default function OverviewTab({
  machine,
  annotatedReadings = {},
  healthScore,
  logText,
  filename,
  diagnosis,
}: Props) {
  if (!machine) {
    return (
      <div style={{ padding: "60px 24px", textAlign: "center" }}>
        <p style={{ fontFamily: "var(--f-mono)", fontSize: 13, color: "var(--t3)" }}>
          NO MACHINE SELECTED.
        </p>
      </div>
    );
  }

  const hs = Math.round(healthScore ?? 75);
  const hsColor = hs < 40 ? "#ef4444" : hs < 65 ? "#f59e0b" : hs < 80 ? "#38bdf8" : "#22c55e";

  const getStatusText = (score: number) => {
    if (score < 40) return { label: "CRITICAL ALERT", color: "#ef4444", bg: "rgba(239,68,68,0.12)" };
    if (score < 65) return { label: "HIGH RISK WARNING", color: "#f59e0b", bg: "rgba(245,158,11,0.12)" };
    if (score < 80) return { label: "ATTENTION REQUIRED", color: "#38bdf8", bg: "rgba(56,189,248,0.12)" };
    return { label: "SYSTEM NOMINAL", color: "#22c55e", bg: "rgba(34,197,94,0.12)" };
  };

  const status = getStatusText(hs);
  const readingKeys = Object.keys(annotatedReadings || {});
  const ratedParams = machine.rated_parameters || {};
  const ratedKeys = Object.keys(ratedParams);

  return (
    <div style={{ padding: "24px 28px", display: "flex", flexDirection: "column", gap: 24 }}>
      {/* ── MACHINE HEADER & HEALTH STATUS ── */}
      <div
        style={{
          background: "rgba(15,23,42,0.75)",
          border: "1px solid rgba(255,255,255,0.1)",
          borderRadius: 14,
          padding: "24px 28px",
          backdropFilter: "blur(12px)",
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 20,
        }}
      >
        <div style={{ flex: 1, minWidth: 260 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
            <span
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 10,
                fontWeight: 700,
                letterSpacing: "0.12em",
                color: "var(--amber)",
                textTransform: "uppercase",
              }}
            >
              REGISTERED INDUSTRIAL ASSET TELEMETRY
            </span>
            <span style={{ color: "var(--t4)" }}>·</span>
            <span
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 10,
                padding: "2px 8px",
                borderRadius: 4,
                background: status.bg,
                color: status.color,
                fontWeight: 600,
              }}
            >
              {status.label}
            </span>
          </div>

          <h2
            style={{
              fontFamily: "var(--font-display)",
              fontSize: 28,
              fontWeight: 800,
              color: "#f8fafc",
              marginBottom: 6,
              letterSpacing: "-0.01em",
            }}
          >
            {machine.machine_name}
          </h2>

          <p style={{ fontFamily: "var(--f-mono)", fontSize: 13, color: "#94a3b8" }}>
            {machine.machine_type} · ID:{" "}
            <span style={{ color: "#e2e8f0", fontWeight: 600 }}>{machine.machine_id}</span>
            {machine.location ? ` · ${machine.location}` : ""}
            {filename ? ` · File: ${filename}` : ""}
          </p>
        </div>

        {/* Circular Health Dial */}
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
          <div style={{ textAlign: "right" }}>
            <p
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 11,
                color: "var(--t4)",
                textTransform: "uppercase",
                letterSpacing: "0.08em",
              }}
            >
              Calculated Health
            </p>
            <p style={{ fontFamily: "var(--font-display)", fontSize: 28, fontWeight: 800, color: hsColor, lineHeight: 1 }}>
              {hs}%
            </p>
            <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: status.color, marginTop: 2 }}>
              {status.label}
            </p>
          </div>

          <div style={{ position: "relative", width: 84, height: 84 }}>
            <svg viewBox="0 0 100 100" style={{ width: "100%", height: "100%", transform: "rotate(-90deg)" }}>
              <circle cx="50" cy="50" r="40" fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth="8" />
              <circle
                cx="50"
                cy="50"
                r="40"
                fill="none"
                stroke={hsColor}
                strokeWidth="8"
                strokeLinecap="round"
                strokeDasharray={`${(2 * Math.PI * 40 * Math.min(100, Math.max(0, hs))) / 100} ${2 * Math.PI * 40}`}
                style={{ filter: `drop-shadow(0 0 8px ${hsColor}80)`, transition: "stroke-dasharray 0.6s ease" }}
              />
            </svg>
            <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
              <span style={{ fontFamily: "var(--font-display)", fontSize: 18, fontWeight: 700, color: hsColor }}>
                {hs}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* ── EXECUTIVE AI DIAGNOSTIC SYNTHESIS SUMMARY (IF DIAGNOSIS RUN) ── */}
      {diagnosis && (
        <div
          style={{
            background: "var(--bg-2)",
            border: "1px solid rgba(245,166,35,0.3)",
            borderLeft: "4px solid var(--amber)",
            borderRadius: 10,
            padding: "20px 24px",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <span className="pulse p-blue" style={{ width: 6, height: 6, display: "inline-block" }} />
              <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, fontWeight: 700, color: "var(--blue-light)", letterSpacing: "0.12em" }}>
                ACTIVE AI PIPELINE DIAGNOSTIC SYNTHESIS
              </p>
            </div>
            <span
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 10,
                padding: "2px 8px",
                borderRadius: 4,
                background: (diagnosis.model_name || "").toLowerCase().includes("nemotron") ? "rgba(168,85,247,0.15)" : "var(--amber-dim)",
                color: (diagnosis.model_name || "").toLowerCase().includes("nemotron") ? "#c084fc" : "var(--amber)",
                border: (diagnosis.model_name || "").toLowerCase().includes("nemotron") ? "1px solid rgba(168,85,247,0.3)" : "1px solid rgba(245,166,35,0.3)",
                fontWeight: 700,
              }}
            >
              {diagnosis.model_name ? diagnosis.model_name.toUpperCase() : "GEMINI 3.5 FLASH LITE"}
            </span>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))", gap: 14 }}>
            <div style={{ background: "rgba(255,255,255,0.02)", padding: "12px 14px", borderRadius: 8, border: "1px solid rgba(255,255,255,0.05)" }}>
              <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", marginBottom: 4 }}>PRIMARY FAILURE MODE</p>
              <p style={{ fontSize: 14, fontWeight: 700, color: "var(--red)", lineHeight: 1.35 }}>
                {diagnosis.failure_prediction?.primary_failure_mode || "Telemetry Alert"}
              </p>
            </div>
            <div style={{ background: "rgba(255,255,255,0.02)", padding: "12px 14px", borderRadius: 8, border: "1px solid rgba(255,255,255,0.05)" }}>
              <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", marginBottom: 4 }}>IDENTIFIED ROOT CAUSE</p>
              <p style={{ fontSize: 14, fontWeight: 600, color: "var(--amber)", lineHeight: 1.35 }}>
                {diagnosis.root_cause_analysis?.primary_root_cause || "Mechanical Friction Escalation"}
              </p>
            </div>
            <div style={{ background: "rgba(255,255,255,0.02)", padding: "12px 14px", borderRadius: 8, border: "1px solid rgba(255,255,255,0.05)" }}>
              <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", marginBottom: 4 }}>MAINTENANCE URGENCY</p>
              <p style={{ fontSize: 14, fontWeight: 600, color: "var(--blue-light)", lineHeight: 1.35 }}>
                {diagnosis.maintenance_plan?.maintenance_urgency || "SCHEDULED"} ({diagnosis.maintenance_plan?.maintenance_window || "48h window"})
              </p>
            </div>
            <div style={{ background: "rgba(255,255,255,0.02)", padding: "12px 14px", borderRadius: 8, border: "1px solid rgba(255,255,255,0.05)" }}>
              <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", marginBottom: 4 }}>NET FINANCIAL SAVINGS</p>
              <p style={{ fontSize: 15, fontWeight: 800, color: "var(--green)", lineHeight: 1.35 }}>
                ${(diagnosis.cost_analysis?.cost_comparison?.savings_by_acting_now || 0).toLocaleString()} <span style={{ fontSize: 11, fontWeight: 600, color: "var(--t3)" }}>({diagnosis.cost_analysis?.roi_of_preventive_maintenance || "400%"} ROI)</span>
              </p>
            </div>
          </div>
        </div>
      )}

      {/* ── TYPE-SPECIFIC EVALUATED PARAMETERS GRID ── */}
      <div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <p
            style={{
              fontFamily: "var(--f-mono)",
              fontSize: 11,
              color: "var(--t4)",
              letterSpacing: "0.1em",
              textTransform: "uppercase",
            }}
          >
            Type-Specific Operating Parameters & Threshold Status
          </p>
          <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "#22c55e", display: "flex", alignItems: "center", gap: 5 }}>
            <span className="pulse p-green" style={{ width: 6, height: 6, display: "inline-block" }} />
            SPEC MAPPER ACTIVE
          </span>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))", gap: 14 }}>
          {readingKeys.length > 0
            ? readingKeys.map((key) => {
                const r = annotatedReadings[key];
                const c = statusColor(r.status);
                return (
                  <div
                    key={key}
                    style={{
                      background: "rgba(15,23,42,0.6)",
                      border: `1px solid ${r.status !== "NORMAL" ? c + "60" : "rgba(255,255,255,0.08)"}`,
                      borderRadius: 10,
                      padding: "16px",
                      position: "relative",
                      overflow: "hidden",
                    }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
                      <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", textTransform: "uppercase" }}>
                        {formatParamName(key)}
                      </p>
                      <span
                        style={{
                          fontFamily: "var(--f-mono)",
                          fontSize: 9,
                          fontWeight: 700,
                          padding: "2px 6px",
                          borderRadius: 3,
                          background: `${c}18`,
                          color: c,
                          border: `1px solid ${c}40`,
                        }}
                      >
                        {r.status}
                      </span>
                    </div>

                    <div style={{ display: "flex", alignItems: "baseline", gap: 6, marginBottom: 4 }}>
                      <span style={{ fontFamily: "var(--font-display)", fontSize: 22, fontWeight: 700, color: c }}>
                        {typeof r.value === "number" ? r.value.toFixed(1) : r.value}
                      </span>
                      <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)" }}>{r.unit}</span>
                    </div>

                    <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)" }}>
                      Rated: {r.rated} {r.unit} (Limit: {r.min} ~ {r.max})
                    </p>

                    {(r.deviation || r.summary) && (
                      <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: c, marginTop: 6, lineHeight: 1.3 }}>
                        {r.deviation || r.summary}
                      </p>
                    )}
                  </div>
                );
              })
            : ratedKeys.map((key) => {
                const p = ratedParams[key];
                return (
                  <div
                    key={key}
                    style={{
                      background: "rgba(15,23,42,0.6)",
                      border: "1px solid rgba(255,255,255,0.08)",
                      borderRadius: 10,
                      padding: "16px",
                    }}
                  >
                    <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", textTransform: "uppercase", marginBottom: 6 }}>
                      {formatParamName(key)}
                    </p>
                    <div style={{ display: "flex", alignItems: "baseline", gap: 6, marginBottom: 4 }}>
                      <span style={{ fontFamily: "var(--font-display)", fontSize: 22, fontWeight: 700, color: "#f8fafc" }}>
                        {p.rated}
                      </span>
                      <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)" }}>{p.unit}</span>
                    </div>
                    <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)" }}>
                      Safe Limit: {p.min} ~ {p.max} {p.unit}
                    </p>
                  </div>
                );
              })}
        </div>
      </div>

      {/* ── 5 CORE INDUSTRIAL AI PIPELINE SUMMARY ── */}
      <div
        style={{
          background: "rgba(15,23,42,0.5)",
          border: "1px solid rgba(56,189,248,0.2)",
          borderRadius: 14,
          padding: "24px",
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
          <div>
            <p
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 10,
                fontWeight: 700,
                color: "var(--amber)",
                letterSpacing: "0.12em",
                textTransform: "uppercase",
              }}
            >
              SEQUENTIAL 4-STAGE PIPELINE & AGENTS
            </p>
            <h3 style={{ fontFamily: "var(--font-display)", fontSize: 18, fontWeight: 700, color: "#f8fafc", marginTop: 2 }}>
              Active Intelligence Agents
            </h3>
          </div>
          <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)" }}>
            Select any tab above to inspect full diagnostic telemetry
          </span>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 14 }}>
          {[
            {
              id: "1",
              name: "Failure Risk Prediction",
              tabs: "Tab: Failure Prediction",
              icon: "▲",
              color: "#ef4444",
              desc: "Predicts failure probability %, estimated days to failure, and component risk breakdown.",
            },
            {
              id: "2",
              name: "Root Cause Analysis",
              tabs: "Tab: Root Cause Analysis",
              icon: "◉",
              color: "#f59e0b",
              desc: "Identifies mechanical failure origin, contributing factors, and causal sequence.",
            },
            {
              id: "3",
              name: "Maintenance Planning",
              tabs: "Tab: Maintenance Plan",
              icon: "⊕",
              color: "#38bdf8",
              desc: "Prescribes corrective tasks, required skills, planned downtime, and safety precautions.",
            },
            {
              id: "4",
              name: "Cost Modeling & ROI",
              tabs: "Tab: Cost Planning",
              icon: "◈",
              color: "#22c55e",
              desc: "Calculates Immediate Repair vs. Failure Replacement cost and preventive ROI %.",
            },
            {
              id: "5",
              name: "Digital Twin & 3D Kinematics",
              tabs: "Tabs: Digital Twin · 3D View",
              icon: "⬡",
              color: "#a855f7",
              desc: "Dynamic wear degradation simulation and interactive WebGL 3D mechanical model.",
            },
          ].map((agent) => (
            <div
              key={agent.id}
              style={{
                background: "rgba(255,255,255,0.02)",
                border: "1px solid rgba(255,255,255,0.07)",
                borderRadius: 10,
                padding: "16px",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
              }}
            >
              <div>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 10 }}>
                  <span style={{ fontSize: 16, color: agent.color }}>{agent.icon}</span>
                  <span
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 9,
                      color: agent.color,
                      background: `${agent.color}15`,
                      border: `1px solid ${agent.color}30`,
                      padding: "2px 6px",
                      borderRadius: 4,
                      fontWeight: 700,
                    }}
                  >
                    READY
                  </span>
                </div>
                <h4 style={{ fontFamily: "var(--font-display)", fontSize: 14, fontWeight: 700, color: "#f8fafc", marginBottom: 4 }}>
                  {agent.name}
                </h4>
                <p style={{ fontSize: 12, color: "#94a3b8", lineHeight: 1.5, marginBottom: 10 }}>{agent.desc}</p>
              </div>
              <p
                style={{
                  fontFamily: "var(--f-mono)",
                  fontSize: 10,
                  color: "var(--t4)",
                  borderTop: "1px solid rgba(255,255,255,0.06)",
                  paddingTop: 8,
                }}
              >
                {agent.tabs}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* ── RAW LOG PREVIEW ── */}
      {logText && (
        <div
          style={{
            background: "rgba(10,14,24,0.6)",
            border: "1px solid rgba(255,255,255,0.06)",
            borderRadius: 10,
            padding: "18px 22px",
          }}
        >
          <p
            style={{
              fontFamily: "var(--f-mono)",
              fontSize: 10,
              color: "var(--t4)",
              textTransform: "uppercase",
              letterSpacing: "0.1em",
              marginBottom: 8,
            }}
          >
            Extracted Log Excerpt
          </p>
          <pre
            style={{
              fontFamily: "var(--f-mono)",
              fontSize: 11,
              color: "#94a3b8",
              whiteSpace: "pre-wrap",
              lineHeight: 1.6,
              maxHeight: 160,
              overflowY: "auto",
            }}
          >
            {logText}
          </pre>
        </div>
      )}
    </div>
  );
}
