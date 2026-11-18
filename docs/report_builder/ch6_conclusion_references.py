from builder_utils import (
    add_chapter_heading, add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet_point
)
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def build_chapter_6(doc):
    add_chapter_heading(doc, 6, "Conclusions and Future Scope")

    # ── 6.1 CONCLUSIONS ────────────────────────────────────────
    add_heading_1(doc, "6.1 Conclusions")
    add_paragraph(doc,
        "The research, architectural formulation, implementation, and experimental validation of IndustrialVerse AI (Version 2.0.0) demonstrate a successful cyber-physical integration of certified engineering standards, deterministic physics degradation modeling, chained multi-agent generative artificial intelligence, and interactive 3D WebGL visualization. By addressing the critical structural deficiencies of contemporary industrial maintenance—specifically the disconnect between binary machine learning alerts and actionable engineering work orders—the platform establishes a new paradigm in industrial intelligence."
    )
    add_paragraph(doc,
        "Key engineering breakthroughs and conclusions verified through this project include:"
    )
    add_bullet_point(doc, "1. Elimination of Multi-Agent Contradictions", 
        "Implementing a strictly chained four-stage sequential pipeline in FastAPI (Failure Prediction -> Root Cause Analysis -> Prescriptive Maintenance Planning -> Plant Economics) successfully eliminates semantic drift and inter-agent discrepancies. Downstream maintenance work orders and financial ROI models resolve the exact failure mode identified upstream."
    )
    add_bullet_point(doc, "2. Grounding Generative AI in Certified Engineering Standards", 
        "Evaluating observed telemetry against certified manufacturer nameplate tolerances (ISO 10816-3 for vibration velocity, NEMA MG-1 for motor insulation, and ASME BPVC for pressure boundaries) prior to AI inference prevents hallucination, ensuring all diagnostics are rooted in established physical boundaries."
    )
    add_bullet_point(doc, "3. Efficiency of Hybrid Deterministic-Generative Architecture", 
        "Implementing non-linear wear modeling (1.35 power-law fatigue progression and diurnal day/night harmonic waves) in closed-form Python yields sub-millisecond execution (under 5 ms) with zero token expenditure. This proves that deterministic mathematics should handle time-series simulation, reserving generative AI for qualitative causal reasoning and procedural work order drafting."
    )
    add_bullet_point(doc, "4. Tail-Weighted Smart Decimation Effectiveness", 
        "The formulated decimation strategy successfully handles multi-megabyte industrial log files by partitioning data into start-up, steady-state, and shutdown phases, guaranteeing that emergency shutdown trips occurring in the final 15 minutes of a shift are never discarded during LLM context window ingestion."
    )
    add_bullet_point(doc, "5. Actionable Financial Decision Support", 
        "Computing Fix-Now vs. Fix-Later return on investment directly from prescriptive maintenance downtime estimates bridges the historical communication divide between shop-floor reliability engineers and corporate executive leadership."
    )
    add_bullet_point(doc, "6. Auditable Human-in-the-Loop Governance", 
        "Providing an engineering override interface with automatic ChromaDB vector re-indexing ensures the platform functions as a governed decision-support tool, enabling certified plant engineers to refine AI findings and continuously expand the organizational knowledge base."
    )

    # ── 6.2 SYSTEM LIMITATIONS ─────────────────────────────────
    add_heading_1(doc, "6.2 System Limitations")
    add_paragraph(doc,
        "While IndustrialVerse AI provides a fully functional, end-to-end industrial diagnostics platform, several engineering limitations must be recognized within the current Version 2.0.0 implementation:"
    )
    add_bullet_point(doc, "1. Dependency on File-Based Log Ingestion", 
        "The current implementation relies on uploading structured or semi-structured run logs (PDF, CSV, JSON). While it includes a real-time WebSocket simulator, it lacks native direct fieldbus drivers (such as OPC-UA, MQTT Sparkplug B, or Modbus TCP) to interface directly with physical PLC hardware."
    )
    add_bullet_point(doc, "2. Cloud Inference Latency & Internet Dependency", 
        "While the spec comparator and physics wear engine execute locally in sub-millisecond time, the multi-agent diagnostic pipeline requires active network connectivity to external cloud LLM APIs (Google Gemini or NVIDIA NIM). Network interruptions can delay diagnostic generation."
    )
    add_bullet_point(doc, "3. Telemetry Channel Coverage Bounds", 
        "Diagnostic fidelity is inherently bounded by the sensor instrumentation present on the physical asset. If a machine lacks vibration or current sensors, the AI pipeline must rely on thermal and pressure data, which limits its ability to detect early-stage mechanical unbalance."
    )

    # ── 6.3 FUTURE SCOPE ───────────────────────────────────────
    add_heading_1(doc, "6.3 Future Scope and Development Roadmap")
    add_paragraph(doc,
        "To advance IndustrialVerse AI toward commercial industrial deployment and complete autonomous factory integration, five key development directions are established:"
    )
    add_bullet_point(doc, "1. Direct Industrial Fieldbus Protocol Ingestion (OPC-UA / MQTT)", 
        "Incorporate native OPC-UA client adapters and MQTT Sparkplug B message brokers directly into the FastAPI ingestion gateway, allowing the platform to stream live telemetry directly from Siemens S7, Rockwell Allen-Bradley, and Beckhoff PLCs without file uploads."
    )
    add_bullet_point(doc, "2. On-Premises Edge SLM Deployment (Zero-Cloud Air-Gapped Operation)", 
        "Containerize the four-stage sequential pipeline using quantized Small Language Models (such as Google Gemma-2 9B, Microsoft Phi-3, or Mistral NeMo) running locally on industrial DIN-rail edge computers (e.g., NVIDIA Jetson AGX Orin or Siemens IPC), enabling 100% offline air-gapped operation in defense and nuclear facilities."
    )
    add_bullet_point(doc, "3. Augmented Reality (AR) Technician Overlays via WebXR", 
        "Extend the React Three Fiber component models into WebXR spatial headsets (Apple Vision Pro and Meta Quest 3), allowing plant technicians to view 3D visual stress shaders and step-by-step repair checklists superimposed directly onto the physical machine in front of them."
    )
    add_bullet_point(doc, "4. Enterprise ERP & CMMS Automated Work Order Dispatch", 
        "Develop bidirectional REST connectors for SAP Plant Maintenance (SAP PM), IBM Maximo, and Infor EAM to automatically generate procurement purchase requisitions for certified spare parts and schedule maintenance technicians upon engineer HITL approval."
    )
    add_bullet_point(doc, "5. Fleet-Wide Cross-Factory Federated Reliability Learning", 
        "Implement privacy-preserving federated learning across multiple geographically distributed manufacturing facilities, aggregating anonymized machine wear rates to continuously refine certified nameplate degradation curves."
    )

