from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


RunStatus = Literal["queued", "running", "done", "error"]
StepKind = Literal["plan", "gather", "synthesize", "followup"]
MessageRole = Literal["system", "user", "assistant", "tool_result"]
ArtifactKind = Literal["source", "brief", "note"]


class Run(BaseModel):
    id: str
    goal: str
    status: RunStatus
    created_at: datetime
    finished_at: Optional[datetime] = None
    brief_path: Optional[str] = None
    error: Optional[str] = None
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_cache_read: int = 0


class Step(BaseModel):
    id: int
    run_id: str
    idx: int
    kind: StepKind
    summary: Optional[str] = None
    created_at: datetime


class Message(BaseModel):
    id: int
    run_id: str
    step_id: Optional[int] = None
    role: MessageRole
    content: Any
    created_at: datetime


class ToolCall(BaseModel):
    id: int
    run_id: str
    step_id: Optional[int] = None
    tool_name: str
    input: Any
    output: Any = None
    duration_ms: Optional[int] = None
    created_at: datetime


class Artifact(BaseModel):
    id: int
    run_id: str
    kind: ArtifactKind
    path: str
    meta: dict = Field(default_factory=dict)
    created_at: datetime
