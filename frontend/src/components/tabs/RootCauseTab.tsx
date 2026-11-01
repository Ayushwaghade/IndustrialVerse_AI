"use client";
import AgentPanel from "@/components/ui/AgentPanel";
import { getRootCause } from "@/lib/api";

function bc(l: string): string {
  const s = (l || "").toLowerCase();
  if (s.includes("crit")) return "b-red";
  if (s.includes("high")) return "b-orange";
  if (s.includes("med")) return "b-amber";
  return "b-green";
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

interface P {
  sessionId: string;
  machineId: string;
  diagnosisData?: any;
  onDataUpdated?: (updated: any) => void;
}

export default function RootCauseTab({ sessionId, machineId, diagnosisData, onDataUpdated }: P) {
  return (
    <AgentPanel
      agentType="root_cause_analysis"
      sessionId={sessionId}
      machineId={machineId}
      agentName="Root Cause Analysis Agent"
      initialData={diagnosisData}
      fetchFn={() => getRootCause(sessionId, machineId)}
      cacheKey={`rca_${sessionId}_${machineId}`}
      onDataUpdated={onDataUpdated}
    >
      {(d) => (
        <div style={{ padding: "30px 26px", display: "flex", flexDirection: "column", gap: 22 }}>
          {/* Root cause primary banner */}
          <div
            style={{
              background: "var(--bg-2)",
              border: "1px solid rgba(239,68,68,0.22)",
              borderLeft: "4px solid var(--red)",
              borderRadius: 8,
              padding: "22px 26px",
            }}
          >
            <SL t="Root Cause Identified" />
            <h3
              style={{
                fontFamily: "var(--f-sans)",
                fontSize: 19,
                fontWeight: 600,
                color: "var(--t1)",
                marginBottom: 10,
                lineHeight: 1.35,
              }}
            >
              {d.primary_root_cause}
            </h3>
            <span className={`badge ${bc(d.cause_category || "")}`}>
              {(d.cause_category || "General Mechanical").toUpperCase()}
            </span>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
            {/* Contributing factors */}
            {d.contributing_factors?.length > 0 && (
              <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, padding: "18px 22px" }}>
                <SL t="Contributing Factors" />
                {d.contributing_factors.map((f: any, i: number) => {
                  const impact = (f.impact || "MEDIUM").toUpperCase();
                  const ic = impact === "HIGH" ? "var(--red)" : impact === "MEDIUM" ? "var(--amber)" : "var(--green)";
                  return (
                    <div key={i} style={{ paddingBottom: 13, borderBottom: "1px solid rgba(255,255,255,0.04)", marginBottom: 13 }}>
                      <div style={{ display: "flex", gap: 9, alignItems: "center", marginBottom: 4 }}>
                        <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, fontWeight: 600, color: ic, letterSpacing: "0.1em" }}>
                          {impact}
                        </span>
                        <span style={{ fontSize: 15, fontWeight: 500, color: "var(--t1)" }}>{f.factor}</span>
                      </div>
                      <p style={{ fontSize: 13, color: "var(--t4)", lineHeight: 1.5 }}>{f.description}</p>
                    </div>
                  );
                })}
              </div>
            )}

            {/* Causal Chain */}
            {d.causal_chain?.length > 0 && (
              <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, padding: "18px 22px" }}>
                <SL t="Causal Sequence Chain" />
                {d.causal_chain.map((c: any, i: number) => (
                  <div key={i} style={{ display: "flex", gap: 12, alignItems: "flex-start" }}>
                    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", flexShrink: 0 }}>
                      <div
                        style={{
                          width: 26,
                          height: 26,
                          background: "var(--amber-dim)",
                          border: "1px solid rgba(245,166,35,0.35)",
                          borderRadius: 6,
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "center",
                          fontFamily: "var(--f-mono)",
                          fontSize: 12,
                          fontWeight: 600,
                          color: "var(--amber)",
                        }}
                      >
                        {c.step ?? i + 1}
                      </div>
                      {i < d.causal_chain.length - 1 && (
                        <div style={{ width: 1, height: 16, background: "rgba(245,166,35,0.25)", margin: "2px 0" }} />
                      )}
                    </div>
                    <div style={{ paddingBottom: 12 }}>
                      <p style={{ fontSize: 14, color: "var(--t1)", lineHeight: 1.4 }}>
                        {c.description || c.event}
                      </p>
                      {c.consequence && (
                        <p style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t4)", marginTop: 3 }}>
                          → {c.consequence}
                        </p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Fault Tree Analysis */}
          {d.fault_tree && (
            <div
              style={{
                background: "var(--bg-2)",
                border: "1px solid var(--bd-1)",
                borderRadius: 8,
                padding: "20px 24px",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
                <SL t="Root Cause Fault Tree Analysis" />
                <span
                  style={{
                    fontFamily: "var(--f-mono)",
                    fontSize: 10,
                    padding: "2px 8px",
                    borderRadius: 4,
                    background: "rgba(239,68,68,0.12)",
                    color: "var(--red)",
                    border: "1px solid rgba(239,68,68,0.3)",
                    fontWeight: 700,
                  }}
                >
                  FAULT TREE SYNTHESIS
                </span>
              </div>

              {/* Top Event Node */}
              <div
                style={{
                  background: "rgba(239,68,68,0.08)",
                  border: "1px solid rgba(239,68,68,0.3)",
                  borderRadius: 8,
                  padding: "14px 18px",
                  marginBottom: 16,
                  display: "flex",
                  alignItems: "center",
                  gap: 12,
                }}
              >
                <div
                  style={{
                    width: 30,
                    height: 30,
                    borderRadius: 6,
                    background: "rgba(239,68,68,0.2)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontFamily: "var(--f-mono)",
                    fontSize: 13,
                    fontWeight: 700,
                    color: "var(--red)",
                    flexShrink: 0,
                  }}
                >
                  ▲
                </div>
                <div>
                  <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", textTransform: "uppercase", letterSpacing: "0.1em" }}>
                    Top Unwanted Event (System Degradation Origin)
                  </p>
                  <p style={{ fontFamily: "var(--f-sans)", fontSize: 15, fontWeight: 700, color: "var(--t1)", marginTop: 2 }}>
                    {d.fault_tree.top_event}
                  </p>
                </div>
              </div>

              {/* Branches */}
              {d.fault_tree.branches && d.fault_tree.branches.length > 0 && (
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))", gap: 14 }}>
                  {d.fault_tree.branches.map((b: any, bi: number) => (
                    <div
                      key={bi}
                      style={{
                        background: "var(--bg-3)",
                        border: "1px solid rgba(255,255,255,0.07)",
                        borderRadius: 8,
                        padding: "14px 16px",
                      }}
                    >
                      <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
                        <span style={{ color: "var(--amber)", fontSize: 13 }}>◆</span>
                        <p style={{ fontFamily: "var(--f-sans)", fontSize: 14, fontWeight: 600, color: "var(--t1)" }}>
                          {b.cause || b.event || `Failure Branch ${bi + 1}`}
                        </p>
                      </div>
                      {b.sub_causes && b.sub_causes.length > 0 && (
                        <div style={{ display: "flex", flexDirection: "column", gap: 6, paddingLeft: 14, borderLeft: "2px solid rgba(245,158,11,0.25)" }}>
                          {b.sub_causes.map((sub: string, si: number) => (
                            <p key={si} style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t3)", lineHeight: 1.4 }}>
                              ↳ {sub}
                            </p>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Corrective Action Plan */}
          {d.corrective_actions && d.corrective_actions.length > 0 ? (
            <div>
              <SL t="Corrective Action Plan" />
              <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, overflow: "hidden" }}>
                <table className="dtable">
                  <thead>
                    <tr>
                      <th style={{ width: 100 }}>Priority</th>
                      <th>Required Engineering Action</th>
                      <th style={{ width: 160 }}>Target Timeline</th>
                    </tr>
                  </thead>
                  <tbody>
                    {d.corrective_actions.map((ca: any, i: number) => {
                      const prio = (ca.priority || "MEDIUM").toUpperCase();
                      const pc = prio === "HIGH" || prio === "CRITICAL" ? "var(--red)" : prio === "MEDIUM" ? "var(--amber)" : "var(--green)";
                      return (
                        <tr key={i}>
                          <td>
                            <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, fontWeight: 700, color: pc }}>
                              {prio}
                            </span>
                          </td>
                          <td style={{ color: "var(--t1)", fontSize: 14, fontWeight: 500 }}>
                            {ca.action}
                          </td>
                          <td style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--blue-light)" }}>
                            {ca.timeline}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          ) : (
            (d.remediation_recommendations?.length > 0) && (
              <div>
                <SL t="Remediation Recommendations" />
                <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, padding: "18px 22px" }}>
                  <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                    {d.remediation_recommendations.map((item: any, i: number) => {
                      const text = typeof item === "string" ? item : item.action || item.description || JSON.stringify(item);
                      return (
                        <div key={i} style={{ display: "flex", gap: 10, alignItems: "flex-start" }}>
                          <span style={{ color: "var(--blue-light)", fontWeight: 700 }}>•</span>
                          <span style={{ fontSize: 14, color: "var(--t2)", lineHeight: 1.5 }}>{text}</span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            )
          )}

          {/* Preventive Measures */}
          {d.preventive_measures && d.preventive_measures.length > 0 && (
            <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, padding: "18px 22px" }}>
              <SL t="Systemic Preventive Measures (Long-Term Prevention)" />
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: 10 }}>
                {d.preventive_measures.map((pm: string, i: number) => (
                  <div
                    key={i}
                    style={{
                      display: "flex",
                      gap: 10,
                      alignItems: "flex-start",
                      background: "var(--bg-3)",
                      border: "1px solid rgba(255,255,255,0.05)",
                      borderRadius: 6,
                      padding: "10px 14px",
                    }}
                  >
                    <div
                      style={{
                        width: 18,
                        height: 18,
                        borderRadius: 4,
                        background: "rgba(34,197,94,0.15)",
                        color: "var(--green)",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        fontSize: 11,
                        fontWeight: 700,
                        flexShrink: 0,
                        marginTop: 1,
                      }}
                    >
                      ✓
                    </div>
                    <span style={{ fontSize: 13, color: "var(--t2)", lineHeight: 1.45 }}>{pm}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {d.rca_narrative && <AI text={d.rca_narrative} model={d.model_used || d.model_name} />}
        </div>
      )}
    </AgentPanel>
  );
}
