"""Validated API payloads."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
class AttemptCreate(BaseModel):
    name: str = Field(min_length=2,max_length=100)
    email: str = Field(min_length=5,max_length=254)
class TriageUpdate(BaseModel):
    classification: Literal["true_positive","false_positive","informational"]
    severity: Literal["critical","high","medium","low","none"]
    evidence_refs: list[str] = Field(default_factory=list,max_length=12)
    controls: list[str] = Field(default_factory=list,max_length=30)
    actions: list[str] = Field(default_factory=list,max_length=25)
    notes: str = Field(default="",max_length=2000)
class PriorityUpdate(BaseModel): ranking: list[str] = Field(max_length=10)
class ReplyUpdate(BaseModel): subject: str = Field(default="",max_length=180); body: str = Field(default="",max_length=5000)
class EventUpdate(BaseModel): event_type: str = Field(min_length=2,max_length=80); payload: dict = Field(default_factory=dict)
class EvidenceViewUpdate(BaseModel): duration_seconds: int = Field(default=0,ge=0,le=86400)
