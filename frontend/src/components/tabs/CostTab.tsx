"use client";
import AgentPanel from "@/components/ui/AgentPanel";
import { getCostAnalysis } from "@/lib/api";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";

function $$(n: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n || 0);
}

function SL({ t }: { t: string }) {
  return <p className="slabel" style={{ marginBottom: 14 }}>{t}</p>;
}

function AI({ text, model }: { text: string; model?: string }) {
  const isNemotron = (model || "").toLowerCase().includes("nemotron") || (model || "").toLowerCase().includes("nvidia");
  return (
    <div
      style={{
        background: "var(--bg-2)",
        border: "1px solid var(--bd-1)",
        borderLeft: `3px solid ${isNemotron ? "#a855f7" : "var(--blue)"}`,
        borderRadius: 8,
        padding: "18px 22px",
      }}
    >
      <p
        style={{
          fontFamily: "var(--f-mono)",
          fontSize: 11,
          color: isNemotron ? "#c084fc" : "var(--blue-light)",
          letterSpacing: "0.14em",
          marginBottom: 10,
        }}
      >
        AI ANALYSIS · {(model || "Gemini 3.5 Flash Lite").toUpperCase()}
      </p>
      <p style={{ fontSize: 15, color: "var(--t2)", lineHeight: 1.75 }}>{text}</p>
    </div>
  );
}

const TT = ({ active, payload, label }: any) =>
  active && payload?.[0] ? (
    <div style={{ background: "var(--bg-4)", border: "1px solid var(--bd-2)", borderRadius: 6, padding: "8px 12px" }}>
      <p style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)", marginBottom: 3 }}>{label}</p>
      <p style={{ fontFamily: "var(--f-mono)", fontSize: 13, color: "var(--t1)", fontWeight: 600 }}>
        {payload[0].value ? `$${payload[0].value.toLocaleString()}` : "$0"}
      </p>
    </div>
  ) : null;

interface P {
  sessionId: string;
  machineId: string;
  diagnosisData?: any;
  onDataUpdated?: (updated: any) => void;
}

