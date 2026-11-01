"""
Machines & Log Sessions Router for IndustrialVerse AI
Resource-oriented API managing:
- Machine Registration & Rated Parameters Lifecycle
- Log Uploads (PDF/CSV/JSON) & Automated Spec Comparison
- Sequential 4-Stage AI Diagnostic Pipeline
- Persistent Human-in-the-Loop Refinement
- Standalone Digital Twin, 3D Simulation & Chat
"""
import uuid
import logging
import asyncio
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends, Query
from pydantic import BaseModel, Field

from db.database import (
    SessionLocal, Machine, LogSession, User,
    get_machine, list_all_machines, list_user_machines
)
from services.auth_service import get_current_user
from services.log_parser_service import parse_uploaded_log
from services.sensor_validator_service import validate_log_compatibility
from services.spec_comparator_service import compare_readings_to_specs
from services.pipeline_service import run_diagnostic_pipeline
from services.vector_service import store_hitl_correction_embedding
from services.gemini_service import generate_json_response, generate_response
from agents.digitaltwin_agent import DigitalTwinAgent
from agents.simulation_agent import Simulation3DAgent
from agents.chat_agent import ChatAgent

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/machines", tags=["Machine Registry & Diagnostics"])

digital_twin_agent = DigitalTwinAgent()
simulation_3d_agent = Simulation3DAgent()
chat_agent = ChatAgent()

MAX_LOG_FILE_SIZE = 25 * 1024 * 1024  # 25MB limit


# ─── Pydantic Request Models ─────────────────────────────────────────────────
class MachineRegisterRequest(BaseModel):
    model_config = {"protected_namespaces": ()}
    machine_name: str
    machine_type: str
    machine_id: Optional[str] = None
    manufacturer: Optional[str] = None
    model_number: Optional[str] = None
    installation_date: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None
    rated_parameters: Dict[str, dict]


class MachineUpdateRequest(BaseModel):
    machine_name: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None
    rated_parameters: Optional[Dict[str, dict]] = None


class HITLCorrectionRequest(BaseModel):
    agent_stage: Optional[str] = "failure_prediction" # failure_prediction | root_cause | maintenance | cost
    correction: str


class ChatMessageRequest(BaseModel):
    message: str
    history: Optional[List[Dict[str, Any]]] = []
    provider: Optional[str] = "gemini"


# ─── 1. Machine Registry Endpoints ───────────────────────────────────────────
@router.get("", response_model=List[Dict[str, Any]])
async def get_machines(current_user: User = Depends(get_current_user)):
    """List all registered machines belonging strictly to the authenticated user."""
    return await asyncio.to_thread(list_user_machines, current_user.id, current_user.username)


@router.post("", status_code=201)
async def register_machine(req: MachineRegisterRequest, current_user: User = Depends(get_current_user)):
    """Register a new machine isolated to the authenticated operator."""
    machine_id = req.machine_id or f"MCH_{uuid.uuid4().hex[:6].upper()}"

    def _create():
        db = SessionLocal()
        try:
            existing = db.query(Machine).filter(Machine.machine_id == machine_id).first()
            if existing:
                raise HTTPException(400, f"Machine with ID '{machine_id}' already exists.")

            new_m = Machine(
                machine_id=machine_id,
                machine_name=req.machine_name,
                machine_type=req.machine_type,
                manufacturer=req.manufacturer,
                model_number=req.model_number,
                installation_date=req.installation_date,
                location=req.location,
                notes=req.notes,
                rated_parameters=req.rated_parameters,
                status="active",
                user_id=current_user.id,
                owner_username=current_user.username
            )
            db.add(new_m)
            db.commit()
            db.refresh(new_m)
            return {
                "message": "Machine registered successfully",
                "machine_id": new_m.machine_id,
                "machine_name": new_m.machine_name,
                "machine_type": new_m.machine_type,
                "parameters_count": len(new_m.rated_parameters)
            }
        finally:
            db.close()

    return await asyncio.to_thread(_create)


