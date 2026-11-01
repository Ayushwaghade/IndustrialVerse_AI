"use client";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAuth } from "@/context/AuthContext";

export default function AuthScreen() {
  const { login, register, loginDemo, error, clearError, isLoading } = useAuth();
  const [tab, setTab] = useState<"login" | "register">("login");

  // Login form state
  const [loginUsername, setLoginUsername] = useState("");
  const [loginPassword, setLoginPassword] = useState("");
  const [showLoginPassword, setShowLoginPassword] = useState(false);

  // Register form state
  const [regFullName, setRegFullName] = useState("");
  const [regUsername, setRegUsername] = useState("");
  const [regEmail, setRegEmail] = useState("");
  const [regPassword, setRegPassword] = useState("");
  const [regConfirmPassword, setRegConfirmPassword] = useState("");
  const [showRegPassword, setShowRegPassword] = useState(false);
  const [localError, setLocalError] = useState("");

  const handleTabChange = (newTab: "login" | "register") => {
    setTab(newTab);
    clearError();
    setLocalError("");
  };

  const handleLoginSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLocalError("");
    clearError();
    if (!loginUsername.trim()) {
      setLocalError("Please enter your username.");
      return;
    }
    if (!loginPassword) {
      setLocalError("Please enter your password.");
      return;
    }
    try {
      await login({ username: loginUsername.trim(), password: loginPassword });
    } catch {
      // Handled in context
    }
  };

  const handleRegisterSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLocalError("");
    clearError();
    if (!regUsername.trim()) {
      setLocalError("Please enter a username.");
      return;
    }
    if (regUsername.trim().length < 3) {
      setLocalError("Username must be at least 3 characters.");
      return;
    }
    if (regPassword.length < 4) {
      setLocalError("Password must be at least 4 characters.");
      return;
    }
    if (regPassword !== regConfirmPassword) {
      setLocalError("Passwords do not match.");
      return;
    }
    try {
      await register({
        username: regUsername.trim(),
        password: regPassword,
        email: regEmail.trim() || undefined,
        full_name: regFullName.trim() || undefined,
      });
    } catch {
      // Handled in context
    }
  };

  const activeError = localError || error;

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "30px 20px",
        background: "radial-gradient(ellipse at 50% 15%, rgba(245,166,35,0.07) 0%, #0a0a08 65%, #050504 100%)",
        position: "relative",
        overflow: "hidden",
      }}
    >
      {/* Background Decorative Grid */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage:
            "linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px)",
          backgroundSize: "44px 44px",
          pointerEvents: "none",
        }}
      />

      {/* Main Container */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        style={{
          width: "100%",
          maxWidth: 460,
          position: "relative",
          zIndex: 1,
        }}
      >
        {/* Brand Header */}
        <div style={{ textAlign: "center", marginBottom: 28 }}>
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              width: 52,
              height: 52,
              borderRadius: 12,
              background: "rgba(245,166,35,0.12)",
              border: "1px solid rgba(245,166,35,0.35)",
              boxShadow: "0 0 24px rgba(245,166,35,0.2)",
              marginBottom: 16,
            }}
          >
            <svg width="30" height="30" viewBox="0 0 34 34" fill="none">
              <rect x="1.5" y="1.5" width="31" height="31" rx="4" stroke="var(--amber)" strokeWidth="1.4" />
              <rect x="7" y="7" width="20" height="20" rx="2" stroke="var(--amber)" strokeWidth="0.7" strokeOpacity="0.4" />
              <circle cx="17" cy="17" r="5" fill="none" stroke="var(--amber)" strokeWidth="1.5" />
              <circle cx="17" cy="17" r="2" fill="var(--amber)" />
              <line x1="17" y1="1.5" x2="17" y2="7" stroke="var(--amber)" strokeWidth="1.3" />
              <line x1="17" y1="27" x2="17" y2="32.5" stroke="var(--amber)" strokeWidth="1.3" />
              <line x1="1.5" y1="17" x2="7" y2="17" stroke="var(--amber)" strokeWidth="1.3" />
              <line x1="27" y1="17" x2="32.5" y2="17" stroke="var(--amber)" strokeWidth="1.3" />
            </svg>
          </div>

          <h1
            style={{
              fontFamily: "var(--f-cond)",
              fontSize: 26,
              fontWeight: 800,
              letterSpacing: "0.1em",
              color: "#f8fafc",
              margin: 0,
              lineHeight: 1.1,
            }}
          >
            INDUSTRY<span style={{ color: "var(--amber)" }}>VERSE AI</span>
          </h1>
          <p
            style={{
              fontFamily: "var(--f-mono)",
              fontSize: 11,
              color: "var(--t4)",
              letterSpacing: "0.12em",
              marginTop: 6,
              textTransform: "uppercase",
            }}
          >
            SECURE ENTERPRISE INDUSTRIAL INTELLIGENCE
          </p>
        </div>

        {/* Auth Card */}
        <div
          style={{
            background: "var(--bg-2)",
            border: "1px solid var(--bd-2)",
            borderRadius: 16,
            padding: "26px 28px",
            backdropFilter: "blur(16px)",
            boxShadow: "0 20px 45px rgba(0,0,0,0.5)",
          }}
        >
          {/* Tabs: Sign In / Create Account */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: 4,
              background: "rgba(0,0,0,0.35)",
              border: "1px solid rgba(255,255,255,0.06)",
              borderRadius: 8,
              padding: 4,
              marginBottom: 20,
            }}
          >
            <button
              type="button"
              onClick={() => handleTabChange("login")}
              style={{
                fontFamily: "var(--f-sans)",
                fontSize: 13,
                fontWeight: 700,
                padding: "8px 0",
                borderRadius: 6,
                border: "none",
                cursor: "pointer",
                background: tab === "login" ? "var(--amber)" : "transparent",
                color: tab === "login" ? "#0a0a08" : "var(--t3)",
                transition: "all 0.18s ease",
              }}
            >
              Sign In
            </button>
            <button
              type="button"
              onClick={() => handleTabChange("register")}
              style={{
                fontFamily: "var(--f-sans)",
                fontSize: 13,
                fontWeight: 700,
                padding: "8px 0",
                borderRadius: 6,
                border: "none",
                cursor: "pointer",
                background: tab === "register" ? "var(--amber)" : "transparent",
                color: tab === "register" ? "#0a0a08" : "var(--t3)",
                transition: "all 0.18s ease",
              }}
            >
              Create Account
            </button>
          </div>

          {/* Error Banner */}
          {activeError && (
            <motion.div
              initial={{ opacity: 0, y: -6 }}
              animate={{ opacity: 1, y: 0 }}
              style={{
                background: "rgba(239,68,68,0.14)",
                border: "1px solid rgba(239,68,68,0.35)",
                borderRadius: 8,
                padding: "10px 14px",
                marginBottom: 16,
                display: "flex",
                alignItems: "flex-start",
                gap: 8,
              }}
            >
              <span style={{ color: "#ef4444", fontSize: 13 }}>⚠</span>
              <p
                style={{
                  fontFamily: "var(--f-mono)",
                  fontSize: 11,
                  color: "#f87171",
                  margin: 0,
                  lineHeight: 1.45,
                }}
              >
                {activeError}
              </p>
            </motion.div>
          )}

          {/* Form Switching */}
          <AnimatePresence mode="wait">
            {tab === "login" ? (
              <motion.form
                key="login-form"
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 10 }}
                transition={{ duration: 0.2 }}
                onSubmit={handleLoginSubmit}
                style={{ display: "flex", flexDirection: "column", gap: 14 }}
              >
                <div>
                  <label
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 10,
                      fontWeight: 700,
                      color: "var(--t3)",
                      letterSpacing: "0.08em",
                      textTransform: "uppercase",
                      display: "block",
                      marginBottom: 6,
                    }}
                  >
                    Username
                  </label>
                  <input
                    type="text"
                    value={loginUsername}
                    onChange={(e) => setLoginUsername(e.target.value)}
                    placeholder="e.g. demouser or your username"
                    disabled={isLoading}
                    className="inp"
                    style={{
                      width: "100%",
                      padding: "10px 12px",
                      fontSize: 13,
                      background: "rgba(0,0,0,0.4)",
                      borderColor: "rgba(255,255,255,0.12)",
                      borderRadius: 6,
                      color: "#f8fafc",
                    }}
                  />
                </div>

                <div>
                  <label
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 10,
                      fontWeight: 700,
                      color: "var(--t3)",
                      letterSpacing: "0.08em",
                      textTransform: "uppercase",
                      display: "block",
                      marginBottom: 6,
                    }}
                  >
                    Password
                  </label>
                  <div style={{ position: "relative" }}>
                    <input
                      type={showLoginPassword ? "text" : "password"}
                      value={loginPassword}
                      onChange={(e) => setLoginPassword(e.target.value)}
                      placeholder="••••••••"
                      disabled={isLoading}
                      className="inp"
                      style={{
                        width: "100%",
                        padding: "10px 38px 10px 12px",
                        fontSize: 13,
                        background: "rgba(0,0,0,0.4)",
                        borderColor: "rgba(255,255,255,0.12)",
                        borderRadius: 6,
                        color: "#f8fafc",
                      }}
                    />
                    <button
                      type="button"
                      onClick={() => setShowLoginPassword(!showLoginPassword)}
                      style={{
                        position: "absolute",
                        right: 10,
                        top: "50%",
                        transform: "translateY(-50%)",
                        background: "transparent",
                        border: "none",
                        color: "var(--t4)",
                        cursor: "pointer",
                        fontSize: 12,
                        padding: 2,
                      }}
                    >
                      {showLoginPassword ? "👁" : "👁‍🗨"}
                    </button>
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className="btn btn-primary"
                  style={{
                    width: "100%",
                    padding: "11px 0",
                    fontSize: 13,
                    fontWeight: 700,
                    marginTop: 6,
                    cursor: isLoading ? "wait" : "pointer",
                  }}
                >
                  {isLoading ? (
                    <>
                      <div className="spinner" style={{ width: 14, height: 14, borderWidth: 2 }} />
                      Authenticating...
                    </>
                  ) : (
                    "Sign In to Plant Console"
                  )}
                </button>
              </motion.form>
            ) : (
              <motion.form
                key="register-form"
                initial={{ opacity: 0, x: 10 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -10 }}
                transition={{ duration: 0.2 }}
                onSubmit={handleRegisterSubmit}
                style={{ display: "flex", flexDirection: "column", gap: 12 }}
              >
                <div>
                  <label
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 10,
                      fontWeight: 700,
                      color: "var(--t3)",
                      letterSpacing: "0.08em",
                      textTransform: "uppercase",
                      display: "block",
                      marginBottom: 4,
                    }}
                  >
                    Full Name (Optional)
                  </label>
                  <input
                    type="text"
                    value={regFullName}
                    onChange={(e) => setRegFullName(e.target.value)}
                    placeholder="e.g. John Doe"
                    disabled={isLoading}
                    className="inp"
                    style={{
                      width: "100%",
                      padding: "9px 12px",
                      fontSize: 13,
                      background: "rgba(0,0,0,0.4)",
                      borderColor: "rgba(255,255,255,0.12)",
                      borderRadius: 6,
                      color: "#f8fafc",
                    }}
                  />
                </div>

                <div>
                  <label
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 10,
                      fontWeight: 700,
                      color: "var(--t3)",
                      letterSpacing: "0.08em",
                      textTransform: "uppercase",
                      display: "block",
                      marginBottom: 4,
                    }}
                  >
                    Username *
                  </label>
                  <input
                    type="text"
                    value={regUsername}
                    onChange={(e) => setRegUsername(e.target.value)}
                    placeholder="Choose unique username"
                    disabled={isLoading}
                    className="inp"
                    style={{
                      width: "100%",
                      padding: "9px 12px",
                      fontSize: 13,
                      background: "rgba(0,0,0,0.4)",
                      borderColor: "rgba(255,255,255,0.12)",
                      borderRadius: 6,
                      color: "#f8fafc",
                    }}
                  />
                </div>

                <div>
                  <label
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 10,
                      fontWeight: 700,
                      color: "var(--t3)",
                      letterSpacing: "0.08em",
                      textTransform: "uppercase",
                      display: "block",
                      marginBottom: 4,
                    }}
                  >
                    Email Address (Optional)
                  </label>
                  <input
                    type="email"
                    value={regEmail}
                    onChange={(e) => setRegEmail(e.target.value)}
                    placeholder="engineer@plant.com"
                    disabled={isLoading}
                    className="inp"
                    style={{
                      width: "100%",
                      padding: "9px 12px",
                      fontSize: 13,
                      background: "rgba(0,0,0,0.4)",
                      borderColor: "rgba(255,255,255,0.12)",
                      borderRadius: 6,
                      color: "#f8fafc",
                    }}
                  />
                </div>

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                  <div>
                    <label
                      style={{
                        fontFamily: "var(--f-mono)",
                        fontSize: 10,
                        fontWeight: 700,
                        color: "var(--t3)",
                        letterSpacing: "0.08em",
                        textTransform: "uppercase",
                        display: "block",
                        marginBottom: 4,
                      }}
                    >
                      Password *
                    </label>
                    <input
                      type={showRegPassword ? "text" : "password"}
                      value={regPassword}
                      onChange={(e) => setRegPassword(e.target.value)}
                      placeholder="Min 4 chars"
                      disabled={isLoading}
                      className="inp"
                      style={{
                        width: "100%",
                        padding: "9px 12px",
                        fontSize: 13,
                        background: "rgba(0,0,0,0.4)",
                        borderColor: "rgba(255,255,255,0.12)",
                        borderRadius: 6,
                        color: "#f8fafc",
                      }}
                    />
                  </div>
                  <div>
                    <label
                      style={{
                        fontFamily: "var(--f-mono)",
                        fontSize: 10,
                        fontWeight: 700,
                        color: "var(--t3)",
                        letterSpacing: "0.08em",
                        textTransform: "uppercase",
                        display: "block",
                        marginBottom: 4,
                      }}
                    >
                      Confirm *
                    </label>
                    <input
                      type={showRegPassword ? "text" : "password"}
                      value={regConfirmPassword}
                      onChange={(e) => setRegConfirmPassword(e.target.value)}
                      placeholder="Repeat password"
                      disabled={isLoading}
                      className="inp"
                      style={{
                        width: "100%",
                        padding: "9px 12px",
                        fontSize: 13,
                        background: "rgba(0,0,0,0.4)",
                        borderColor: "rgba(255,255,255,0.12)",
                        borderRadius: 6,
                        color: "#f8fafc",
                      }}
                    />
                  </div>
                </div>

                <div style={{ display: "flex", alignItems: "center", gap: 6, margin: "2px 0 6px" }}>
                  <input
                    type="checkbox"
                    id="showRegPass"
                    checked={showRegPassword}
                    onChange={(e) => setShowRegPassword(e.target.checked)}
                    style={{ cursor: "pointer" }}
                  />
                  <label htmlFor="showRegPass" style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)", cursor: "pointer" }}>
                    Show passwords
                  </label>
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className="btn btn-primary"
                  style={{
                    width: "100%",
                    padding: "11px 0",
                    fontSize: 13,
                    fontWeight: 700,
                    cursor: isLoading ? "wait" : "pointer",
                  }}
                >
                  {isLoading ? (
                    <>
                      <div className="spinner" style={{ width: 14, height: 14, borderWidth: 2 }} />
                      Registering Tenant...
                    </>
                  ) : (
                    "Register & Create Workspace"
                  )}
                </button>
              </motion.form>
            )}
          </AnimatePresence>

          {/* Divider */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 12,
              margin: "22px 0 16px",
            }}
          >
            <div style={{ flex: 1, height: 1, background: "rgba(255,255,255,0.08)" }} />
            <span style={{ fontFamily: "var(--f-mono)", fontSize: 10, color: "var(--t4)", textTransform: "uppercase" }}>
              OR DEMO ACCESS
            </span>
            <div style={{ flex: 1, height: 1, background: "rgba(255,255,255,0.08)" }} />
          </div>

          {/* 1-Click Demo Operator Button */}
          <div
            style={{
              background: "rgba(245,166,35,0.06)",
              border: "1px solid rgba(245,166,35,0.3)",
              borderRadius: 10,
              padding: "14px 16px",
              display: "flex",
              flexDirection: "column",
              gap: 10,
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                <span style={{ fontSize: 15 }}>⚡</span>
                <span style={{ fontFamily: "var(--font-display)", fontSize: 13, fontWeight: 700, color: "#f8fafc" }}>
                  Demo Operator Access
                </span>
              </div>
              <span
                style={{
                  fontFamily: "var(--f-mono)",
                  fontSize: 10,
                  color: "var(--amber)",
                  background: "var(--amber-dim)",
                  padding: "2px 8px",
                  borderRadius: 4,
                  fontWeight: 600,
                  border: "1px solid rgba(245,166,35,0.3)",
                }}
              >
                4 ASSETS READY
              </span>
            </div>
            <p style={{ fontFamily: "var(--f-sans)", fontSize: 11, color: "var(--t3)", margin: 0, lineHeight: 1.45 }}>
              Instant login as <strong style={{ color: "var(--amber)" }}>demouser</strong> with 4 pre-configured industrial machines (Conveyor, Turbine, Pump, Motor) and sample telemetry logs.
            </p>
            <button
              type="button"
              onClick={loginDemo}
              disabled={isLoading}
              style={{
                width: "100%",
                padding: "10px 0",
                fontSize: 12,
                fontWeight: 700,
                fontFamily: "var(--f-mono)",
                letterSpacing: "0.06em",
                textTransform: "uppercase",
                borderRadius: 6,
                border: "1px solid var(--amber)",
                background: "linear-gradient(135deg, rgba(245,166,35,0.2) 0%, rgba(229,151,23,0.35) 100%)",
                color: "var(--amber)",
                cursor: isLoading ? "wait" : "pointer",
                transition: "all 0.18s ease",
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.background = "var(--amber)";
                e.currentTarget.style.color = "#0a0a08";
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.background = "linear-gradient(135deg, rgba(245,166,35,0.2) 0%, rgba(229,151,23,0.35) 100%)";
                e.currentTarget.style.color = "var(--amber)";
              }}
            >
              Launch as Demo Operator (demouser) →
            </button>
          </div>
        </div>

        {/* Footer info */}
        <p
          style={{
            fontFamily: "var(--f-mono)",
            fontSize: 10,
            color: "var(--t4)",
            textAlign: "center",
            marginTop: 18,
          }}
        >
          JWT Cryptographic Signature · Multi-Tenant Isolated Storage
        </p>
      </motion.div>
    </div>
  );
}
