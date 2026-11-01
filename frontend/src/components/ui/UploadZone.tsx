"use client";
import { useCallback, useState, useRef } from "react";
import { motion } from "framer-motion";
import { Machine } from "@/lib/api";

interface Props {
  machine: Machine;
  onUpload: (f: File) => void;
  onBack: () => void;
  uploading: boolean;
  error: string;
}

function formatParamName(key: string): string {
  return key
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

export default function UploadZone({ machine, onUpload, onBack, uploading, error }: Props) {
  const [drag, setDrag] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDrag(false);
      const f = e.dataTransfer.files[0];
      if (f) onUpload(f);
    },
    [onUpload]
  );

  const handleSampleLoad = async (type: string) => {
    try {
      let url = "/sample_machine_logs.pdf";
      let filename = "sample_machine_logs.pdf";
      let mime = "application/pdf";

      if (type === "hourly") {
        url = "/sample_conveyor_hourly_log.csv";
        filename = "sample_conveyor_hourly_log.csv";
        mime = "text/csv";
      } else if (type === "conveyor_24hr" || type === "csv") {
        url = "/sample_conveyor_24hr_log.csv";
        filename = "sample_conveyor_24hr_log.csv";
        mime = "text/csv";
      } else if (type === "turbine") {
        url = "/sample_turbine_24hr_log.csv";
        filename = "sample_turbine_24hr_log.csv";
        mime = "text/csv";
      } else if (type === "pump") {
        url = "/sample_pump_24hr_log.csv";
        filename = "sample_pump_24hr_log.csv";
        mime = "text/csv";
      } else if (type === "motor") {
        url = "/sample_motor_24hr_log.csv";
        filename = "sample_motor_24hr_log.csv";
        mime = "text/csv";
      }

      const res = await fetch(url);
      const blob = await res.blob();
      const file = new File([blob], filename, { type: mime });
      onUpload(file);
    } catch (e) {
      console.error("Failed to load sample log:", e);
    }
  };

  const params = machine?.rated_parameters || {};
  const paramKeys = Object.keys(params);
  const machineTypeLower = (machine?.machine_type || "").toLowerCase();
  const isConveyor = machineTypeLower.includes("conveyor");
  const isTurbine = machineTypeLower.includes("turbine");
  const isPump = machineTypeLower.includes("pump");
  const isMotor = machineTypeLower.includes("motor");

  const isMismatchError =
    error &&
    (error.includes("Incompatible Telemetry") ||
      error.includes("Insufficient Sensor Coverage") ||
      error.includes("Low Telemetry Coverage"));

  return (
    <div style={{ minHeight: "calc(100vh - 70px)", padding: "36px 24px 80px" }}>
      <div style={{ maxWidth: 880, margin: "0 auto" }}>
        {/* Back Link & Machine Context Banner */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
          <button
            onClick={onBack}
            className="btn btn-secondary"
            style={{ fontSize: 12, padding: "6px 14px", gap: 6 }}
          >
            ← Back to Machine Registry
          </button>

          <span
            style={{
              fontFamily: "var(--f-mono)",
              fontSize: 11,
              color: "var(--amber)",
              letterSpacing: "0.1em",
              textTransform: "uppercase",
            }}
          >
            PHASE 2: SELECT LOG FILE FOR SPEC MAPPING
          </span>
        </div>

        {/* Selected Machine Identity Card */}
        <motion.div
          initial={{ opacity: 0, y: -8 }}
          animate={{ opacity: 1, y: 0 }}
          style={{
            background: "var(--bg-2)",
            border: "1px solid rgba(245,166,35,0.3)",
            borderRadius: 10,
            padding: "20px 24px",
            marginBottom: 28,
            boxShadow: "0 8px 24px rgba(0,0,0,0.4)",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 14 }}>
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
                <span className="pulse p-green" style={{ width: 6, height: 6, display: "inline-block" }} />
                <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", letterSpacing: "0.1em" }}>
                  TARGET ASSET CONFIGURED
                </span>
              </div>
              <h2 style={{ fontFamily: "var(--font-display)", fontSize: 24, fontWeight: 800, color: "#f8fafc", marginBottom: 3 }}>
                {machine.machine_name}
              </h2>
              <p style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t3)" }}>
                {machine.machine_type} · ID: <span style={{ color: "var(--amber)", fontWeight: 600 }}>{machine.machine_id}</span>
                {machine.location ? ` · ${machine.location}` : ""}
              </p>
            </div>

            <div style={{ textAlign: "right" }}>
              <span
                style={{
                  fontFamily: "var(--f-mono)",
                  fontSize: 10,
                  padding: "4px 10px",
                  borderRadius: 4,
                  background: "rgba(34,197,94,0.12)",
                  color: "#22c55e",
                  border: "1px solid rgba(34,197,94,0.3)",
                  fontWeight: 700,
                }}
              >
                {machine.status?.toUpperCase() || "ACTIVE"}
              </span>
            </div>
          </div>

          {/* Registered Parameter Badges */}
          <div style={{ marginTop: 16, paddingTop: 14, borderTop: "1px solid rgba(255,255,255,0.06)" }}>
            <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 8 }}>
              Active Rated Parameters Checked Against Log ({paramKeys.length} specs):
            </p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              {paramKeys.map((k) => {
                const p = params[k];
                return (
                  <span
                    key={k}
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 11,
                      padding: "4px 9px",
                      borderRadius: 4,
                      background: "rgba(255,255,255,0.04)",
                      border: "1px solid rgba(255,255,255,0.08)",
                      color: "#e2e8f0",
                    }}
                  >
                    <span style={{ color: "var(--t4)" }}>{formatParamName(k)}:</span> {p.rated} {p.unit}
                  </span>
                );
              })}
            </div>
          </div>
        </motion.div>

        {/* Upload Drop Zone */}
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
          <div
            onDrop={onDrop}
            onDragOver={(e) => {
              e.preventDefault();
              setDrag(true);
            }}
            onDragLeave={() => setDrag(false)}
            onClick={() => !uploading && inputRef.current?.click()}
            style={{
              background: drag ? "rgba(245,166,35,0.08)" : "var(--bg-2)",
              border: `2px dashed ${drag ? "var(--amber)" : "var(--bd-2)"}`,
              borderRadius: 10,
              padding: "48px 32px",
              textAlign: "center",
              cursor: uploading ? "wait" : "pointer",
              transition: "all 0.22s ease",
            }}
          >
            <input
              ref={inputRef}
              type="file"
              accept=".pdf,.csv,.json"
              className="hidden"
              style={{ display: "none" }}
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) onUpload(f);
              }}
            />

            {uploading ? (
              <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
                <div className="spinner" style={{ width: 32, height: 32, borderWidth: 3 }} />
                <div>
                  <p style={{ fontFamily: "var(--f-mono)", fontSize: 13, color: "var(--amber)", letterSpacing: "0.12em" }}>
                    PARSING LOG & EVALUATING SPECS
                  </p>
                  <p style={{ fontFamily: "var(--f-sans)", fontSize: 12, color: "var(--t4)", marginTop: 4 }}>
                    Extracting metrics, evaluating thresholds, and generating deviation scores...
                  </p>
                </div>
              </div>
            ) : (
              <>
                <div style={{ display: "flex", justifyContent: "center", gap: 12, marginBottom: 16 }}>
                  <span style={{ fontSize: 32 }}>📄</span>
                  <span style={{ fontSize: 32 }}>📊</span>
                  <span style={{ fontSize: 32 }}>📑</span>
                </div>

                <h3 style={{ fontFamily: "var(--font-display)", fontSize: 20, fontWeight: 700, color: "#f8fafc", marginBottom: 6 }}>
                  Drop 24-Hour Run Log for {machine.machine_name}
                </h3>
                <p style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)", letterSpacing: "0.08em", marginBottom: 20 }}>
                  SUPPORTS PDF INSPECTION REPORTS · 24-HR CSV TELEMETRY · JSON LOG EXPORTS
                </p>

                <div style={{ display: "flex", gap: 10, justifyContent: "center", flexWrap: "wrap", marginBottom: 24 }}>
                  <span className="badge b-amber">PDF Maintenance Log</span>
                  <span className="badge b-green">24-Hr Time-Series CSV</span>
                  <span className="badge b-amber">Sensor Data Logger JSON</span>
                </div>

                <p style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--amber)" }}>
                  Click to browse from local computer
                </p>
              </>
            )}
          </div>

          {/* Context-Aware Quick-Test Sample Load Buttons */}
          <div
            style={{
              marginTop: 18,
              padding: "16px 20px",
              background: "rgba(255,255,255,0.02)",
              border: "1px solid rgba(255,255,255,0.06)",
              borderRadius: 8,
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              flexWrap: "wrap",
              gap: 12,
            }}
          >
            <div>
              <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", textTransform: "uppercase", letterSpacing: "0.08em" }}>
                Need test data? Load preset log for this machine:
              </p>
            </div>
            <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
              {isConveyor && (
                <>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleSampleLoad("hourly");
                    }}
                    disabled={uploading}
                    className="btn btn-primary"
                    style={{ fontSize: 12, padding: "6px 14px", gap: 6 }}
                  >
                    ⚡ 60-Min Incident Log (CB-03)
                  </button>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleSampleLoad("conveyor_24hr");
                    }}
                    disabled={uploading}
                    className="btn btn-secondary"
                    style={{ fontSize: 12, padding: "6px 14px", gap: 6 }}
                  >
                    📊 24-Hr Conveyor CSV
                  </button>
                </>
              )}

              {isTurbine && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleSampleLoad("turbine");
                  }}
                  disabled={uploading}
                  className="btn btn-primary"
                  style={{ fontSize: 12, padding: "6px 14px", gap: 6 }}
                >
                  ⚡ 24-Hr Turbine Telemetry (ST-9000)
                </button>
              )}

              {isPump && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleSampleLoad("pump");
                  }}
                  disabled={uploading}
                  className="btn btn-primary"
                  style={{ fontSize: 12, padding: "6px 14px", gap: 6 }}
                >
                  ⚡ 24-Hr Pump Telemetry (CR-120)
                </button>
              )}

              {isMotor && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleSampleLoad("motor");
                  }}
                  disabled={uploading}
                  className="btn btn-primary"
                  style={{ fontSize: 12, padding: "6px 14px", gap: 6 }}
                >
                  ⚡ 24-Hr Motor Telemetry (M3BP)
                </button>
              )}

              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  handleSampleLoad("pdf");
                }}
                disabled={uploading}
                className="btn btn-secondary"
                style={{ fontSize: 12, padding: "6px 14px", gap: 6 }}
              >
                📄 Sample PDF Report
              </button>
            </div>
          </div>

          {/* Error Display with Industrial Mismatch Card */}
          {error && (
            <motion.div
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              style={{
                marginTop: 20,
                padding: "16px 20px",
                background: isMismatchError ? "rgba(239,68,68,0.08)" : "rgba(239,68,68,0.12)",
                border: `1px solid ${isMismatchError ? "rgba(239,68,68,0.45)" : "rgba(239,68,68,0.3)"}`,
                borderRadius: 10,
                boxShadow: isMismatchError ? "0 4px 20px rgba(239,68,68,0.15)" : undefined,
              }}
            >
              {isMismatchError ? (
                <div>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
                    <span style={{ fontSize: 16 }}>🚫</span>
                    <span
                      style={{
                        fontFamily: "var(--f-mono)",
                        fontSize: 11,
                        color: "#f87171",
                        fontWeight: 700,
                        letterSpacing: "0.1em",
                        textTransform: "uppercase",
                      }}
                    >
                      Cross-Equipment Telemetry Mismatch Detected
                    </span>
                  </div>
                  <p
                    style={{
                      fontFamily: "var(--f-sans)",
                      fontSize: 13,
                      lineHeight: 1.5,
                      color: "#fecaca",
                      marginBottom: 10,
                    }}
                  >
                    {error}
                  </p>
                  <div
                    style={{
                      padding: "8px 12px",
                      background: "rgba(0,0,0,0.3)",
                      borderRadius: 6,
                      borderLeft: "3px solid #ef4444",
                    }}
                  >
                    <p style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t3)" }}>
                      💡 <strong style={{ color: "#e2e8f0" }}>Target Asset:</strong> {machine.machine_name} ({machine.machine_type}).
                      To prevent diagnostic corruption, please ensure you upload telemetry matching this equipment's sensor specifications.
                    </p>
                  </div>
                </div>
              ) : (
                <div style={{ color: "var(--red)", fontFamily: "var(--f-mono)", fontSize: 12 }}>
                  ⚠ {error}
                </div>
              )}
            </motion.div>
          )}
        </motion.div>
      </div>
    </div>
  );
}
