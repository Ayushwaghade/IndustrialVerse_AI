from builder_utils import (
    add_chapter_heading, add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet_point, add_table, add_mermaid_figure,
    add_formula_block
)

def build_chapter_3(doc):
    add_chapter_heading(doc, 3, "System Architecture / Analysis")

    # ── 3.1 SYSTEM ARCHITECTURE & MULTI-TIER TOPOLOGY ──────────
    add_heading_1(doc, "3.1 System Architecture and Multi-Tier Topology")
    add_paragraph(doc,
        "IndustrialVerse AI is architected as an asynchronous, decoupled, multi-tier cyber-physical platform designed to process continuous telemetry streams, evaluate engineering standards, execute deterministic physics simulations, coordinate generative multi-agent diagnostic pipelines, and render high-performance 3D WebGL visualizations in modern web browsers. The system strictly separates presentation logic, API gateway orchestration, deterministic mathematical engines, multi-agent reasoning, and persistent data stores."
    )

    mermaid_arch = """flowchart TD
    subgraph ClientPresentation ["1. Client Presentation Tier (Next.js 16 + React 19 + TypeScript)"]
        UI_Dash["Main Dashboard & Tab Manager (MainDashboard.tsx)"]
        UI_Specs["Overview & Spec Evaluation Matrix (OverviewTab.tsx)"]
        UI_3D["3D Kinematics & FEA Shaders (MachineViewer3D.tsx via Three.js)"]
        UI_Twin["Digital Twin Multi-Day Fatigue Charts (DigitalTwinTab.tsx)"]
        UI_Chat["AI RAG Conversational Drawer (ChatTab.tsx)"]
        UI_HITL["Human-in-the-Loop Override Panel (HumanInTheLoop.tsx)"]
    end

    subgraph APIGateway ["2. API Gateway & Middleware Tier (Python 3.11 + FastAPI)"]
        R_Auth["Authentication Router (/api/auth)"]
        R_Mach["Machine Registry & Spec Router (/api/machines)"]
        R_Up["Log Ingestion & Multipart Parser (/api/upload)"]
        R_Diag["Sequential AI Diagnostic Orchestrator (/api/diagnose)"]
        R_Sim["Physics Degradation Router (/api/simulation)"]
        R_WS["WebSocket Telemetry Stream Router (/ws/stream)"]
    end

    subgraph ComputationalEngines ["3. Deterministic & AI Computation Tier"]
        Svc_Parser["Smart Log Decimator & Sensor Extractor (log_parser_service.py)"]
        Svc_Spec["Spec Comparator & Penalty Health Engine (spec_comparator_service.py)"]
        Svc_Phys["1.35 Power-Law Physics Wear Engine (physics_engine.py)"]
        Svc_Pipe["4-Stage Sequential AI Diagnostic Pipeline (pipeline_service.py)"]
    end

    subgraph StorageLayer ["4. Persistence & Knowledge Storage Tier"]
        DB_SQL[("Primary Relational Database: SQLite (machina.db)")]
        DB_Chroma[("Persistent Vector Database: ChromaDB (./db/chroma)")]
        JSON_Master[("Certified Nameplate Registry (machine_ratings_master.json)")]
    end

    UI_Dash -->|REST API over HTTPS| APIGateway
    UI_3D -->|Real-time Full-Duplex WebSocket| R_WS
    APIGateway --> ComputationalEngines
    ComputationalEngines --> StorageLayer
    Svc_Pipe -->|External Inference API| Cloud_LLM["Google Gemini 2.5 Flash-Lite / NVIDIA NIM"]"""
    
    add_mermaid_figure(doc, mermaid_arch, "Fig. 3.1: Complete Multi-Tier System Architecture of IndustrialVerse AI", 
                       "Depicts the four coordinated architectural tiers: Next.js Client Presentation, FastAPI Gateway, Deterministic/AI Engines, and Persistence Stores.")

    add_paragraph(doc,
        "The architecture is partitioned into four distinct operational tiers:"
    )
    add_bullet_point(doc, "1. Client Presentation Tier", 
        "Developed using Next.js 16.4 (App Router) with React 19.3 in TypeScript. It provides a single-page reactive dashboard managing eight operational tabs. 3D visualization is handled through @react-three/fiber and @react-three/drei, compiling declarative WebGL scenes directly into browser canvas elements with dynamic orbit controls, HTML annotation pins, and real-time stress shaders."
    )
    add_bullet_point(doc, "2. API Gateway and Middleware Tier", 
        "Implemented in Python 3.11 using the FastAPI framework running on the Uvicorn ASGI server. It manages asynchronous HTTP request validation via Pydantic schemas, handles multipart/form-data log file uploads (up to 25 MB), enforces CORS security policies, and provides full-duplex WebSocket connections for live telemetry broadcasting."
    )
    add_bullet_point(doc, "3. Core Computation and Diagnostic Tier", 
        "Houses the deterministic analytical engines and the generative AI pipeline. To ensure ultra-low latency and absolute reliability, sensor extraction, spec deviation calculations, penalty scoring, and multi-day wear projections are executed by deterministic Python engines in sub-millisecond time with zero token expenditure. Generative AI is reserved for semantic reasoning, root cause analysis, work order drafting, and financial cost modeling."
    )
    add_bullet_point(doc, "4. Persistence and Knowledge Storage Tier", 
        "Utilizes a dual-database design. Structured entities (users, machine registrations, rated parameters, log sessions, and diagnostic JSON payloads) are persisted in SQLite (machina.db) via SQLAlchemy 2.0 ORM and aiosqlite. Unstructured technical documentation, equipment manuals, and operator HITL corrections are converted into vector embeddings and stored in a local persistent ChromaDB instance."
    )

    # ── 3.2 SYSTEM REQUIREMENTS ANALYSIS ───────────────────────
    add_heading_1(doc, "3.2 Hardware and Software Requirements Analysis")
    add_paragraph(doc,
        "To ensure robust industrial deployment across varying manufacturing environments—from on-premises factory control rooms to edge industrial computers—a thorough requirements analysis was conducted."
    )

    headers_req = ["Requirement Category", "Minimum Development Specification", "Recommended Industrial Production Specification"]
    rows_req = [
        ["Host Processor (CPU)", "Intel Core i5 (8th Gen) / AMD Ryzen 5 (4 Cores, 2.5 GHz)", "Intel Core i7 / Xeon E-2200 / AMD Ryzen 7 (8 Cores, 3.6 GHz+)"],
        ["System Memory (RAM)", "8 GB DDR4 RAM", "16 GB – 32 GB DDR4/DDR5 ECC RAM"],
        ["Graphics Processing (GPU)", "Integrated Intel UHD / AMD Radeon Graphics (WebGL 2.0)", "Dedicated NVIDIA GeForce GTX 1650 / RTX A2000 (4 GB+ VRAM)"],
        ["Primary Storage", "256 GB SATA SSD (2 GB free space for database & ChromaDB)", "512 GB NVMe M.2 SSD (High endurance for continuous log writes)"],
        ["Network Interface", "Standard 100 Mbps Ethernet / 802.11ac Wi-Fi", "Gigabit Ethernet (1000BASE-T) with isolated Industrial OT VLAN"],
        ["Operating System", "Microsoft Windows 10/11 (64-bit) / Ubuntu Linux 20.04 LTS", "Ubuntu Linux 22.04 LTS Server / Windows Server 2022 (64-bit)"],
        ["Node.js Runtime", "Node.js v18.17.0 LTS with npm v9.x", "Node.js v20.x LTS with pnpm / npm"],
        ["Python Runtime", "Python 3.10.x / 3.11.x (64-bit)", "Python 3.11.x (64-bit virtual environment)"],
        ["Web Browser Client", "Google Chrome v110+ / Mozilla Firefox v115+ / MS Edge v110+", "Latest Chromium-based browser with WebGL 2.0 hardware acceleration"]
    ]
    add_table(doc, headers_req, rows_req, "Table 3.1: Hardware and Software System Requirements Specifications", [1.5, 2.1, 2.2])

    # ── 3.3 SENSOR TELEMETRY EXTRACTION ────────────────────────
    add_heading_1(doc, "3.3 Sensor Telemetry Extraction and Smart Decimation Analysis")
    add_paragraph(doc,
        "A critical engineering challenge in industrial monitoring is handling heterogeneous, multi-megabyte log files generated by disparate machinery. In a continuous production shift, an electric drive motor or centrifugal pump may generate tens of thousands of time-series observations. Directly feeding thousands of lines of raw numbers into a generative AI model is financially prohibitive, introduces severe token-processing latency, and risks exceeding model context boundaries. However, naive decimation methods (such as simple uniform downsampling or truncating the file after the first 1,000 lines) introduce catastrophic failure modes: in physical factories, the emergency trip, severe thermal spike, or bearing seizure almost always occurs in the final 15 minutes of an operational shift!"
    )
    add_paragraph(doc,
        "To resolve this, IndustrialVerse AI formulates and implements a domain-specific, physics-informed data extraction and decimation pipeline that guarantees complete retention of failure events while maintaining sub-second ingestion latency."
    )

    # ── 3.4 MATHEMATICAL FORMULATIONS ──────────────────────────
    add_heading_1(doc, "3.4 Mathematical and Physical Formulations Explained in Words and Equations")
    add_paragraph(doc,
        "Every analytical calculation, degradation projection, visual shader parameter, and financial ROI figure in IndustrialVerse AI is governed by explicit mathematical and physical equations. In this section, each formulation is systematically presented: first in plain English describing the physical intuition, followed by the verbal formula, the formal mathematical equation, the exact definitions of all variables with physical units, and a practical industrial factory example."
    )

    # 3.4.1 Ingestion Strategies
    add_heading_2(doc, "3.4.1 Sensor Ingestion Aggregation Formulations")
    
    add_formula_block(
        doc,
        title="Strategy A — Nominal Operating Average (Continuous Flow & Drive Parameters)",
        plain_words="For continuous, steady-state physical processes, short-term electrical noise and minor sensor fluctuations must be smoothed out to establish the machine's true operating baseline. To find this nominal average, we sum all telemetry measurements recorded across the log session and divide that sum by the total count of observations.",
        formula_text="Average Reading = [ Sum of All Telemetry Readings ] / [ Total Number of Observations ]\n\nx_avg = (1 / N) * SUM_{i=1}^{N} ( x_i )",
        variable_defs=[
            "x_avg: The computed nominal steady-state baseline value for the parameter.",
            "x_i: The individual numerical sensor measurement recorded at observation time-step i.",
            "N: The total integer count of observations contained in the operational run log.",
            "Physical Units Applied To: Motor RPM, Conveyor Belt Speed (m/s), Pump Fluid Delivery Rate (m3/h), Hydraulic Line Pressure (bar), Supply Voltage (V)."
        ],
        practical_example="A conveyor belt motor log contains 3,600 readings over a one-hour shift. The measured voltage fluctuates between 396 V and 404 V due to grid ripple. Summing all 3,600 values and dividing by 3,600 yields an x_avg of exactly 400.2 V, representing the true steady-state electrical supply."
    )

    add_formula_block(
        doc,
        title="Strategy B — Peak Stress Value (Thermal and Dynamic Harmonic Shocks)",
        plain_words="Mechanical components, rolling-element bearings, and electrical insulation do not fail because of average temperatures or average vibrations; they fail because of the highest extreme thermal or vibrational shock spike! A roller bearing will crack and spall from a brief burst of severe vibration even if it ran smoothly for the rest of the shift. To capture maximum mechanical stress, we scan the entire log and extract the single highest numerical measurement observed.",
        formula_text="Peak Stress Reading = Highest Single Measurement Recorded Across the Entire Log\n\nx_peak = MAX_{1 <= i <= N} ( x_i )",
        variable_defs=[
            "x_peak: The absolute highest stress measurement recorded during the operational run.",
            "x_i: The sensor reading at index i.",
            "Physical Units Applied To: Vibration Velocity RMS (mm/s), Roller & Casing Temperature (°C), Stator Copper Winding Temperature (°C), Motor Phase Amperage (A), Structural Load Weight (kg)."
        ],
        practical_example="A centrifugal pump casing temperature runs at 65°C for 23 hours, but during a 10-minute cooling water loss it spikes to 88°C before stabilizing. Strategy B extracts x_peak = 88.0°C. Evaluating 88°C alerts the maintenance engineer that the mechanical seal faces experienced severe thermal degradation, which averaging (66°C) would have completely hidden."
    )

    add_formula_block(
        doc,
        title="Strategy C — Lowest Floor Value (Loss-of-Tension and Suction Cavitation)",
        plain_words="Certain industrial assets experience catastrophic failure when a parameter collapses below a minimum safe threshold. For example, if conveyor belt tension drops, the belt sags and burns the drive pulley; if centrifugal pump inlet pressure drops, the pump cavitates and destroys the impeller. To capture this hazard, we scan the entire log and extract the single lowest numerical measurement observed.",
        formula_text="Lowest Floor Reading = Lowest Single Measurement Recorded Across the Entire Log\n\nx_floor = MIN_{1 <= i <= N} ( x_i )",
        variable_defs=[
            "x_floor: The absolute lowest operating measurement recorded during the operational run.",
            "x_i: The sensor reading at index i.",
            "Physical Units Applied To: Conveyor Belt Take-Up Tension (N), Pump Suction Inlet Head Pressure (PSI/bar), Pneumatic Air Receiver Pressure (PSI)."
        ],
        practical_example="A conveyor belt take-up carriage is rated for 800 N tension with a minimum floor of 450 N. A transient mechanical binding causes tension to momentarily drop to 380 N. Strategy C extracts x_floor = 380 N, immediately flagging a severe lower floor breach."
    )

    add_formula_block(
        doc,
        title="Strategy D — Tail-Weighted Smart Decimation Formulation",
        plain_words="When a raw log contains thousands of entries exceeding model context limits, we partition the dataset into three distinct time zones: we preserve the first five minutes to capture how the machine warmed up from cold start, sample the middle runtime evenly to observe steady-state drift, and preserve one hundred percent of the final fifteen minutes prior to shutdown to guarantee that emergency trips or component seizures are never discarded.",
        formula_text="Log Partition = { Head (First 5 mins) } UNION { Middle (Even Stride) } UNION { Tail (100% Final 15 mins) }\n\nL_decimated = L_head UNION L_sample UNION L_tail",
        variable_defs=[
            "L_head: Uncompressed telemetry representing the initial start-up phase (0 to 5 minutes).",
            "L_tail: Uncompressed telemetry representing 100% of the final 15 minutes of operation.",
            "L_sample: Uniformly sampled steady-state telemetry with stride S = floor( (N_total - N_head - N_tail) / N_budget )."
        ],
        practical_example="A 24-hour pump log contains 86,400 per-second rows. The decimation engine retains the first 300 rows (5 mins), the final 900 rows (15 mins), and samples 800 evenly spaced rows from the middle 23.6 hours, compressing 86,400 rows into 2,000 highly informative points that capture both baseline stability and the final trip event."
    )

    # 3.4.2 Spec Deviation and Penalties
    add_heading_2(doc, "3.4.2 Nameplate Spec Deviation and Penalty Point Formulation")
    
    add_formula_block(
        doc,
        title="Percentage Deviation (Delta %)",
        plain_words="To determine how far a machine has drifted from its ideal design baseline, we subtract the certified manufacturer nameplate rated target from the observed measurement, divide that difference by the rated target, and multiply by one hundred to obtain the exact percentage deviation above or below ideal operating conditions.",
        formula_text="Percentage Deviation = [ ( Measured Value - Rated Design Target ) / Rated Design Target ] * 100 %\n\nDelta% = [ ( V_measured - V_rated ) / V_rated ] * 100.0",
        variable_defs=[
            "Delta%: The calculated percentage deviation from certified nameplate baseline (positive indicates higher, negative indicates lower).",
            "V_measured: The extracted sensor reading (nominal, peak, or floor depending on parameter type).",
            "V_rated: The ideal manufacturer design operating rating specified on the equipment nameplate."
        ],
        practical_example="A heavy-duty conveyor drive motor is rated to draw 30.0 A full-load current. Under heavy mechanical friction, the log records a peak current of 42.0 A. Delta% = [ (42.0 - 30.0) / 30.0 ] * 100 = +40.0% above rated target, alerting operators to severe mechanical overloading."
    )

    add_formula_block(
        doc,
        title="Penalty Point Assessment Function P(V)",
        plain_words="To calculate a fair and objective health score, every sensor begins with zero penalties. If a sensor operates outside its safe operating envelope, penalty points are deducted based on the severity of the violation: an extreme ceiling breach incurs thirty points, a moderate ceiling breach incurs fifteen points, a severe floor drop incurs twenty-eight points, a moderate floor drop incurs fourteen points, and a significant baseline drift inside the envelope incurs ten points.",
        formula_text="Penalty Points P(V) = 30  if  V > 1.15 * Max_Safe        (Extreme Ceiling Breach - Critical)\n                      15  if  Max_Safe < V <= 1.15 * Max  (Moderate Ceiling Breach - Warning)\n                      28  if  V < 0.85 * Min_Safe        (Severe Floor Drop - Critical)\n                      14  if  0.85 * Min <= V < Min_Safe  (Moderate Floor Drop - Warning)\n                      10  if  Min <= V <= Max and |Delta%| >= 35%  (Baseline Drift)\n                       0  otherwise                       (Nominal Safe Zone)",
        variable_defs=[
            "P(V): The integer penalty points assessed against the specific monitored sensor.",
            "V: The extracted operational measurement for that sensor.",
            "Max_Safe: The absolute upper safe boundary specified by manufacturer engineering standards.",
            "Min_Safe: The absolute lower safe boundary specified by manufacturer engineering standards.",
            "|Delta%|: The absolute value of the percentage deviation from rated design baseline."
        ],
        practical_example="A steam turbine high-pressure casing is rated for 195°C with a Max_Safe ceiling of 230°C. In the log, casing temp hits 242°C. Because 242°C is greater than 230°C but less than 1.15 * 230 = 264.5°C, it is categorized as a Moderate Ceiling Breach, assessing exactly +15 penalty points."
    )

    # 3.4.3 Composite Health Score
    add_heading_2(doc, "3.4.3 Composite Health Score Formulation and Color Band Calibration")
    
    add_formula_block(
        doc,
        title="Final Composite Machine Health Score (H)",
        plain_words="To compute the overall health score of an industrial asset, we start with a perfect score of one hundred points, subtract the sum of all penalty points assessed across all monitored sensors, and clamp the resulting score between an absolute physical floor of twelve percent and an upper ceiling of ninety-eight percent.",
        formula_text="Raw Health Score = 100.0 - [ Sum of All Sensor Penalty Points ]\nFinal Health Score = Clamp( Raw Health Score, 12.0 %, 98.0 % )\n\nH_final = MIN( 98.0, MAX( 12.0, 100.0 - SUM_{j=1}^{M} P(V_j) ) )",
        variable_defs=[
            "H_final: The final normalized machine health score displayed on the dashboard gauge (12.0% to 98.0%).",
            "P(V_j): The penalty points assessed for the j-th monitored sensor.",
            "M: The total number of rated sensors registered for that specific machine class.",
            "12.0% Floor Justification: A broken machine still physically in one piece on the shop floor has not dropped to 0% until it is complete scrap metal.",
            "98.0% Ceiling Justification: In real-world physical machinery, thermodynamic friction and mechanical wear ensure no operating machine is 100.0% perfect."
        ],
        practical_example="A conveyor belt incurs a +15 penalty for temperature (74°C) and a +15 penalty for vibration (4.8 mm/s). Raw Health = 100 - (15 + 15) = 70.0%. Since 70.0% lies within [12.0, 98.0], the final health score is exactly 70.0%, placing the asset in the ATTENTION REQUIRED status band."
    )

    headers_bands = ["Health Score Range", "Dashboard Status Badge", "Hex Color Code", "Operational Meaning & Operator Protocol"]
    rows_bands = [
        ["80.0% – 98.0%", "SYSTEM NOMINAL", "#22c55e (Green)", "All parameters operating within certified tolerances. Continue normal production schedule."],
        ["65.0% – 79.9%", "ATTENTION REQUIRED", "#38bdf8 (Sky Blue)", "Minor baseline drift or single moderate threshold excursion. Schedule inspection on next shift."],
        ["40.0% – 64.9%", "HIGH RISK WARNING", "#f59e0b (Amber)", "Multiple parameters breaching safety limits. Accelerated fatigue. Intervene within 48 to 72 hours."],
        ["12.0% – 39.9%", "CRITICAL ALERT", "#ef4444 (Red)", "Severe safety ceiling breach. Extreme risk of catastrophic seizure or line trip. Immediate shutdown."]
    ]
    add_table(doc, headers_bands, rows_bands, "Table 3.2: Health Score Status Classification, Color Calibration, and Operator Protocols", [1.3, 1.4, 1.1, 2.0])

    # 3.4.4 Physics Wear Engine
    add_heading_2(doc, "3.4.4 Deterministic 1.35 Power-Law Accelerated Fatigue Wear Formulation")
    
    add_formula_block(
        doc,
        title="Weibull 1.35 Power-Law Mechanical Fatigue Progression",
        plain_words="In physical materials and rotating machinery, metal fatigue and bearing wear do not progress in a straight linear line. When micro-cracks form inside a roller bearing, wear progresses very slowly at first. As metal flakes off, friction multiplies, and wear accelerates exponentially until functional breakdown occurs. To model this, the wear progress at any day is calculated by taking the ratio of the elapsed day to the predicted failure day, raised to the one-point-thirty-five power. Health on that day is then determined by subtracting the wear progress multiplied by the total degradable health margin.",
        formula_text="Wear Progress at Day d = [ Elapsed Day d / Predicted Failure Day d_fail ] ^ 1.35\nHealth at Day d = Day 0 Health - [ ( Day 0 Health - 32.0 ) * Wear Progress at Day d ]\n\nProg(d) = ( d / d_fail ) ^ 1.35\nH_base(d) = H_0 - [ ( H_0 - 32.0 ) * ( d / d_fail ) ^ 1.35 ]",
        variable_defs=[
            "H_base(d): The baseline computed machine health on simulated day d.",
            "H_0: The initial starting health score computed from the uploaded run log at Day 0.",
            "d: The elapsed simulation day index (0 <= d <= d_fail).",
            "d_fail: The predicted failure day where machine health reaches functional breakdown.",
            "32.0%: The critical functional breakdown threshold where severe mechanical damage begins.",
            "1.35 Exponent: The validated non-linear mechanical fatigue exponent calibrated from industrial bearing fatigue literature."
        ],
        practical_example="A machine starts at Day 0 with H_0 = 70.0% health, and failure is predicted in d_fail = 10 days. At Day 5 (halfway point, 50% time elapsed), Prog(5) = (5/10)^1.35 = (0.5)^1.35 = 0.392 (39.2% wear progress). Health at Day 5 = 70.0 - [ (70.0 - 32.0) * 0.392 ] = 70.0 - [ 38.0 * 0.392 ] = 55.1%. At Day 10 (100% elapsed), Prog(10) = 1.0, reaching exactly 32.0%."
    )

    add_formula_block(
        doc,
        title="Post-Failure Catastrophic Asymptotic Decay Formulation",
        plain_words="If plant operators ignore alarms and force a machine to continue running after its predicted failure day, the asset enters catastrophic runaway degradation. Machine health drops rapidly from thirty-two percent down toward an absolute asymptotic physical floor of fourteen percent.",
        formula_text="Post-Failure Health = 32.0 - [ 18.0 * ( 1.0 - e ^ ( -0.18 * Days Past Failure ) ) ]\n\nH_post(d) = 32.0 - 18.0 * ( 1.0 - exp( -0.18 * ( d - d_fail ) ) )",
        variable_defs=[
            "H_post(d): The catastrophic health score on day d where d > d_fail.",
            "d - d_fail: The integer number of days the machine has been operated beyond breakdown point.",
            "0.18: The exponential decay rate parameter governing thermal-mechanical destruction.",
            "14.0% Asymptotic Floor: Calculated as 32.0 - 18.0 = 14.0%, representing total mechanical seizure."
        ],
        practical_example="A pump runs 5 days past failure (d - d_fail = 5). H_post = 32.0 - 18.0 * (1 - exp(-0.18 * 5)) = 32.0 - 18.0 * (1 - 0.406) = 32.0 - 18.0 * 0.593 = 32.0 - 10.68 = 21.32% health, indicating severe irreversible motor burn and housing warping."
    )

    add_formula_block(
        doc,
        title="Diurnal Day/Night Thermal-Harmonic Breathing Wave Formulation",
        plain_words="Real physical machines in operating factories heat up and experience heavier loads during daytime production shifts, and cool down slightly during night shifts. To mirror this physical reality without injecting random numbers, we add a smooth, repeatable mathematical harmonic wave combining sine and cosine functions.",
        formula_text="Harmonic Wave = [ 0.55 * sin( 0.72 * Day ) ] + [ 0.35 * cos( 1.45 * Day ) ]\nFinal Daily Health = Baseline Health + Harmonic Wave\n\nW(d) = 0.55 * sin( 0.72 * d ) + 0.35 * cos( 1.45 * d )\nH_final(d) = H_base(d) + W(d)",
        variable_defs=[
            "W(d): The diurnal harmonic wave adjustment on day d (bounded between -0.9% and +0.9%).",
            "0.72 & 1.45: Angular frequencies representing primary 24-hour shift cycles and secondary thermal cooling harmonics.",
            "H_final(d): The composite daily health score plotted on the digital twin chart."
        ],
        practical_example="On Day 2, W(2) = 0.55 * sin(1.44) + 0.35 * cos(2.90) = 0.55 * (0.991) + 0.35 * (-0.971) = 0.545 - 0.340 = +0.205%. Adding +0.2% provides realistic breathing cycles without introducing chaotic noise."
    )

    add_formula_block(
        doc,
        title="Dynamic Sensor Parameter Drift Formulations (Upward and Downward)",
        plain_words="As an industrial asset degrades, individual sensors drift in two opposing physical directions: friction, heat, and vibration drift upward toward red ceiling limits, while line pressure, belt speed, and delivery flow decay downward due to internal seal leakage and mechanical slippage.",
        formula_text="Upward Drifting Sensors (Temp, Vibration, Current):\nS_up(d) = S_measured + [ ( S_max - S_measured ) * ( WearProgress(d) ^ 1.2 ) ] + [ 0.05 * W(d) ]\n\nDownward Drifting Sensors (Pressure, Speed, Flow):\nS_down(d) = S_measured - [ ( S_measured - S_min ) * ( WearProgress(d) ^ 1.1 ) ] - [ 0.03 * W(d) ]",
        variable_defs=[
            "S_up(d): The projected value of an upward-drifting sensor on day d.",
            "S_down(d): The projected value of a downward-drifting sensor on day d.",
            "S_measured: The initial sensor reading recorded at Day 0.",
            "S_max / S_min: The certified maximum safe ceiling and minimum safe floor limits.",
            "1.2 & 1.1 Exponents: Non-linear escalation factors for thermal friction and fluid leakage."
        ],
        practical_example="A motor front bearing starts at 65°C with a Max_Safe ceiling of 95°C. At WearProgress = 1.0 (failure day), S_up = 65 + (95 - 65) * (1.0)^1.2 = 65 + 30 = 95.0°C, punching through its safety ceiling exactly on the failure day."
    )

    # 3.4.5 Kinematics and 3D FEA
    add_heading_2(doc, "3.4.5 3D Kinematics and Visual FEA Stress Mapping Formulations")
    
    add_formula_block(
        doc,
        title="Global FEA Visual Stress Index and Angular Kinematics",
        plain_words="In the 3D WebGL digital twin, physical telemetry directly controls visual rendering. The global mechanical stress index mapped to mesh shaders is exactly one hundred percent minus the evaluated health score. Meanwhile, 3D rotating components (such as motor shafts, turbine blades, or pump impellers) rotate at an angular velocity in radians per second calculated from their operational RPM.",
        formula_text="FEA Visual Stress Index = 100.0 % - Current Evaluated Health Score\nAngular Rotational Velocity = [ Machine RPM * 2 * pi ] / 60 seconds\n\nStress_Index = 100.0 - H_final(d)\nomega = RPM * ( 2 * pi / 60 )",
        variable_defs=[
            "Stress_Index: The percentage value driving mesh emissive color shaders (0% cool slate to 100% pulsing red).",
            "omega: Angular rotational velocity of the 3D mesh in radians per second.",
            "RPM: Rotational speed extracted from telemetry (revolutions per minute).",
            "2 * pi / 60: Conversion constant from RPM to rad/s (approx. 0.10472)."
        ],
        practical_example="A motor running at 1,450 RPM has a health score of 64.0%. Its Stress_Index = 100 - 64 = 36.0%, triggering an amber shader highlight across the bearing mesh. Its 3D shaft rotates in WebGL at omega = 1450 * 0.10472 = 151.84 rad/s."
    )

    # 3.4.6 Economics and ROI
    add_heading_2(doc, "3.4.6 Plant Economics, Downtime Cost, and Financial ROI Formulations")
    
    add_formula_block(
        doc,
        title="Planned Downtime Loss and Proactive Repair Cost ('Fix Now')",
        plain_words="Plant executives make maintenance decisions based on bottom-line dollars. Planned downtime cost is calculated by multiplying the estimated maintenance duration in hours by the factory's hourly lost-production rate. The total proactive 'Fix Now' cost is the sum of new replacement parts, certified technician labor, alignment calibration, and the planned downtime loss.",
        formula_text="Planned Downtime Expense = Maintenance Duration in Hours * Hourly Factory Lost-Production Rate\nTotal Fix-Now Cost = Replacement Parts + Certified Labor + Calibration + Planned Downtime Loss\n\nC_planned_dt = T_dt * R_loss_hr\nC_FixNow = C_parts + C_labor + C_calib + C_planned_dt",
        variable_defs=[
            "C_planned_dt: Total lost production revenue incurred during planned maintenance downtime (USD).",
            "T_dt: Estimated duration required to perform the maintenance procedure (hours).",
            "R_loss_hr: Factory lost production rate per offline hour (USD/hour, e.g., $2,800/hr).",
            "C_parts: Cost of certified industrial replacement parts and consumables (USD).",
            "C_labor: Cost of specialized technician labor (hours * certified labor rate, USD).",
            "C_calib: Post-maintenance laser alignment and vibration baseline verification cost (USD)."
        ],
        practical_example="A bearing replacement takes T_dt = 3.5 hours at a plant downtime rate of $2,800/hr. Planned downtime expense = 3.5 * $2,800 = $9,800. Parts cost $650, certified millwright labor costs $750, and calibration costs $250. Total Fix-Now Investment = 650 + 750 + 250 + 9,800 = $11,450."
    )

    add_formula_block(
        doc,
        title="Catastrophic Failure Exposure ('Fix Later') and Return on Investment (ROI)",
        plain_words="If maintenance is deferred and the machine fails catastrophically, the plant incurs emergency replacement costs for the entire destroyed assembly, overtime emergency labor, ruined scrap production material, and extensive unplanned downtime (often 12 to 24 hours). Return on Investment is calculated by taking the net dollars saved by acting now, dividing by the proactive Fix-Now cost, and multiplying by one hundred.",
        formula_text="Catastrophic Fix-Later Cost = Complete Replacement + Emergency Overtime Labor + Scrapped Batch + Unplanned Downtime\nROI of Proactive Maintenance = [ ( Catastrophic Fix-Later Cost - Proactive Fix-Now Cost ) / Proactive Fix-Now Cost ] * 100 %\n\nC_FixLater = C_repl + C_emerg_labor + C_scrap + ( T_catastrophic_dt * R_loss_hr )\nROI = [ ( C_FixLater - C_FixNow ) / C_FixNow ] * 100.0",
        variable_defs=[
            "C_FixLater: Total catastrophic breakdown exposure (USD).",
            "C_repl: Cost of purchasing a brand-new complete machine assembly (e.g., $28,000).",
            "T_catastrophic_dt: Extended emergency outage hours (e.g., 12.0 hours).",
            "ROI: Return on Investment percentage achieved by performing proactive maintenance."
        ],
        practical_example="Ignoring the conveyor warning causes roller seizure, destroying the drive motor and ripping the belt. Complete replacement costs $28,000, emergency labor is $2,200, scrapped parts on the line cost $3,500, and 12 hours of unplanned downtime costs 12 * $2,800 = $33,600. Total Fix-Later Exposure = $67,300. Net Savings = $67,300 - $11,450 = $55,850. Proactive Maintenance ROI = ($55,850 / $11,450) * 100 = +487.7% ROI!"
    )

    # ── 3.5 DATABASE SCHEMA & PERSISTENCE ──────────────────────
    add_heading_1(doc, "3.5 Relational Database Schema and Persistence Analysis")
    add_paragraph(doc,
        "IndustrialVerse AI utilizes a high-performance relational database implemented in SQLite (machina.db) managed through SQLAlchemy 2.0 ORM. The relational schema is structured into three primary tables: Users, Machines, and LogSessions, supplemented by legacy telemetry tables for backward compatibility."
    )

    mermaid_er = """erDiagram
    USERS ||--o{ MACHINES : "owns and configures"
    USERS ||--o{ LOG_SESSIONS : "uploads and inspects"
    MACHINES ||--o{ LOG_SESSIONS : "historical run logs"

    USERS {
        int id PK "Primary Key (Auto-increment)"
        string username UK "Unique Username (Indexed)"
        string email UK "Unique Email Address"
        string full_name "Operator Full Name"
        string hashed_password "Bcrypt Secure Hash"
        int is_active "Active Status Flag (1/0)"
        datetime created_at "Account Creation Timestamp"
    }

    MACHINES {
        int id PK "Primary Key (Auto-increment)"
        string machine_id UK "Unique Identifier e.g. MCH-C001"
        string machine_name "Descriptive Name"
        string machine_type "Category Index"
        string manufacturer "OEM Vendor"
        string model_number "Vendor Model Number"
        string location "Plant Floor Bay / Line"
        json rated_parameters "Dynamic Manufacturer Nameplate Specs"
        string status "active / maintenance / retired"
        int user_id FK "Owner User ID Reference"
        datetime created_at "Registration Timestamp"
    }

    LOG_SESSIONS {
        int id PK "Primary Key (Auto-increment)"
        string session_id UK "UUID Unique Session ID (Indexed)"
        string machine_id FK "Foreign Key to Machines Table"
        string filename "Uploaded Log Filename"
        string file_type "csv / pdf / json"
        float run_duration_hours "Operational Hours Represented"
        text log_text "Extracted Text / Stream"
        json raw_metrics "Extracted Sensor Values (Avg, Peak, Floor)"
        json annotated_readings "Evaluated Deviations & Statuses"
        json diagnosis_result "4-in-1 Chained AI Diagnostic JSON"
        json hitl_corrections "Audit History of Operator Corrections"
        int user_id FK "Uploader User ID Reference"
        datetime created_at "Upload Timestamp"
    }"""
    
    add_mermaid_figure(doc, mermaid_er, "Fig. 3.2: Relational Database Entity-Relationship (ER) Schema Diagram (SQLite / SQLAlchemy)",
                       "Illustrates the normalized relational schema connecting Users, Machines, and LogSessions with JSON spec encapsulation.")

print("Chapter 3 module defined successfully.")
