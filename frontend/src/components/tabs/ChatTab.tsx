"use client";
import { useState, useRef, useEffect } from "react";
import { motion } from "framer-motion";
import { sendChat, Machine, DiagnosisResult } from "@/lib/api";

interface Props {
  sessionId: string;
  machineId: string;
  machineName: string;
  machine?: Machine;
  diagnosis?: DiagnosisResult | null;
}

interface Message {
  role: "user" | "assistant";
  content: string;
  provider?: string;
  sourcesUsed?: number;
}

const SUGGESTED = [
  "🚨 What are the main failure risks, probability, and RUL for this machine?",
  "🔍 What is the primary root cause and how did this anomaly propagate?",
  "🔧 What actionable work orders, spare parts, and tools are needed?",
  "💰 What is the downtime cost rate and ROI of proactive repair now?",
  "📊 Which rated operating parameters are currently in violation?",
];

export default function ChatTab({
  sessionId,
  machineId,
  machineName,
  machine,
  diagnosis,
}: Props) {
  const [provider, setProvider] = useState<"gemini" | "nvidia">("gemini");
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content: `Hello! I am Industry Verse AI's expert industrial assistant. I am fully grounded in **${machineName}** (${machine?.machine_type || "Equipment"}), including its rated engineering specifications, live telemetry threshold deviations, and all 4 multi-agent pipeline results (Failure Prediction, Root Cause Analysis, Maintenance Planning, and Cost Modeling).\n\nAsk me anything about failure likelihood, root causes, work orders, spare parts, financial ROI, or rated spec violations!`,
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const send = async (msg: string) => {
    if (!msg.trim() || loading) return;
    const userMsg: Message = { role: "user", content: msg };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const historyPayload = messages.map((m) => ({
        role: m.role,
        content: m.content,
      }));

      const { data } = await sendChat(
        sessionId,
        machineId,
        msg,
        historyPayload,
        provider
      );

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.response,
          provider: data.machine_context || provider,
          sourcesUsed: data.sources_used,
        },
      ]);
    } catch (err: any) {
      const errorMsg =
        err?.response?.data?.detail ||
        err?.message ||
        "Connection error. Please ensure the backend is running.";
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `⚠ Diagnostic Chat Error: ${errorMsg}\n\nPlease verify that the backend is running and that your session is authenticated.`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const hasFP = Boolean(diagnosis?.failure_prediction);
  const hasRCA = Boolean(diagnosis?.root_cause_analysis);
  const hasMaint = Boolean(diagnosis?.maintenance_plan);
  const hasCost = Boolean(diagnosis?.cost_analysis);
  const paramCount = Object.keys(machine?.rated_parameters || {}).length;

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        height: "calc(100vh - 12rem)",
        background: "var(--bg-2)",
        borderRadius: 10,
        border: "1px solid var(--bd-1)",
        overflow: "hidden",
      }}
    >
      {/* Top Briefing Header */}
      <div
        style={{
          padding: "14px 20px",
          background: "var(--bg-3)",
          borderBottom: "1px solid var(--bd-1)",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: 12,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span
              className="pulse p-green"
              style={{ width: 8, height: 8, display: "inline-block" }}
            />
            <span
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 11,
                color: "var(--amber)",
                letterSpacing: "0.08em",
                fontWeight: 700,
                textTransform: "uppercase",
              }}
            >
              RAG CHATBOT GROUNDED IN 4-AGENT PIPELINE & MACHINE SPECS
            </span>
          </div>

          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            <span
              style={{
                fontSize: 10,
                fontFamily: "var(--f-mono)",
                padding: "2px 8px",
                borderRadius: 4,
                background: "var(--amber-dim)",
                color: "var(--amber)",
                border: "1px solid rgba(245,166,35,0.3)",
              }}
            >
              Specs ({paramCount} channels) ✓
            </span>
            <span
              style={{
                fontSize: 10,
                fontFamily: "var(--f-mono)",
                padding: "2px 8px",
                borderRadius: 4,
                background: hasFP
                  ? "rgba(34,197,94,0.12)"
                  : "rgba(255,255,255,0.05)",
                color: hasFP ? "#86efac" : "var(--t4)",
                border: `1px solid ${
                  hasFP ? "rgba(34,197,94,0.3)" : "rgba(255,255,255,0.1)"
                }`,
              }}
            >
              Failure Pred {hasFP ? "✓" : "○"}
            </span>
            <span
              style={{
                fontSize: 10,
                fontFamily: "var(--f-mono)",
                padding: "2px 8px",
                borderRadius: 4,
                background: hasRCA
                  ? "rgba(34,197,94,0.12)"
                  : "rgba(255,255,255,0.05)",
                color: hasRCA ? "#86efac" : "var(--t4)",
                border: `1px solid ${
                  hasRCA ? "rgba(34,197,94,0.3)" : "rgba(255,255,255,0.1)"
                }`,
              }}
            >
              RCA {hasRCA ? "✓" : "○"}
            </span>
            <span
              style={{
                fontSize: 10,
                fontFamily: "var(--f-mono)",
                padding: "2px 8px",
                borderRadius: 4,
                background: hasMaint
                  ? "rgba(34,197,94,0.12)"
                  : "rgba(255,255,255,0.05)",
                color: hasMaint ? "#86efac" : "var(--t4)",
                border: `1px solid ${
                  hasMaint ? "rgba(34,197,94,0.3)" : "rgba(255,255,255,0.1)"
                }`,
              }}
            >
              Maintenance {hasMaint ? "✓" : "○"}
            </span>
            <span
              style={{
                fontSize: 10,
                fontFamily: "var(--f-mono)",
                padding: "2px 8px",
                borderRadius: 4,
                background: hasCost
                  ? "rgba(34,197,94,0.12)"
                  : "rgba(255,255,255,0.05)",
                color: hasCost ? "#86efac" : "var(--t4)",
                border: `1px solid ${
                  hasCost ? "rgba(34,197,94,0.3)" : "rgba(255,255,255,0.1)"
                }`,
              }}
            >
              Cost Model {hasCost ? "✓" : "○"}
            </span>
          </div>
        </div>

        {/* Model Selector Toggle */}
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <span
            style={{
              fontFamily: "var(--f-mono)",
              fontSize: 10,
              color: "var(--t4)",
              letterSpacing: "0.06em",
              textTransform: "uppercase",
            }}
          >
            AI MODEL:
          </span>
          <div
            style={{
              display: "flex",
              background: "rgba(0,0,0,0.4)",
              padding: 2,
              borderRadius: 6,
              border: "1px solid rgba(255,255,255,0.1)",
            }}
          >
            <button
              type="button"
              onClick={() => setProvider("gemini")}
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 11,
                padding: "4px 10px",
                borderRadius: 4,
                border: "none",
                cursor: "pointer",
                background:
                  provider === "gemini" ? "var(--amber)" : "transparent",
                color: provider === "gemini" ? "#0a0a08" : "var(--t4)",
                fontWeight: provider === "gemini" ? 700 : 400,
                transition: "all 0.15s ease",
              }}
            >
              ⚡ Gemini
            </button>
            <button
              type="button"
              onClick={() => setProvider("nvidia")}
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 11,
                padding: "4px 10px",
                borderRadius: 4,
                border: "none",
                cursor: "pointer",
                background:
                  provider === "nvidia" ? "var(--amber)" : "transparent",
                color: provider === "nvidia" ? "#0a0a08" : "var(--t4)",
                fontWeight: provider === "nvidia" ? 700 : 400,
                transition: "all 0.15s ease",
              }}
            >
              🧠 NVIDIA Nemotron
            </button>
          </div>
        </div>
      </div>

      {/* Messages Scroll Area */}
      <div
        style={{
          flex: 1,
          overflowY: "auto",
          padding: "20px 24px",
          display: "flex",
          flexDirection: "column",
          gap: 16,
        }}
      >
        {messages.map((msg, i) => (
          <div
            key={i}
            style={{
              display: "flex",
              justifyContent: msg.role === "user" ? "flex-end" : "flex-start",
            }}
          >
            <div
              style={{
                maxWidth: "82%",
                borderRadius: 8,
                padding: "14px 18px",
                background:
                  msg.role === "user"
                    ? "rgba(245,166,35,0.12)"
                    : "var(--bg-3)",
                border:
                  msg.role === "user"
                    ? "1px solid rgba(245,166,35,0.35)"
                    : "1px solid var(--bd-1)",
                boxShadow: "0 4px 14px rgba(0,0,0,0.3)",
              }}
            >
              {msg.role === "assistant" && (
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 8,
                    marginBottom: 8,
                    paddingBottom: 6,
                    borderBottom: "1px solid rgba(255,255,255,0.06)",
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    <span
                      className="pulse p-green"
                      style={{ width: 6, height: 6, display: "inline-block" }}
                    />
                    <span
                      style={{
                        fontFamily: "var(--f-mono)",
                        fontSize: 10,
                        color: "var(--blue-light)",
                        letterSpacing: "0.1em",
                        fontWeight: 700,
                      }}
                    >
                      INDUSTRY VERSE AI · {machineName}
                    </span>
                  </div>
                  {msg.provider && (
                    <span
                      style={{
                        fontFamily: "var(--f-mono)",
                        fontSize: 9,
                        color: "var(--t4)",
                        textTransform: "uppercase",
                      }}
                    >
                      Grounding: Multi-Agent + RAG
                    </span>
                  )}
                </div>
              )}
              <div
                style={{
                  fontFamily: "var(--f-sans)",
                  fontSize: 13,
                  lineHeight: 1.6,
                  color: msg.role === "user" ? "#f8fafc" : "#e2e8f0",
                  whiteSpace: "pre-wrap",
                }}
              >
                {msg.content}
              </div>
            </div>
          </div>
        ))}

        {loading && (
          <div style={{ display: "flex", justifyContent: "flex-start" }}>
            <div
              style={{
                borderRadius: 12,
                padding: "14px 18px",
                background: "rgba(15,23,42,0.85)",
                border: "1px solid rgba(59,130,246,0.3)",
              }}
            >
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  marginBottom: 6,
                }}
              >
                <div
                  className="spinner"
                  style={{ width: 14, height: 14, borderWidth: 2 }}
                />
                <span
                  style={{
                    fontFamily: "var(--f-mono)",
                    fontSize: 11,
                    color: "var(--blue-light)",
                    letterSpacing: "0.1em",
                  }}
                >
                  SYNTHESIZING MULTI-AGENT GROUNDING & SPECS ({provider.toUpperCase()})...
                </span>
              </div>
              <p
                style={{
                  fontFamily: "var(--f-sans)",
                  fontSize: 11,
                  color: "var(--t4)",
                }}
              >
                Consulting Failure Prediction, RCA, Maintenance Schedule, and Cost models...
              </p>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Suggested Prompts Pill Row */}
      {messages.length <= 4 && (
        <div
          style={{
            padding: "10px 20px",
            background: "rgba(15,23,42,0.5)",
            borderTop: "1px solid rgba(255,255,255,0.05)",
          }}
        >
          <p
            style={{
              fontFamily: "var(--f-mono)",
              fontSize: 10,
              color: "var(--t4)",
              letterSpacing: "0.08em",
              textTransform: "uppercase",
              marginBottom: 8,
            }}
          >
            QUICK INDUSTRIAL INQUIRIES (CLICK TO ASK):
          </p>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            {SUGGESTED.map((s, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => send(s)}
                disabled={loading}
                style={{
                  fontFamily: "var(--f-mono)",
                  fontSize: 11,
                  padding: "5px 12px",
                  borderRadius: 4,
                  background: "rgba(255,255,255,0.03)",
                  border: "1px solid var(--bd-1)",
                  color: "var(--text-2)",
                  cursor: "pointer",
                  textAlign: "left",
                  transition: "all 0.15s ease",
                }}
                onMouseOver={(e) => {
                  e.currentTarget.style.background = "var(--amber-dim)";
                  e.currentTarget.style.borderColor = "rgba(245,166,35,0.5)";
                  e.currentTarget.style.color = "var(--amber)";
                }}
                onMouseOut={(e) => {
                  e.currentTarget.style.background = "rgba(255,255,255,0.03)";
                  e.currentTarget.style.borderColor = "var(--bd-1)";
                  e.currentTarget.style.color = "var(--text-2)";
                }}
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input Field & Send Action */}
      <div
        style={{
          padding: "16px 20px",
          borderTop: "1px solid rgba(255,255,255,0.08)",
          background: "rgba(10,15,26,0.9)",
        }}
      >
        <div style={{ display: "flex", gap: 10 }}>
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && send(input)}
            placeholder={`Ask anything about ${machineName}'s health, root cause, work orders, or costs...`}
            style={{
              flex: 1,
              background: "rgba(255,255,255,0.04)",
              border: "1px solid rgba(255,255,255,0.12)",
              borderRadius: 8,
              padding: "12px 16px",
              fontFamily: "var(--f-sans)",
              fontSize: 13,
              color: "#f8fafc",
              outline: "none",
            }}
          />
          <button
            onClick={() => send(input)}
            disabled={loading || !input.trim()}
            className="btn btn-primary"
            style={{
              fontSize: 12,
              padding: "10px 22px",
              letterSpacing: "0.08em",
              fontWeight: 700,
            }}
          >
            SEND →
          </button>
        </div>
      </div>
    </div>
  );
}