def build_references(doc):
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run("REFERENCES\n")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(14)
    r1.font.bold = True
    r2 = p.add_run("(As per IEEE Citation Format)")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)
    r2.font.italic = True

    p_div = doc.add_paragraph()
    p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_div.paragraph_format.space_before = Pt(2)
    p_div.paragraph_format.space_after = Pt(14)
    r_div = p_div.add_run("─" * 45)
    r_div.font.name = "Times New Roman"
    r_div.font.size = Pt(10)
    r_div.font.color.rgb = RGBColor(140, 140, 140)

    refs_data = [
        "[1] M. Grieves and J. Vickers, 'Digital Twin: Manufacturing Excellence through Virtual Factory Replication,' White Paper, pp. 1–7, 2014.",
        "[2] F. Tao, H. Zhang, A. Liu, and A. Y. C. Nee, 'Digital Twin in Industry: State-of-the-Art,' IEEE Transactions on Industrial Informatics, vol. 15, no. 4, pp. 2405–2415, Apr. 2019, doi: 10.1109/TII.2018.2873186.",
        "[3] W. Kritzinger, M. Karner, G. Traar, J. Henjes, and W. Sihn, 'Digital Twin in Manufacturing: A Categorical Literature Review and Classification,' IFAC-PapersOnLine, vol. 51, no. 11, pp. 1016–1022, 2018, doi: 10.1016/j.ifacol.2018.08.474.",
        "[4] A. Fuller, Z. Fan, C. Day, and C. Barlow, 'Digital Twin: Enabling Technologies, Challenges and Open Research,' IEEE Access, vol. 8, pp. 108952–108971, 2020, doi: 10.1109/ACCESS.2020.2998358.",
        "[5] Q. Qi and F. Tao, 'Digital Twin and Big Data Towards Smart Manufacturing and Industry 4.0: 360 Degree Comparison,' IEEE Access, vol. 6, pp. 3585–3593, Jan. 2018, doi: 10.1109/ACCESS.2018.2799369.",
        "[6] F. Tao and M. Zhang, 'Digital Twin Shop-Floor: A New Shop-Floor Paradigm Towards Smart Manufacturing,' IEEE Access, vol. 5, pp. 20418–20427, 2017, doi: 10.1109/ACCESS.2017.2756069.",
        "[7] B. R. Barricelli, E. Casiraghi, and D. Fogli, 'A Survey on Digital Twin: Definitions, Characteristics, Applications, and Design Implications,' IEEE Access, vol. 7, pp. 167653–167671, 2019, doi: 10.1109/ACCESS.2019.2953499.",
        "[8] J. Lee, B. Bagheri, and H.-A. Kao, 'A Cyber-Physical Systems Architecture for Industry 4.0-Based Manufacturing Systems,' Manufacturing Letters, vol. 3, pp. 18–23, 2015, doi: 10.1016/j.mfglet.2014.12.001.",
        "[9] G. A. Susto, A. Schirru, S. Pampuri, S. McLoone, and A. Beghi, 'Machine Learning for Predictive Maintenance: A Multiple Classifier Approach,' IEEE Transactions on Industrial Informatics, vol. 11, no. 3, pp. 812–820, Jun. 2015, doi: 10.1109/TII.2014.2349359.",
        "[10] A. K. S. Jardine, D. Lin, and D. Banjevic, 'A Review on Machinery Diagnostics and Prognostics Implementing Condition-Based Maintenance,' Mechanical Systems and Signal Processing, vol. 20, no. 7, pp. 1483–1510, 2006, doi: 10.1016/j.ymssp.2005.09.012.",
        "[11] Y. Lei, B. Yang, X. Jiang, F. Jia, N. Li, and A. K. Nandi, 'Applications of Machine Learning to Machine Fault Diagnosis: A Review and Roadmap,' Mechanical Systems and Signal Processing, vol. 138, p. 106587, 2020, doi: 10.1016/j.ymssp.2019.106587.",
        "[12] Z. Gao, C. Cecati, and S. X. Ding, 'A Survey of Fault Diagnosis and Fault-Tolerant Techniques—Part I: Fault Diagnosis with Model-Based and Signal-Based Approaches,' IEEE Transactions on Industrial Electronics, vol. 62, no. 6, pp. 3757–3767, Jun. 2015, doi: 10.1109/TIE.2015.2417538.",
        "[13] S. Zheng, K. Ristovski, A. Farahat, and C. Gupta, 'Long Short-Term Memory Network for Remaining Useful Life Estimation,' in Proc. 2017 IEEE International Conference on Prognostics and Health Management (ICPHM), Dallas, TX, USA, 2017, pp. 88–95, doi: 10.1109/ICPHM.2017.7998311.",
        "[14] X. Li, Q. Ding, and J.-Q. Sun, 'Remaining Useful Life Estimation in Prognostics Using Deep Convolution Neural Networks,' Reliability Engineering & System Safety, vol. 172, pp. 1–11, 2018, doi: 10.1016/j.ress.2017.11.021.",
        "[15] D. T. Hoang and H. J. Kang, 'Rolling Element Bearing Fault Diagnosis Using Convolutional Neural Network and Vibration Image,' Cognitive Systems Research, vol. 53, pp. 42–50, 2019, doi: 10.1016/j.cogsys.2018.03.007.",
        "[16] M. Xia, T. Li, L. Xu, L. Liu, and C. W. de Silva, 'Fault Diagnosis for Rotating Machinery Using Multiple Sensors and Convolutional Neural Networks,' IEEE/ASME Transactions on Mechatronics, vol. 23, no. 1, pp. 101–110, Feb. 2018, doi: 10.1109/TMECH.2017.2728371.",
        "[17] S. Wang, J. Wan, D. Zhang, D. Li, and C. Zhang, 'Towards Smart Factory for Industry 4.0: A Self-Organized Multi-Agent System with Big Data Based Feedback and Coordination,' Computer Networks, vol. 101, pp. 158–168, 2016, doi: 10.1016/j.comnet.2015.12.017.",
        "[18] S. Hong et al., 'MetaGPT: Meta Programming for a Multi-Agent Collaborative Framework,' in Proc. 12th International Conference on Learning Representations (ICLR), Vienna, Austria, 2024.",
        "[19] P. Lewis et al., 'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,' in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, 2020, pp. 9459–9474.",
        "[20] G. Izacard and E. Grave, 'Leveraging Passage Retrieval with Generative Models for Open Domain Question Answering,' in Proc. 16th Conference of the European Chapter of the Association for Computational Linguistics (EACL), 2021, pp. 874–880.",
        "[21] B. Galloway and G. P. Hancke, 'Introduction to Industrial Control Networks,' IEEE Communications Surveys & Tutorials, vol. 15, no. 2, pp. 860–880, 2013, doi: 10.1109/SURV.2012.071812.00124.",
        "[22] Y. Wen, F. Rahman, H. Xu, and T.-L. B. Tseng, 'Recent Advances and Trends of Predictive Maintenance from a Data-Driven Machine Prognostics Perspective,' Measurement, vol. 187, p. 110276, Jan. 2022, doi: 10.1016/j.measurement.2021.110276.",
        "[23] R. Minerva, G. M. Lee, and N. Crespi, 'Digital Twin in the IoT Context: A Survey on Technical Features, Scenarios, and Architectural Models,' Proceedings of the IEEE, vol. 108, no. 10, pp. 1785–1824, Oct. 2020, doi: 10.1109/JPROC.2020.2998530.",
        "[24] C. G. Huang, H. Z. Huang, and Y. F. Li, 'A Bidirectional LSTM Prognostics Method Under Multiple Operational Conditions,' IEEE Transactions on Industrial Electronics, vol. 66, no. 11, pp. 8792–8802, Nov. 2019, doi: 10.1109/TIE.2019.2891463.",
        "[25] Q. Qi, F. Tao, Y. Zuo, and D. Zhao, 'Enabling Technologies and Tools for Digital Twin,' Journal of Manufacturing Systems, vol. 58, pp. 3–21, 2019, doi: 10.1016/j.jmsy.2019.10.001."
    ]

    for ref in refs_data:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.line_spacing = 1.15
        p_ref.paragraph_format.space_before = Pt(3)
        p_ref.paragraph_format.space_after = Pt(3)
        p_ref.paragraph_format.left_indent = Inches(0.4)
        p_ref.paragraph_format.first_line_indent = Inches(-0.4)
        r_ref = p_ref.add_run(ref)
        r_ref.font.name = "Times New Roman"
        r_ref.font.size = Pt(10)

print("Chapter 6 and References module defined successfully.")
