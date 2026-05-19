# models.py
from pydantic import BaseModel
from typing import Optional

class AgentRecord(BaseModel):
    domain: str
    endpoint: Optional[str] = None
    protocol: str = "a2a"
    auth: str = "none"
    hashid: Optional[str] = None
    version: str = "1.2"

class ErrorResponse(BaseModel):
    error: str
