from builder_utils import (
    add_chapter_heading, add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet_point
)

def build_chapter_1(doc):
    add_chapter_heading(doc, 1, "Introduction")

    # ── 1.1 OVERVIEW ───────────────────────────────────────────
    add_heading_1(doc, "1.1 Overview")
    
    add_heading_2(doc, "1.1.1 Industrial Context and Modern Smart Manufacturing")
    add_paragraph(doc, 
        "Modern manufacturing facilities operate within intensely competitive, high-throughput global environments where plant uptime, operational safety, energy efficiency, and resource utilization directly dictate commercial viability. Across continuous process manufacturing, power generation, heavy metal stamping, thermal fluid processing, and intralogistics, operations rely on an interconnected ecosystem of mission-critical electromechanical machinery. These assets include continuous conveyor belt systems, multi-stage centrifugal pumps, high-pressure steam turbines, three-phase electric induction drive motors, heavy hydraulic forging presses, high-precision CNC milling centers, rotary screw air compressors, industrial steam boilers, diesel power generators, and precision fluid control valves."
    )
    add_paragraph(doc,
        "As the fourth industrial revolution (Industry 4.0) permeates modern factory operations, these industrial assets are increasingly retrofitted and instrumented with multi-channel sensor topologies. These sensors record thermal gradients, mechanical vibration velocity spectra, hydraulic pressures, rotational velocities, three-phase electrical voltages, and phase current draws at frequencies ranging from sub-second intervals to hourly batch aggregations. However, the exponential accumulation of telemetry data has created a structural paradox within industrial asset management: manufacturing facilities have become extraordinarily data-rich yet remain dangerously insight-poor."
    )

    add_heading_2(doc, "1.1.2 Traditional Maintenance Paradigms and Their Inherent Limitations")
    add_paragraph(doc,
        "Despite decades of industrial automation research, physical factory operations remain largely constrained by two historical, suboptimal maintenance paradigms:"
    )
    add_bullet_point(doc, "Reactive Maintenance (Run-to-Failure)", 
        "In this paradigm, machinery is operated continuously until functional seizure or catastrophic mechanical failure occurs. While this strategy minimizes day-to-day inspection labor, the economic and operational fallout of an unpredicted breakdown is severe. An unaddressed bearing raceway defect or dry friction state rapidly triggers secondary mechanical destruction—such as bent drive shafts, scorched motor stator windings, blown mechanical seals, and ruptured hydraulic manifolds. Furthermore, unplanned emergency outages halt production lines, incur punitive expedited parts freight charges, cause expensive batch spoilage, and introduce catastrophic safety hazards for shop-floor personnel."
    )
    add_bullet_point(doc, "Preventive Maintenance (Calendar-Based Scheduled Overhauls)", 
        "In this paradigm, equipment is taken offline at arbitrary calendar or runtime intervals (e.g., every 90 days or every 2,000 operating hours) for manual teardown, inspection, and component replacement, regardless of the asset's actual physical condition. This strategy introduces substantial direct labor costs, causes unnecessary production halts, and frequently discards components with significant remaining useful life. Crucially, statistical studies in reliability engineering demonstrate that human intervention during invasive overhauls is a primary cause of infant mortality failures due to reassembly misalignment, improper bolt torquing, or lubricant contamination."
    )

    add_heading_2(doc, "1.1.3 The Emergence of Cyber-Physical Systems and Autonomous Digital Twins")
    add_paragraph(doc,
        "To transcend the dual failures of reactive and calendar-based maintenance, the industrial sector has turned toward Cyber-Physical Systems (CPS) and Digital Twin (DT) technology. A true industrial digital twin is a dynamic, high-fidelity virtual representation of a physical asset, sub-assembly, or facility that mirrors its real-world counterpart across its operational lifecycle. When continuously synchronized with live telemetry and historical maintenance context, a digital twin transforms scattered, isolated data streams into an interactive, intuitive, and explainable decision-support ecosystem."
    )
    add_paragraph(doc,
        "IndustrialVerse AI is engineered as an Autonomous Factory Digital Twin and Industrial Diagnostics Platform that bridges the divide between physical industrial machinery and intelligent digital oversight. Built on a modern web-native architecture (Next.js 16, React 19, TypeScript, Three.js, FastAPI, SQLite, ChromaDB, and Google Gemini / NVIDIA NIM), the platform unifies real-time log ingestion, certified nameplate engineering standard comparisons, deterministic physics wear simulations, four-stage chained generative AI diagnostics, interactive 3D component kinematics, and natural-language technical knowledge retrieval into a single cohesive industrial operating system."
    )

    # ── 1.2 MOTIVATION ─────────────────────────────────────────
    add_heading_1(doc, "1.2 Motivation")
    
    add_heading_2(doc, "1.2.1 The Data-Rich, Insight-Poor Industrial Dilemma")
    add_paragraph(doc,
        "The primary motivation behind IndustrialVerse AI arises from the fragmented, siloed nature of contemporary factory intelligence. In typical industrial plants, machine telemetry is scattered across legacy SCADA display consoles, proprietary Programmable Logic Controller (PLC) historians, paper-based operator logs, and unstructured PDF shift handovers. Plant managers and reliability engineers are burdened with manually collating rows of telemetry figures to assess machine health, a process that is time-prohibitive and highly prone to human oversight during shift changeovers."
    )

    add_heading_2(doc, "1.2.2 Pitfalls of Narrow Black-Box Machine Learning Classifiers")
    add_paragraph(doc,
        "A critical observation driving this project is that the academic and commercial predictive maintenance landscape is dominated by narrow, black-box classification algorithms. Conventional research focuses on training statistical models (such as Support Vector Machines, Random Forests, or Long Short-Term Memory networks) that terminate at a binary failure classification or a statistical failure probability. In a physical factory environment, alerting a maintenance supervisor that a centrifugal pump has an '82% probability of failure' without explaining which mechanical component is failing, what physical mechanism caused the deviation, what repair procedure is required, what parts are needed, or what the intervention will cost renders the predictive alert virtually useless."
    )

    add_heading_2(doc, "1.2.3 Economic Accessibility for Small and Medium Enterprises (SMEs)")
    add_paragraph(doc,
        "Existing commercial enterprise asset management and digital twin suites (such as Siemens MindSphere, GE Digital APM, or PTC ThingWorx) require capital expenditures exceeding hundreds of thousands of dollars, proprietary sensor hardware lock-in, and specialized systems integration teams. Small and medium manufacturing enterprises (SMEs)—which represent the backbone of global manufacturing—are completely priced out of these solutions. IndustrialVerse AI is motivated by the opportunity to deliver a lightweight, open-standard, cost-effective digital twin platform that executes on standard commodity hardware, ingests everyday log files (PDF, CSV, JSON), and provides enterprise-grade predictive diagnostics at minimal operational expense."
    )

    add_heading_2(doc, "1.2.4 Eliminating Contradictions in Multi-Agent Reasoning")
    add_paragraph(doc,
        "While modern Large Language Models (LLMs) and multi-agent frameworks offer extraordinary capabilities in natural-language synthesis and diagnostic reasoning, unconstrained multi-agent systems frequently suffer from inter-agent contradictions. In poorly orchestrated systems, an independent failure prediction agent may diagnose an impending bearing raceway seizure within 48 hours, while an independent maintenance planner recommends a standard six-month inspection. IndustrialVerse AI addresses this challenge by establishing a strictly chained, sequential four-stage pipeline where each downstream agent directly consumes the structured, validated output of the upstream agent, enforcing 100% diagnostic and financial cohesion."
    )

    # ── 1.3 PROBLEM DEFINITION ─────────────────────────────────
    add_heading_1(doc, "1.3 Problem Definition")
    add_paragraph(doc,
        "Industrial manufacturing environments lack an integrated, automated software framework capable of ingesting heterogeneous operational run logs, evaluating observed measurements against certified physical nameplate safety standards, mathematically simulating non-linear component wear, and generating cohesive, contradiction-free diagnostic and financial maintenance plans alongside component-level 3D visualization."
    )
    add_paragraph(doc,
        "Formally, consider a registered industrial asset M_k belonging to an equipment category governed by certified manufacturer nameplate bounds S_k = {(p_j, rated_j, min_j, max_j)}, where p_j represents a monitored physical parameter (such as bearing temperature, vibration velocity, or hydraulic line pressure). When presented with an operational telemetry log L representing continuous operation over duration T hours, the problem requires:"
    )
    add_bullet_point(doc, "Sensor Telemetry Extraction", 
        "Extracting representative nominal baselines, peak stress values, and lower floor boundaries using physics-informed sampling while retaining 100% of the final emergency shutdown trip window."
    )
    add_bullet_point(doc, "Safety Boundary Evaluation", 
        "Evaluating percentage deviations and penalty point assessments across all monitored channels to derive a normalized composite Health Score H bounded strictly between 12.0% and 98.0%."
    )
    add_bullet_point(doc, "Deterministic Degradation Modeling", 
        "Projecting continuous non-linear fatigue wear over a multi-day planning horizon d in [0, D_sim] using a closed-form power-law mathematical engine that incorporates diurnal harmonic cycles without stochastic hallucination."
    )
    add_bullet_point(doc, "Sequential Multi-Agent Diagnostics", 
        "Coordinating four specialized artificial intelligence reasoning agents in strict sequential dependency: Failure Mode Prediction -> Root Cause Analysis -> Prescriptive Maintenance Planning -> Plant Economics and ROI Modeling."
    )
    add_bullet_point(doc, "Cyber-Physical 3D Visualization", 
        "Rendering an interactive component-level 3D digital twin in the browser that directly maps calculated physical stress indices to visual mesh shaders, rotational kinematics, and mechanical sub-assembly annotations."
    )

    # ── 1.4 PROJECT GOAL AND OBJECTIVES ────────────────────────
    add_heading_1(doc, "1.4 Project Goal and Objectives")
    
    add_heading_2(doc, "1.4.1 Primary Project Goal")
    add_paragraph(doc,
        "The overarching goal of this B.Tech project is to research, architect, implement, and validate IndustrialVerse AI—a production-grade, cyber-physical Autonomous Factory Digital Twin and Industrial Diagnostics Platform that seamlessly transforms raw machinery telemetry logs into certified standard evaluations, deterministic physics degradation curves, cohesive multi-agent diagnostic work orders, interactive 3D WebGL kinematics, and actionable financial ROI projections."
    )

    add_heading_2(doc, "1.4.2 Specific Technical Objectives")
    add_paragraph(doc, "To achieve this primary goal, the project is structured around eight measurable technical objectives:")
    add_bullet_point(doc, "Objective 1: Dynamic Machine Registry Construction", 
        "Engineer a relational machine registry supporting 10 foundational industrial machine classes with certified nameplate boundaries (ISO 10816-3, NEMA MG-1, ASME BPVC) while supporting dynamic schema definitions for arbitrary custom plant machinery."
    )
    add_bullet_point(doc, "Objective 2: Multimodal Log Ingestion & Smart Decimation", 
        "Develop high-performance ingestion parsers for unstructured PDF run sheets, tabular CSV time-series, and JSON payloads, incorporating physics-informed aggregation strategies (Average, Peak, Floor) and tail-weighted decimation that preserves 100% of the final 15-minute shutdown trip window."
    )
    add_bullet_point(doc, "Objective 3: Certified Spec Evaluation & Health Scoring", 
        "Implement a deterministic rule-based evaluation engine that penalizes safety ceiling breaches, floor drops, and baseline drifts to compute an objective 0–100% composite health score with standardized industrial color status bands."
    )
    add_bullet_point(doc, "Objective 4: Deterministic Physics Wear Engine Development", 
        "Formulate and implement a closed-form mathematical degradation engine based on a 1.35 power-law wear progression and diurnal harmonic waves, enabling sub-millisecond, zero-token multi-day wear and sensor drift simulations over 7 to 180 days."
    )
    add_bullet_point(doc, "Objective 5: Four-Stage Chained Multi-Agent Pipeline", 
        "Design and deploy a strictly sequential AI diagnostic pipeline (Failure Prediction -> Root Cause Analysis -> Maintenance Planning -> Cost & ROI Modeling) powered by Google Gemini and NVIDIA NIM with typed Pydantic validation, eliminating cross-agent contradictions."
    )
    add_bullet_point(doc, "Objective 6: Component-Level 3D WebGL Kinematics", 
        "Construct interactive 3D machinery digital twins using Three.js and React Three Fiber, mapping telemetry directly to angular rotational velocity, vibration jitter damping, wireframe overlays, and Finite Element Analysis (FEA) visual stress shaders."
    )
    add_bullet_point(doc, "Objective 7: Grounded Industrial RAG Conversational Assistant", 
        "Implement a Retrieval-Augmented Generation (RAG) conversational agent backed by a local persistent ChromaDB vector store and LangChain, enabling natural-language querying of technical manuals and historical incident reports."
    )
    add_bullet_point(doc, "Objective 8: Human-in-the-Loop (HITL) Governance Workflow", 
        "Engineer an auditable human-in-the-loop review interface allowing certified reliability engineers to inspect, adjust, and override AI diagnoses, automatically re-embedding verified corrections into the vector database."
    )

    # ── 1.5 CONTRIBUTION OF THE PROJECT ────────────────────────
    add_heading_1(doc, "1.5 Contribution of the Project")
    add_paragraph(doc,
        "This project delivers five significant engineering and scientific contributions to the fields of industrial informatics, cyber-physical systems, and applied artificial intelligence:"
    )
    add_bullet_point(doc, "1. Grounding Generative AI in Certified Engineering Standards", 
        "Unlike standard LLM implementations that hallucinate mechanical recommendations, IndustrialVerse AI anchors all diagnostic prompts in certified physical nameplate baselines (ISO 10816-3 for vibration, NEMA MG-1 for motor insulation, and ASME BPVC for pressure vessels). This ensures that AI reasoning is bound to verified physical tolerances."
    )
    add_bullet_point(doc, "2. Closed-Form 1.35 Power-Law Degradation Engine", 
        "The project formulates and validates a deterministic mathematical wear engine that replaces opaque neural network projections. Executing in sub-millisecond time with zero token consumption, it accurately captures non-linear metal fatigue and day/night temperature cycles without stochastic instability."
    )
    add_bullet_point(doc, "3. Contradiction-Free Sequential Multi-Agent Architecture", 
        "The system introduces a strict upstream-to-downstream context passing pipeline. By directly piping the failure mode from Stage 1 into Stage 2's root-cause fault tree, Stage 2 into Stage 3's repair checklist, and Stage 3's downtime hours into Stage 4's ROI math, cross-agent contradictions are completely eliminated."
    )
    add_bullet_point(doc, "4. Tail-Weighted Smart Log Decimation Algorithm", 
        "IndustrialVerse AI formulates an intelligent log ingestion algorithm that handles multi-megabyte log files by partitioning data into start-up, steady-state, and shutdown phases, guaranteeing that critical failure trips occurring in the final 15 minutes are never lost during decimation."
    )
    add_bullet_point(doc, "5. Web-Native Component-Level 3D Digital Twin", 
        "Moving beyond plant-level floor plans, the system provides component-level 3D visual inspections. Internal mechanical assemblies (impellers, bearings, rotor shafts, stator windings) are procedurally rendered in WebGL with dynamic FEA stress heat-maps driven by live health scores."
    )

    # ── 1.6 ORGANIZATION OF THE REPORT ─────────────────────────
    add_heading_1(doc, "1.6 Organization of the Report")
    add_paragraph(doc,
        "This project report is structured into six comprehensive chapters in strict accordance with the curriculum guidelines of the Department of Computer Science & Engineering, Prof. Ram Meghe Institute of Technology and Research (PRMIT&R), Badnera - Amravati:"
    )
    add_bullet_point(doc, "Chapter 1: Introduction", 
        "Establishes the industrial context, details the operational motivation, defines the formal problem, presents the project goals and eight technical objectives, highlights the primary contributions, and outlines the structural organization."
    )
    add_bullet_point(doc, "Chapter 2: Literature Review", 
        "Surveys foundational and contemporary research in digital twin paradigms, condition-based maintenance, international vibration standards, multi-agent frameworks, and retrieval-augmented generation, contextualizing the theoretical foundation of IndustrialVerse AI."
    )
    add_bullet_point(doc, "Chapter 3: System Architecture / Analysis", 
        "Presents the complete multi-tier system architecture, hardware/software requirement analysis, sensor decimation techniques, in-depth mathematical formulations explained in plain words and equations, and the relational database schema."
    )
    add_bullet_point(doc, "Chapter 4: System Design", 
        "Illustrates Data Flow Diagrams (Level 0, Level 1, and Level 2), details the four-stage sequential agent architecture, documents the 10 master machine standards, and details the Human-in-the-Loop and 3D WebGL kinematics design."
    )
    add_bullet_point(doc, "Chapter 5: Implementation and Results", 
        "Details the production technology stack, documents core engine source implementations, presents automated end-to-end integration test results, provides an exhaustive screenshot placement guide for nine system interfaces, and analyzes processing latency benchmarks."
    )
    add_bullet_point(doc, "Chapter 6: Conclusions and Future Scope", 
        "Summarizes the key technical breakthroughs and operational achievements of IndustrialVerse AI, acknowledges current system limitations, and outlines an ambitious future development roadmap."
    )
    add_bullet_point(doc, "References", 
        "Presents the complete bibliography of 25 foundational research articles, books, and international engineering standards formatted in standard IEEE citation style."
    )

print("Chapter 1 module defined successfully.")