@router.get("/{machine_id}")
async def get_machine_details(machine_id: str, current_user: User = Depends(get_current_user)):
    """Get full details and rated parameter specifications of an owned machine."""
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m:
        raise HTTPException(404, f"Machine '{machine_id}' not found.")
    return {
        "machine_id": m.machine_id,
        "machine_name": m.machine_name,
        "machine_type": m.machine_type,
        "manufacturer": m.manufacturer,
        "model_number": m.model_number,
        "installation_date": m.installation_date,
        "location": m.location,
        "notes": m.notes,
        "status": m.status,
        "rated_parameters": m.rated_parameters,
        "owner_username": m.owner_username,
        "created_at": m.created_at.isoformat() if m.created_at else None
    }


@router.put("/{machine_id}")
async def update_machine(machine_id: str, req: MachineUpdateRequest, current_user: User = Depends(get_current_user)):
    """Update machine information or rated parameters for an owned machine."""
    def _update():
        db = SessionLocal()
        try:
            m = db.query(Machine).filter(
                Machine.machine_id == machine_id,
                (Machine.user_id == current_user.id) | (Machine.owner_username == current_user.username)
            ).first()
            if not m:
                raise HTTPException(404, f"Machine '{machine_id}' not found.")
            if req.machine_name is not None: m.machine_name = req.machine_name
            if req.location is not None: m.location = req.location
            if req.notes is not None: m.notes = req.notes
            if req.status is not None: m.status = req.status
            if req.rated_parameters is not None: m.rated_parameters = req.rated_parameters
            db.commit()
            return {"message": "Machine updated successfully", "machine_id": machine_id}
        finally:
            db.close()

    return await asyncio.to_thread(_update)


@router.delete("/{machine_id}")
async def delete_machine(machine_id: str, current_user: User = Depends(get_current_user)):
    """Delete an owned registered machine."""
    def _delete():
        db = SessionLocal()
        try:
            m = db.query(Machine).filter(
                Machine.machine_id == machine_id,
                (Machine.user_id == current_user.id) | (Machine.owner_username == current_user.username)
            ).first()
            if not m:
                raise HTTPException(404, f"Machine '{machine_id}' not found.")
            db.delete(m)
            db.commit()
            return {"message": f"Machine '{machine_id}' removed from registry."}
        finally:
            db.close()

    return await asyncio.to_thread(_delete)


