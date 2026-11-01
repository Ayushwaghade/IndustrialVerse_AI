"use client";
import { motion } from "framer-motion";
import { Machine } from "@/lib/api";

interface Props {
  machines: Machine[];
  onSelect: (m: Machine) => void;
  onOpenRegisterModal: () => void;
}

function getMachineIcon(type: string): string {
  const t = (type || "").toLowerCase();
  if (t.includes("conveyor")) return "📦";
  if (t.includes("motor")) return "⚡";
  if (t.includes("pump")) return "🔄";
  if (t.includes("turbine")) return "💨";
  if (t.includes("hydraulic") || t.includes("press")) return "⚙️";
  if (t.includes("valve")) return "🚰";
  return "🏭";
}

function formatParamName(key: string): string {
  return key
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

export default function MachineSelector({ machines, onSelect, onOpenRegisterModal }: Props) {
  return (
    <div style={{ minHeight: "calc(100vh - 70px)", padding: "40px 24px 80px" }}>
      <div style={{ maxWidth: 1240, margin: "0 auto" }}>
        {/* Header Section */}
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          style={{ marginBottom: 32 }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 16 }}>
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
                <span className="pulse p-green" style={{ width: 8, height: 8, display: "inline-block" }} />
                <p
                  style={{
                    fontFamily: "var(--f-mono)",
                    fontSize: 11,
                    fontWeight: 700,
                    letterSpacing: "0.14em",
                    color: "var(--amber)",
                    textTransform: "uppercase",
                  }}
                >
                  PHASE 1 & 2: SELECT REGISTERED MACHINE · {machines.length} UNITS CONFIGURED
                </p>
              </div>

              <h1
                style={{
                  fontFamily: "var(--font-display)",
                  fontSize: 32,
                  fontWeight: 800,
                  color: "#f8fafc",
                  letterSpacing: "-0.02em",
                  marginBottom: 8,
                }}
              >
                Industrial Machine Registry
              </h1>

              <p style={{ color: "var(--text-2)", fontSize: 14, maxWidth: 680, lineHeight: 1.6 }}>
                Select an equipment unit to upload its 24-hour log file (PDF/CSV/JSON). The engine maps sensor telemetry directly against its registered rated specifications before running AI diagnostics.
              </p>
            </div>

            {/* "+ Register New Machine" Action */}
            <button
              onClick={onOpenRegisterModal}
              className="btn btn-primary"
              style={{
                fontSize: 13,
                padding: "10px 20px",
                gap: 8,
              }}
            >
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#0a0a08" strokeWidth="2.5" strokeLinecap="round">
                <line x1="12" y1="5" x2="12" y2="19" />
                <line x1="5" y1="12" x2="19" y2="12" />
              </svg>
              + Register New Machine
            </button>
          </div>

          <div style={{ width: "100%", height: 1, background: "rgba(255,255,255,0.08)", marginTop: 24 }} />
        </motion.div>

        {/* Machine Cards Grid */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(360px, 1fr))",
            gap: 22,
          }}
        >
          {machines.map((m, i) => {
            const icon = getMachineIcon(m.machine_type);
            const params = m.rated_parameters || {};
            const paramKeys = Object.keys(params);
            const displayedParams = paramKeys.slice(0, 4);

            return (
              <motion.div
                key={m.machine_id}
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05, duration: 0.35, ease: [0.16, 1, 0.3, 1] }}
                onClick={() => onSelect(m)}
                whileHover={{ y: -4, borderColor: "var(--amber)", boxShadow: "0 10px 28px -10px rgba(245,166,35,0.25)" }}
                style={{
                  background: "var(--bg-2)",
                  border: "1px solid var(--bd-1)",
                  borderRadius: 10,
                  padding: 24,
                  cursor: "pointer",
                  transition: "all 0.22s ease",
                  position: "relative",
                  overflow: "hidden",
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                }}
              >
                <div>
                  {/* Top Bar: Unit ID & Status Pill */}
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                      <span style={{ fontSize: 20 }}>{icon}</span>
                      <span
                        style={{
                          fontFamily: "var(--f-mono)",
                          fontSize: 11,
                          color: "#94a3b8",
                          letterSpacing: "0.08em",
                          fontWeight: 600,
                        }}
                      >
                        {m.machine_id}
                      </span>
                    </div>

                    <span
                      style={{
                        fontFamily: "var(--f-mono)",
                        fontSize: 10,
                        fontWeight: 700,
                        letterSpacing: "0.08em",
                        padding: "3px 8px",
                        borderRadius: 4,
                        background: "rgba(34,197,94,0.12)",
                        color: "#22c55e",
                        border: "1px solid rgba(34,197,94,0.3)",
                        display: "flex",
                        alignItems: "center",
                        gap: 5,
                      }}
                    >
                      <span style={{ width: 5, height: 5, borderRadius: "50%", background: "#22c55e" }} />
                      {m.status?.toUpperCase() || "ACTIVE"}
                    </span>
                  </div>

                  {/* Machine Name & Type */}
                  <h3
                    style={{
                      fontFamily: "var(--font-display)",
                      fontSize: 20,
                      fontWeight: 700,
                      color: "#f8fafc",
                      marginBottom: 4,
                      lineHeight: 1.3,
                    }}
                  >
                    {m.machine_name}
                  </h3>
                  <p style={{ fontSize: 13, color: "#64748b", marginBottom: 16 }}>
                    {m.machine_type} {m.location ? `· ${m.location}` : ""}
                  </p>

                  {/* Type-Specific Operating Specs Preview */}
                  <div
                    style={{
                      background: "rgba(0,0,0,0.25)",
                      borderRadius: 8,
                      border: "1px solid rgba(255,255,255,0.06)",
                      padding: "12px 14px",
                      marginBottom: 18,
                    }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                      <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", textTransform: "uppercase", letterSpacing: "0.08em" }}>
                        Rated Parameters ({paramKeys.length})
                      </span>
                      <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--amber)" }}>
                        Custom Schema
                      </span>
                    </div>

                    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
                      {displayedParams.map((k) => {
                        const p = params[k];
                        return (
                          <div
                            key={k}
                            style={{
                              background: "rgba(255,255,255,0.02)",
                              padding: "6px 8px",
                              borderRadius: 4,
                              border: "1px solid rgba(255,255,255,0.04)",
                            }}
                          >
                            <p style={{ fontFamily: "var(--f-mono)", fontSize: 9, color: "var(--t3)", textTransform: "uppercase", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                              {formatParamName(k)}
                            </p>
                            <p style={{ fontFamily: "var(--f-mono)", fontSize: 12, fontWeight: 600, color: "#e2e8f0", marginTop: 1 }}>
                              {p.rated} {p.unit} <span style={{ fontSize: 9, color: "var(--t5)" }}>(max {p.max})</span>
                            </p>
                          </div>
                        );
                      })}
                    </div>
                    {paramKeys.length > 4 && (
                      <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", textAlign: "center", marginTop: 8 }}>
                        +{paramKeys.length - 4} more parameters registered
                      </p>
                    )}
                  </div>
                </div>

                {/* Bottom Action */}
                <div
                  style={{
                    paddingTop: 14,
                    borderTop: "1px solid rgba(255,255,255,0.08)",
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 12,
                      fontWeight: 600,
                      color: "var(--amber)",
                      display: "flex",
                      alignItems: "center",
                      gap: 6,
                    }}
                  >
                    Select Unit for Log Upload
                  </span>
                  <span
                    style={{
                      color: "var(--amber)",
                      fontSize: 15,
                      fontWeight: 700,
                      fontFamily: "var(--f-mono)",
                    }}
                  >
                    →
                  </span>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
