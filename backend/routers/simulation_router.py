"""3D Simulation and Machine Kinematics Router"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import asyncio
import logging

from agents.simulation_agent import Simulation3DAgent
from db.database import get_machine_data

logger = logging.getLogger(__name__)
router = APIRouter()
agent = Simulation3DAgent()

class AgentRequest(BaseModel):
    session_id: str
    machine_id: str

@router.post("/simulation-3d")
async def simulation_3d(req: AgentRequest):
    """Run 3D finite element, kinematic, and component risk simulation for the selected machine."""
    machine_data = await asyncio.to_thread(get_machine_data, req.session_id, req.machine_id)
    return await asyncio.to_thread(agent.run, machine_data, req.session_id)

@router.post("/simulation")
async def simulation_alias(req: AgentRequest):
    """Alias for /simulation-3d"""
    machine_data = await asyncio.to_thread(get_machine_data, req.session_id, req.machine_id)
    return await asyncio.to_thread(agent.run, machine_data, req.session_id)