# ─── 2. Log Upload & Automated Spec Comparison ──────────────────────────────
@router.post("/{machine_id}/logs")
async def upload_machine_log(
    machine_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    Upload a log file (PDF/CSV/JSON) for a specific owned machine.
    Automatically parses metrics and computes deviations against registered specs.
    """
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m:
        raise HTTPException(404, f"Machine '{machine_id}' is not registered.")

    file_bytes = await file.read(MAX_LOG_FILE_SIZE + 1)
    if len(file_bytes) > MAX_LOG_FILE_SIZE:
        raise HTTPException(413, "Log file exceeds 25 MB limit.")

    def _process():
        # 1. Parse uploaded file
        parsed = parse_uploaded_log(file_bytes, file.filename)

        # 2. Validate sensor signature compatibility against target equipment
        is_valid, error_msg = validate_log_compatibility(
            raw_metrics=parsed.get("raw_metrics", {}),
            machine_name=m.machine_name,
            machine_type=m.machine_type,
            rated_parameters=m.rated_parameters or {},
            raw_columns=parsed.get("raw_columns")
        )
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)

        # 3. Compare against machine's rated parameters
        annotated_readings, health_score = compare_readings_to_specs(
            parsed.get("raw_metrics", {}),
            m.rated_parameters or {}
        )

        # 3. Save LogSession
        session_id = uuid.uuid4().hex
        db = SessionLocal()
        try:
            log_session = LogSession(
                session_id=session_id,
                machine_id=machine_id,
                filename=file.filename,
                file_type=parsed.get("file_type", "csv"),
                run_duration_hours=parsed.get("run_duration_hours", 24.0),
                log_text=parsed.get("log_text", ""),
                raw_metrics=parsed.get("raw_metrics", {}),
                annotated_readings=annotated_readings,
                hitl_corrections=[],
                user_id=current_user.id,
                owner_username=current_user.username
            )
            db.add(log_session)
            db.commit()

            return {
                "message": "Log uploaded and evaluated against machine specs successfully",
                "session_id": session_id,
                "machine_id": machine_id,
                "machine_name": m.machine_name,
                "filename": file.filename,
                "calculated_health_score": health_score,
                "annotated_readings": annotated_readings,
                "ready_for_diagnosis": True
            }
        finally:
            db.close()

    return await asyncio.to_thread(_process)


@router.get("/{machine_id}/logs")
async def list_machine_logs(machine_id: str, current_user: User = Depends(get_current_user)):
    """List all uploaded log sessions for this owned machine."""
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m:
        raise HTTPException(404, f"Machine '{machine_id}' not found.")

    def _list():
        db = SessionLocal()
        try:
            sessions = db.query(LogSession).filter(LogSession.machine_id == machine_id).order_by(LogSession.created_at.desc()).all()
            return [
                {
                    "session_id": s.session_id,
                    "filename": s.filename,
                    "file_type": s.file_type,
                    "has_diagnosis": s.diagnosis_result is not None,
                    "created_at": s.created_at.isoformat() if s.created_at else None
                }
                for s in sessions
            ]
        finally:
            db.close()

    return await asyncio.to_thread(_list)


@router.get("/{machine_id}/logs/{session_id}")
async def get_log_session_details(machine_id: str, session_id: str, current_user: User = Depends(get_current_user)):
    """Retrieve details and annotated readings for a specific log session."""
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m:
        raise HTTPException(404, f"Machine '{machine_id}' not found.")

    def _get():
        db = SessionLocal()
        try:
            s = db.query(LogSession).filter(
                LogSession.machine_id == machine_id,
                LogSession.session_id == session_id
            ).first()
            if not s:
                raise HTTPException(404, f"Log session '{session_id}' not found for machine '{machine_id}'.")
            return {
                "session_id": s.session_id,
                "machine_id": s.machine_id,
                "filename": s.filename,
                "file_type": s.file_type,
                "run_duration_hours": s.run_duration_hours,
                "log_text": s.log_text,
                "raw_metrics": s.raw_metrics,
                "annotated_readings": s.annotated_readings,
                "has_diagnosis": s.diagnosis_result is not None,
                "diagnosis_result": s.diagnosis_result,
                "hitl_corrections": s.hitl_corrections,
                "created_at": s.created_at.isoformat() if s.created_at else None
            }
        finally:
            db.close()

    return await asyncio.to_thread(_get)


# ─── 3. Sequential AI Diagnostic Pipeline ────────────────────────────────────
@router.post("/{machine_id}/logs/{session_id}/diagnose")
async def diagnose_log_session(
    machine_id: str,
    session_id: str,
    provider: str = Query("gemini", description="LLM Provider: 'gemini' or 'nvidia'"),
    current_user: User = Depends(get_current_user)
):
    """
    Executes the sequential 4-stage AI diagnostic pipeline:
    Failure Prediction -> Root Cause Analysis -> Maintenance Planning -> Cost Modeling.
    Supports provider: 'gemini' (ultra-fast) or 'nvidia' (Nemotron 3.5 deep reasoning).
    Saves and returns the complete unified 4-in-1 diagnosis payload.
    """
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m:
        raise HTTPException(404, f"Machine '{machine_id}' not found.")

    def _execute():
        db = SessionLocal()
        try:
            s = db.query(LogSession).filter(
                LogSession.machine_id == machine_id,
                LogSession.session_id == session_id
            ).first()
            if not s:
                raise HTTPException(404, f"Log session '{session_id}' not found.")

            # Compute health score from annotated readings
            _, health_score = compare_readings_to_specs(
                s.raw_metrics or {},
                m.rated_parameters or {}
            )

            # Run sequential pipeline
            unified_result = run_diagnostic_pipeline(
                machine=m,
                annotated_readings=s.annotated_readings or {},
                log_text=s.log_text or "",
                health_score=health_score,
                provider=provider
            )

            # Persist diagnosis in DB
            s.diagnosis_result = unified_result
            db.commit()

            return unified_result
        finally:
            db.close()

    return await asyncio.to_thread(_execute)


@router.get("/{machine_id}/logs/{session_id}/diagnosis")
async def get_saved_diagnosis(machine_id: str, session_id: str, current_user: User = Depends(get_current_user)):
    """Fetch previously computed diagnosis without re-running the pipeline."""
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m:
        raise HTTPException(404, f"Machine '{machine_id}' not found.")

    def _fetch():
        db = SessionLocal()
        try:
            s = db.query(LogSession).filter(
                LogSession.machine_id == machine_id,
                LogSession.session_id == session_id
            ).first()
            if not s or not s.diagnosis_result:
                raise HTTPException(404, f"No diagnosis found for session '{session_id}'. Run /diagnose first.")
            return s.diagnosis_result
        finally:
            db.close()

    return await asyncio.to_thread(_fetch)


# ─── 4. Persistent Human-in-the-Loop (HITL) ──────────────────────────────────
@router.post("/{machine_id}/logs/{session_id}/hitl")
async def submit_hitl_correction(
    machine_id: str,
    session_id: str,
    req: HITLCorrectionRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Submit an engineering correction on an AI diagnosis.
    Re-refines the diagnosis, saves the revision, and embeds it in ChromaDB for future RAG recall!
    """
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m:
        raise HTTPException(404, f"Machine '{machine_id}' not found.")

    def _apply_correction():
        db = SessionLocal()
        try:
            s = db.query(LogSession).filter(
                LogSession.machine_id == machine_id,
                LogSession.session_id == session_id
            ).first()
            if not s or not s.diagnosis_result:
                raise HTTPException(400, "Cannot apply correction: Run diagnosis first.")

            # Build refinement prompt
            prev_diagnosis = s.diagnosis_result
            prompt = f"""You are an industrial AI engineering agent refining an equipment diagnosis.

EQUIPMENT: {m.machine_name} ({m.machine_type})
PREVIOUS DIAGNOSIS:
{json.dumps(prev_diagnosis, indent=2)}

OPERATOR CORRECTION & FEEDBACK:
"{req.correction}"

Update the diagnosis to faithfully reflect the operator's correction while preserving valid context. Return valid JSON matching the exact same schema."""

            refined = generate_json_response(prompt, temperature=0.15)
            if not isinstance(refined, dict) or not refined.get("failure_prediction"):
                # Retain previous with revised note
                prev_diagnosis["hitl_revision_note"] = f"Corrected by operator: {req.correction}"
                refined = prev_diagnosis

            # Record correction entry
            correction_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "agent_stage": req.agent_stage,
                "correction": req.correction
            }
            corrections_list = list(s.hitl_corrections or [])
            corrections_list.append(correction_entry)
            s.hitl_corrections = corrections_list
            s.diagnosis_result = refined
            db.commit()

            # Store in ChromaDB for future RAG memory!
            store_hitl_correction_embedding(
                machine_id=machine_id,
                machine_type=m.machine_type,
                correction=req.correction,
                previous_diagnosis=prev_diagnosis.get("failure_prediction", {})
            )

            return {
                "message": "Human correction applied, saved, and embedded in knowledge base",
                "refined_diagnosis": refined
            }
        finally:
            db.close()

    return await asyncio.to_thread(_apply_correction)


