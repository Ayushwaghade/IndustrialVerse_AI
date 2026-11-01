"""Failure prediction router"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import asyncio
import logging

from agents.failure_agent import FailurePredictionAgent
from db.database import get_machine_data

logger = logging.getLogger(__name__)
router = APIRouter()
agent = FailurePredictionAgent()

class AgentRequest(BaseModel):
    session_id: str
    machine_id: str

@router.post("/predict-failure")
async def predict_failure(req: AgentRequest):
    machine_data = await asyncio.to_thread(get_machine_data, req.session_id, req.machine_id)
    return await asyncio.to_thread(agent.run, machine_data, req.session_id)
