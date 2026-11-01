"""SQLite database setup with SQLAlchemy for IndustrialVerse AI"""
from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
import logging
from typing import Dict, Any, List, Optional
from fastapi import HTTPException

logger = logging.getLogger(__name__)

_DB_DIR = os.path.dirname(os.path.abspath(__file__))
SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH")
if not SQLITE_DB_PATH or SQLITE_DB_PATH == "./db/machina.db":
    SQLITE_DB_PATH = os.path.join(_DB_DIR, "machina.db")
engine = create_engine(f"sqlite:///{SQLITE_DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ─── User Authentication Model ───────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)
    full_name = Column(String, nullable=True)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


# ─── Machine Registry Model ──────────────────────────────────────────────────
class Machine(Base):
    __tablename__ = "machines"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(String, unique=True, index=True, nullable=False)
    machine_name = Column(String, nullable=False)
    machine_type = Column(String, nullable=False, index=True)
    manufacturer = Column(String, nullable=True)
    model_number = Column(String, nullable=True)
    installation_date = Column(String, nullable=True)
    location = Column(String, nullable=True)
    notes = Column(Text, nullable=True)
    rated_parameters = Column(JSON, nullable=False)  # Dynamic specs per machine
    status = Column(String, default="active")       # active | maintenance | retired
    user_id = Column(Integer, nullable=True, index=True)          # Owner user ID
    owner_username = Column(String, nullable=True, index=True)    # Owner username
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ─── Log Session Model ───────────────────────────────────────────────────────
class LogSession(Base):
    __tablename__ = "log_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True, nullable=False)
    machine_id = Column(String, index=True, nullable=False)
    filename = Column(String, nullable=False)
    file_type = Column(String, default="pdf")        # pdf | csv | json
    run_duration_hours = Column(Float, default=24.0)
    log_text = Column(Text, nullable=True)
    raw_metrics = Column(JSON, nullable=True)         # Extracted sensor values
    annotated_readings = Column(JSON, nullable=True)  # Readings vs rated specs with deviations
    diagnosis_result = Column(JSON, nullable=True)    # 4-in-1 pipeline output
    hitl_corrections = Column(JSON, default=list)     # Operator corrections history
    user_id = Column(Integer, nullable=True, index=True)
    owner_username = Column(String, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# ─── Legacy Models for Backwards Compatibility ──────────────────────────────
class MachineLog(Base):
    __tablename__ = "machine_logs"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    machine_id = Column(String, index=True)
    machine_name = Column(String)
    machine_type = Column(String)
    timestamp = Column(String)
    temperature = Column(Float, nullable=True)
    vibration = Column(Float, nullable=True)
    pressure = Column(Float, nullable=True)
    rpm = Column(Float, nullable=True)
    voltage = Column(Float, nullable=True)
    current = Column(Float, nullable=True)
    health_score = Column(Float, nullable=True)
    failure_label = Column(String, nullable=True)
    failure_in_days = Column(Float, nullable=True)
    log_text = Column(Text)
    raw_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


class Session(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True)
    filename = Column(String)
    machines_detected = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


# ─── Seed Data: 4 Standard Industrial Machines with Dynamic Specs ───────────
DEFAULT_MACHINES = [
    {
        "machine_id": "MCH-C001",
        "machine_name": "Conveyor Belt Line-1",
        "machine_type": "Conveyor Belt",
        "manufacturer": "Siemens Intralogistics",
        "model_number": "SC-400X",
        "installation_date": "2022-04-10",
        "location": "Section A - Production Line 1",
        "notes": "Main intake conveyor for stamping shop. Continuous 24/7 duty.",
        "status": "active",
        "rated_parameters": {
            "temperature":  {"unit": "°C",   "rated": 45.0, "max": 75.0,  "min": 10.0, "description": "Drive roller & bearing temperature"},
            "vibration":    {"unit": "mm/s", "rated": 1.2,  "max": 4.0,   "min": 0.0,  "description": "Drive motor & pulley vibration"},
            "belt_speed":   {"unit": "m/s",  "rated": 2.5,  "max": 4.0,   "min": 1.0,  "description": "Linear belt travel speed"},
            "voltage":      {"unit": "V",    "rated": 400.0,"max": 420.0, "min": 380.0,"description": "3-phase supply voltage"},
            "current":      {"unit": "A",    "rated": 12.0, "max": 18.0,  "min": 3.0,  "description": "Motor operating current"},
            "belt_tension": {"unit": "N",    "rated": 800.0,"max": 1200.0,"min": 450.0,"description": "Take-up carriage tension"},
            "load_weight":  {"unit": "kg",   "rated": 500.0,"max": 800.0, "min": 0.0,  "description": "Conveyed mass throughput"}
        }
    },
    {
        "machine_id": "MCH-T001",
        "machine_name": "Steam Turbine T1",
        "machine_type": "Steam Turbine",
        "manufacturer": "General Electric Power",
        "model_number": "ST-9000",
        "installation_date": "2020-08-15",
        "location": "Section D - Power Generation",
        "notes": "Co-generation steam turbine generating 11kV electrical output.",
        "status": "active",
        "rated_parameters": {
            "temperature":       {"unit": "°C",   "rated": 195.0, "max": 230.0, "min": 150.0, "description": "High-pressure casing temperature"},
            "vibration":         {"unit": "mm/s", "rated": 3.5,   "max": 8.5,   "min": 0.0,   "description": "Rotor stage 2 vibration"},
            "pressure":          {"unit": "PSI",  "rated": 320.0, "max": 380.0, "min": 250.0, "description": "Main steam inlet pressure"},
            "rpm":               {"unit": "RPM",  "rated": 3000.0,"max": 3200.0,"min": 2800.0,"description": "Turbine shaft rotation speed"},
            "voltage":           {"unit": "V",    "rated": 11000.0,"max": 11500.0,"min": 10500.0,"description": "Alternator generation voltage"},
            "current":           {"unit": "A",    "rated": 175.0, "max": 220.0, "min": 50.0,  "description": "Generator stator output current"},
            "steam_inlet_temp":  {"unit": "°C",   "rated": 480.0, "max": 540.0, "min": 400.0, "description": "Superheated steam throttle temperature"}
        }
    },
    {
        "machine_id": "MCH-P001",
        "machine_name": "Centrifugal Pump P1",
        "machine_type": "Centrifugal Pump",
        "manufacturer": "Grundfos Industrial",
        "model_number": "CR-120",
        "installation_date": "2021-11-20",
        "location": "Section C - Cooling Water Circuit",
        "notes": "Primary coolant circulation pump for main plant heat exchangers.",
        "status": "active",
        "rated_parameters": {
            "temperature": {"unit": "°C",   "rated": 68.0,  "max": 88.0,  "min": 20.0, "description": "Pump casing & seal temperature"},
            "vibration":   {"unit": "mm/s", "rated": 2.2,   "max": 5.5,   "min": 0.0,  "description": "Impeller housing vibration"},
            "pressure":    {"unit": "PSI",  "rated": 115.0, "max": 145.0, "min": 75.0, "description": "Discharge line fluid pressure"},
            "rpm":         {"unit": "RPM",  "rated": 2900.0,"max": 3100.0,"min": 2600.0,"description": "Motor/pump shaft RPM"},
            "voltage":     {"unit": "V",    "rated": 400.0, "max": 420.0, "min": 380.0,"description": "Drive motor voltage"},
            "current":     {"unit": "A",    "rated": 25.0,  "max": 34.0,  "min": 5.0,  "description": "Motor full-load operating current"},
            "flow_rate":   {"unit": "m³/h", "rated": 120.0, "max": 140.0, "min": 80.0, "description": "Volumetric water delivery rate"}
        }
    },
    {
        "machine_id": "MCH-E001",
        "machine_name": "Electric Drive Motor M1",
        "machine_type": "Electric Motor",
        "manufacturer": "ABB Drives",
        "model_number": "M3BP-315",
        "installation_date": "2023-03-01",
        "location": "Section B - Milling Station",
        "notes": "Heavy-duty induction motor driving the primary ball mill.",
        "status": "active",
        "rated_parameters": {
            "temperature":  {"unit": "°C",   "rated": 72.0,  "max": 95.0,  "min": 20.0, "description": "Drive-end bearing temperature"},
            "vibration":    {"unit": "mm/s", "rated": 2.5,   "max": 5.0,   "min": 0.0,  "description": "DE/NDE bearing housing vibration"},
            "rpm":          {"unit": "RPM",  "rated": 1450.0,"max": 1550.0,"min": 1380.0,"description": "Synchronous rotor RPM"},
            "voltage":      {"unit": "V",    "rated": 400.0, "max": 420.0, "min": 380.0,"description": "3-phase balanced supply voltage"},
            "current":      {"unit": "A",    "rated": 38.0,  "max": 52.0,  "min": 5.0,  "description": "Full-load phase current"},
            "winding_temp": {"unit": "°C",   "rated": 85.0,  "max": 125.0, "min": 30.0, "description": "Internal stator winding thermal probe"}
        }
    },
    {
        "machine_id": "MCH-V001",
        "machine_name": "Flow Control Valve CV-12",
        "machine_type": "Control Valve",
        "manufacturer": "Emerson Fisher",
        "model_number": "GX-200",
        "installation_date": "2023-01-15",
        "location": "Section C - Chemical Refining Header",
        "notes": "Pneumatic modulating globe control valve for precision chemical metering.",
        "status": "active",
        "rated_parameters": {
            "valve_position":    {"unit": "%",    "rated": 65.0, "max": 75.0,  "min": 20.0, "description": "Modulated stem stroke opening percentage"},
            "inlet_pressure":    {"unit": "PSI",  "rated": 95.0, "max": 115.0, "min": 75.0, "description": "Upstream process fluid pressure"},
            "outlet_pressure":   {"unit": "PSI",  "rated": 45.0, "max": 55.0,  "min": 38.0, "description": "Downstream delivered fluid pressure"},
            "fluid_temp":        {"unit": "°C",   "rated": 52.0, "max": 70.0,  "min": 20.0, "description": "Process fluid temperature"},
            "flow_rate":         {"unit": "m³/h", "rated": 85.0, "max": 100.0, "min": 75.0, "description": "Delivered fluid volumetric flow rate"},
            "actuator_pressure": {"unit": "bar",  "rated": 4.2,  "max": 5.0,   "min": 3.2,  "description": "Pneumatic diaphragm instrument pressure"}
        }
    }
]


# ─── Database Seeding & Initialization ──────────────────────────────────────
def seed_default_machines(db):
    """Seed demo user, default machines and sample logs so platform is ready out-of-the-box."""
    import bcrypt

    # 1. Ensure demouser exists
    demo_user = db.query(User).filter(User.username == "demouser").first()
    if not demo_user:
        hashed = bcrypt.hashpw(b"demouser123", bcrypt.gensalt()).decode("utf-8")
        demo_user = User(
            username="demouser",
            email="demouser@industrialverse.ai",
            full_name="Demo Operator",
            hashed_password=hashed,
            is_active=1
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
        logger.info(f"Created demo user: {demo_user.username} (ID: {demo_user.id})")

    # 2. Seed/Assign the 4 default machines to demouser
    for m in DEFAULT_MACHINES:
        existing = db.query(Machine).filter(Machine.machine_id == m["machine_id"]).first()
        if not existing:
            new_machine = Machine(
                machine_id=m["machine_id"],
                machine_name=m["machine_name"],
                machine_type=m["machine_type"],
                manufacturer=m.get("manufacturer"),
                model_number=m.get("model_number"),
                installation_date=m.get("installation_date"),
                location=m.get("location"),
                notes=m.get("notes"),
                rated_parameters=m["rated_parameters"],
                status=m.get("status", "active"),
                user_id=demo_user.id,
                owner_username=demo_user.username
            )
            db.add(new_machine)
            logger.info(f"Seeded machine: {m['machine_id']} ({m['machine_name']}) for {demo_user.username}")
        else:
            # Ensure existing default machines belong to demouser
            if not existing.user_id or not existing.owner_username:
                existing.user_id = demo_user.id
                existing.owner_username = demo_user.username
                db.add(existing)

    # Also seed a default MachineLog for backwards compatibility
    legacy_log = db.query(MachineLog).filter(MachineLog.machine_id == "MCH-C001").first()
    if not legacy_log:
        c1 = DEFAULT_MACHINES[0]
        db.add(MachineLog(
            session_id="default_session",
            machine_id=c1["machine_id"],
            machine_name=c1["machine_name"],
            machine_type=c1["machine_type"],
            timestamp=datetime.utcnow().isoformat(),
            temperature=84.3,
            vibration=7.2,
            pressure=None,
            rpm=None,
            voltage=398.0,
            current=15.2,
            health_score=58.0,
            log_text="Elevated temperature observed on conveyor roller. Vibration reading exceeding 7.2 mm/s.",
            raw_data={
                "machine_id": c1["machine_id"],
                "machine_name": c1["machine_name"],
                "machine_type": c1["machine_type"],
                "sensor_data": {"temperature": 84.3, "vibration": 7.2, "voltage": 398.0, "current": 15.2, "health_score": 58.0},
                "log_text": "Elevated temperature observed on conveyor roller. Vibration reading exceeding 7.2 mm/s."
            }
        ))
    db.commit()


def init_db():
    import sqlite3
    os.makedirs(os.path.dirname(SQLITE_DB_PATH) if os.path.dirname(SQLITE_DB_PATH) else ".", exist_ok=True)

    # Safe lightweight schema auto-migration for existing SQLite databases
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cur = conn.cursor()
        
        # Check machines table columns
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='machines'")
        if cur.fetchone():
            cur.execute("PRAGMA table_info(machines)")
            m_cols = [r[1] for r in cur.fetchall()]
            if "user_id" not in m_cols:
                cur.execute("ALTER TABLE machines ADD COLUMN user_id INTEGER")
            if "owner_username" not in m_cols:
                cur.execute("ALTER TABLE machines ADD COLUMN owner_username VARCHAR")
                
        # Check log_sessions table columns
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='log_sessions'")
        if cur.fetchone():
            cur.execute("PRAGMA table_info(log_sessions)")
            ls_cols = [r[1] for r in cur.fetchall()]
            if "user_id" not in ls_cols:
                cur.execute("ALTER TABLE log_sessions ADD COLUMN user_id INTEGER")
            if "owner_username" not in ls_cols:
                cur.execute("ALTER TABLE log_sessions ADD COLUMN owner_username VARCHAR")

        conn.commit()
        conn.close()
    except Exception as e_mig:
        logger.warning(f"Database column migration note: {e_mig}")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_default_machines(db)
    except Exception as e:
        logger.warning(f"Error checking/seeding DB on init: {e}")
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ─── Registry Operations ─────────────────────────────────────────────────────
def get_machine(machine_id: str, user_id: Optional[int] = None, username: Optional[str] = None) -> Optional[Machine]:
    db = SessionLocal()
    try:
        query = db.query(Machine).filter(Machine.machine_id == machine_id)
        if user_id is not None or username is not None:
            clauses = []
            if user_id is not None:
                clauses.append(Machine.user_id == user_id)
            if username is not None:
                clauses.append(Machine.owner_username == username)
            from sqlalchemy import or_
            query = query.filter(or_(*clauses))
        return query.first()
    finally:
        db.close()


def list_user_machines(user_id: Optional[int] = None, username: Optional[str] = None) -> List[Dict[str, Any]]:
    """List machines isolated per user so tenants never interfere with each other."""
    db = SessionLocal()
    try:
        query = db.query(Machine)
        if user_id is not None or username is not None:
            clauses = []
            if user_id is not None:
                clauses.append(Machine.user_id == user_id)
            if username is not None:
                clauses.append(Machine.owner_username == username)
            from sqlalchemy import or_
            query = query.filter(or_(*clauses))
        machines = query.order_by(Machine.created_at.desc()).all()
        return [
            {
                "id": m.id,
                "machine_id": m.machine_id,
                "machine_name": m.machine_name,
                "machine_type": m.machine_type,
                "manufacturer": m.manufacturer,
                "model_number": m.model_number,
                "location": m.location,
                "notes": m.notes,
                "status": m.status,
                "rated_parameters": m.rated_parameters,
                "owner_username": m.owner_username,
                "created_at": m.created_at.isoformat() if m.created_at else None,
                "updated_at": m.updated_at.isoformat() if m.updated_at else None,
            }
            for m in machines
        ]
    finally:
        db.close()


def list_all_machines() -> List[Dict[str, Any]]:
    """Legacy helper returning all machines across all users."""
    return list_user_machines(user_id=None, username=None)


def get_machine_data(session_id: str = None, machine_id: str = None) -> dict:
    """
    Resilient lookup for machine data used by existing agents and backward compatibility.
    1. Check LogSession for annotated_readings and machine info
    2. Check Machine registry
    3. Check legacy MachineLog
    """
    db = SessionLocal()
    try:
        # Check LogSession if session_id is provided
        if session_id:
            log_sess = db.query(LogSession).filter(LogSession.session_id == session_id).first()
            if log_sess:
                mach = db.query(Machine).filter(Machine.machine_id == log_sess.machine_id).first()
                sensors = {}
                if log_sess.raw_metrics:
                    sensors = dict(log_sess.raw_metrics)
                elif log_sess.annotated_readings:
                    sensors = {k: v.get("value") for k, v in log_sess.annotated_readings.items()}

                failure_pred = None
                hs = 75.0
                if log_sess.diagnosis_result and isinstance(log_sess.diagnosis_result, dict):
                    failure_pred = log_sess.diagnosis_result.get("failure_prediction")
                    if log_sess.diagnosis_result.get("health_score") is not None:
                        hs = float(log_sess.diagnosis_result["health_score"])
                    elif failure_pred and "health_score" in failure_pred:
                        hs = float(failure_pred["health_score"])
                    elif failure_pred and "failure_probability" in failure_pred:
                        hs = float(max(10.0, 100.0 - failure_pred["failure_probability"]))
                
                # If still default, evaluate directly from specs
                if hs == 75.0 and mach and mach.rated_parameters:
                    from services.spec_comparator_service import compare_readings_to_specs
                    eval_metrics = sensors or log_sess.raw_metrics or {}
                    if eval_metrics:
                        _, hs = compare_readings_to_specs(eval_metrics, mach.rated_parameters)
                        hs = float(hs)

                return {
                    "machine_id": log_sess.machine_id,
                    "machine_name": mach.machine_name if mach else log_sess.machine_id,
                    "machine_type": mach.machine_type if mach else "Industrial Equipment",
                    "manufacturer": mach.manufacturer if mach else None,
                    "model_number": mach.model_number if mach else None,
                    "installation_date": mach.installation_date if mach else None,
                    "location": mach.location if mach else None,
                    "status": mach.status if mach else "active",
                    "notes": mach.notes if mach else "",
                    "sensor_data": sensors,
                    "health_score": hs,
                    "failure_prediction": failure_pred,
                    "diagnosis_result": log_sess.diagnosis_result,
                    "hitl_corrections": log_sess.hitl_corrections or [],
                    "log_text": log_sess.log_text or "",
                    "filename": log_sess.filename or "",
                    "run_duration_hours": log_sess.run_duration_hours or 24.0,
                    "rated_parameters": mach.rated_parameters if mach else {},
                    "annotated_readings": log_sess.annotated_readings or {}
                }

        # Check Machine registry by machine_id
        if machine_id:
            mach = db.query(Machine).filter(Machine.machine_id == machine_id).first()
            if mach:
                # Return rated specs as baseline
                sensor_data = {k: v.get("rated", 0.0) for k, v in (mach.rated_parameters or {}).items()}
                return {
                    "machine_id": mach.machine_id,
                    "machine_name": mach.machine_name,
                    "machine_type": mach.machine_type,
                    "sensor_data": sensor_data,
                    "log_text": f"Registered machine {mach.machine_name} ({mach.machine_type}) operating under nominal conditions.",
                    "rated_parameters": mach.rated_parameters or {},
                    "annotated_readings": {}
                }

        # Fallback to legacy MachineLog
        m = db.query(MachineLog).order_by(MachineLog.id.desc()).first()
        if m and m.raw_data:
            return m.raw_data

        raise HTTPException(status_code=404, detail="Machine not found")
    finally:
        db.close()
