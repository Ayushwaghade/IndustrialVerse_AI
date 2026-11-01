"use client";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { registerMachine, ParameterSpec } from "@/lib/api";

interface Props {
  isOpen: boolean;
  onClose: () => void;
  onMachineRegistered: (machineId: string) => void;
}

interface ParamRow {
  name: string;
  unit: string;
  rated: number;
  max: number;
  min: number;
}

const MACHINE_PRESETS: Record<string, { label: string; defaultParams: ParamRow[] }> = {
  "Conveyor Belt": {
    label: "Conveyor Belt (No RPM, No Pressure)",
    defaultParams: [
      { name: "belt_speed", unit: "m/s", rated: 2.5, max: 4.0, min: 0.5 },
      { name: "belt_tension", unit: "N", rated: 800, max: 1200, min: 400 },
      { name: "load_weight", unit: "kg", rated: 500, max: 800, min: 0 },
      { name: "temperature", unit: "°C", rated: 45, max: 75, min: 10 },
      { name: "vibration", unit: "mm/s", rated: 1.2, max: 4.0, min: 0 },
      { name: "voltage", unit: "V", rated: 400, max: 420, min: 380 },
      { name: "current", unit: "A", rated: 12, max: 18, min: 2 },
    ],
  },
  "Steam Turbine": {
    label: "Steam Turbine (High RPM & PSI)",
    defaultParams: [
      { name: "rpm", unit: "RPM", rated: 3600, max: 3750, min: 3400 },
      { name: "steam_pressure", unit: "PSI", rated: 600, max: 750, min: 500 },
      { name: "inlet_temperature", unit: "°C", rated: 480, max: 540, min: 420 },
      { name: "exhaust_temperature", unit: "°C", rated: 120, max: 160, min: 90 },
      { name: "vibration", unit: "mm/s", rated: 1.8, max: 4.5, min: 0 },
      { name: "bearing_temperature", unit: "°C", rated: 65, max: 95, min: 25 },
    ],
  },
  "Hydraulic Press": {
    label: "Hydraulic Press (Tonnage & Bar)",
    defaultParams: [
      { name: "hydraulic_pressure", unit: "bar", rated: 210, max: 280, min: 150 },
      { name: "ram_force", unit: "kN", rated: 1200, max: 1500, min: 600 },
      { name: "cycle_time", unit: "s", rated: 14.5, max: 22.0, min: 8.0 },
      { name: "oil_temperature", unit: "°C", rated: 50, max: 75, min: 20 },
      { name: "oil_viscosity", unit: "cSt", rated: 46, max: 68, min: 32 },
    ],
  },
  "Centrifugal Pump": {
    label: "Centrifugal Pump (Flow & Head)",
    defaultParams: [
      { name: "flow_rate", unit: "m³/h", rated: 120, max: 160, min: 80 },
      { name: "head_pressure", unit: "bar", rated: 8.5, max: 12.0, min: 5.0 },
      { name: "rpm", unit: "RPM", rated: 2950, max: 3100, min: 2800 },
      { name: "vibration", unit: "mm/s", rated: 2.1, max: 4.5, min: 0 },
      { name: "motor_current", unit: "A", rated: 45, max: 62, min: 10 },
      { name: "bearing_temp", unit: "°C", rated: 55, max: 80, min: 20 },
    ],
  },
  "Electric Motor": {
    label: "Electric Induction Motor",
    defaultParams: [
      { name: "rpm", unit: "RPM", rated: 1480, max: 1550, min: 1400 },
      { name: "winding_temperature", unit: "°C", rated: 80, max: 130, min: 25 },
      { name: "voltage", unit: "V", rated: 415, max: 440, min: 380 },
      { name: "current", unit: "A", rated: 28, max: 38, min: 5 },
      { name: "vibration", unit: "mm/s", rated: 1.5, max: 3.5, min: 0 },
      { name: "power_factor", unit: "cos φ", rated: 0.88, max: 0.95, min: 0.75 },
    ],
  },
  Custom: {
    label: "Custom Industrial Asset",
    defaultParams: [
      { name: "temperature", unit: "°C", rated: 60, max: 85, min: 15 },
      { name: "vibration", unit: "mm/s", rated: 1.5, max: 4.0, min: 0 },
    ],
  },
};

