"use client";
import { useState } from "react";
import { motion } from "framer-motion";
import { AnnotatedReading } from "@/lib/api";

interface Props {
  machineName: string;
  machineType: string;
  machineId: string;
  filename: string;
  calculatedHealthScore: number;
  readings: Record<string, AnnotatedReading>;
  onRunDiagnosis: (provider: "gemini" | "nvidia") => void;
  isDiagnosing: boolean;
}

function statusColor(status: string) {
  const s = (status || "").toUpperCase();
  if (s === "CRITICAL") return "#ef4444";
  if (s === "WARNING") return "#f59e0b";
  return "#22c55e";
}

function formatParamName(key: string): string {
  return key
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

export default function SpecEvaluationTable({
  machineName,
  machineType,
  machineId,
  filename,
  calculatedHealthScore,
  readings,
  onRunDiagnosis,
  isDiagnosing,
}: Props) {
  const [selectedProvider, setSelectedProvider] = useState<"gemini" | "nvidia">("gemini");
  const readingKeys = Object.keys(readings || {});

  const criticalCount = readingKeys.filter((k) => readings[k].status === "CRITICAL").length;
  const warningCount = readingKeys.filter((k) => readings[k].status === "WARNING").length;
  const normalCount = readingKeys.filter((k) => readings[k].status === "NORMAL").length;

  const hs = Math.round(calculatedHealthScore);
  const hsColor = hs < 40 ? "#ef4444" : hs < 65 ? "#f59e0b" : hs < 80 ? "#38bdf8" : "#22c55e";

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      style={{
        background: "var(--bg-2)",
        border: "1px solid var(--bd-1)",
        borderRadius: 10,
        padding: "24px 28px",
        boxShadow: "0 12px 30px rgba(0,0,0,0.5)",
        display: "flex",
        flexDirection: "column",
        gap: 20,
      }}
    >
      {/* Top Banner: Machine info & Health Score */}
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "space-between",
          alignItems: "center",
          gap: 16,
          paddingBottom: 16,
          borderBottom: "1px solid rgba(255,255,255,0.08)",
        }}
      >
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
            <span className="pulse p-green" style={{ width: 7, height: 7, display: "inline-block" }} />
            <span
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 10,
                color: "var(--amber)",
                letterSpacing: "0.12em",
                fontWeight: 700,
                textTransform: "uppercase",
              }}
            >
              LOG PARSED & EVALUATED AGAINST RATED SPECS
            </span>
          </div>
          <h2
            style={{
              fontFamily: "var(--font-display)",
              fontSize: 22,
              fontWeight: 800,
              color: "#f8fafc",
              marginBottom: 4,
            }}
          >
            {machineName}
          </h2>
          <p style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t4)" }}>
            {machineType} · ID: {machineId} · File: <span style={{ color: "var(--t2)" }}>{filename}</span>
          </p>
        </div>

        {/* Health Score & Counts */}
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
          <div style={{ textAlign: "right" }}>
            <p
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 10,
                color: "var(--t4)",
                letterSpacing: "0.08em",
                textTransform: "uppercase",
              }}
            >
              Calculated Health Score
            </p>
            <p style={{ fontFamily: "var(--font-display)", fontSize: 28, fontWeight: 800, color: hsColor, lineHeight: 1 }}>
              {hs}
              <span style={{ fontSize: 16, color: "var(--t4)" }}>/100</span>
            </p>
            <div style={{ display: "flex", gap: 6, marginTop: 4, justifyContent: "flex-end" }}>
              {criticalCount > 0 && (
                <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "#ef4444", background: "rgba(239,68,68,0.15)", padding: "1px 6px", borderRadius: 3 }}>
                  {criticalCount} Critical
                </span>
              )}
              {warningCount > 0 && (
                <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "#f59e0b", background: "rgba(245,158,11,0.15)", padding: "1px 6px", borderRadius: 3 }}>
                  {warningCount} Warning
                </span>
              )}
              <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "#22c55e", background: "rgba(34,197,94,0.15)", padding: "1px 6px", borderRadius: 3 }}>
                {normalCount} Normal
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Spec Comparison Table */}
      <div>
        <p style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t3)", textTransform: "uppercase", letterSpacing: "0.08em", marginBottom: 10 }}>
          Sensor Telemetry vs. Rated Equipment Specifications
        </p>

        <div
          style={{
            background: "rgba(0,0,0,0.3)",
            border: "1px solid rgba(255,255,255,0.06)",
            borderRadius: 8,
            overflow: "hidden",
          }}
        >
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1.8fr 1.2fr 1.2fr 1.4fr 1fr 2.4fr",
              gap: 8,
              padding: "10px 14px",
              background: "rgba(255,255,255,0.03)",
              borderBottom: "1px solid rgba(255,255,255,0.08)",
              fontFamily: "var(--f-mono)",
              fontSize: 10,
              color: "var(--t4)",
              letterSpacing: "0.08em",
              textTransform: "uppercase",
            }}
          >
            <span>Parameter</span>
            <span>Measured Reading</span>
            <span>Rated Target</span>
            <span>Safe Operating Limits</span>
            <span>Status</span>
            <span>Deviation Analysis</span>
          </div>

          <div style={{ display: "flex", flexDirection: "column" }}>
            {readingKeys.map((key) => {
              const r = readings[key];
              const c = statusColor(r.status);

              return (
                <div
                  key={key}
                  style={{
                    display: "grid",
                    gridTemplateColumns: "1.8fr 1.2fr 1.2fr 1.4fr 1fr 2.4fr",
                    gap: 8,
                    padding: "11px 14px",
                    alignItems: "center",
                    borderBottom: "1px solid rgba(255,255,255,0.04)",
                  }}
                >
                  <span style={{ fontFamily: "var(--f-sans)", fontSize: 13, fontWeight: 600, color: "#f8fafc" }}>
                    {formatParamName(key)}
                  </span>

                  <span style={{ fontFamily: "var(--f-mono)", fontSize: 13, fontWeight: 700, color: c }}>
                    {typeof r.value === "number" ? r.value.toFixed(1) : r.value} {r.unit}
                  </span>

                  <span style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t3)" }}>
                    {r.rated} {r.unit}
                  </span>

                  <span style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t4)" }}>
                    [{r.min} ~ {r.max}] {r.unit}
                  </span>

                  <div>
                    <span
                      style={{
                        fontFamily: "var(--f-mono)",
                        fontSize: 10,
                        fontWeight: 700,
                        padding: "3px 8px",
                        borderRadius: 4,
                        background: `${c}18`,
                        color: c,
                        border: `1px solid ${c}40`,
                        display: "inline-block",
                      }}
                    >
                      {r.status}
                    </span>
                  </div>

                  <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t3)", lineHeight: 1.4 }}>
                    {r.deviation || r.summary || "Operating within rated limits"}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Model Selection & Action CTA: Run AI Diagnostics Pipeline */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          gap: 16,
          background: "rgba(15,23,42,0.6)",
          border: "1px solid rgba(255,255,255,0.08)",
          borderRadius: 12,
          padding: "20px 22px",
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
          <div>
            <h4 style={{ fontFamily: "var(--font-display)", fontSize: 15, fontWeight: 700, color: "#f8fafc", marginBottom: 3 }}>
              Select AI Diagnostic Engine
            </h4>
            <p style={{ fontFamily: "var(--f-sans)", fontSize: 12, color: "var(--t3)" }}>
              Choose your diagnostic model for the 4-stage sequential agent pipeline.
            </p>
          </div>
          <span
            style={{
              fontFamily: "var(--f-mono)",
              fontSize: 10,
              color: selectedProvider === "nvidia" ? "#a855f7" : "#38bdf8",
              background: selectedProvider === "nvidia" ? "rgba(168,85,247,0.12)" : "rgba(56,189,248,0.12)",
              border: `1px solid ${selectedProvider === "nvidia" ? "rgba(168,85,247,0.3)" : "rgba(56,189,248,0.3)"}`,
              padding: "3px 10px",
              borderRadius: 20,
              fontWeight: 700,
              textTransform: "uppercase",
              letterSpacing: "0.06em",
            }}
          >
            ACTIVE: {selectedProvider === "nvidia" ? "NVIDIA NEMOTRON 3.5 LIGHTNING" : "GOOGLE GEMINI 3.5 FLASH LITE"}
          </span>
        </div>

        {/* Model Selector Cards */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: 12 }}>
          {/* Option 1: Gemini */}
          <div
            onClick={() => !isDiagnosing && setSelectedProvider("gemini")}
            style={{
              cursor: isDiagnosing ? "not-allowed" : "pointer",
              borderRadius: 8,
              padding: "14px 16px",
              border: selectedProvider === "gemini" ? "1.5px solid var(--amber)" : "1px solid var(--bd-1)",
              background: selectedProvider === "gemini" ? "rgba(245,166,35,0.1)" : "rgba(255,255,255,0.02)",
              transition: "all 0.18s ease",
              position: "relative",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 6 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <span style={{ fontSize: 16 }}>⚡</span>
                <span style={{ fontFamily: "var(--font-display)", fontSize: 14, fontWeight: 700, color: "#f8fafc" }}>
                  Google Gemini 3.5 Flash Lite
                </span>
              </div>
              <span
                style={{
                  fontFamily: "var(--f-mono)",
                  fontSize: 10,
                  color: "#22c55e",
                  background: "rgba(34,197,94,0.12)",
                  padding: "1px 6px",
                  borderRadius: 4,
                  fontWeight: 600,
                }}
              >
                FAST (~1s)
              </span>
            </div>
            <p style={{ fontFamily: "var(--f-sans)", fontSize: 11, color: "var(--t3)", lineHeight: 1.45, margin: 0 }}>
              Ultra-responsive, instant turnaround, high quota tier. Recommended for fast telemetry scanning.
            </p>
          </div>

          {/* Option 2: NVIDIA Nemotron */}
          <div
            onClick={() => !isDiagnosing && setSelectedProvider("nvidia")}
            style={{
              cursor: isDiagnosing ? "not-allowed" : "pointer",
              borderRadius: 8,
              padding: "14px 16px",
              border: selectedProvider === "nvidia" ? "1.5px solid var(--amber)" : "1px solid var(--bd-1)",
              background: selectedProvider === "nvidia" ? "rgba(245,166,35,0.1)" : "rgba(255,255,255,0.02)",
              transition: "all 0.18s ease",
              position: "relative",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 6 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <span style={{ fontSize: 16 }}>🧠</span>
                <span style={{ fontFamily: "var(--font-display)", fontSize: 14, fontWeight: 700, color: "#f8fafc" }}>
                  NVIDIA Nemotron 3.5 Lightning
                </span>
              </div>
              <span
                style={{
                  fontFamily: "var(--f-mono)",
                  fontSize: 10,
                  color: "var(--amber)",
                  background: "var(--amber-dim)",
                  padding: "1px 6px",
                  borderRadius: 4,
                  fontWeight: 600,
                  border: "1px solid rgba(245,166,35,0.3)",
                }}
              >
                DEEP REASONING
              </span>
            </div>
            <p style={{ fontFamily: "var(--f-sans)", fontSize: 11, color: "var(--t3)", lineHeight: 1.45, margin: 0 }}>
              NVIDIA NIM hosted · Internal chain-of-thought analysis for complex physical degradation & friction patterns.
            </p>
          </div>
        </div>

        {/* Action Button */}
        <div style={{ display: "flex", justifyContent: "flex-end", alignItems: "center", paddingTop: 6 }}>
          <button
            onClick={() => onRunDiagnosis(selectedProvider)}
            disabled={isDiagnosing}
            className="btn btn-primary"
            style={{
              fontSize: 13,
              padding: "11px 28px",
              gap: 10,
              cursor: isDiagnosing ? "wait" : "pointer",
            }}
          >
            {isDiagnosing ? (
              <>
                <div className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} />
                Running Pipeline via {selectedProvider === "nvidia" ? "NVIDIA Nemotron 3.5" : "Gemini 3.5"}...
              </>
            ) : (
              <>
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#0a0a08" strokeWidth="2.5" strokeLinecap="round">
                  <polygon points="5 3 19 12 5 21 5 3" />
                </svg>
                Run AI Diagnostic Pipeline ({selectedProvider === "nvidia" ? "Nemotron 3.5" : "Gemini 3.5"})
              </>
            )}
          </button>
        </div>
      </div>
    </motion.div>
  );
}
