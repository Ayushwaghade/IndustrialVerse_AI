"use client";
import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import TabNav from "@/components/ui/TabNav";
import OverviewTab from "@/components/tabs/OverviewTab";
import FailureTab from "@/components/tabs/FailureTab";
import RootCauseTab from "@/components/tabs/RootCauseTab";
import MaintenanceTab from "@/components/tabs/MaintenanceTab";
import CostTab from "@/components/tabs/CostTab";
import DigitalTwinTab from "@/components/tabs/DigitalTwinTab";
import View3DTab from "@/components/tabs/View3DTab";
import ChatTab from "@/components/tabs/ChatTab";
import { Machine, AnnotatedReading, DiagnosisResult, getSavedDiagnosis, diagnoseLogSession } from "@/lib/api";

const TABS = [
  { id: "overview",    label: "Overview & Specs",     icon: "◎" },
  { id: "failure",     label: "Failure Prediction",   icon: "▲" },
  { id: "rootcause",   label: "Root Cause Analysis",  icon: "◉" },
  { id: "maintenance", label: "Maintenance Plan",     icon: "⊕" },
  { id: "cost",        label: "Cost Planning",        icon: "◈" },
  { id: "digitaltwin", label: "Digital Twin",         icon: "⬡" },
  { id: "3dview",      label: "3D Simulation",        icon: "⬢" },
  { id: "chat",        label: "AI RAG Chat",          icon: "▣" },
];

interface Props {
  sessionId: string;
  machine: Machine;
  allMachines: Machine[];
  onChangeMachine: (m: Machine) => void;
  initialDiagnosis?: DiagnosisResult | null;
  annotatedReadings?: Record<string, AnnotatedReading>;
  calculatedHealthScore?: number;
  filename?: string;
  onNewScan: () => void;
}