# ─── 5. Standalone Agents (Digital Twin, 3D Simulation, Chat) ────────────────
def _resolve_session_health(s: Optional[LogSession], m: Machine, explicit_health: Optional[float] = None) -> float:
    """Accurately resolves the actual starting health score of the equipment."""
    if explicit_health is not None and explicit_health > 0:
        return float(explicit_health)
    
    if s and s.diagnosis_result and isinstance(s.diagnosis_result, dict):
        # 1. Root diagnosis health_score
        if s.diagnosis_result.get("health_score") is not None:
            return float(s.diagnosis_result["health_score"])
        # 2. Failure prediction nested health_score
        fp = s.diagnosis_result.get("failure_prediction")
        if fp and isinstance(fp, dict):
            if fp.get("health_score") is not None:
                return float(fp["health_score"])
            if fp.get("failure_probability") is not None:
                return float(max(10.0, 100.0 - fp["failure_probability"]))

    # 3. Direct calculation from spec comparison
    if s and m and m.rated_parameters:
        metrics = s.raw_metrics or {}
        if not metrics and s.annotated_readings:
            metrics = {k: v.get("value") for k, v in s.annotated_readings.items() if isinstance(v, dict) and "value" in v}
        if metrics:
            _, calculated_hs = compare_readings_to_specs(metrics, m.rated_parameters)
            return float(calculated_hs)

    return 75.0


