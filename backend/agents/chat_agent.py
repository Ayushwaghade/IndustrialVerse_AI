"""
RAG Chat Assistant Agent for IndustrialVerse AI
Grounded in:
1. Machine Identity, Physical Location & Rated Engineering Specs
2. Live/Observed Telemetry & Calculated Threshold Deviations
3. All 4 Multi-Agent Diagnostic Pipeline Outputs:
   - Failure Prediction (Probability, RUL, Failure Modes, Component Risks)
   - Root Cause Analysis (Primary Cause, Causal Chain, Contributing Factors)
   - Maintenance Planning (Tasks, Parts, Tools, Procedures, Safety LOTO)
   - Cost Modeling (Downtime Loss, Repair vs Catastrophic Loss, ROI)
4. Human-in-the-Loop (HITL) Engineer Calibrations
5. Historical Vectorstore Patterns from ChromaDB
"""
import logging
from typing import Dict, Any, List, Optional

from agents.base_agent import BaseAgent
from services.gemini_service import generate_response
from services.vector_service import query_rag_context, query_dataset

logger = logging.getLogger(__name__)


class ChatAgent(BaseAgent):
    def __init__(self):
        super().__init__("RAG Industrial Chatbot", "Intelligent conversational assistant grounded in machine specs, telemetry and 4-agent diagnostic results")

    def format_full_industrial_context(self, data: Dict[str, Any]) -> str:
        """
        Builds a comprehensive, authoritative technical briefing of the machine,
        its sensor deviations, and all 4 diagnostic agents' findings.
        """
        sections: List[str] = []

        # ── 1. ASSET SPECIFICATIONS & STATUS ──
        machine_id = data.get("machine_id", "N/A")
        machine_name = data.get("machine_name", "Unknown Equipment")
        machine_type = data.get("machine_type", "Industrial Machine")
        manufacturer = data.get("manufacturer") or "N/A"
        model_number = data.get("model_number") or "N/A"
        location = data.get("location") or "Plant Operations Floor"
        installation_date = data.get("installation_date") or "N/A"
        status = str(data.get("status") or "active").upper()
        notes = data.get("notes") or "Continuous industrial duty."
        health_score = data.get("health_score") or data.get("calculated_health_score")
        if health_score is not None:
            health_str = f"{health_score}%"
        else:
            health_str = "Evaluating..."

        asset_info = [
            "=== 1. MACHINE ASSET SPECIFICATIONS & IDENTITY ===",
            f"• Machine Name: {machine_name}",
            f"• Asset ID: {machine_id}",
            f"• Machine Type: {machine_type}",
            f"• Manufacturer & Model: {manufacturer} ({model_number})",
            f"• Plant Location: {location}",
            f"• Commissioning Date: {installation_date}",
            f"• Asset Operational Status: {status}",
            f"• Composite Health Score: {health_str}",
            f"• Engineering Field Notes: {notes}"
        ]
        if data.get("filename"):
            dur = data.get("run_duration_hours", 24.0)
            asset_info.append(f"• Active Log File: {data.get('filename')} ({dur} hours duration)")
        sections.append("\n".join(asset_info))

        # ── 2. RATED PARAMETERS VS OBSERVED SENSOR TELEMETRY & DEVIATIONS ──
        rated_params = data.get("rated_parameters") or {}
        sensor_data = data.get("sensor_data") or {}
        annotated = data.get("annotated_readings") or {}

        telemetry_lines = ["=== 2. RATED PARAMETERS VS OBSERVED TELEMETRY DEVIATIONS ==="]
        all_metrics = sorted(set(list(rated_params.keys()) + list(sensor_data.keys()) + list(annotated.keys())))

        if all_metrics:
            for k in all_metrics:
                spec = rated_params.get(k, {})
                unit = spec.get("unit", "")
                rated_val = spec.get("rated", "N/A")
                min_val = spec.get("min", "N/A")
                max_val = spec.get("max", "N/A")
                desc = spec.get("description", k.replace("_", " ").title())

                ann = annotated.get(k, {})
                obs_val = ann.get("value", sensor_data.get(k, "N/A"))
                dev_pct = ann.get("deviation_pct", 0.0)
                status_flag = ann.get("status", "NORMAL")
                summary = ann.get("summary", "")

                line = f"• {k.upper()} ({desc}): Observed={obs_val} {unit} | Rated={rated_val} {unit} [Safe Range: {min_val} to {max_val} {unit}] | Status={status_flag} ({'+' if dev_pct > 0 else ''}{dev_pct}% deviation)"
                if summary:
                    line += f" -> Note: {summary}"
                telemetry_lines.append(line)
        else:
            telemetry_lines.append("• No telemetry readings recorded for this session.")
        sections.append("\n".join(telemetry_lines))

        # ── 3. EXTRACT 4-STAGE PIPELINE RESULTS ──
        diagnosis = data.get("diagnosis_result") or {}
        if not diagnosis and data.get("failure_prediction"):
            diagnosis = {
                "failure_prediction": data.get("failure_prediction"),
                "root_cause_analysis": data.get("root_cause_analysis"),
                "maintenance_plan": data.get("maintenance_plan"),
                "cost_analysis": data.get("cost_analysis")
            }

        # ── STAGE 1: FAILURE PREDICTION AGENT ──
        fp = diagnosis.get("failure_prediction") if isinstance(diagnosis, dict) else None
        if fp:
            fp_lines = [
                "=== 3. STAGE 1: FAILURE PREDICTION AGENT FINDINGS ===",
                f"• Projected Failure Probability: {fp.get('failure_probability', 'N/A')}%",
                f"• Failure Risk Level: {fp.get('failure_risk_level', 'N/A')}",
                f"• Remaining Useful Life (RUL): {fp.get('estimated_days_to_failure', 'N/A')} days to functional failure",
                f"• Primary Failure Mode: {fp.get('primary_failure_mode', 'N/A')}",
                f"• Secondary Failure Modes: {', '.join(fp.get('secondary_failure_modes', [])) if fp.get('secondary_failure_modes') else 'None'}",
                f"• AI Confidence Score: {fp.get('confidence_score', 'N/A')}%",
                f"• Predictive Analysis Explanation: {fp.get('ai_explanation', '')}"
            ]
            comp_risks = fp.get("component_risks", [])
            if comp_risks:
                fp_lines.append("• Critical Component Risk Breakdown:")
                for cr in comp_risks:
                    c_name = cr.get("component", "Subsystem")
                    r_score = cr.get("risk_score", "N/A")
                    p_issue = cr.get("primary_issue") or cr.get("reason") or "Elevated mechanical stress"
                    fp_lines.append(f"   - {c_name}: Risk {r_score}/100 -> {p_issue}")

            anomalies = fp.get("sensor_anomalies", [])
            if anomalies:
                fp_lines.append("• Flagged Telemetry Anomalies:")
                for an in anomalies:
                    s_name = an.get("sensor", "")
                    curr_v = an.get("current_value", "")
                    rat_v = an.get("rated_value", "")
                    dev = an.get("deviation", "")
                    fp_lines.append(f"   - {s_name}: Value={curr_v} (Rated={rat_v}) -> {dev}")

            sections.append("\n".join(fp_lines))
        else:
            sections.append("=== 3. STAGE 1: FAILURE PREDICTION AGENT ===\n• Pipeline Stage 1 not executed yet.")

        # ── STAGE 2: ROOT CAUSE ANALYSIS (RCA) AGENT ──
        rca = diagnosis.get("root_cause_analysis") if isinstance(diagnosis, dict) else None
        if rca:
            rca_lines = [
                "=== 4. STAGE 2: ROOT CAUSE ANALYSIS (RCA) AGENT FINDINGS ===",
                f"• Primary Root Cause: {rca.get('primary_root_cause', 'N/A')}",
                f"• Root Cause Category: {rca.get('cause_category', 'N/A')}",
                f"• RCA Technical Narrative: {rca.get('rca_narrative', '')}"
            ]
            factors = rca.get("contributing_factors", [])
            if factors:
                rca_lines.append("• Contributing Root Factors:")
                for f in factors:
                    rca_lines.append(f"   - {f.get('factor')}: [{f.get('impact')} Impact] - {f.get('description')}")

            chain = rca.get("causal_chain", [])
            if chain:
                rca_lines.append("• Causal Chain of Events:")
                for step in chain:
                    step_num = step.get("step", "?")
                    desc = step.get("description") or step.get("event") or ""
                    conseq = f" -> Consequence: {step.get('consequence')}" if step.get("consequence") else ""
                    rca_lines.append(f"   - Step {step_num}: {desc}{conseq}")

            actions = rca.get("corrective_actions", [])
            if actions:
                rca_lines.append("• Prescribed Corrective Actions:")
                for a in actions:
                    rca_lines.append(f"   - [{a.get('priority')} Priority | Timeline: {a.get('timeline')}]: {a.get('action')}")

            prev_measures = rca.get("preventive_measures", [])
            if prev_measures:
                rca_lines.append(f"• Long-Term Preventive Measures: {'; '.join(prev_measures)}")

            sections.append("\n".join(rca_lines))
        else:
            sections.append("=== 4. STAGE 2: ROOT CAUSE ANALYSIS AGENT ===\n• Pipeline Stage 2 not executed yet.")

        # ── STAGE 3: MAINTENANCE PLANNING AGENT ──
        mp = diagnosis.get("maintenance_plan") if isinstance(diagnosis, dict) else None
        if mp:
            mp_lines = [
                "=== 5. STAGE 3: MAINTENANCE PLANNING AGENT FINDINGS ===",
                f"• Service Urgency: {mp.get('maintenance_urgency', 'N/A')}",
                f"• Recommended Service Date: {mp.get('recommended_maintenance_date', 'Immediate')}",
                f"• Maintenance Strategy Type: {mp.get('maintenance_type', 'Condition-Based')}",
                f"• Line Shutdown Required: {'YES (Safety LOTO Isolation Mandated)' if mp.get('shutdown_required') else 'NO (Online Running Service)'}",
                f"• Estimated Downtime Window: {mp.get('estimated_downtime_hours', 'N/A')} hours ({mp.get('maintenance_window', 'N/A')})",
                f"• Strategy Narrative: {mp.get('maintenance_narrative') or mp.get('plan_narrative') or ''}"
            ]
            tasks = mp.get("tasks", [])
            if tasks:
                mp_lines.append("• Actionable Work Order Tasks:")
                for t in tasks:
                    t_id = t.get("task_id", "WO")
                    desc = t.get("description", "")
                    prio = t.get("priority", "High")
                    dur = t.get("duration_hours") or t.get("duration", "N/A")
                    skill = t.get("skill_required", "Mechanical Technician")
                    parts = ", ".join(t.get("parts_needed", [])) if t.get("parts_needed") else "Standard consumables"
                    mp_lines.append(f"   - Task [{t_id}] {desc} (Priority: {prio} | Skill: {skill} | Est: {dur} hrs | Parts: {parts})")

            tools = mp.get("tools_required", [])
            if tools:
                mp_lines.append(f"• Specialized Tools Required: {', '.join(tools)}")

            safety = mp.get("safety_precautions", [])
            if safety:
                mp_lines.append(f"• Safety Precautions & LOTO Protocols: {'; '.join(safety)}")

            post_tests = mp.get("post_maintenance_tests", [])
            if post_tests:
                mp_lines.append(f"• Post-Maintenance Commissioning Tests: {'; '.join(post_tests)}")

            sections.append("\n".join(mp_lines))
        else:
            sections.append("=== 5. STAGE 3: MAINTENANCE PLANNING AGENT ===\n• Pipeline Stage 3 not executed yet.")

        # ── STAGE 4: COST MODELING AGENT ──
        cost = diagnosis.get("cost_analysis") if isinstance(diagnosis, dict) else None
        if cost:
            imm_c = cost.get("immediate_repair_cost")
            fail_c = cost.get("failure_replacement_cost")
            dt_r = cost.get("downtime_cost_per_hour")
            tot_dt = cost.get("total_downtime_cost")
            prod_l = cost.get("production_loss_estimate")
            roi_v = cost.get("roi_of_preventive_maintenance", "N/A")

            cost_lines = [
                "=== 6. STAGE 4: COST MODELING & FINANCIAL IMPACT AGENT FINDINGS ===",
                f"• Immediate Proactive Repair Cost: ${imm_c:,.2f}" if isinstance(imm_c, (int, float)) else f"• Immediate Repair Cost: ${imm_c}",
                f"• Catastrophic Failure Replacement Cost: ${fail_c:,.2f}" if isinstance(fail_c, (int, float)) else f"• Failure Cost: ${fail_c}",
                f"• Downtime Cost Rate: ${dt_r}/hour",
                f"• Total Estimated Downtime Cost: ${tot_dt:,.2f}" if isinstance(tot_dt, (int, float)) else f"• Downtime Cost: ${tot_dt}",
                f"• Production Loss Estimate: ${prod_l:,.2f}" if isinstance(prod_l, (int, float)) else f"• Production Loss: ${prod_l}",
                f"• Financial ROI of Preventive Action: {roi_v}",
                f"• Financial Risk Assessment: {cost.get('financial_risk_level', 'High')}",
                f"• Executive Financial Narrative: {cost.get('cost_narrative', '')}"
            ]
            cost_comp = cost.get("cost_comparison", {})
            if cost_comp:
                fn = cost_comp.get("fix_now", "N/A")
                fl = cost_comp.get("fix_later", "N/A")
                sav = cost_comp.get("savings_by_acting_now", "N/A")
                cost_lines.append(f"• Financial Cost Comparison: Proactive Repair = ${fn} vs Run-to-Failure = ${fl} -> NET CAPITAL SAVED: ${sav}")

            breakdown = cost.get("cost_breakdown", [])
            if breakdown:
                cost_lines.append("• Budget Itemization Breakdown:")
                for b in breakdown:
                    cat = b.get("category", "")
                    amt = b.get("amount", 0)
                    cost_lines.append(f"   - {cat}: ${amt:,.2f}" if isinstance(amt, (int, float)) else f"   - {cat}: ${amt}")

            sections.append("\n".join(cost_lines))
        else:
            sections.append("=== 6. STAGE 4: COST MODELING AGENT ===\n• Pipeline Stage 4 not executed yet.")

        # ── 5. PRIOR HUMAN ENGINEER CALIBRATIONS (HITL) ──
        hitl = data.get("hitl_corrections") or []
        if hitl:
            hitl_lines = ["=== 7. PRIOR HUMAN OPERATOR OVERRIDES & CALIBRATIONS ==="]
            for h in hitl:
                t_stamp = h.get("timestamp", "")
                stg = h.get("stage", "general")
                corr = h.get("correction", "")
                hitl_lines.append(f"• [{t_stamp}] Stage: {stg} -> Human Feedback: {corr}")
            sections.append("\n".join(hitl_lines))

        return "\n\n".join(sections)

    def run(
        self,
        machine_data: Dict[str, Any],
        session_id: str,
        message: str = "",
        history: Optional[List[Dict[str, Any]]] = None,
        provider: str = "gemini"
    ) -> Dict[str, Any]:
        """
        Executes grounded conversational response with full machine details,
        sensor telemetry deviations, 4-stage agent results, and ChromaDB RAG recall.
        """
        machine_name = machine_data.get("machine_name", "Equipment")
        machine_type = machine_data.get("machine_type", "")

        # 1. Format complete industrial context
        industrial_context = self.format_full_industrial_context(machine_data)

        # 2. Query historical domain failure patterns from ChromaDB vectorstore
        rag_context = ""
        sources_count = 0
        try:
            rag_context = query_rag_context(
                query_text=f"{machine_type} {message}",
                machine_type=machine_type,
                n_results=2
            )
            if rag_context and "Standard operational baseline" not in rag_context:
                sources_count += 2
        except Exception as e_rag:
            logger.debug(f"RAG query skipped: {e_rag}")
            rag_context = "Historical benchmark operational baseline."

        # 3. Format Conversation History
        history_text = ""
        if history:
            formatted_turns = []
            for h in history[-8:]:
                role = (h.get("role") or "user").upper()
                content = h.get("content") or ""
                formatted_turns.append(f"{role}: {content}")
            history_text = "\n".join(formatted_turns)
        else:
            history_text = "No prior conversation turns."

        # 4. Construct System Prompt
        prompt = f"""You are Industry Verse AI's expert industrial predictive maintenance and plant engineering conversational assistant.
You have authoritative access to this machine's exact technical identity, physical specifications, sensor telemetry deviations, and the findings of all 4 pipeline agents:
1. Failure Prediction Agent (probability, risk, RUL, failure mode, component risks)
2. Root Cause Analysis Agent (root causes, causal chains, contributing factors, corrective actions)
3. Maintenance Planning Agent (urgency, shutdown requirement, work order tasks, spare parts, safety LOTO, tools)
4. Cost Modeling Agent (repair costs, catastrophic failure losses, hourly downtime rate, ROI)

FULL TECHNICAL BRIEFING FOR THIS MACHINE:
{industrial_context}

HISTORICAL DOMAIN BENCHMARKS (FROM VECTORSTORE):
{rag_context}

PRIOR CONVERSATION HISTORY:
{history_text}

USER QUESTION:
{message}

INSTRUCTIONS FOR YOUR RESPONSE:
1. Ground your answers directly in the provided machine identity, rated specs, sensor telemetry, and 4-agent diagnostic findings above.
2. If the user asks about machine health, failure probability, or RUL, cite the Failure Prediction Agent findings.
3. If the user asks about causes or why an anomaly occurred, explain the Root Cause Analysis findings and causal progression chain.
4. If the user asks about maintenance, work orders, parts, or procedures, cite the Maintenance Planning tasks, tools, and safety protocols.
5. If the user asks about financial impact, repair costs, downtime costs, or ROI, cite the exact numbers from the Cost Modeling Agent.
6. If the user asks about rated specifications or thresholds, compare observed sensor values against the rated baseline and safe limits.
7. Be concise, authoritative, professional, and formatted in clear markdown paragraphs and bullet points. Never make up numbers that contradict the provided briefing."""

        # 5. Generate LLM response (supports Gemini and NVIDIA Nemotron)
        response = generate_response(
            prompt,
            provider=provider,
            temperature=0.3
        )

        has_diagnosis = bool(
            machine_data.get("diagnosis_result") or
            machine_data.get("failure_prediction")
        )

        return {
            "response": response,
            "machine_context": machine_name,
            "machine_id": machine_data.get("machine_id"),
            "provider": provider,
            "pipeline_context_loaded": has_diagnosis,
            "sources_used": sources_count,
        }