export default function MainDashboard({
  sessionId,
  machine,
  allMachines,
  onChangeMachine,
  initialDiagnosis = null,
  annotatedReadings = {},
  calculatedHealthScore,
  filename,
  onNewScan,
}: Props) {
  const [tab, setTab] = useState("overview");
  const [diagnosis, setDiagnosis] = useState<DiagnosisResult | null>(initialDiagnosis);
  const [loadingDiagnosis, setLoadingDiagnosis] = useState(false);
  const [error, setError] = useState("");

  const s = sessionId;
  const m = machine.machine_id;
  const n = machine.machine_name;

  // If diagnosis not passed, fetch saved diagnosis or run it
  useEffect(() => {
    if (initialDiagnosis) {
      setDiagnosis(initialDiagnosis);
      return;
    }

    if (!sessionId || !m) return;

    let active = true;
    const fetchOrRun = async () => {
      setLoadingDiagnosis(true);
      setError("");
      try {
        // Try getting saved diagnosis first
        const saved = await getSavedDiagnosis(m, s);
        if (active && saved.data) {
          setDiagnosis(saved.data);
          return;
        }
      } catch {
        // Run diagnosis if not found
        try {
          const res = await diagnoseLogSession(m, s);
          if (active && res.data) {
            setDiagnosis(res.data);
          }
        } catch (err: any) {
          if (active) {
            setError(err?.response?.data?.detail || "Diagnosis failed to run.");
          }
        }
      } finally {
        if (active) setLoadingDiagnosis(false);
      }
    };

    fetchOrRun();

    return () => {
      active = false;
    };
  }, [sessionId, m, initialDiagnosis]);

  const handleDiagnosisUpdated = (updated: any) => {
    setDiagnosis((prev) => ({
      ...(prev || ({} as DiagnosisResult)),
      ...updated,
    }));
  };

  const renderTab = () => {
    switch (tab) {
      case "overview":
        return (
          <OverviewTab
            machine={machine}
            annotatedReadings={annotatedReadings}
            healthScore={calculatedHealthScore}
            filename={filename}
            diagnosis={diagnosis}
          />
        );
      case "failure":
        return (
          <FailureTab
            sessionId={s}
            machineId={m}
            diagnosisData={diagnosis?.failure_prediction}
            onDataUpdated={handleDiagnosisUpdated}
          />
        );
      case "rootcause":
        return (
          <RootCauseTab
            sessionId={s}
            machineId={m}
            diagnosisData={diagnosis?.root_cause_analysis}
            onDataUpdated={handleDiagnosisUpdated}
          />
        );
      case "maintenance":
        return (
          <MaintenanceTab
            sessionId={s}
            machineId={m}
            diagnosisData={diagnosis?.maintenance_plan}
            onDataUpdated={handleDiagnosisUpdated}
          />
        );
      case "cost":
        return (
          <CostTab
            sessionId={s}
            machineId={m}
            diagnosisData={diagnosis?.cost_analysis}
            onDataUpdated={handleDiagnosisUpdated}
          />
        );
      case "digitaltwin":
        return <DigitalTwinTab sessionId={s} machineId={m} healthScore={calculatedHealthScore} />;
      case "3dview":
        return (
          <View3DTab
            sessionId={s}
            machineId={m}
            machineName={n}
            machineType={machine.machine_type}
          />
        );
      case "chat":
        return (
          <ChatTab
            sessionId={s}
            machineId={m}
            machineName={n}
            machine={machine}
            diagnosis={diagnosis}
          />
        );
      default:
        return (
          <OverviewTab
            machine={machine}
            annotatedReadings={annotatedReadings}
            healthScore={calculatedHealthScore}
            filename={filename}
          />
        );
    }
  };

  return (
    <div>
      {/* Top Units Switcher Bar */}
      {allMachines.length > 1 && (
        <div className="mbar">
          <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)", padding: "0 18px", flexShrink: 0 }}>
            UNITS
          </span>
          <div style={{ width: 1, height: 26, background: "var(--bd-1)" }} />
          {allMachines.map((mc) => (
            <button
              key={mc.machine_id}
              onClick={() => onChangeMachine(mc)}
              className={`mbar-btn ${mc.machine_id === machine.machine_id ? "active" : ""}`}
            >
              {mc.machine_id === machine.machine_id && (
                <span className="pulse p-green" style={{ width: 6, height: 6, display: "inline-block" }} />
              )}
              {mc.machine_name}
            </button>
          ))}
        </div>
      )}

      {/* Info Header Bar */}
      <div className="ibar" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <span className="pulse p-green" style={{ width: 9, height: 9, display: "inline-block" }} />
          <span style={{ fontFamily: "var(--f-sans)", fontSize: 17, fontWeight: 600, color: "var(--t1)" }}>
            {machine.machine_name}
          </span>
          <span style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t4)" }}>
            {machine.machine_type} · {machine.machine_id}
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)" }}>
            SESSION: {sessionId ? sessionId.slice(0, 10).toUpperCase() : "ACTIVE"}···
          </span>
          <button
            onClick={onNewScan}
            className="btn btn-secondary"
            style={{ fontSize: 12, padding: "5px 12px" }}
          >
            ← Change Log / Machine
          </button>
        </div>
      </div>

      {/* Pipeline Loading Alert */}
      {loadingDiagnosis && !diagnosis && (
        <div
          style={{
            margin: "16px auto",
            maxWidth: 1400,
            padding: "16px 24px",
            background: "rgba(245,166,35,0.08)",
            border: "1px solid rgba(245,166,35,0.3)",
            borderRadius: 8,
            display: "flex",
            alignItems: "center",
            gap: 14,
          }}
        >
          <div className="spinner" style={{ width: 20, height: 20, borderWidth: 2 }} />
          <div>
            <p style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--amber)", letterSpacing: "0.1em" }}>
              EXECUTING 4-STAGE AI DIAGNOSTIC PIPELINE...
            </p>
            <p style={{ fontFamily: "var(--f-sans)", fontSize: 12, color: "var(--t3)", marginTop: 2 }}>
              Stage 1: Failure Risk → Stage 2: Root Cause Analysis → Stage 3: Maintenance Tasks → Stage 4: Financial Impact
            </p>
          </div>
        </div>
      )}

      {/* Error Alert */}
      {error && (
        <div
          style={{
            margin: "16px auto",
            maxWidth: 1400,
            padding: "12px 20px",
            background: "rgba(239,68,68,0.12)",
            border: "1px solid rgba(239,68,68,0.3)",
            borderRadius: 8,
            color: "var(--red)",
            fontFamily: "var(--f-mono)",
            fontSize: 12,
          }}
        >
          ⚠ {error}
        </div>
      )}

      {/* Tab Navigation */}
      <TabNav tabs={TABS} activeTab={tab} onTabChange={setTab} />

      {/* Main Tab Content View */}
      <div style={{ maxWidth: 1400, margin: "0 auto", paddingBottom: 80 }}>
        <AnimatePresence mode="wait">
          <motion.div
            key={tab}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.22 }}
          >
            {renderTab()}
          </motion.div>
        </AnimatePresence>
      </div>
    </div>
  );
}
