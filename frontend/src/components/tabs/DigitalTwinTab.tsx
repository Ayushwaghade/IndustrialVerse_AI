"use client";
import { useState, useMemo } from "react";
import AgentPanel from "@/components/ui/AgentPanel";
import { getDigitalTwin } from "@/lib/api";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine } from "recharts";

function rc(v: string | number): string {
  if (typeof v === "number") {
    if (v > 75) return "var(--red)";
    if (v > 50) return "var(--orange)";
    if (v > 25) return "var(--amber)";
    return "var(--green)";
  }
  const s = (v || "").toLowerCase();
  if (s.includes("crit")) return "var(--red)";
  if (s.includes("high")) return "var(--orange)";
  if (s.includes("med")) return "var(--amber)";
  return "var(--green)";
}

function formatParamName(key: string): string {
  return key
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

function SL({ t }: { t: string }) {
  return <p className="slabel" style={{ marginBottom: 14 }}>{t}</p>;
}

function PB({ v, c }: { v: number; c?: string }) {
  const col = c || rc(v);
  return (
    <div className="prog" style={{ flex: 1 }}>
      <div className="prog-fill" style={{ width: `${Math.min(v, 100)}%`, background: col }} />
    </div>
  );
}

function AI({ text }: { text: string }) {
  return (
    <div
      style={{
        background: "var(--bg-2)",
        border: "1px solid var(--bd-1)",
        borderLeft: "3px solid var(--blue)",
        borderRadius: 8,
        padding: "18px 22px",
      }}
    >
      <p
        style={{
          fontFamily: "var(--f-mono)",
          fontSize: 11,
          color: "var(--blue-light)",
          letterSpacing: "0.14em",
          marginBottom: 10,
        }}
      >
        DIGITAL TWIN ANALYSIS · GEMINI 3.5 FLASH LITE
      </p>
      <p style={{ fontSize: 15, color: "var(--t2)", lineHeight: 1.75 }}>{text}</p>
    </div>
  );
}

const TT = ({ active, payload, label }: any) => {
  if (!active || !payload || !payload.length) return null;
  return (
    <div style={{ background: "var(--bg-4)", border: "1px solid var(--bd-2)", borderRadius: 6, padding: "8px 12px" }}>
      <p style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)", marginBottom: 4 }}>
        Day {label}
      </p>
      {payload.map((entry: any, i: number) => (
        <div key={i} style={{ display: "flex", justifyContent: "space-between", gap: 14, alignItems: "center" }}>
          <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: entry.color }}>
            {entry.name}:
          </span>
          <span style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t1)", fontWeight: 600 }}>
            {entry.value}
          </span>
        </div>
      ))}
    </div>
  );
};

const PALETTE = ["#f5a623", "#22C55E", "#A855F7", "#EC4899", "#F97316"];

interface P {
  sessionId: string;
  machineId: string;
  healthScore?: number;
}

