"use client";
import React, { useState, useRef } from "react";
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
      { name: "rpm", unit: "RPM", rated: 3000, max: 3750, min: 2500 },
      { name: "steam_pressure", unit: "PSI", rated: 320, max: 450, min: 200 },
      { name: "steam_inlet_temp", unit: "°C", rated: 480, max: 540, min: 400 },
      { name: "casing_temp", unit: "°C", rated: 190, max: 240, min: 100 },
      { name: "vibration", unit: "mm/s", rated: 3.5, max: 5.5, min: 0 },
      { name: "generator_current", unit: "A", rated: 175, max: 220, min: 50 },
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
  "CNC Milling Center": {
    label: "CNC 5-Axis Milling Center",
    defaultParams: [
      { name: "spindle_rpm", unit: "RPM", rated: 12000, max: 15000, min: 8000 },
      { name: "spindle_load", unit: "%", rated: 45, max: 85, min: 0 },
      { name: "feed_rate", unit: "mm/min", rated: 1800, max: 3000, min: 200 },
      { name: "coolant_pressure", unit: "bar", rated: 20, max: 35, min: 12 },
      { name: "spindle_temp", unit: "°C", rated: 48, max: 75, min: 15 },
      { name: "vibration", unit: "mm/s", rated: 0.9, max: 2.8, min: 0 },
    ],
  },
  "Industrial Boiler": {
    label: "Industrial Steam Boiler",
    defaultParams: [
      { name: "steam_pressure", unit: "bar", rated: 16.0, max: 22.0, min: 10.0 },
      { name: "steam_temp", unit: "°C", rated: 205, max: 250, min: 160 },
      { name: "flue_gas_temp", unit: "°C", rated: 160, max: 210, min: 120 },
      { name: "feedwater_flow", unit: "t/h", rated: 25.0, max: 32.0, min: 15.0 },
      { name: "water_level_pct", unit: "%", rated: 50.0, max: 75.0, min: 25.0 },
      { name: "o2_flue_pct", unit: "%", rated: 3.5, max: 5.5, min: 1.8 },
    ],
  },
  "Control Valve": {
    label: "Flow Control Valve (Position & Pressure)",
    defaultParams: [
      { name: "valve_position", unit: "%", rated: 65.0, max: 75.0, min: 20.0 },
      { name: "inlet_pressure", unit: "PSI", rated: 95.0, max: 115.0, min: 75.0 },
      { name: "outlet_pressure", unit: "PSI", rated: 45.0, max: 55.0, min: 38.0 },
      { name: "fluid_temp", unit: "°C", rated: 52.0, max: 70.0, min: 20.0 },
      { name: "flow_rate", unit: "m³/h", rated: 85.0, max: 100.0, min: 75.0 },
      { name: "actuator_pressure", unit: "bar", rated: 4.2, max: 5.0, min: 3.2 },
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

/**
 * Intelligent helper to extract clean parameter name, infer engineering unit,
 * and calculate rated, min, and max limits from observed numbers.
 */
function inferUnitAndLimits(rawName: string, values: number[]) {
  const lower = rawName.toLowerCase();
  let unit = "";
  let cleanName = rawName.trim();

  // 1. Detect unit from common column suffixes (e.g. belt_speed_mps, casing_temp_c, steam_pressure_psi)
  if (lower.endsWith("_mps") || lower.endsWith("_m/s")) {
    unit = "m/s";
    cleanName = cleanName.replace(/_(mps|m\/s)$/i, "");
  } else if (lower.endsWith("_mms") || lower.endsWith("_mm/s")) {
    unit = "mm/s";
    cleanName = cleanName.replace(/_(mms|mm\/s)$/i, "");
  } else if (lower.endsWith("_psi")) {
    unit = "PSI";
    cleanName = cleanName.replace(/_psi$/i, "");
  } else if (lower.endsWith("_bar")) {
    unit = "bar";
    cleanName = cleanName.replace(/_bar$/i, "");
  } else if (lower.endsWith("_c") || lower.endsWith("_degc") || lower.endsWith("_deg_c")) {
    unit = "°C";
    cleanName = cleanName.replace(/_(c|degc|deg_c)$/i, "");
  } else if (lower.endsWith("_f") || lower.endsWith("_degf")) {
    unit = "°F";
    cleanName = cleanName.replace(/_(f|degf)$/i, "");
  } else if (lower.endsWith("_a") || lower.endsWith("_amps") || lower.endsWith("_amp")) {
    unit = "A";
    cleanName = cleanName.replace(/_(a|amps|amp)$/i, "");
  } else if (lower.endsWith("_v") || lower.endsWith("_volts")) {
    unit = "V";
    cleanName = cleanName.replace(/_(v|volts)$/i, "");
  } else if (lower.endsWith("_n") || lower.endsWith("_newtons")) {
    unit = "N";
    cleanName = cleanName.replace(/_(n|newtons)$/i, "");
  } else if (lower.endsWith("_kn")) {
    unit = "kN";
    cleanName = cleanName.replace(/_kn$/i, "");
  } else if (lower.endsWith("_kg")) {
    unit = "kg";
    cleanName = cleanName.replace(/_kg$/i, "");
  } else if (lower.endsWith("_rpm")) {
    unit = "RPM";
    cleanName = cleanName.replace(/_rpm$/i, "");
  } else if (lower.endsWith("_m3h") || lower.endsWith("_m3/h") || lower.endsWith("_m3ph")) {
    unit = "m³/h";
    cleanName = cleanName.replace(/_(m3h|m3\/h|m3ph)$/i, "");
  } else if (lower.endsWith("_kw")) {
    unit = "kW";
    cleanName = cleanName.replace(/_kw$/i, "");
  } else if (lower.endsWith("_hz")) {
    unit = "Hz";
    cleanName = cleanName.replace(/_hz$/i, "");
  } else if (lower.endsWith("_pct") || lower.endsWith("_percent")) {
    unit = "%";
    cleanName = cleanName.replace(/_(pct|percent)$/i, "");
  } else if (lower.endsWith("_s") || lower.endsWith("_sec")) {
    unit = "s";
    cleanName = cleanName.replace(/_(s|sec)$/i, "");
  }

  // 2. Fallback keyword heuristic if suffix didn't specify unit
  const cleanLower = cleanName.toLowerCase();
  if (!unit) {
    if (cleanLower.includes("temp")) unit = "°C";
    else if (cleanLower.includes("vib")) unit = "mm/s";
    else if (cleanLower.includes("speed") || cleanLower.includes("velocity")) unit = cleanLower.includes("rpm") ? "RPM" : "m/s";
    else if (cleanLower.includes("rpm")) unit = "RPM";
    else if (cleanLower.includes("pressure") || cleanLower.includes("head")) unit = cleanLower.includes("psi") ? "PSI" : "bar";
    else if (cleanLower.includes("current") || cleanLower.includes("amp")) unit = "A";
    else if (cleanLower.includes("volt")) unit = "V";
    else if (cleanLower.includes("tension") || cleanLower.includes("force")) unit = cleanLower.includes("ram") ? "kN" : "N";
    else if (cleanLower.includes("flow")) unit = "m³/h";
    else if (cleanLower.includes("load") || cleanLower.includes("weight")) unit = cleanLower.includes("pct") ? "%" : "kg";
    else if (cleanLower.includes("time") || cleanLower.includes("cycle")) unit = "s";
    else if (cleanLower.includes("power")) unit = "kW";
    else if (cleanLower.includes("factor")) unit = "cos φ";
    else unit = "-";
  }

  // 3. Infer rated target and safe bounds from observed numbers
  let rated = 100;
  let min = 0;
  let max = 150;

  if (values && values.length > 0) {
    const validNums = values.filter((v) => !isNaN(v) && isFinite(v));
    if (validNums.length > 0) {
      const sum = validNums.reduce((a, b) => a + b, 0);
      const avg = sum / validNums.length;
      const obsMin = Math.min(...validNums);
      const obsMax = Math.max(...validNums);

      if (avg >= 500) {
        rated = Math.round(avg);
        min = Math.max(0, Math.round(Math.min(obsMin * 0.8, rated * 0.7)));
        max = Math.round(Math.max(obsMax * 1.25, rated * 1.3));
      } else if (avg >= 10) {
        rated = Math.round(avg * 10) / 10;
        min = Math.max(0, Math.round(Math.min(obsMin * 0.8, rated * 0.7) * 10) / 10);
        max = Math.round(Math.max(obsMax * 1.25, rated * 1.3) * 10) / 10;
      } else {
        rated = Math.round(avg * 100) / 100;
        min = Math.max(0, Math.round(Math.min(obsMin * 0.8, rated * 0.7) * 100) / 100);
        max = Math.round(Math.max(obsMax * 1.25, rated * 1.3) * 100) / 100;
      }

      if (min >= max) {
        min = Math.max(0, Math.round(rated * 0.6 * 10) / 10);
        max = Math.round(rated * 1.4 * 10) / 10;
      }
    }
  }

  return { cleanName, unit, rated, min, max };
}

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

  // Auto-extraction states
  const [isExtracting, setIsExtracting] = useState(false);
  const [extractSuccess, setExtractSuccess] = useState<string | null>(null);
  const [extractedFileName, setExtractedFileName] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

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
      { name: `param_${prev.length + 1}`, unit: "-", rated: 100, max: 150, min: 0 },
    ]);
  };

  const removeParameter = (index: number) => {
    setParameters((prev) => prev.filter((_, i) => i !== index));
  };

  /**
   * Fast-track parser: Reads uploaded CSV / JSON log file, extracts sensor column names,
   * infers units, estimates rated targets, and auto-populates the parameter list!
   */
  const processLogFile = async (file: File) => {
    setIsExtracting(true);
    setError("");
    setExtractSuccess(null);
    setExtractedFileName(file.name);

    try {
      const content = await file.text();
      const extractedRows: ParamRow[] = [];
      let detectedMachineId = "";
      let detectedMachineName = "";

      // ─── A. JSON Format ───────────────────────────────────────────
      if (file.name.endsWith(".json") || content.trim().startsWith("{") || content.trim().startsWith("[")) {
        try {
          const parsed = JSON.parse(content);
          let sampleRecords: Record<string, any>[] = [];

          if (Array.isArray(parsed)) {
            sampleRecords = parsed.slice(0, 50);
          } else if (typeof parsed === "object" && parsed !== null) {
            if (Array.isArray(parsed.data)) sampleRecords = parsed.data.slice(0, 50);
            else if (Array.isArray(parsed.readings)) sampleRecords = parsed.readings.slice(0, 50);
            else if (Array.isArray(parsed.logs)) sampleRecords = parsed.logs.slice(0, 50);
            else sampleRecords = [parsed.sensor_data || parsed.raw_metrics || parsed];
          }

          if (sampleRecords.length > 0) {
            const allKeys = Object.keys(sampleRecords[0] || {});
            const metaKeys = ["timestamp", "time", "date", "id", "machine_id", "status", "event", "index", "label"];

            for (const key of allKeys) {
              const lowerKey = key.toLowerCase();
              if (metaKeys.includes(lowerKey)) {
                if ((lowerKey === "machine_id" || lowerKey === "id") && sampleRecords[0][key]) {
                  detectedMachineId = String(sampleRecords[0][key]);
                }
                continue;
              }

              const values: number[] = [];
              for (const row of sampleRecords) {
                const val = parseFloat(row[key]);
                if (!isNaN(val)) values.push(val);
              }

              if (values.length > 0) {
                const info = inferUnitAndLimits(key, values);
                extractedRows.push({
                  name: info.cleanName,
                  unit: info.unit,
                  rated: info.rated,
                  min: info.min,
                  max: info.max,
                });
              }
            }
          }
        } catch (jsonErr) {
          // If JSON parse fails, fall through to CSV parser
        }
      }

      // ─── B. CSV / Delimited Format ─────────────────────────────────
      if (extractedRows.length === 0) {
        const lines = content.split(/\r?\n/).map((l) => l.trim()).filter((l) => l.length > 0);
        if (lines.length >= 2) {
          // Detect separator: comma, tab, or semicolon
          const firstLine = lines[0];
          const sep = firstLine.includes("\t") ? "\t" : firstLine.includes(";") ? ";" : ",";
          const rawHeaders = firstLine.split(sep).map((h) => h.replace(/["']/g, "").trim());

          const metaKeywords = ["timestamp", "time", "date", "datetime", "id", "machine_id", "status", "event", "index", "alert", "label", "notes"];
          const dataRows = lines.slice(1, Math.min(lines.length, 60));

          rawHeaders.forEach((header, colIdx) => {
            if (!header) return;
            const lowerHeader = header.toLowerCase();

            // Check if this is an ID or Timestamp column
            if (metaKeywords.includes(lowerHeader) || lowerHeader.startsWith("time") || lowerHeader === "index") {
              if ((lowerHeader === "machine_id" || lowerHeader === "id") && dataRows.length > 0) {
                const firstVal = dataRows[0].split(sep)[colIdx]?.replace(/["']/g, "").trim();
                if (firstVal && !detectedMachineId) detectedMachineId = firstVal;
              }
              return;
            }

            // Gather numbers
            const colVals: number[] = [];
            for (const row of dataRows) {
              const cells = row.split(sep);
              if (colIdx < cells.length) {
                const num = parseFloat(cells[colIdx]?.replace(/["']/g, "").trim());
                if (!isNaN(num)) colVals.push(num);
              }
            }

            if (colVals.length > 0) {
              const info = inferUnitAndLimits(header, colVals);
              extractedRows.push({
                name: info.cleanName,
                unit: info.unit,
                rated: info.rated,
                min: info.min,
                max: info.max,
              });
            }
          });
        }
      }

      // ─── C. Filename-based Machine Name / Preset Inference ────────
      const cleanFileName = file.name.toLowerCase().replace(/[-_.]/g, " ");
      for (const presetKey of Object.keys(MACHINE_PRESETS)) {
        if (presetKey === "Custom") continue;
        const keyTerms = presetKey.toLowerCase().split(" ");
        if (keyTerms.some((term) => cleanFileName.includes(term))) {
          setMachineType(presetKey);
          detectedMachineName = presetKey;
          break;
        }
      }

      // If we couldn't match a preset, format filename into nice title
      if (!detectedMachineName && !machineName) {
        const namePart = file.name.replace(/\.[^/.]+$/, "").replace(/[0-9]+[_-]/g, "").replace(/[_-]/g, " ").trim();
        if (namePart) {
          detectedMachineName = namePart.replace(/\b\w/g, (c) => c.toUpperCase());
        }
      }

      if (extractedRows.length > 0) {
        setParameters(extractedRows);
        if (detectedMachineId && !machineId) setMachineId(detectedMachineId);
        if (detectedMachineName && !machineName) setMachineName(detectedMachineName);

        setExtractSuccess(
          `Extracted ${extractedRows.length} parameters from "${file.name}"! You can now review, edit names, or adjust thresholds below.`
        );
      } else {
        setError(
          `Could not extract numeric parameters from "${file.name}". Please ensure it is a valid CSV or JSON sensor log file.`
        );
      }
    } catch (err: any) {
      console.error("Log file extraction error:", err);
      setError(`Failed to read log file: ${err?.message || "Unknown file read error"}`);
    } finally {
      setIsExtracting(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) processLogFile(file);
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    const file = e.dataTransfer.files?.[0];
    if (file) processLogFile(file);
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
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          width: "100vw",
          height: "100vh",
          background: "rgba(0, 0, 0, 0.82)",
          backdropFilter: "blur(8px)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          zIndex: 9999,
          padding: "20px",
          boxSizing: "border-box",
        }}
        onClick={(e) => {
          if (e.target === e.currentTarget) onClose();
        }}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.96, y: 12 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.96, y: 12 }}
          transition={{ duration: 0.22 }}
          style={{
            background: "var(--bg-2, #12120e)",
            border: "1px solid rgba(245, 166, 35, 0.4)",
            borderRadius: 12,
            width: "100%",
            maxWidth: 900,
            maxHeight: "92vh",
            display: "flex",
            flexDirection: "column",
            overflow: "hidden",
            boxShadow: "0 25px 60px rgba(0, 0, 0, 0.95), 0 0 30px rgba(245, 166, 35, 0.08)",
            margin: "auto",
            boxSizing: "border-box",
          }}
          onClick={(e) => e.stopPropagation()}
        >
          {/* ── Modal Header ── */}
          <div
            style={{
              padding: "18px 24px",
              background: "var(--bg-3, #181814)",
              borderBottom: "1px solid rgba(255, 255, 255, 0.08)",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              flexShrink: 0,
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
                  margin: 0,
                }}
              >
                Register Equipment & Operating Specs
              </h2>
            </div>
            <button
              onClick={onClose}
              type="button"
              style={{
                background: "transparent",
                border: "none",
                color: "var(--t4)",
                fontSize: 26,
                cursor: "pointer",
                lineHeight: 1,
                padding: "4px 8px",
              }}
              title="Close modal"
            >
              ×
            </button>
          </div>

          {/* ── Modal Body (Scrollable & Symmetrically Aligned) ── */}
          <form
            onSubmit={handleSubmit}
            style={{
              flex: 1,
              overflowY: "auto",
              padding: "24px",
              display: "flex",
              flexDirection: "column",
              gap: 22,
              boxSizing: "border-box",
            }}
          >
            {/* ── FAST TRACK: AUTO-EXTRACT FROM LOG FILE ── */}
            <div
              onDragOver={(e) => e.preventDefault()}
              onDrop={handleDrop}
              style={{
                background: "rgba(245, 166, 35, 0.04)",
                border: "1px dashed rgba(245, 166, 35, 0.45)",
                borderRadius: 8,
                padding: "16px 20px",
                display: "flex",
                flexDirection: "column",
                gap: 10,
                transition: "all 0.2s ease",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
                <div>
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <span style={{ fontSize: 16 }}>⚡</span>
                    <span
                      style={{
                        fontFamily: "var(--f-mono)",
                        fontSize: 12,
                        fontWeight: 700,
                        color: "var(--amber)",
                        letterSpacing: "0.06em",
                      }}
                    >
                      FAST TRACK: AUTO-EXTRACT FROM LOG FILE
                    </span>
                  </div>
                  <p style={{ fontFamily: "var(--f-sans)", fontSize: 12, color: "var(--t3)", marginTop: 4, margin: "4px 0 0" }}>
                    Drop or choose a CSV/JSON log file. Sensor names, units, and baseline values will be populated automatically below.
                  </p>
                </div>

                <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept=".csv,.json,.txt"
                    onChange={handleFileChange}
                    style={{ display: "none" }}
                  />
                  <button
                    type="button"
                    onClick={() => fileInputRef.current?.click()}
                    disabled={isExtracting}
                    className="btn btn-secondary"
                    style={{
                      fontSize: 12,
                      padding: "7px 14px",
                      gap: 6,
                      background: "rgba(245, 166, 35, 0.12)",
                      borderColor: "rgba(245, 166, 35, 0.35)",
                      color: "var(--amber)",
                    }}
                  >
                    {isExtracting ? (
                      <>
                        <span className="spinner" style={{ width: 12, height: 12 }} />
                        Extracting Telemetry...
                      </>
                    ) : (
                      <>
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
                          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                          <polyline points="17 8 12 3 7 8" />
                          <line x1="12" y1="3" x2="12" y2="15" />
                        </svg>
                        Upload Log & Auto-Fill
                      </>
                    )}
                  </button>
                </div>
              </div>

              {/* Extraction Feedback Pill */}
              {extractSuccess && (
                <motion.div
                  initial={{ opacity: 0, y: -4 }}
                  animate={{ opacity: 1, y: 0 }}
                  style={{
                    background: "rgba(34, 197, 94, 0.12)",
                    border: "1px solid rgba(34, 197, 94, 0.3)",
                    borderRadius: 6,
                    padding: "8px 12px",
                    display: "flex",
                    alignItems: "center",
                    gap: 8,
                    fontFamily: "var(--f-mono)",
                    fontSize: 11,
                    color: "#4ade80",
                  }}
                >
                  <span>✓</span>
                  <span>{extractSuccess}</span>
                </motion.div>
              )}
            </div>

            {/* ── 1. IDENTITY & CLASSIFICATION (Balanced 2-Column Grid) ── */}
            <div>
              <p
                style={{
                  fontFamily: "var(--f-mono)",
                  fontSize: 11,
                  color: "var(--amber)",
                  letterSpacing: "0.1em",
                  textTransform: "uppercase",
                  marginBottom: 12,
                  fontWeight: 700,
                }}
              >
                1. Equipment Identity & Preset
              </p>

              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
                {/* Machine Type */}
                <div style={{ minWidth: 0 }}>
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
                      boxSizing: "border-box",
                      padding: "9px 12px",
                      background: "rgba(10, 10, 8, 0.9)",
                      border: "1px solid rgba(255, 255, 255, 0.14)",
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

                {/* Machine Name */}
                <div style={{ minWidth: 0 }}>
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
                    placeholder="e.g. Line 2 Main Feed Conveyor"
                    value={machineName}
                    onChange={(e) => setMachineName(e.target.value)}
                    style={{
                      width: "100%",
                      boxSizing: "border-box",
                      padding: "9px 12px",
                      background: "rgba(10, 10, 8, 0.9)",
                      border: "1px solid rgba(255, 255, 255, 0.14)",
                      borderRadius: 6,
                      color: "#f8fafc",
                      fontFamily: "var(--f-sans)",
                      fontSize: 13,
                    }}
                  />
                </div>

                {/* Machine ID */}
                <div style={{ minWidth: 0 }}>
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
                    placeholder="e.g. MCH-C001"
                    value={machineId}
                    onChange={(e) => setMachineId(e.target.value)}
                    style={{
                      width: "100%",
                      boxSizing: "border-box",
                      padding: "9px 12px",
                      background: "rgba(10, 10, 8, 0.9)",
                      border: "1px solid rgba(255, 255, 255, 0.14)",
                      borderRadius: 6,
                      color: "#f8fafc",
                      fontFamily: "var(--f-mono)",
                      fontSize: 13,
                    }}
                  />
                </div>

                {/* Location */}
                <div style={{ minWidth: 0 }}>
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
                    placeholder="e.g. Bay 4 - Heavy Transport"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    style={{
                      width: "100%",
                      boxSizing: "border-box",
                      padding: "9px 12px",
                      background: "rgba(10, 10, 8, 0.9)",
                      border: "1px solid rgba(255, 255, 255, 0.14)",
                      borderRadius: 6,
                      color: "#f8fafc",
                      fontFamily: "var(--f-sans)",
                      fontSize: 13,
                    }}
                  />
                </div>

                {/* Manufacturer */}
                <div style={{ minWidth: 0 }}>
                  <label
                    style={{
                      display: "block",
                      fontFamily: "var(--f-mono)",
                      fontSize: 11,
                      color: "var(--t3)",
                      marginBottom: 6,
                    }}
                  >
                    Manufacturer (Optional)
                  </label>
                  <input
                    type="text"
                    placeholder="e.g. Siemens / ABB"
                    value={manufacturer}
                    onChange={(e) => setManufacturer(e.target.value)}
                    style={{
                      width: "100%",
                      boxSizing: "border-box",
                      padding: "9px 12px",
                      background: "rgba(10, 10, 8, 0.9)",
                      border: "1px solid rgba(255, 255, 255, 0.14)",
                      borderRadius: 6,
                      color: "#f8fafc",
                      fontFamily: "var(--f-sans)",
                      fontSize: 13,
                    }}
                  />
                </div>

                {/* Model Number */}
                <div style={{ minWidth: 0 }}>
                  <label
                    style={{
                      display: "block",
                      fontFamily: "var(--f-mono)",
                      fontSize: 11,
                      color: "var(--t3)",
                      marginBottom: 6,
                    }}
                  >
                    Model Number (Optional)
                  </label>
                  <input
                    type="text"
                    placeholder="e.g. CV-400-HD"
                    value={modelNumber}
                    onChange={(e) => setModelNumber(e.target.value)}
                    style={{
                      width: "100%",
                      boxSizing: "border-box",
                      padding: "9px 12px",
                      background: "rgba(10, 10, 8, 0.9)",
                      border: "1px solid rgba(255, 255, 255, 0.14)",
                      borderRadius: 6,
                      color: "#f8fafc",
                      fontFamily: "var(--f-sans)",
                      fontSize: 13,
                    }}
                  />
                </div>
              </div>
            </div>

            {/* ── 2. RATED OPERATING PARAMETERS TABLE (Precision Column Alignment) ── */}
            <div>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: 10,
                  flexWrap: "wrap",
                  gap: 8,
                }}
              >
                <div>
                  <p
                    style={{
                      fontFamily: "var(--f-mono)",
                      fontSize: 11,
                      color: "var(--amber)",
                      letterSpacing: "0.1em",
                      textTransform: "uppercase",
                      margin: 0,
                      fontWeight: 700,
                    }}
                  >
                    2. Rated Operating Parameters & Safety Thresholds ({parameters.length})
                  </p>
                  <p style={{ fontFamily: "var(--f-sans)", fontSize: 12, color: "var(--t4)", marginTop: 2, margin: "2px 0 0" }}>
                    Observed sensor logs are compared against these baselines to compute health scores and trigger warning penalties.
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

              {/* Table Container */}
              <div
                style={{
                  background: "rgba(0, 0, 0, 0.4)",
                  border: "1px solid rgba(255, 255, 255, 0.08)",
                  borderRadius: 8,
                  overflow: "hidden",
                }}
              >
                {/* Header Row */}
                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "1.8fr 1fr 1.1fr 1.1fr 1.1fr 40px",
                    gap: 8,
                    padding: "10px 14px",
                    background: "rgba(255, 255, 255, 0.03)",
                    borderBottom: "1px solid rgba(255, 255, 255, 0.08)",
                    fontFamily: "var(--f-mono)",
                    fontSize: 10,
                    color: "var(--t4)",
                    textTransform: "uppercase",
                    letterSpacing: "0.06em",
                    alignItems: "center",
                  }}
                >
                  <span>Parameter Name</span>
                  <span>Unit</span>
                  <span>Rated Target</span>
                  <span>Min Safe</span>
                  <span>Max Safe</span>
                  <span style={{ textAlign: "center" }}>Del</span>
                </div>

                {/* Rows List */}
                <div style={{ display: "flex", flexDirection: "column", maxHeight: "280px", overflowY: "auto" }}>
                  {parameters.length === 0 ? (
                    <div style={{ padding: "24px", textAlign: "center", color: "var(--t4)", fontFamily: "var(--f-mono)", fontSize: 12 }}>
                      No parameters defined. Click "+ Add Parameter" or upload a log file above.
                    </div>
                  ) : (
                    parameters.map((p, i) => (
                      <div
                        key={i}
                        style={{
                          display: "grid",
                          gridTemplateColumns: "1.8fr 1fr 1.1fr 1.1fr 1.1fr 40px",
                          gap: 8,
                          padding: "8px 14px",
                          alignItems: "center",
                          borderBottom: i < parameters.length - 1 ? "1px solid rgba(255, 255, 255, 0.04)" : "none",
                        }}
                      >
                        {/* Parameter Name */}
                        <div style={{ minWidth: 0 }}>
                          <input
                            type="text"
                            value={p.name}
                            onChange={(e) => handleParamChange(i, "name", e.target.value)}
                            placeholder="e.g. vibration"
                            style={{
                              width: "100%",
                              boxSizing: "border-box",
                              minWidth: 0,
                              background: "rgba(10, 10, 8, 0.8)",
                              border: "1px solid rgba(255, 255, 255, 0.12)",
                              borderRadius: 4,
                              padding: "6px 8px",
                              color: "#f8fafc",
                              fontFamily: "var(--f-mono)",
                              fontSize: 12,
                            }}
                          />
                        </div>

                        {/* Unit */}
                        <div style={{ minWidth: 0 }}>
                          <input
                            type="text"
                            value={p.unit}
                            onChange={(e) => handleParamChange(i, "unit", e.target.value)}
                            placeholder="e.g. mm/s"
                            style={{
                              width: "100%",
                              boxSizing: "border-box",
                              minWidth: 0,
                              background: "rgba(10, 10, 8, 0.8)",
                              border: "1px solid rgba(255, 255, 255, 0.12)",
                              borderRadius: 4,
                              padding: "6px 8px",
                              color: "var(--amber)",
                              fontFamily: "var(--f-mono)",
                              fontSize: 12,
                            }}
                          />
                        </div>

                        {/* Rated Target */}
                        <div style={{ minWidth: 0 }}>
                          <input
                            type="number"
                            step="any"
                            value={p.rated}
                            onChange={(e) => handleParamChange(i, "rated", e.target.value)}
                            style={{
                              width: "100%",
                              boxSizing: "border-box",
                              minWidth: 0,
                              background: "rgba(10, 10, 8, 0.8)",
                              border: "1px solid rgba(255, 255, 255, 0.12)",
                              borderRadius: 4,
                              padding: "6px 8px",
                              color: "#f8fafc",
                              fontFamily: "var(--f-mono)",
                              fontSize: 12,
                            }}
                          />
                        </div>

                        {/* Min Safe */}
                        <div style={{ minWidth: 0 }}>
                          <input
                            type="number"
                            step="any"
                            value={p.min}
                            onChange={(e) => handleParamChange(i, "min", e.target.value)}
                            style={{
                              width: "100%",
                              boxSizing: "border-box",
                              minWidth: 0,
                              background: "rgba(10, 10, 8, 0.8)",
                              border: "1px solid rgba(255, 255, 255, 0.12)",
                              borderRadius: 4,
                              padding: "6px 8px",
                              color: "#f8fafc",
                              fontFamily: "var(--f-mono)",
                              fontSize: 12,
                            }}
                          />
                        </div>

                        {/* Max Safe */}
                        <div style={{ minWidth: 0 }}>
                          <input
                            type="number"
                            step="any"
                            value={p.max}
                            onChange={(e) => handleParamChange(i, "max", e.target.value)}
                            style={{
                              width: "100%",
                              boxSizing: "border-box",
                              minWidth: 0,
                              background: "rgba(10, 10, 8, 0.8)",
                              border: "1px solid rgba(255, 255, 255, 0.12)",
                              borderRadius: 4,
                              padding: "6px 8px",
                              color: "#f8fafc",
                              fontFamily: "var(--f-mono)",
                              fontSize: 12,
                            }}
                          />
                        </div>

                        {/* Delete Action */}
                        <div style={{ display: "flex", justifyContent: "center" }}>
                          <button
                            type="button"
                            onClick={() => removeParameter(i)}
                            title="Remove parameter"
                            style={{
                              background: "transparent",
                              border: "none",
                              color: "var(--red, #ef4444)",
                              cursor: "pointer",
                              fontSize: 15,
                              lineHeight: 1,
                              padding: "4px",
                            }}
                          >
                            🗑
                          </button>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>

            {/* ── Error Message Banner ── */}
            {error && (
              <div
                style={{
                  background: "rgba(239, 68, 68, 0.12)",
                  border: "1px solid rgba(239, 68, 68, 0.35)",
                  borderRadius: 6,
                  padding: "10px 14px",
                  color: "#fca5a5",
                  fontFamily: "var(--f-mono)",
                  fontSize: 12,
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                }}
              >
                <span>⚠</span>
                <span>{error}</span>
              </div>
            )}

            {/* ── Footer Actions ── */}
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                borderTop: "1px solid rgba(255, 255, 255, 0.08)",
                paddingTop: 16,
                marginTop: 4,
              }}
            >
              <span style={{ fontFamily: "var(--f-mono)", fontSize: 11, color: "var(--t4)" }}>
                {parameters.length} parameter{parameters.length === 1 ? "" : "s"} configured
              </span>

              <div style={{ display: "flex", gap: 12 }}>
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
                  disabled={loading || parameters.length === 0}
                  className="btn btn-primary"
                  style={{ fontSize: 13, padding: "8px 22px", gap: 6 }}
                >
                  {loading ? (
                    <>
                      <span className="spinner" style={{ width: 14, height: 14 }} />
                      Registering...
                    </>
                  ) : (
                    "Register & Save Machine"
                  )}
                </button>
              </div>
            </div>
          </form>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
