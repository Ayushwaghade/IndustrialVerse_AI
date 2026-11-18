from builder_utils import (
    add_chapter_heading, add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet_point, add_table, add_mermaid_figure
)

def build_chapter_4(doc):
    add_chapter_heading(doc, 4, "System Design")

    # ── 4.1 DATA FLOW DIAGRAMS ─────────────────────────────────
    add_heading_1(doc, "4.1 Data Flow Diagrams (DFD)")
    add_paragraph(doc,
        "Data Flow Diagrams (DFDs) provide a hierarchical, graphical representation of how information enters, flows through, is transformed by, and is stored within IndustrialVerse AI. The design is modeled across three levels of abstraction: Level 0 (Context Level), Level 1 (Operational Decomposition), and Level 2 (Detailed Diagnostic Pipeline)."
    )

    # 4.1.1 Level 0 DFD
    add_heading_2(doc, "4.1.1 Level 0 DFD (Context Level Diagram)")
    add_paragraph(doc,
        "The Level 0 Context Diagram establishes the global boundary of IndustrialVerse AI. It portrays external entities (Plant Reliability Engineers, Maintenance Operators, Physical Machinery Run Logs, and Cloud LLM Inference Providers) interacting with the centralized system boundary."
    )

    mermaid_dfd0 = """flowchart LR
    Operator["Plant Reliability Engineer / Maintenance Tech"]
    RawLog["Physical Run Logs (PDF / CSV / JSON)"]
    Sys["IndustrialVerse AI System Boundary"]
    Storage[("SQLite Relational DB & ChromaDB Vector Store")]
    LLM_API["LLM Inference Providers (Google Gemini / NVIDIA NIM)"]

    Operator -->|1. Registers Equipment & Sets Certified Specs| Sys
    RawLog -->|2. Ingests Multi-Channel Telemetry Stream| Sys
    Sys -->|3. Displays Health Score, 3D Kinematics, 4-Stage Work Order| Operator
    Operator -->|4. Submits Human-in-the-Loop (HITL) Overrides| Sys
    Sys <-->|5. Reads/Writes Machine State, Sessions & Embeddings| Storage
    Sys <-->|6. Transmits Chained Diagnostic Prompts & Typed JSON| LLM_API"""
    
    add_mermaid_figure(doc, mermaid_dfd0, "Fig. 4.1: Level 0 Data Flow Diagram (Context Level)",
                       "Depicts external human actors, physical log inputs, cloud AI inference APIs, and the system boundary.")

    # 4.1.2 Level 1 DFD
    add_heading_2(doc, "4.1.2 Level 1 DFD (Operational Functional Decomposition)")
    add_paragraph(doc,
        "The Level 1 DFD decomposes the system boundary into six core operational sub-processes: (1.0) File Ingestion & Parsing, (2.0) Spec Evaluation & Health Scoring, (3.0) Deterministic Physics Wear Simulation, (4.0) Chained Multi-Agent AI Diagnostics, (5.0) 3D Component Kinematics & Presentation, and (6.0) Human-in-the-Loop Governance & Re-indexing."
    )

    mermaid_dfd1 = """flowchart TD
    P1["1.0 File Ingestion & Decimation Parser"]
    P2["2.0 Spec Evaluator & Health Scoring Engine"]
    P3["3.0 Deterministic Physics Wear Engine"]
    P4["4.0 Chained Multi-Agent AI Diagnostic Pipeline"]
    P5["5.0 3D WebGL Kinematics & Dashboard Presentation"]
    P6["6.0 HITL Override & Vector Re-indexing Engine"]

    FileInput["Raw Log File (PDF/CSV/JSON)"] --> P1
    Registry[("Master Machine Specs DB")] --> P2
    P1 -->|Extracted Metrics (Avg, Peak, Floor)| P2
    P2 -->|Annotated Readings & Health Score| P3
    P2 -->|Annotated Readings & Chronological Stream| P4
    P3 -->|Multi-Day Wear Curves & Sensor Drift| P5
    P4 -->|Cohesive 4-in-1 Diagnostic Payload| P5
    OperatorReview["Engineer Review & Calibration"] --> P6
    P6 -->|Stores Correction Audit| SQLiteStore[("SQLite machina.db")]
    P6 -->|Generates Semantic Embedding| VectorStore[("ChromaDB Vector Store")]"""
    
    add_mermaid_figure(doc, mermaid_dfd1, "Fig. 4.2: Level 1 Data Flow Diagram (Operational Decomposition)",
                       "Decomposes system into six distinct functional processes from ingestion to 3D presentation.")

    # 4.1.3 Level 2 DFD
    add_heading_2(doc, "4.1.3 Level 2 DFD (Detailed Diagnostic Pipeline & Vector RAG Flow)")
    add_paragraph(doc,
        "The Level 2 DFD details the inner workings of Sub-Process 4.0 (Chained Multi-Agent AI Diagnostics). It demonstrates how semantic context is retrieved from ChromaDB, how Stage 1 failure predictions feed Stage 2 root cause analysis, how Stage 2 feeds Stage 3 maintenance planning, and how Stage 3 downtime hours feed Stage 4 cost modeling."
    )

    mermaid_dfd2 = """flowchart TD
    AnnotatedIn["Annotated Readings & Spec Deviations"] --> S1["4.1 Failure Prediction Agent"]
    ChromaStore[("ChromaDB Vector Store")] -->|Top-K Historical RAG Context| S1
    ChromaStore -->|RCA Knowledge Base Embeddings| S2["4.2 Root Cause Analysis Agent"]
    
    S1 -->|Failure Mode, Probability %, Days to Failure| S2
    S2 -->|Primary Root Cause, 5-Step Causal Chain| S3["4.3 Maintenance Planner Agent"]
    S3 -->|Downtime Hours, Parts Required, Task Procedures| S4["4.4 Plant Economics & Cost Agent"]
    
    S4 -->|Immediate vs Catastrophic Cost, Net ROI %| Consolidator["4.5 Diagnosis Payload Consolidator"]
    Consolidator --> OutputJSON["Unified 4-in-1 Diagnosis Result"]"""
    
    add_mermaid_figure(doc, mermaid_dfd2, "Fig. 4.3: Level 2 Data Flow Diagram (Sequential Multi-Agent AI Pipeline)",
                       "Illustrates upstream-to-downstream context flow across the four specialized diagnostic agents.")

    # ── 4.2 SEQUENTIAL AGENT ARCHITECTURE ──────────────────────
    add_heading_1(doc, "4.2 Four-Stage Sequential Multi-Agent Architecture and Design")
    add_paragraph(doc,
        "To enforce absolute technical cohesion and eliminate inter-agent contradictions across dashboard tabs, IndustrialVerse AI abandons decentralized, uncoordinated agent loops in favor of a strictly chained, sequential four-stage pipeline implemented in pipeline_service.py. Each agent is modeled with an explicit industrial persona, rigid prompt templates, and strict typed Pydantic output schemas."
    )

    add_heading_2(doc, "4.2.1 Stage 1: Failure Prediction Agent Design")
    add_paragraph(doc,
        "Persona & Responsibility: Acts as an expert predictive reliability engineer. It receives the evaluated spec deviations, the chronological telemetry stream, and top-K similar historical failure patterns retrieved from ChromaDB. It identifies the primary failure mode, calculates failure probability (0–100%), determines the qualitative risk level (CRITICAL, HIGH, MEDIUM, LOW), and estimates remaining useful life in days."
    )
    add_bullet_point(doc, "Output Schema", 
        "{ failure_probability: float, failure_risk_level: str, estimated_days_to_failure: int, primary_failure_mode: str, secondary_failure_modes: list[str], component_risks: list[dict], recommendation_summary: str, ai_explanation: str }"
    )

    add_heading_2(doc, "4.2.2 Stage 2: Root Cause Analysis (RCA) Agent Design")
    add_paragraph(doc,
        "Persona & Responsibility: Acts as a certified Root Cause Analysis (RCA) specialist in rotating machinery and industrial systems. It does not re-diagnose the machine; rather, it accepts the primary_failure_mode and estimated_days_to_failure from Stage 1 as established facts. It analyzes the chronological telemetry progression to identify the initiating physical event, constructs a 5-step causal degradation timeline, and generates a structured fault tree."
    )
    add_bullet_point(doc, "Output Schema", 
        "{ primary_root_cause: str, cause_category: str, contributing_factors: list[dict], causal_chain: list[dict], fault_tree: dict, corrective_actions: list[dict], preventive_measures: list[str], rca_narrative: str }"
    )

    add_heading_2(doc, "4.2.3 Stage 3: Maintenance Planner Agent Design")
    add_paragraph(doc,
        "Persona & Responsibility: Acts as an industrial maintenance planning engineer. It receives the primary_root_cause and corrective_actions from Stage 2. It formulates a comprehensive work order specifically designed to eliminate the root cause, determining maintenance urgency, required mechanical trade/skills, certified spare parts, mandatory OSHA Lockout/Tagout (LOTO) protocols, and the exact planned downtime duration in hours."
    )
    add_bullet_point(doc, "Output Schema", 
        "{ maintenance_urgency: str, recommended_maintenance_date: str, maintenance_type: str, tasks: list[dict], shutdown_required: bool, estimated_downtime_hours: float, safety_precautions: list[str], tools_required: list[str], maintenance_narrative: str }"
    )

    add_heading_2(doc, "4.2.4 Stage 4: Plant Economics & Cost Planner Agent Design")
    add_paragraph(doc,
        "Persona & Responsibility: Acts as a senior plant accountant and industrial economics analyst. It consumes the estimated_downtime_hours and spare parts list from Stage 3. It calculates planned downtime expense using the factory's hourly lost-production rate, computes proactive 'Fix Now' costs, contrasts them against catastrophic 'Fix Later' exposure (replacement assembly, overtime labor, scrapped material, extended outage), and calculates net dollar savings and return on investment (ROI)."
    )
    add_bullet_point(doc, "Output Schema", 
        "{ immediate_repair_cost: float, failure_replacement_cost: float, downtime_cost_per_hour: float, estimated_downtime_hours: float, total_downtime_cost: float, cost_comparison: { fix_now: float, fix_later: float, savings_by_acting_now: float }, roi_of_preventive_maintenance: str, cost_narrative: str }"
    )

    # ── 4.3 MASTER MACHINE REGISTRY ────────────────────────────
    add_heading_1(doc, "4.3 Master Certified Machine Registry Design (10 Foundational Machines)")
    add_paragraph(doc,
        "To ensure comprehensive operational coverage across varied manufacturing environments, IndustrialVerse AI includes certified nameplate engineering baselines for 10 foundational machine classes, documented in machine_ratings_master.json and certified against international engineering standards:"
    )

    headers_m10 = ["ID & Slug", "Machine Name & OEM Model", "Category & Industry", "Standard Basis", "Key Monitored Parameter Envelope"]
    rows_m10 = [
        ["MCH-C001\nconveyor_belt", "Conveyor Belt Line-1\nSiemens SC-400X", "Continuous Bulk Handling\nIntralogistics", "ISO 10816-3\nClass I", "Belt Speed: 2.5 m/s (1.0–4.0)\nMotor Current: 12.0 A (3.0–18.0)\nRoller Temp: 42°C (10.0–70.0)\nTension: 800 N (450–1200)\nVibration: 1.2 mm/s (0.0–4.0)"],
        ["MCH-T001\nsteam_turbine", "Steam Turbine T1\nGE Power ST-9000", "Thermal Co-Generation\nPower Plant", "ISO 10816-3\nZone C", "RPM: 3,000 (2,800–3,200)\nSteam Pressure: 320 PSI (250–380)\nCasing Temp: 195°C (150–230)\nInlet Steam Temp: 480°C (400–540)\nVibration: 3.5 mm/s (0.0–7.5)"],
        ["MCH-P001\ncentrifugal_pump", "Centrifugal Pump P1\nGrundfos CR-120", "Industrial Fluid Circulation\nHeat Exchanger", "Hydraulic Inst.\nHI 9.6", "RPM: 2,900 (2,600–3,100)\nDischarge Head: 115 PSI (80–145)\nFlow Rate: 120 m3/h (80–150)\nCasing Temp: 68°C (20.0–88.0)\nVibration: 2.2 mm/s (0.0–5.5)"],
        ["MCH-E001\nelectric_motor", "Electric Drive Motor M1\nABB Drives M3BP-315", "Continuous Electromechanical\nPrime Mover", "NEMA MG-1\nClass F", "RPM: 1,450 (1,380–1,550)\nWinding Temp: 85°C (30.0–125.0)\nBearing Temp: 65°C (20.0–95.0)\nVibration: 2.0 mm/s (0.0–4.8)\nCurrent: 38.0 A (5.0–50.0)"],
        ["MCH-H001\nhydraulic_press", "Hydraulic Press HP-99\nSchuler HP-1200T", "Heavy Metal Stamping\nAutomotive Forging", "DIN 24312\nHydraulic Std", "Ram Pressure: 200 bar (150–260)\nOil Temp: 48°C (20.0–75.0)\nCycle Time: 12.0 s (7.0–19.0)\nClamping Force: 2,000 kN"],
        ["MCH-M001\ncnc_milling", "CNC Milling Center X1\nDMG MORI DMU-50", "Precision Machining\nAerospace Tooling", "ISO 230-2\nMachine Tools", "Spindle Speed: 8,000 RPM\nSpindle Load: 45% (10–85%)\nAxis Vibration: 0.8 mm/s (0–2.5)\nCoolant Temp: 22°C (15–35)"],
        ["MCH-A001\nair_compressor", "Screw Air Compressor AC-01\nAtlas Copco GA-75", "Continuous Pneumatic Air\nPlant Automation", "ISO 1217\nPneumatics", "Delivery Pressure: 7.5 bar (5–10)\nDischarge Temp: 82°C (40–105)\nMotor Current: 65.0 A (15–90)\nOperating Vibration: 1.8 mm/s"],
        ["MCH-B001\nindustrial_boiler", "High-Pressure Boiler B1\nBabcock & Wilcox B-200", "Thermal Steam Utility\nProcess Heating", "ASME BPVC\nSection I", "Steam Pressure: 15.0 bar (8–22)\nSteam Temp: 280°C (180–350)\nFeedwater Flow: 45 m3/h (20–65)\nFlue Gas Temp: 160°C (110–220)"],
        ["MCH-G001\npower_generator", "Diesel Generator DG-500\nCummins QSK-19", "Emergency Standby Power\nCritical Infrastructure", "ISO 8528\nGen-Sets", "Engine Speed: 1,500 RPM\nOutput Voltage: 415 V (380–440)\nFrequency: 50.0 Hz (48.5–51.5)\nCoolant Temp: 85°C (60–102)"],
        ["MCH-V001\ncontrol_valve", "Flow Control Valve CV-12\nFisher Emerson ET-Series", "Process Fluid Throttling\nChemical Processing", "ANSI/FCI 70-2\nControl Valves", "Valve Position: 50% (0–100%)\nInlet Pressure: 6.0 bar (2–10)\nFluid Flow: 35 m3/h (5–60)\nActuator Air: 4.0 bar (2.5–6.0)"]
    ]
    add_table(doc, headers_m10, rows_m10, "Table 4.1: Master Certified Industrial Equipment Registry (10 Machine Classes)", [1.1, 1.2, 1.1, 1.1, 1.5])

    # ── 4.4 HUMAN-IN-THE-LOOP GOVERNANCE ───────────────────────
    add_heading_1(doc, "4.4 Human-in-the-Loop (HITL) Governance Architecture")
    add_paragraph(doc,
        "Industrial systems operate under stringent safety regulations where autonomous artificial intelligence must never act as an unchecked controller. IndustrialVerse AI enforces a robust Human-in-the-Loop (HITL) governance framework. When the sequential AI pipeline generates a diagnostic payload, the result is flagged with an auditable status. Certified plant reliability engineers can open the HITL inspection modal to:"
    )
    add_bullet_point(doc, "1. Inspect & Verify Diagnostic Rationales", 
        "Examine the evidence cited by Stage 1 and Stage 2, cross-referencing sensor deviations against physical physical observations on the shop floor."
    )
    add_bullet_point(doc, "2. Calibrate Urgency & Downtime Windows", 
        "Adjust maintenance deadlines based on real-world factory logistics (e.g., deferring a repair by 24 hours to align with an already planned weekend shift outage)."
    )
    add_bullet_point(doc, "3. Persistent Vector Store Re-indexing", 
        "When an engineer submits a correction, the backend saves the audit entry to SQLite (machina.db) and automatically converts the verified finding into a text embedding stored in ChromaDB. Downstream RAG queries immediately incorporate the human correction, enabling continuous organizational learning."
    )

    # ── 4.5 3D KINEMATICS & PROCEDURAL WEBGL ───────────────────
    add_heading_1(doc, "4.5 Component-Level 3D Kinematics and Procedural WebGL Design")
    add_paragraph(doc,
        "Unlike generic factory floor-plan visualizations that depict machines as static bounding boxes on a factory map, IndustrialVerse AI delivers component-level 3D visual inspections. Implemented in MachineViewer3D.tsx using Three.js and React Three Fiber, the 3D scene procedurally constructs the internal mechanical sub-assemblies of the selected machine class:"
    )
    add_bullet_point(doc, "Centrifugal Pump Sub-Assemblies", 
        "Constructed using Three.js LatheGeometry with smooth Bézier spline cross-sections. Renders volute casing, horizontal suction pipe, vertical discharge flange, internal semi-transparent impeller, bearing housing, shaft seal ring, and four high-tensile mounting bolts."
    )
    add_bullet_point(doc, "Electric Drive Motor Sub-Assemblies", 
        "Renders cylindrical stator housing with eight radial cooling fins, drive-end and non-drive-end bearing caps, high-permeability terminal junction box, and a continuous rotating drive shaft."
    )
    add_bullet_point(doc, "Steam Turbine Sub-Assemblies", 
        "Renders dual-shell high-pressure outer casing, central rotor assembly with dynamic multi-stage blading, steam chest inlet throttle valve, and high-temperature labyrinth gland seals."
    )
    add_bullet_point(doc, "Dynamic FEA Visual Stress Shader", 
        "Vertex and fragment shaders compute emissive color intensities based on the calculated stress index: nominal components render in cool dark graphite (#141410), escalating through warning amber (#f5a623) to critical red (#e8473f) across assemblies with elevated failure probability."
    )
    add_bullet_point(doc, "3D Interactive Annotation Leader Lines", 
        "Renders 3D leader lines connecting sub-assemblies to interactive HTML annotation pins. Hovering over a pin reveals localized component risk percentages (e.g., 'Main Bearing — Risk: 80%') and operational descriptions."
    )

print("Chapter 4 module defined successfully.")