@router.post("/{machine_id}/logs/{session_id}/digital-twin")
async def run_digital_twin(
    machine_id: str,
    session_id: str,
    days: int = 30,
    health_score: Optional[float] = None,
    current_user: User = Depends(get_current_user)
):
    """Run dynamic time-series Digital Twin degradation simulation for owned machine."""
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m: raise HTTPException(404, f"Machine '{machine_id}' not found.")

    def _run():
        db = SessionLocal()
        try:
            s = db.query(LogSession).filter(LogSession.session_id == session_id).first()
            actual_health = _resolve_session_health(s, m, health_score)

            failure_pred = None
            if s and s.diagnosis_result and isinstance(s.diagnosis_result, dict):
                failure_pred = s.diagnosis_result.get("failure_prediction")

            data = {
                "machine_id": m.machine_id,
                "machine_name": m.machine_name,
                "machine_type": m.machine_type,
                "sensor_data": s.raw_metrics if s else {},
                "raw_metrics": s.raw_metrics if s else {},
                "annotated_readings": s.annotated_readings if s else {},
                "health_score": actual_health,
                "rated_parameters": m.rated_parameters or {},
                "failure_prediction": failure_pred
            }
            return digital_twin_agent.run(data, session_id, simulation_days=days)
        finally:
            db.close()

    return await asyncio.to_thread(_run)


@router.post("/{machine_id}/logs/{session_id}/simulation")
async def run_3d_simulation(
    machine_id: str,
    session_id: str,
    health_score: Optional[float] = None,
    current_user: User = Depends(get_current_user)
):
    """Run 3D dynamic finite element stress and kinematics simulation for owned machine."""
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m: raise HTTPException(404, f"Machine '{machine_id}' not found.")

    def _run():
        db = SessionLocal()
        try:
            s = db.query(LogSession).filter(LogSession.session_id == session_id).first()
            actual_health = _resolve_session_health(s, m, health_score)

            data = {
                "machine_id": m.machine_id,
                "machine_name": m.machine_name,
                "machine_type": m.machine_type,
                "sensor_data": s.raw_metrics if s else {},
                "health_score": actual_health,
                "rated_parameters": m.rated_parameters or {}
            }
            return simulation_3d_agent.run(data, session_id)
        finally:
            db.close()

    return await asyncio.to_thread(_run)


@router.post("/{machine_id}/logs/{session_id}/chat")
async def chat_with_machine(
    machine_id: str,
    session_id: str,
    req: ChatMessageRequest,
    current_user: User = Depends(get_current_user)
):
    """Q&A AI assistant grounded in this specific machine's specs, live telemetry, and 4-agent diagnostic pipeline results."""
    m = await asyncio.to_thread(get_machine, machine_id, current_user.id, current_user.username)
    if not m:
        raise HTTPException(404, f"Machine '{machine_id}' not found.")

    def _run():
        db = SessionLocal()
        try:
            s = None
            if session_id and session_id != "default":
                s = db.query(LogSession).filter(LogSession.session_id == session_id).first()
            if not s:
                # Fallback to the latest log session for this machine
                s = db.query(LogSession).filter(LogSession.machine_id == machine_id).order_by(LogSession.created_at.desc()).first()

            # Resolve starting health score
            hs = None
            if s and s.diagnosis_result and isinstance(s.diagnosis_result, dict):
                hs = s.diagnosis_result.get("health_score")
            if hs is None and s and s.annotated_readings:
                from services.spec_comparator_service import compare_readings_to_specs
                _, hs = compare_readings_to_specs(s.raw_metrics or {}, m.rated_parameters or {})

            data = {
                "machine_id": m.machine_id,
                "machine_name": m.machine_name,
                "machine_type": m.machine_type,
                "manufacturer": m.manufacturer,
                "model_number": m.model_number,
                "installation_date": m.installation_date,
                "location": m.location,
                "status": m.status,
                "notes": m.notes,
                "rated_parameters": m.rated_parameters or {},
                "sensor_data": s.raw_metrics if s else {},
                "annotated_readings": s.annotated_readings if s else {},
                "health_score": hs,
                "diagnosis_result": s.diagnosis_result if s else None,
                "hitl_corrections": s.hitl_corrections if s else [],
                "log_text": s.log_text if s else "",
                "filename": s.filename if s else "",
                "run_duration_hours": s.run_duration_hours if s else 24.0,
            }
            return chat_agent.run(
                machine_data=data,
                session_id=session_id,
                message=req.message,
                history=req.history,
                provider=req.provider or "gemini"
            )
        finally:
            db.close()

    return await asyncio.to_thread(_run)