export default function RegisterMachineModal({ isOpen, onClose, onMachineRegistered }: Props) {
  const [machineName, setMachineName] = useState("");
  const [machineId, setMachineId] = useState("");
  const [machineType, setMachineType] = useState("Conveyor Belt");
  const [manufacturer, setManufacturer] = useState("");
  const [modelNumber, setModelNumber] = useState("");
  const [location, setLocation] = useState("");
  const [notes, setNotes] = useState("");
  const [parameters, setParameters] = useState<ParamRow[]>(MACHINE_PRESETS["Conveyor Belt"].defaultParams);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleTypeChange = (type: string) => {
    setMachineType(type);
    if (MACHINE_PRESETS[type]) {
      setParameters(JSON.parse(JSON.stringify(MACHINE_PRESETS[type].defaultParams)));
    }
  };

  const handleParamChange = (index: number, field: keyof ParamRow, val: any) => {
    setParameters((prev) => {
      const next = [...prev];
      next[index] = { ...next[index], [field]: val };
      return next;
    });
  };

  const addParameter = () => {
    setParameters((prev) => [
      ...prev,
      { name: `param_${prev.length + 1}`, unit: "", rated: 100, max: 150, min: 0 },
    ]);
  };

  const removeParameter = (index: number) => {
    setParameters((prev) => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!machineName.trim()) {
      setError("Machine name is required.");
      return;
    }
    if (parameters.length === 0) {
      setError("Please define at least one operating parameter.");
      return;
    }

    // Build rated_parameters dictionary
    const ratedParamsDict: Record<string, ParameterSpec> = {};
    for (const p of parameters) {
      const key = p.name.trim().toLowerCase().replace(/\s+/g, "_");
      if (!key) continue;
      ratedParamsDict[key] = {
        unit: p.unit.trim() || "-",
        rated: Number(p.rated) || 0,
        max: Number(p.max) || 0,
        min: Number(p.min) || 0,
      };
    }

    setLoading(true);
    setError("");

    try {
      const res = await registerMachine({
        machine_name: machineName.trim(),
        machine_type: machineType,
        machine_id: machineId.trim() || undefined,
        manufacturer: manufacturer.trim() || undefined,
        model_number: modelNumber.trim() || undefined,
        location: location.trim() || undefined,
        notes: notes.trim() || undefined,
        rated_parameters: ratedParamsDict,
      });

      onMachineRegistered(res.data.machine_id);
      onClose();
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Registration failed. Please check backend status.");
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <div
        style={{
          position: "fixed",
          inset: 0,
          background: "rgba(0,0,0,0.75)",
          backdropFilter: "blur(8px)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          zIndex: 100,
          padding: "20px",
        }}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 15 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 15 }}
          transition={{ duration: 0.25 }}
          style={{
            background: "var(--bg-2)",
            border: "1px solid rgba(245,166,35,0.35)",
            borderRadius: 10,
            width: "100%",
            maxWidth: 840,
            maxHeight: "90vh",
            display: "flex",
            flexDirection: "column",
            overflow: "hidden",
            boxShadow: "0 25px 50px -12px rgba(0, 0, 0, 0.8)",
          }}
        >
          {/* Modal Header */}
          <div
            style={{
              padding: "18px 24px",
              background: "var(--bg-3)",
              borderBottom: "1px solid rgba(255,255,255,0.08)",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
                <span className="pulse p-green" style={{ width: 7, height: 7, display: "inline-block" }} />
                <span
                  style={{
                    fontFamily: "var(--f-mono)",
                    fontSize: 10,
                    letterSpacing: "0.14em",
                    color: "var(--amber)",
                    fontWeight: 700,
                  }}
                >
                  PHASE 1: MACHINE REGISTRY
                </span>
              </div>
              <h2
                style={{
                  fontFamily: "var(--font-display)",
                  fontSize: 20,
                  fontWeight: 700,
                  color: "#f8fafc",
                }}
              >
                Register New Equipment & Rated Specifications
              </h2>
            </div>
            <button
              onClick={onClose}
              style={{
                background: "transparent",
                border: "none",
                color: "var(--t4)",
                fontSize: 24,
                cursor: "pointer",
                lineHeight: 1,
              }}
            >
              ×
            </button>
          </div>

          {/* Modal Body (Scrollable) */}
          <form
            onSubmit={handleSubmit}
            style={{
              flex: 1,
              overflowY: "auto",
              padding: "24px",
              display: "flex",
              flexDirection: "column",
              gap: 24,
            }}
          >
            {/* 1. Identity & Classification */}
            <div>
              <p
                style={{
                  fontFamily: "var(--f-mono)",
                  fontSize: 11,
                  color: "var(--blue-light)",
                  letterSpacing: "0.1em",
                  textTransform: "uppercase",
                  marginBottom: 12,
                }}
              >
                1. Equipment Identity & Preset
              </p>

              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
                <div>
                  <label
                    style={{
                      display: "block",
                      fontFamily: "var(--f-mono)",
                      fontSize: 11,
                      color: "var(--t3)",
                      marginBottom: 6,
                    }}
                  >
                    Machine Type (Preset Schema)
                  </label>
                  <select
                    value={machineType}
                    onChange={(e) => handleTypeChange(e.target.value)}
                    style={{
                      width: "100%",
                      padding: "9px 12px",
                      background: "rgba(15,23,42,0.8)",
                      border: "1px solid rgba(255,255,255,0.12)",
                      borderRadius: 6,
                      color: "#f8fafc",
                      fontFamily: "var(--f-sans)",
                      fontSize: 13,
                    }}
                  >
                    {Object.keys(MACHINE_PRESETS).map((t) => (
                      <option key={t} value={t}>
                        {MACHINE_PRESETS[t].label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label
                    style={{
                      display: "block",
                      fontFamily: "var(--f-mono)",
                      fontSize: 11,
                      color: "var(--t3)",
                      marginBottom: 6,
                    }}
                  >
                    Machine Name *
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. Conveyor Belt Line-2"
                    value={machineName}
                    onChange={(e) => setMachineName(e.target.value)}
                    style={{
                      width: "100%",
                      padding: "9px 12px",
                      background: "rgba(15,23,42,0.8)",
                      border: "1px solid rgba(255,255,255,0.12)",
                      borderRadius: 6,
                      color: "#f8fafc",
                      fontFamily: "var(--f-sans)",
                      fontSize: 13,
                    }}
                  />
                </div>

                <div>
                  <label
                    style={{
                      display: "block",
                      fontFamily: "var(--f-mono)",
                      fontSize: 11,
                      color: "var(--t3)",
                      marginBottom: 6,
                    }}
                  >
                    Machine ID (Optional - auto-generated if blank)
                  </label>
                  <input
                    type="text"
                    placeholder="e.g. MCH-C002"
                    value={machineId}
                    onChange={(e) => setMachineId(e.target.value)}
                    style={{
                      width: "100%",
                      padding: "9px 12px",
                      background: "rgba(15,23,42,0.8)",
                      border: "1px solid rgba(255,255,255,0.12)",
                      borderRadius: 6,
                      color: "#f8fafc",
                      fontFamily: "var(--f-sans)",
                      fontSize: 13,
                    }}
                  />
                </div>

                <div>
                  <label
                    style={{
                      display: "block",
                      fontFamily: "var(--f-mono)",
                      fontSize: 11,
                      color: "var(--t3)",
                      marginBottom: 6,
                    }}
                  >
                    Location / Production Line
                  </label>
                  <input
                    type="text"
                    placeholder="e.g. Plant 2 - Section C"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    style={{
                      width: "100%",
                      padding: "9px 12px",
                      background: "rgba(15,23,42,0.8)",
                      border: "1px solid rgba(255,255,255,0.12)",
                      borderRadius: 6,
                      color: "#f8fafc",
                      fontFamily: "var(--f-sans)",
                      fontSize: 13,
                    }}
                  />
                </div>
              </div>
            </div>

            {/* 2. Rated Operating Parameters */}
            <div>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: 10,
                }}
              >
                <div>
                  <p
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 11,
                      color: "var(--blue-light)",
                      letterSpacing: "0.1em",
                      textTransform: "uppercase",
                    }}
                  >
                    2. Rated Operating Parameters & Safety Thresholds
                  </p>
                  <p style={{ fontFamily: "var(--f-sans)", fontSize: 12, color: "var(--t4)", marginTop: 2 }}>
                    Define the manufacturer baseline. AI compares uploaded logs against these to calculate health and flag anomalies.
                  </p>
                </div>

                <button
                  type="button"
                  onClick={addParameter}
                  className="btn btn-secondary"
                  style={{
                    padding: "5px 12px",
                    fontSize: 11,
                    gap: 4,
                  }}
                >
                  + Add Parameter
                </button>
              </div>

              {/* Parameters Table */}
              <div
                style={{
                  background: "rgba(0,0,0,0.3)",
                  border: "1px solid rgba(255,255,255,0.08)",
                  borderRadius: 8,
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "1.8fr 1fr 1fr 1fr 1fr 40px",
                    gap: 8,
                    padding: "8px 12px",
                    background: "rgba(255,255,255,0.03)",
                    borderBottom: "1px solid rgba(255,255,255,0.08)",
                    fontFamily: "var(--f-mono)",
                    fontSize: 10,
                    color: "var(--t4)",
                    textTransform: "uppercase",
                  }}
                >
                  <span>Parameter Name</span>
                  <span>Unit</span>
                  <span>Rated Baseline</span>
                  <span>Min Safe</span>
                  <span>Max Safe</span>
                  <span />
                </div>

                <div style={{ display: "flex", flexDirection: "column" }}>
                  {parameters.map((p, i) => (
                    <div
                      key={i}
                      style={{
                        display: "grid",
                        gridTemplateColumns: "1.8fr 1fr 1fr 1fr 1fr 40px",
                        gap: 8,
                        padding: "8px 12px",
                        alignItems: "center",
                        borderBottom: "1px solid rgba(255,255,255,0.04)",
                      }}
                    >
                      <input
                        type="text"
                        value={p.name}
                        onChange={(e) => handleParamChange(i, "name", e.target.value)}
                        placeholder="param_name"
                        style={{
                          background: "rgba(15,23,42,0.6)",
                          border: "1px solid rgba(255,255,255,0.1)",
                          borderRadius: 4,
                          padding: "6px 8px",
                          color: "#f8fafc",
                          fontFamily: "var(--f-mono)",
                          fontSize: 12,
                        }}
                      />
                      <input
                        type="text"
                        value={p.unit}
                        onChange={(e) => handleParamChange(i, "unit", e.target.value)}
                        placeholder="e.g. °C, RPM"
                        style={{
                          background: "rgba(15,23,42,0.6)",
                          border: "1px solid rgba(255,255,255,0.1)",
                          borderRadius: 4,
                          padding: "6px 8px",
                          color: "var(--blue-light)",
                          fontFamily: "var(--f-mono)",
                          fontSize: 12,
                        }}
                      />
                      <input
                        type="number"
                        step="any"
                        value={p.rated}
                        onChange={(e) => handleParamChange(i, "rated", e.target.value)}
                        style={{
                          background: "rgba(15,23,42,0.6)",
                          border: "1px solid rgba(255,255,255,0.1)",
                          borderRadius: 4,
                          padding: "6px 8px",
                          color: "#f8fafc",
                          fontFamily: "var(--f-mono)",
                          fontSize: 12,
                        }}
                      />
                      <input
                        type="number"
                        step="any"
                        value={p.min}
                        onChange={(e) => handleParamChange(i, "min", e.target.value)}
                        style={{
                          background: "rgba(15,23,42,0.6)",
                          border: "1px solid rgba(255,255,255,0.1)",
                          borderRadius: 4,
                          padding: "6px 8px",
                          color: "#f8fafc",
                          fontFamily: "var(--f-mono)",
                          fontSize: 12,
                        }}
                      />
                      <input
                        type="number"
                        step="any"
                        value={p.max}
                        onChange={(e) => handleParamChange(i, "max", e.target.value)}
                        style={{
                          background: "rgba(15,23,42,0.6)",
                          border: "1px solid rgba(255,255,255,0.1)",
                          borderRadius: 4,
                          padding: "6px 8px",
                          color: "#f8fafc",
                          fontFamily: "var(--f-mono)",
                          fontSize: 12,
                        }}
                      />
                      <button
                        type="button"
                        onClick={() => removeParameter(i)}
                        title="Remove parameter"
                        style={{
                          background: "transparent",
                          border: "none",
                          color: "var(--red)",
                          cursor: "pointer",
                          fontSize: 16,
                          lineHeight: 1,
                        }}
                      >
                        🗑
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Error Message */}
            {error && (
              <div
                style={{
                  background: "rgba(239,68,68,0.12)",
                  border: "1px solid rgba(239,68,68,0.3)",
                  borderRadius: 6,
                  padding: "10px 14px",
                  color: "var(--red)",
                  fontFamily: "var(--f-mono)",
                  fontSize: 12,
                }}
              >
                ⚠ {error}
              </div>
            )}

            {/* Footer Buttons */}
            <div
              style={{
                display: "flex",
                justifyContent: "flex-end",
                gap: 12,
                borderTop: "1px solid rgba(255,255,255,0.08)",
                paddingTop: 16,
              }}
            >
              <button
                type="button"
                onClick={onClose}
                className="btn btn-secondary"
                style={{ fontSize: 13, padding: "8px 16px" }}
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                className="btn btn-primary"
                style={{ fontSize: 13, padding: "8px 20px" }}
              >
                {loading ? "Registering Machine..." : "Register & Save Machine"}
              </button>
            </div>
          </form>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
