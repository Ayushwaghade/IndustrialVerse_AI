"use client";
import { useState, useCallback, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import MachineSelector from "@/components/ui/MachineSelector";
import UploadZone from "@/components/ui/UploadZone";
import SpecEvaluationTable from "@/components/ui/SpecEvaluationTable";
import RegisterMachineModal from "@/components/ui/RegisterMachineModal";
import MainDashboard from "@/components/MainDashboard";
import AuthScreen from "@/components/auth/AuthScreen";
import { useAuth } from "@/context/AuthContext";
import {
  getMachines,
  uploadMachineLog,
  diagnoseLogSession,
  Machine,
  AnnotatedReading,
  DiagnosisResult,
} from "@/lib/api";

type AppWorkflowStep = "select_machine" | "upload_log" | "spec_evaluation" | "dashboard";

export default function Home() {
  const { user, isAuthenticated, isLoading: authLoading, logout } = useAuth();

  const [step, setStep] = useState<AppWorkflowStep>("select_machine");
  const [machines, setMachines] = useState<Machine[]>([]);
  const [selectedMachine, setSelectedMachine] = useState<Machine | null>(null);

  // Uploaded log session data
  const [sessionId, setSessionId] = useState("");
  const [uploadedFilename, setUploadedFilename] = useState("");
  const [annotatedReadings, setAnnotatedReadings] = useState<Record<string, AnnotatedReading>>({});
  const [calculatedHealthScore, setCalculatedHealthScore] = useState<number>(75);

  // AI Diagnostic Pipeline data
  const [diagnosis, setDiagnosis] = useState<DiagnosisResult | null>(null);
  const [isDiagnosing, setIsDiagnosing] = useState(false);

  // UI state
  const [loadingMachines, setLoadingMachines] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [isRegisterModalOpen, setIsRegisterModalOpen] = useState(false);

  // Load all registered machines on mount for the authenticated user
  const fetchMachines = useCallback(async () => {
    if (!isAuthenticated) return;
    setLoadingMachines(true);
    try {
      const res = await getMachines();
      setMachines(res.data || []);
    } catch (err: any) {
      console.error("Failed to load machine registry:", err);
      setError("Unable to connect to Factory Registry. Ensure backend is running on port 8000.");
    } finally {
      setLoadingMachines(false);
    }
  }, [isAuthenticated]);

  useEffect(() => {
    if (isAuthenticated) {
      fetchMachines();
    } else {
      setMachines([]);
      setSelectedMachine(null);
      setDiagnosis(null);
    }
  }, [isAuthenticated, fetchMachines]);

  // Handle machine selection
  const handleSelectMachine = useCallback((m: Machine) => {
    setSelectedMachine(m);
    setError("");
    setStep("upload_log");
  }, []);

  // Handle log file upload for selected machine
  const handleUploadLog = useCallback(
    async (file: File) => {
      if (!selectedMachine) return;
      setUploading(true);
      setError("");

      try {
        const res = await uploadMachineLog(selectedMachine.machine_id, file);
        setSessionId(res.data.session_id);
        setUploadedFilename(res.data.filename);
        setAnnotatedReadings(res.data.annotated_readings || {});
        setCalculatedHealthScore(res.data.calculated_health_score || 75);
        setStep("spec_evaluation");
      } catch (err: any) {
        setError(err?.response?.data?.detail || "Log parsing failed. Please check file format and backend status.");
      } finally {
        setUploading(false);
      }
    },
    [selectedMachine]
  );

  // Run the 4-stage sequential AI pipeline
  const handleRunDiagnosis = useCallback(async (provider: "gemini" | "nvidia" = "gemini") => {
    if (!selectedMachine || !sessionId) return;
    setIsDiagnosing(true);
    setError("");

    try {
      const res = await diagnoseLogSession(selectedMachine.machine_id, sessionId, provider);
      setDiagnosis(res.data);
      setStep("dashboard");
    } catch (err: any) {
      setError(err?.response?.data?.detail || "AI diagnostic pipeline encountered an error.");
    } finally {
      setIsDiagnosing(false);
    }
  }, [selectedMachine, sessionId]);

  // Reset to initial machine selection
  const handleReset = () => {
    setStep("select_machine");
    setSelectedMachine(null);
    setSessionId("");
    setUploadedFilename("");
    setAnnotatedReadings({});
    setDiagnosis(null);
    setError("");
    fetchMachines();
  };

  const handleMachineRegistered = (newId: string) => {
    fetchMachines().then(() => {
      // Find and select the newly registered machine
      getMachines().then((res) => {
        const found = (res.data || []).find((m) => m.machine_id === newId);
        if (found) {
          setSelectedMachine(found);
          setStep("upload_log");
        }
      });
    });
  };

  // If verifying JWT authentication state on load
  if (authLoading) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 16,
          background: "radial-gradient(ellipse at 50% 20%, rgba(245,166,35,0.06) 0%, #0a0a08 70%)",
        }}
      >
        <div className="spinner" style={{ width: 36, height: 36, borderWidth: 3 }} />
        <p style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t3)", letterSpacing: "0.12em" }}>
          INITIALIZING SECURE INDUSTRIAL GATEWAY...
        </p>
      </div>
    );
  }

  // If not signed in, show authentic JWT Login & Registration screen
  if (!isAuthenticated) {
    return <AuthScreen />;
  }

  return (
    <main className="min-h-screen">
      {/* ── TOP NAVIGATION BAR ── */}
      <header className="app-header">
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
          {/* Logo */}
          <svg width="34" height="34" viewBox="0 0 34 34" fill="none">
            <rect x="1.5" y="1.5" width="31" height="31" rx="4" stroke="var(--amber)" strokeWidth="1.4" />
            <rect x="7" y="7" width="20" height="20" rx="2" stroke="var(--amber)" strokeWidth="0.7" strokeOpacity="0.4" />
            <circle cx="17" cy="17" r="5" fill="none" stroke="var(--amber)" strokeWidth="1.5" />
            <circle cx="17" cy="17" r="2" fill="var(--amber)" />
            <line x1="17" y1="1.5" x2="17" y2="7" stroke="var(--amber)" strokeWidth="1.3" />
            <line x1="17" y1="27" x2="17" y2="32.5" stroke="var(--amber)" strokeWidth="1.3" />
            <line x1="1.5" y1="17" x2="7" y2="17" stroke="var(--amber)" strokeWidth="1.3" />
            <line x1="27" y1="17" x2="32.5" y2="17" stroke="var(--amber)" strokeWidth="1.3" />
          </svg>
          <div>
            <div
              style={{
                fontFamily: "var(--f-cond)",
                fontSize: 18,
                fontWeight: 800,
                letterSpacing: "0.1em",
                color: "var(--t1)",
                lineHeight: 1,
              }}
            >
              INDUSTRY<span style={{ color: "var(--amber)" }}>VERSE AI</span>
            </div>
            <div
              style={{
                fontFamily: "var(--f-mono)",
                fontSize: 10,
                color: "var(--t4)",
                letterSpacing: "0.13em",
                marginTop: 2,
              }}
            >
              DYNAMIC REGISTRY & MULTI-AGENT DIAGNOSTIC PLATFORM
            </div>
          </div>
          <div style={{ width: 1, height: 30, background: "var(--bd-1)", margin: "0 4px" }} />
          <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)" }}>
            Gemini 3.5 & NVIDIA Nemotron · Sequential Pipeline · ChromaDB RAG
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          {/* Authenticated Operator Profile Pill */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              background: "rgba(255,255,255,0.03)",
              border: "1px solid rgba(255,255,255,0.08)",
              borderRadius: 8,
              padding: "4px 10px",
            }}
          >
            <div
              style={{
                width: 24,
                height: 24,
                borderRadius: "50%",
                background: "rgba(245,166,35,0.2)",
                border: "1px solid rgba(245,166,35,0.45)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: 11,
                fontWeight: 700,
                color: "var(--amber)",
              }}
            >
              {user?.username?.slice(0, 1).toUpperCase()}
            </div>
            <div>
              <p style={{ fontFamily: "var(--font-display)", fontSize: 12, fontWeight: 700, color: "#f8fafc", margin: 0, lineHeight: 1.1 }}>
                {user?.full_name || user?.username}
              </p>
              <p style={{ fontFamily: "var(--f-mono)", fontSize: 9, color: "var(--t4)", margin: "2px 0 0", letterSpacing: "0.06em" }}>
                @{user?.username} · {user?.username === "demouser" ? "DEMO FLEET" : "TENANT"}
              </p>
            </div>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span className="pulse p-green" style={{ width: 8, height: 8, display: "inline-block" }} />
            <span style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--green)", letterSpacing: "0.1em" }}>
              SYSTEM NOMINAL
            </span>
          </div>

          <button
            onClick={() => setIsRegisterModalOpen(true)}
            className="btn btn-secondary"
            style={{ fontSize: 12, padding: "6px 14px", gap: 6 }}
          >
            + Register Machine
          </button>

          <a href="/dashboard" style={{ textDecoration: "none" }}>
            <button className="btn btn-primary" style={{ fontSize: 12, padding: "6px 14px", gap: 6 }}>
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#0a0a08" strokeWidth="2.5" strokeLinecap="round">
                <circle cx="12" cy="12" r="1" />
                <circle cx="19" cy="12" r="1" />
                <circle cx="5" cy="12" r="1" />
              </svg>
              Control Room
            </button>
          </a>

          {step !== "select_machine" && (
            <button onClick={handleReset} className="btn btn-secondary" style={{ fontSize: 12, padding: "6px 12px" }}>
              ← Machine Registry
            </button>
          )}

          {/* Sign Out Button */}
          <button
            onClick={() => {
              handleReset();
              logout();
            }}
            className="btn btn-secondary"
            style={{ fontSize: 11, padding: "6px 10px", color: "var(--t3)", gap: 4 }}
            title="Sign out of factory console"
          >
            Sign Out ⎋
          </button>
        </div>
      </header>

      {/* Global Error Notice */}
      {error && step !== "upload_log" && (
        <div style={{ maxWidth: 1100, margin: "16px auto", padding: "0 24px" }}>
          <div
            style={{
              padding: "12px 18px",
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
        </div>
      )}

      {/* ── WORKFLOW VIEWS ── */}
      <AnimatePresence mode="wait">
        {/* PHASE 1: SELECT MACHINE FROM REGISTRY */}
        {step === "select_machine" && (
          <motion.div
            key="select_machine"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.3 }}
          >
            {loadingMachines ? (
              <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", minHeight: "60vh", gap: 16 }}>
                <div className="spinner" />
                <p style={{ fontFamily: "var(--f-mono)", fontSize: 12, color: "var(--t4)" }}>
                  LOADING REGISTERED EQUIPMENT FLEET...
                </p>
              </div>
            ) : (
              <MachineSelector
                machines={machines}
                onSelect={handleSelectMachine}
                onOpenRegisterModal={() => setIsRegisterModalOpen(true)}
              />
            )}
          </motion.div>
        )}

        {/* PHASE 2: UPLOAD LOG FOR SELECTED MACHINE */}
        {step === "upload_log" && selectedMachine && (
          <motion.div
            key="upload_log"
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.3 }}
          >
            <UploadZone
              machine={selectedMachine}
              onUpload={handleUploadLog}
              onBack={() => setStep("select_machine")}
              uploading={uploading}
              error={error}
            />
          </motion.div>
        )}

        {/* PHASE 2.5: SPEC EVALUATION BREAKDOWN (BEFORE DIAGNOSIS) */}
        {step === "spec_evaluation" && selectedMachine && (
          <motion.div
            key="spec_evaluation"
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.3 }}
            style={{ maxWidth: 1100, margin: "36px auto", padding: "0 24px" }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
              <button
                onClick={() => setStep("upload_log")}
                className="btn btn-secondary"
                style={{ fontSize: 12, padding: "6px 14px" }}
              >
                ← Upload Different Log
              </button>
              <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)" }}>
                SESSION: {sessionId.slice(0, 12).toUpperCase()}···
              </span>
            </div>

            <SpecEvaluationTable
              machineName={selectedMachine.machine_name}
              machineType={selectedMachine.machine_type}
              machineId={selectedMachine.machine_id}
              filename={uploadedFilename}
              calculatedHealthScore={calculatedHealthScore}
              readings={annotatedReadings}
              onRunDiagnosis={handleRunDiagnosis}
              isDiagnosing={isDiagnosing}
            />
          </motion.div>
        )}

        {/* PHASE 3: MULTI-AGENT DIAGNOSTICS DASHBOARD */}
        {step === "dashboard" && selectedMachine && (
          <motion.div
            key="dashboard"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3 }}
          >
            <MainDashboard
              sessionId={sessionId}
              machine={selectedMachine}
              allMachines={machines}
              onChangeMachine={handleSelectMachine}
              initialDiagnosis={diagnosis}
              annotatedReadings={annotatedReadings}
              calculatedHealthScore={calculatedHealthScore}
              filename={uploadedFilename}
              onNewScan={handleReset}
            />
          </motion.div>
        )}
      </AnimatePresence>

      {/* Register Machine Modal */}
      <RegisterMachineModal
        isOpen={isRegisterModalOpen}
        onClose={() => setIsRegisterModalOpen(false)}
        onMachineRegistered={handleMachineRegistered}
      />
    </main>
  );
}