export default function DigitalTwinTab({ sessionId, machineId, healthScore }: P) {
  const [days, setDays] = useState(30);
  const [key, setKey] = useState(0);
  const [selectedSecondaryParam, setSelectedSecondaryParam] = useState<string>("");

  return (
    <div style={{ padding: "30px 26px", display: "flex", flexDirection: "column", gap: 22 }}>
      {/* Simulation Controls Header */}
      <div
        style={{
          background: "var(--bg-2)",
          border: "1px solid var(--bd-1)",
          borderRadius: 8,
          padding: "18px 24px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          flexWrap: "wrap",
          gap: 20,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 24, flexWrap: "wrap" }}>
          <div>
            <p className="slabel" style={{ marginBottom: 6 }}>
              Simulation Horizon: <span style={{ color: "var(--blue-light)", fontFamily: "var(--f-mono)", fontSize: 14 }}>{days} Days</span>
            </p>
            <input
              type="range"
              min={7}
              max={90}
              value={days}
              onChange={(e) => setDays(+e.target.value)}
              style={{ width: 220, accentColor: "var(--blue)" }}
            />
          </div>

          <div style={{ borderLeft: "1px solid var(--bd-1)", paddingLeft: 18 }}>
            <span
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 10,
                color: "#22c55e",
                background: "rgba(34,197,94,0.1)",
                border: "1px solid rgba(34,197,94,0.25)",
                padding: "3px 8px",
                borderRadius: 4,
                letterSpacing: "0.08em",
                fontWeight: 700,
              }}
            >
              HYBRID ARCHITECTURE: WEIBULL PHYSICS + GEMINI 3.5 FLASH LITE
            </span>
          </div>
        </div>

        <button
          onClick={() => setKey((k) => k + 1)}
          className="btn btn-primary"
          style={{ fontSize: 13, padding: "8px 18px", gap: 7 }}
        >
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round">
            <polyline points="23 4 23 10 17 10" />
            <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" />
          </svg>
          Re-Run Simulation
        </button>
      </div>

      <AgentPanel
        key={`dt_${key}_${days}_${healthScore ?? "default"}`}
        agentType="digitaltwin"
        sessionId={sessionId}
        machineId={machineId}
        agentName="Digital Twin Physics Engine & AI Wear Analytics"
        fetchFn={() => getDigitalTwin(sessionId, machineId, days, healthScore)}
        cacheKey={`dt_${sessionId}_${machineId}_${days}_${healthScore ?? "default"}_${key}`}
      >
        {(d) => {
          const sm = d.simulation_summary || {};
          const dailySim: any[] = d.daily_simulation || [];

          // Discover available simulated parameters in daily_simulation
          const firstPoint = dailySim[0] || {};
          const nonParamKeys = new Set(["day", "health_score", "status", "event"]);
          const availableParams = Object.keys(firstPoint).filter((k) => !nonParamKeys.has(k));

          const activeParam = selectedSecondaryParam || availableParams[0] || "temperature";
          const startingHealthVal = dailySim[0]?.health_score ?? (healthScore ?? 25.0);

          return (
            <div style={{ display: "flex", flexDirection: "column", gap: 22 }}>
              {/* 5 Summary KPI Cards */}
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: 10 }}>
                {[
                  ["Initial Health (Day 0)", `${startingHealthVal}%`, rc(100 - startingHealthVal)],
                  ["Final Health (Day N)", `${sm.final_health_score ?? "—"}%`, rc(100 - (sm.final_health_score || 0))],
                  ["Failure Occurred?", sm.failure_occurred ? "YES" : "NO", sm.failure_occurred ? "var(--red)" : "var(--green)"],
                  ["Failure Day", sm.failure_day ? `Day ${sm.failure_day}` : "None in window", sm.failure_day ? "var(--orange)" : "var(--green)"],
                  ["Critical Events", sm.critical_events_count ?? 0, sm.critical_events_count > 0 ? "var(--amber)" : "var(--t4)"],
                ].map(([l, v, c]) => (
                  <div key={String(l)} className="kpi">
                    <p className="kpi-label">{l}</p>
                    <span style={{ fontFamily: "var(--f-cond)", fontSize: 24, fontWeight: 700, color: String(c) }}>
                      {v}
                    </span>
                  </div>
                ))}
              </div>

              {/* Degradation Time Series Chart */}
              {dailySim.length > 0 && (
                <div>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
                    <SL t="Physical Degradation Curves over Simulated Horizon" />

                    {/* Secondary Parameter Selector */}
                    {availableParams.length > 1 && (
                      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                        <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)" }}>
                          Overlay Sensor:
                        </span>
                        <select
                          value={activeParam}
                          onChange={(e) => setSelectedSecondaryParam(e.target.value)}
                          style={{
                            background: "var(--bg-3)",
                            border: "1px solid var(--bd-1)",
                            color: "var(--blue-light)",
                            fontFamily: "var(--f-mono)",
                            fontSize: 11,
                            padding: "4px 8px",
                            borderRadius: 4,
                          }}
                        >
                          {availableParams.map((p) => (
                            <option key={p} value={p}>
                              {formatParamName(p)}
                            </option>
                          ))}
                        </select>
                      </div>
                    )}
                  </div>

                  <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, padding: "20px 20px 10px", height: 320 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={dailySim}>
                        <XAxis
                          dataKey="day"
                          tick={{ fill: "var(--t4)", fontSize: 11, fontFamily: "var(--f-mono)" }}
                          axisLine={false}
                          tickLine={false}
                          tickFormatter={(v) => `D${v}`}
                        />
                        <YAxis
                          yAxisId="health"
                          domain={[0, 100]}
                          tick={{ fill: "var(--t4)", fontSize: 11, fontFamily: "var(--f-mono)" }}
                          axisLine={false}
                          tickLine={false}
                          tickFormatter={(v) => `${v}%`}
                        />
                        <YAxis
                          yAxisId="param"
                          orientation="right"
                          tick={{ fill: "var(--t4)", fontSize: 11, fontFamily: "var(--f-mono)" }}
                          axisLine={false}
                          tickLine={false}
                        />
                        <Tooltip content={<TT />} />
                        {sm.failure_day && (
                          <ReferenceLine
                            yAxisId="health"
                            x={sm.failure_day}
                            stroke="var(--red)"
                            strokeDasharray="4 3"
                            strokeWidth={1.5}
                            label={{
                              value: `FAILURE (Day ${sm.failure_day})`,
                              fill: "var(--red)",
                              fontSize: 11,
                              fontFamily: "var(--f-mono)",
                              position: "top",
                            }}
                          />
                        )}
                        <Line
                          yAxisId="health"
                          type="monotone"
                          dataKey="health_score"
                          stroke="#22C55E"
                          strokeWidth={2.5}
                          dot={false}
                          name="Health Score (%)"
                        />
                        {activeParam && (
                          <Line
                            yAxisId="param"
                            type="monotone"
                            dataKey={activeParam}
                            stroke="#F59E0B"
                            strokeWidth={1.8}
                            dot={false}
                            strokeDasharray="3 2"
                            name={formatParamName(activeParam)}
                          />
                        )}
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              )}

              {/* Strategic Intervention Points (NEW!) */}
              {d.intervention_points?.length > 0 && (
                <div>
                  <SL t="Strategic Preventative Intervention Points" />
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 12 }}>
                    {d.intervention_points.map((pt: any, i: number) => (
                      <div
                        key={i}
                        style={{
                          background: "var(--bg-2)",
                          border: "1px solid rgba(245,166,35,0.3)",
                          borderLeft: "3px solid var(--amber)",
                          borderRadius: 8,
                          padding: "16px 18px",
                          display: "flex",
                          flexDirection: "column",
                          gap: 8,
                        }}
                      >
                        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                          <span
                            style={{
                              fontFamily: "var(--f-mono)",
                              fontSize: 11,
                              fontWeight: 700,
                              color: "var(--amber)",
                              background: "var(--amber-dim)",
                              border: "1px solid rgba(245,166,35,0.35)",
                              padding: "2px 8px",
                              borderRadius: 4,
                            }}
                          >
                            DAY {pt.day}
                          </span>
                          <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)" }}>
                            OPTIMAL WINDOW
                          </span>
                        </div>
                        <p style={{ fontFamily: "var(--f-sans)", fontSize: 14, fontWeight: 600, color: "var(--t1)", lineHeight: 1.4 }}>
                          {pt.intervention}
                        </p>
                        {pt.impact && (
                          <p style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t3)", lineHeight: 1.45, borderTop: "1px solid rgba(255,255,255,0.04)", paddingTop: 6 }}>
                            ↳ {pt.impact}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Component Wear Breakdown */}
              {d.component_wear?.length > 0 && (
                <div>
                  <SL t="Machine-Specific Component Wear & Fatigue Analysis" />
                  <div
                    style={{
                      background: "var(--bg-2)",
                      border: "1px solid var(--bd-1)",
                      borderRadius: 8,
                      padding: "20px 24px",
                      display: "flex",
                      flexDirection: "column",
                      gap: 16,
                    }}
                  >
                    {d.component_wear.map((cw: any, i: number) => {
                      const wc = cw.wear_percentage > 75 ? "var(--red)" : cw.wear_percentage > 50 ? "var(--orange)" : "var(--amber)";
                      return (
                        <div key={i}>
                          <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 7 }}>
                            <span style={{ fontSize: 14, fontWeight: 500, color: "var(--t1)" }}>
                              {cw.component}
                            </span>
                            <div style={{ display: "flex", gap: 14 }}>
                              <span style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: wc, fontWeight: 600 }}>
                                {cw.wear_percentage}% worn
                              </span>
                              <span style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t4)" }}>
                                {cw.remaining_life_days}d left
                              </span>
                            </div>
                          </div>
                          <PB v={cw.wear_percentage} c={wc} />
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Twin Narrative */}
              {d.twin_narrative && <AI text={d.twin_narrative} />}
            </div>
          );
        }}
      </AgentPanel>
    </div>
  );
}
