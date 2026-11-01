"use client";
import AgentPanel from "@/components/ui/AgentPanel";
import { getMaintenance } from "@/lib/api";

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

export default function MaintenanceTab({ sessionId, machineId, diagnosisData, onDataUpdated }: P) {
  return (
    <AgentPanel
      agentType="maintenance_plan"
      sessionId={sessionId}
      machineId={machineId}
      agentName="Maintenance Planning Agent"
      initialData={diagnosisData}
      fetchFn={() => getMaintenance(sessionId, machineId)}
      cacheKey={`maint_${sessionId}_${machineId}`}
      onDataUpdated={onDataUpdated}
    >
      {(d) => {
        const urg = (d.maintenance_urgency || "SCHEDULED").toUpperCase();
        const uc = urg.includes("IMMEDIATE") || urg.includes("CRIT") ? "var(--red)" : urg.includes("SCHED") ? "var(--amber)" : "var(--green)";
        const shutdownReq = d.shutdown_required !== undefined ? d.shutdown_required : false;

        return (
          <div style={{ padding: "30px 26px", display: "flex", flexDirection: "column", gap: 22 }}>
            {/* KPI Cards */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: 10 }}>
              {[
                ["Urgency", d.maintenance_urgency || "Scheduled", uc],
                ["Shutdown Required", shutdownReq ? "YES (LOTO Required)" : "NO (Online Operation)", shutdownReq ? "var(--red)" : "var(--green)"],
                ["Planned Downtime", `${d.estimated_downtime_hours || 0} hrs`, "var(--t1)"],
                ["Maintenance Window", d.recommended_maintenance_date || d.maintenance_window || "Next 48 Hours", "var(--blue-light)"],
                ["Maintenance Type", d.maintenance_type || "Preventive", "var(--t2)"],
              ].map(([l, v, c]) => (
                <div key={String(l)} className="kpi">
                  <p className="kpi-label">{l}</p>
                  <span style={{ fontFamily: "var(--f-cond)", fontSize: 19, fontWeight: 700, color: String(c) }}>
                    {v}
                  </span>
                </div>
              ))}
            </div>

            {/* Tasks Table */}
            {d.tasks?.length > 0 && (
              <div>
                <SL t="Prescribed Maintenance Tasks & Technical Work Instructions" />
                <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, overflow: "hidden" }}>
                  <table className="dtable">
                    <thead>
                      <tr>
                        <th style={{ width: 85 }}>ID</th>
                        <th>Task Description & Procedure</th>
                        <th style={{ width: 95 }}>Priority</th>
                        <th style={{ width: 85 }}>Duration</th>
                        <th style={{ width: 140 }}>Skill Required</th>
                      </tr>
                    </thead>
                    <tbody>
                      {d.tasks.map((t: any, i: number) => {
                        const prio = (t.priority || "MED").toUpperCase();
                        const pc = prio === "HIGH" || prio === "CRITICAL" ? "var(--red)" : prio === "MED" || prio === "MEDIUM" ? "var(--amber)" : "var(--green)";
                        return (
                          <tr key={t.task_id || i}>
                            <td style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)", verticalAlign: "top", paddingTop: 14 }}>
                              {t.task_id || `TSK-${i + 1}`}
                            </td>
                            <td style={{ verticalAlign: "top", paddingTop: 14 }}>
                              <p style={{ color: "var(--t1)", fontSize: 14, fontWeight: 600 }}>{t.description}</p>
                              
                              {/* Parts Needed */}
                              {t.parts_needed && t.parts_needed.length > 0 && (
                                <div style={{ marginTop: 8, display: "flex", flexWrap: "wrap", gap: 6, alignItems: "center" }}>
                                  <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)" }}>PARTS:</span>
                                  {t.parts_needed.map((part: string, pIdx: number) => (
                                    <span
                                      key={pIdx}
                                      style={{
                                        fontFamily: "var(--f-mono)",
                                        fontSize: 10,
                                        padding: "2px 7px",
                                        borderRadius: 4,
                                        background: "var(--amber-dim)",
                                        border: "1px solid rgba(245,166,35,0.35)",
                                        color: "var(--amber)",
                                        display: "inline-flex",
                                        alignItems: "center",
                                        gap: 4,
                                      }}
                                    >
                                      ⚙ {part}
                                    </span>
                                  ))}
                                </div>
                              )}

                              {/* Mechanical Procedure */}
                              {t.procedure && (
                                <div
                                  style={{
                                    marginTop: 10,
                                    padding: "10px 14px",
                                    background: "rgba(0,0,0,0.25)",
                                    borderRadius: 6,
                                    border: "1px solid rgba(255,255,255,0.06)",
                                  }}
                                >
                                  <p style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--blue-light)", fontWeight: 700, letterSpacing: "0.08em", marginBottom: 5 }}>
                                    MECHANICAL PROCEDURE INSTRUCTION:
                                  </p>
                                  {Array.isArray(t.procedure) ? (
                                    <ol style={{ margin: 0, paddingLeft: 18, fontSize: 12, color: "var(--t3)", lineHeight: 1.55 }}>
                                      {t.procedure.map((step: string, sIdx: number) => (
                                        <li key={sIdx}>{step}</li>
                                      ))}
                                    </ol>
                                  ) : (
                                    <p style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t3)", lineHeight: 1.5, whiteSpace: "pre-wrap" }}>
                                      {t.procedure}
                                    </p>
                                  )}
                                </div>
                              )}
                            </td>
                            <td style={{ verticalAlign: "top", paddingTop: 14 }}>
                              <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, fontWeight: 700, color: pc }}>
                                {prio}
                              </span>
                            </td>
                            <td style={{ fontFamily: "var(--f-mono)", fontSize: 13, color: "var(--t3)", verticalAlign: "top", paddingTop: 14 }}>
                              {t.duration_hours || t.duration || "1.0"}h
                            </td>
                            <td style={{ fontSize: 13, color: "var(--t4)", verticalAlign: "top", paddingTop: 14 }}>
                              {t.skill_required || "Technician"}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Specialized Tools & Post-Maintenance Verification */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
              {d.tools_required && d.tools_required.length > 0 && (
                <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, padding: "18px 22px" }}>
                  <SL t="Specialized Tools & Equipment" />
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                    {d.tools_required.map((tool: string, idx: number) => (
                      <span
                        key={idx}
                        style={{
                          fontFamily: "var(--f-mono)",
                          fontSize: 12,
                          padding: "6px 12px",
                          borderRadius: 6,
                          background: "var(--amber-dim)",
                          border: "1px solid rgba(245,166,35,0.35)",
                          color: "var(--amber)",
                          display: "inline-flex",
                          alignItems: "center",
                          gap: 6,
                        }}
                      >
                        🔧 {tool}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {d.post_maintenance_tests && d.post_maintenance_tests.length > 0 && (
                <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, padding: "18px 22px" }}>
                  <SL t="Post-Intervention Verification Tests" />
                  <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                    {d.post_maintenance_tests.map((test: string, idx: number) => (
                      <div
                        key={idx}
                        style={{
                          display: "flex",
                          gap: 10,
                          alignItems: "flex-start",
                          padding: "6px 0",
                          borderBottom: "1px solid rgba(255,255,255,0.04)",
                        }}
                      >
                        <div
                          style={{
                            width: 16,
                            height: 16,
                            borderRadius: 3,
                            background: "rgba(34,197,94,0.15)",
                            color: "var(--green)",
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "center",
                            fontSize: 10,
                            fontWeight: 700,
                            flexShrink: 0,
                            marginTop: 1,
                          }}
                        >
                          ✓
                        </div>
                        <span style={{ fontSize: 13, color: "var(--t2)", lineHeight: 1.45 }}>{test}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Checklist & Precautions */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
              {d.inspection_checklist?.length > 0 && (
                <div style={{ background: "var(--bg-2)", border: "1px solid var(--bd-1)", borderRadius: 8, padding: "18px 22px" }}>
                  <SL t="Inspection Checklist" />
                  {d.inspection_checklist.map((item: string, i: number) => (
                    <div
                      key={i}
                      style={{
                        display: "flex",
                        gap: 10,
                        alignItems: "flex-start",
                        padding: "8px 0",
                        borderBottom: "1px solid rgba(255,255,255,0.04)",
                      }}
                    >
                      <div style={{ width: 15, height: 15, border: "1.5px solid var(--blue)", borderRadius: 3, flexShrink: 0, marginTop: 2 }} />
                      <span style={{ fontSize: 14, color: "var(--t2)" }}>{item}</span>
                    </div>
                  ))}
                </div>
              )}

              {d.safety_precautions?.length > 0 && (
                <div
                  style={{
                    background: "var(--bg-2)",
                    border: "1px solid rgba(245,158,11,0.2)",
                    borderLeft: "3px solid var(--amber)",
                    borderRadius: 8,
                    padding: "18px 22px",
                  }}
                >
                  <SL t="Safety Precautions (LOTO / PPE)" />
                  {d.safety_precautions.map((p: string, i: number) => (
                    <div
                      key={i}
                      style={{
                        display: "flex",
                        gap: 10,
                        alignItems: "flex-start",
                        padding: "8px 0",
                        borderBottom: "1px solid rgba(255,255,255,0.04)",
                      }}
                    >
                      <svg
                        width="14"
                        height="14"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="var(--amber)"
                        strokeWidth="2.5"
                        style={{ flexShrink: 0, marginTop: 1 }}
                      >
                        <path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
                      </svg>
                      <span style={{ fontSize: 14, color: "var(--t2)" }}>{p}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {(d.maintenance_narrative || d.plan_narrative) && (
              <AI text={d.maintenance_narrative || d.plan_narrative} model={d.model_used || d.model_name} />
            )}
          </div>
        );
      }}
    </AgentPanel>
  );
}