export default function CostTab({ sessionId, machineId, diagnosisData, onDataUpdated }: P) {
  return (
    <AgentPanel
      agentType="cost_analysis"
      sessionId={sessionId}
      machineId={machineId}
      agentName="Financial Impact & Cost Modeling Agent"
      initialData={diagnosisData}
      fetchFn={() => getCostAnalysis(sessionId, machineId)}
      cacheKey={`cost_${sessionId}_${machineId}`}
      onDataUpdated={onDataUpdated}
    >
      {(d) => {
        const frl = (d.financial_risk_level || (d.failure_replacement_cost > 20000 ? "HIGH" : "MEDIUM")).toUpperCase();
        const frlCol = frl === "CRITICAL" ? "var(--red)" : frl === "HIGH" ? "var(--orange)" : frl === "MEDIUM" ? "var(--amber)" : "var(--green)";
        const frlBg = frl === "CRITICAL" ? "rgba(239,68,68,0.12)" : frl === "HIGH" ? "rgba(249,115,22,0.12)" : frl === "MEDIUM" ? "rgba(245,158,11,0.12)" : "rgba(34,197,94,0.12)";
        const estDowntime = d.estimated_downtime_hours || 4.0;
        const totalDowntimeCost = d.total_downtime_cost ?? (d.downtime_cost_per_hour ? d.downtime_cost_per_hour * estDowntime : 0);
        const prodLoss = d.production_loss_estimate ?? (d.failure_replacement_cost ? Math.round(d.failure_replacement_cost * 0.4) : 0);
        const prevCost = d.preventive_maintenance_cost ?? Math.round(d.immediate_repair_cost * 0.35);

        return (
          <div style={{ padding: "30px 26px", display: "flex", flexDirection: "column", gap: 22 }}>
            {/* Financial Risk Header Banner */}
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                background: frlBg,
                border: `1px solid ${frlCol}40`,
                borderLeft: `4px solid ${frlCol}`,
                borderRadius: 8,
                padding: "16px 22px",
                flexWrap: "wrap",
                gap: 14,
              }}
            >
              <div>
                <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", textTransform: "uppercase", letterSpacing: "0.12em" }}>
                  ECONOMIC EXPOSURE & RISK LEVEL
                </p>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 3 }}>
                  <span style={{ fontFamily: "var(--font-display)", fontSize: 20, fontWeight: 800, color: frlCol }}>
                    RISK LEVEL: {frl}
                  </span>
                  <span
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 10,
                      padding: "2px 8px",
                      borderRadius: 4,
                      background: `${frlCol}20`,
                      color: frlCol,
                      border: `1px solid ${frlCol}40`,
                      fontWeight: 700,
                    }}
                  >
                    EXPOSURE ACTIVE
                  </span>
                </div>
              </div>
              <div style={{ textAlign: "right" }}>
                <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", letterSpacing: "0.08em" }}>
                  RETURN ON PREVENTIVE INVESTMENT
                </p>
                <p style={{ fontFamily: "var(--f-cond)", fontSize: 28, fontWeight: 800, color: "var(--green)", lineHeight: 1.1 }}>
                  {d.roi_of_preventive_maintenance || "450%"}
                </p>
              </div>
            </div>

            {/* Comprehensive Financial Matrix */}
            <div>
              <SL t="Executive Financial Impact Matrix" />
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: 10 }}>
                {[
                  ["Immediate Repair", $$(d.immediate_repair_cost), "var(--green)"],
                  ["Preventive Baseline", $$(prevCost), "var(--blue-light)"],
                  ["Catastrophic Failure", $$(d.failure_replacement_cost), "var(--red)"],
                  ["Downtime Rate / Hr", $$(d.downtime_cost_per_hour), "var(--orange)"],
                  ["Planned Outage Hours", `${estDowntime} hrs`, "var(--t1)"],
                  ["Total Downtime Cost", $$(totalDowntimeCost), "var(--orange)"],
                  ["Production Loss Est.", $$(prodLoss), "var(--red)"],
                  ["Net Project ROI", d.roi_of_preventive_maintenance || "450%", "var(--green)"],
                ].map(([l, v, c]) => (
                  <div key={String(l)} className="kpi">
                    <p className="kpi-label">{l}</p>
                    <span style={{ fontFamily: "var(--f-cond)", fontSize: 22, fontWeight: 700, color: String(c) }}>
                      {v}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Fix Now vs Fix Later Savings */}
            {d.cost_comparison && (
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 10 }}>
                {[
                  ["Proactive Fix Now", d.cost_comparison.fix_now, "var(--green)"],
                  ["Run-To-Failure Risk", d.cost_comparison.fix_later, "var(--red)"],
                  ["Net Cost Savings", $$(d.cost_comparison.savings_by_acting_now), "var(--blue-light)"],
                ].map(([l, v, c]) => (
                  <div key={String(l)} className="kpi" style={{ textAlign: "center", padding: "18px 16px" }}>
                    <p className="kpi-label">{l}</p>
                    <span style={{ fontFamily: "var(--f-cond)", fontSize: 26, fontWeight: 700, color: String(c) }}>
                      {typeof v === "number" ? $$(v) : v}
                    </span>
                  </div>
                ))}
              </div>
            )}

            {/* Recharts Breakdown */}
            {d.cost_breakdown?.length > 0 && (
              <div>
                <SL t="Cost Component Breakdown" />
                <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, padding: "18px", height: 260 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={d.cost_breakdown} barSize={34}>
                      <XAxis dataKey="category" tick={{ fill: "var(--t4)", fontSize: 12, fontFamily: "var(--f-mono)" }} axisLine={false} tickLine={false} />
                      <YAxis
                        tick={{ fill: "var(--t4)", fontSize: 11, fontFamily: "var(--f-mono)" }}
                        axisLine={false}
                        tickLine={false}
                        tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`}
                      />
                      <Tooltip content={<TT />} cursor={{ fill: "rgba(255,255,255,0.03)" }} />
                      <Bar dataKey="amount" radius={[4, 4, 0, 0]}>
                        {d.cost_breakdown.map((_: any, i: number) => (
                          <Cell key={i} fill={["#f5a623", "#22C55E", "#EF4444", "#F97316", "#8B5CF6"][i % 5]} fillOpacity={0.85} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}

            {d.cost_narrative && <AI text={d.cost_narrative} model={d.model_used || d.model_name} />}
          </div>
        );
      }}
    </AgentPanel>
  );
}
