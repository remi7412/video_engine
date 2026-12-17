from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class LogEntry(BaseModel):
    line_number: int
    timestamp: Optional[datetime] = None
    raw_timestamp: Optional[str] = None
    timestamp_assumed_utc: bool = False
    severity: str
    service: str
    message: str
    continuation_lines: List[str] = Field(default_factory=list)
    correlation_id: Optional[str] = None
    raw_line: str


class EvidenceRef(BaseModel):
    line_number: int
    timestamp: Optional[str] = None
    raw_timestamp: Optional[str] = None
    severity: str
    service: str
    message: str
    continuation_lines: List[str] = Field(default_factory=list)
    repeat_count: int = 1


class Incident(BaseModel):
    incident_id: str
    title: str
    severity: str
    status: str = Field(description="e.g. 'confirmed_incident' or 'ambiguous_anomaly'")
    service: str
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    observed_facts: List[str]
    likely_causes: List[str]
    uncertainty: str
    human_verification_steps: List[str]
    evidence: List[EvidenceRef]


class InvestigationReport(BaseModel):
    generated_at_utc: str
    mode: str = "offline_deterministic"
    source_file: str
    total_lines: int
    parsed_lines: int
    malformed_lines: int
    normal_event_count: int
    incidents: List[Incident]
    summary_notes: List[str]
