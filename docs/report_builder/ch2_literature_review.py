from builder_utils import (
    add_chapter_heading, add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet_point, add_table
)

def build_chapter_2(doc):
    add_chapter_heading(doc, 2, "Literature Review")

    # ── 2.1 OVERVIEW ───────────────────────────────────────────
    add_heading_1(doc, "2.1 Overview of Literature Foundation")
    add_paragraph(doc,
        "The conceptualization and architectural design of IndustrialVerse AI are grounded in an extensive survey of academic literature, industrial standards, and peer-reviewed research across five interrelated domains: (1) digital twin paradigms and cyber-physical systems in smart manufacturing; (2) data-driven prognostics and condition-based predictive maintenance; (3) international engineering standards for electromechanical vibration, thermal insulation, and pressure boundaries; (4) autonomous multi-agent orchestration frameworks; and (5) retrieval-augmented generation (RAG) for technical knowledge synthesis. This chapter reviews foundational contributions, traces their evolution, and identifies critical research gaps that IndustrialVerse AI directly addresses."
    )

    # ── 2.2 DIGITAL TWIN CONCEPTS ──────────────────────────────
    add_heading_1(doc, "2.2 Digital Twin Concepts and Cyber-Physical Evolution")
    add_paragraph(doc,
        "The foundational concept of the Digital Twin was originally introduced by Grieves and Vickers [1] as a virtual, digital representation of a physical product spanning its complete lifecycle. They posited that a tight, continuous bidirectional coupling between physical systems and their virtual counterparts enables manufacturing excellence through virtual factory replication, accelerated simulation, and real-time operational feedback. In the context of IndustrialVerse AI, this principle is realized through a component-level virtual counterpart synchronized with real-world sensor logs."
    )
    add_paragraph(doc,
        "Tao et al. [2] conducted a comprehensive state-of-the-art survey of digital twin technology across industrial sectors. They categorized enabling technologies across sensing, multi-source data fusion, high-fidelity geometric modeling, and operational services, highlighting the critical shift from descriptive monitoring toward prescriptive digital twins capable of guiding maintenance interventions. Their findings directly inform the multi-tier service architecture of IndustrialVerse AI, where raw sensor streams are fused with certified nameplate boundaries to drive actionable maintenance workflows."
    )
    add_paragraph(doc,
        "Kritzinger et al. [3] established a categorical classification of digital twin implementations, distinguishing between: (a) a Digital Model, characterized by manual data exchange in both directions; (b) a Digital Shadow, where data flows automatically from physical to digital, but manually from digital to physical; and (c) a true Digital Twin, where bidirectional data flow is fully automated. IndustrialVerse AI is architected to operate as a true cyber-physical digital twin, continuously ingesting operational run logs, updating 3D visual stress shaders, and generating closed-loop maintenance work orders."
    )
    add_paragraph(doc,
        "Fuller et al. [4] surveyed digital twin challenges across smart cities, healthcare, and industrial manufacturing, identifying key bottlenecks including heterogeneous data ingestion, computational scalability, and data integration complexity. Their analysis supported the architectural adoption in IndustrialVerse AI of high-speed RESTful API gateways, async SQLite persistence, and lightweight browser-based Three.js WebGL rendering over resource-intensive desktop CAD suites."
    )
    add_paragraph(doc,
        "Lee, Bagheri, and Kao [8] proposed the renowned five-level Cyber-Physical Systems (5C) architecture for Industry 4.0: Connection (sensor acquisition), Conversion (data-to-information analytics), Cyber (twin modeling), Cognition (decision support), and Configuration (closed-loop supervisory feedback). The data processing pipeline of IndustrialVerse AI closely maps onto this 5C progression: sensor extraction represents Connection/Conversion, the physics wear engine represents Cyber modeling, the four-stage AI pipeline delivers Cognition, and Human-in-the-Loop review enables verified Configuration."
    )

    # ── 2.3 PREDICTIVE MAINTENANCE & PROGNOSTICS ───────────────
    add_heading_1(doc, "2.3 Predictive Maintenance and Prognostic Methodologies")
    add_paragraph(doc,
        "Predictive Maintenance (PdM) and Prognostics and Health Management (PHM) aim to forecast the exact timing and nature of impending equipment degradation. Jardine, Lin, and Banjevic [10] authored a widely cited benchmark review of machinery diagnostics and prognostics, cataloging statistical, model-based, and data-driven methods for Remaining Useful Life (RUL) estimation. They concluded that while pure physics-of-failure models provide high interpretability, they are mathematically intractable for complex plant machinery, whereas pure data-driven models suffer from poor generalization under unseen operating regimes."
    )
    add_paragraph(doc,
        "Susto et al. [9] proposed a multiple-classifier machine learning methodology for predictive maintenance, demonstrating that combining multiple complementary classifiers yields higher prognostic reliability than single-model approaches. Lei et al. [11] reviewed the historical progression of machine fault diagnosis, detailing the transition from manual spectral feature engineering toward deep learning representations. Gao, Cecati, and Ding [12] categorized fault-tolerant techniques, contrasting model-based, signal-based, and knowledge-based approaches."
    )
    add_paragraph(doc,
        "Zheng et al. [13] evaluated Long Short-Term Memory (LSTM) recurrent neural networks for remaining useful life estimation, demonstrating that recurrent architectures effectively capture temporal degradation sequences. Li, Ding, and Sun [14] and Xia et al. [16] demonstrated that deep convolutional neural networks can extract multi-sensor degradation features directly from raw vibration windows. However, as Wen et al. [22] highlighted in their survey, deep learning models in industrial maintenance face severe real-world hurdles: extreme scarcity of run-to-failure labeled training data, high computational training overhead, and vulnerability to black-box hallucinations. IndustrialVerse AI addresses this by deploying a deterministic, closed-form 1.35 power-law wear engine for temporal fatigue modeling, reserving generative AI for diagnostic synthesis."
    )

    # ── 2.4 INTERNATIONAL STANDARDS ────────────────────────────
    add_heading_1(doc, "2.4 International Standards for Industrial Vibration and Thermal Health")
    add_paragraph(doc,
        "A critical flaw in generic predictive maintenance software is the absence of grounding in international mechanical engineering standards. IndustrialVerse AI explicitly incorporates three foundational standard frameworks into its Spec Comparator Engine:"
    )
    add_bullet_point(doc, "ISO 10816-3 (Mechanical Vibration Velocity)", 
        "The International Organization for Standardization defines broad-band vibration velocity (RMS in mm/s) for industrial machines operating in situ. ISO 10816-3 defines four evaluation zones: Zone A (newly commissioned, smooth operation: <1.8 mm/s), Zone B (unrestricted long-term operation: 1.8–4.0 mm/s), Zone C (unsatisfactory for continuous operation, remedial action required: 4.0–7.1 mm/s), and Zone D (severe damage imminent, immediate trip required: >7.1 mm/s). IndustrialVerse AI maps these exact boundary thresholds into its automated penalty scoring engine."
    )
    add_bullet_point(doc, "NEMA MG-1 & IEC 60034-1 (Electric Motor Thermal Insulation)", 
        "The National Electrical Manufacturers Association (NEMA) specifies thermal limits for motor insulation classes. For NEMA Class F insulation (the standard across industrial drive motors), the maximum permissible winding temperature is 155°C, with an operational safety limit of 125°C. According to the Arrhenius degradation rule, every 10°C operation above rated thermal limits cuts electrical insulation lifespan in half. IndustrialVerse AI incorporates these exponential thermal penalty rules."
    )
    add_bullet_point(doc, "ASME Boiler & Pressure Vessel Code (ASME BPVC Section I & VIII)", 
        "The American Society of Mechanical Engineers establishes strict maximum allowable working pressure (MAWP) envelopes and safety factor margins for industrial boilers, steam turbines, and pressure piping. IndustrialVerse AI enforces asymmetric penalty deductions for over-pressure ceiling breaches."
    )

    # ── 2.5 MULTI-AGENT AI & RAG ───────────────────────────────
    add_heading_1(doc, "2.5 Multi-Agent Reasoning and Retrieval-Augmented Generation (RAG)")
    add_paragraph(doc,
        "Wang et al. [17] demonstrated that decentralized multi-agent architectures outperform centralized monolithic systems in smart factories by enabling specialized agents to coordinate around shared production data. Hong et al. [18] introduced MetaGPT, showing that decomposing complex software and analytical workflows into role-based autonomous agents communicating via structured outputs drastically reduces semantic drift and hallucination. IndustrialVerse AI adapts this collaborative pattern by structuring its core diagnostics into a four-stage sequential pipeline where each agent fulfills an expert industrial role (Failure Analyst, Root Cause Specialist, Maintenance Planner, Plant Economist)."
    )
    add_paragraph(doc,
        "Lewis et al. [19] introduced Retrieval-Augmented Generation (RAG) to combine parametric knowledge inside pre-trained large language models with non-parametric retrieval from external vector databases. Izacard and Grave [20] demonstrated that grounding generative models in retrieved historical passages dramatically improves factual correctness in knowledge-intensive domains. IndustrialVerse AI deploys LangChain and ChromaDB to ground its AI Chatbot and diagnostic agents in equipment manuals, historical shift logs, and certified incident reports, ensuring all recommendations cite verified technical documentation."
    )

    # ── 2.6 SUMMARY OF RESEARCH GAPS ───────────────────────────
    add_heading_1(doc, "2.6 Summary and Identified Research Gaps")
    add_paragraph(doc,
        "A rigorous synthesis of the reviewed literature reveals four persistent gaps in the current state of industrial maintenance technology:"
    )
    add_bullet_point(doc, "Gap 1: Absence of Nameplate Standard Grounding", 
        "Statistical machine learning models operate on normalized numerical distributions without awareness of certified physical safety envelopes (such as ISO vibration zones or NEMA thermal limits)."
    )
    add_bullet_point(doc, "Gap 2: Disconnection Between Prediction and Execution", 
        "Existing systems terminate at failure prediction, leaving root cause investigation, task procedure drafting, spare parts specification, and financial ROI justification to manual human interpretation."
    )
    add_bullet_point(doc, "Gap 3: Multi-Agent Contradictions", 
        "Unorchestrated multi-agent LLM systems generate inconsistent diagnostic recommendations across different user views and operational tabs."
    )
    add_bullet_point(doc, "Gap 4: Prohibitive Enterprise Digital Twin Costs", 
        "Legacy digital twins require multi-million dollar CAD suites and proprietary hardware, remaining inaccessible to small and medium enterprises."
    )

    # Table 2.1
    headers_t21 = ["Feature / Capability", "Traditional SCADA", "Narrow ML PdM Tools", "Enterprise Twin Suites", "IndustrialVerse AI"]
    rows_t21 = [
        ["Certified Nameplate Standards", "Manual Thresholds", "None (Black Box)", "Configurable (Costly)", "Built-in (ISO, NEMA, ASME)"],
        ["Health Scoring Mechanism", "Rule-based Alarms", "Statistical Prob. Only", "Proprietary Algorithm", "Deterministic Penalty Engine"],
        ["Degradation Wear Simulation", "Static Extrapolation", "Black-Box LSTM/RNN", "Physics FEA (Offline)", "1.35 Power-Law Engine (Real-Time)"],
        ["Root Cause Analysis (RCA)", "Manual Investigation", "None", "Semi-manual Trees", "Automated 5-Step Chained RCA"],
        ["Prescriptive Maintenance Work Orders", "Manual Entry", "None", "CMMS Module (Manual)", "Automated AI Work Orders & Parts"],
        ["Plant Economics & ROI Math", "None", "None", "Separate ERP Add-on", "Built-in Fix-Now vs Fix-Later ROI"],
        ["3D Component-Level Kinematics", "2D P&ID Diagrams", "None", "Heavy Desktop CAD", "Browser-Native Three.js WebGL"],
        ["Conversational RAG Assistant", "None", "None", "Rare / Experimental", "Built-in LangChain + ChromaDB"],
        ["Human-in-the-Loop Governance", "Operator Acknowledge", "None", "Complex Admin Audit", "Interactive Override + Re-embedding"],
        ["Target Market & Cost", "Plant Floor Standard", "Mid-to-High Cost", "Very High Enterprise CapEx", "Lightweight Web-Native / SME Accessible"]
    ]
    add_table(doc, headers_t21, rows_t21, "Table 2.1: Comprehensive Comparative Analysis of IndustrialVerse AI vs Existing Platforms", [1.3, 1.1, 1.1, 1.1, 1.2])

print("Chapter 2 module defined successfully.")
