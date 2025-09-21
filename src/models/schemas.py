"""Pydantic schemas for video analysis data structures."""

from pydantic import BaseModel
from typing import Literal


class TimelineDetail(BaseModel):
    """Details for a specific point in the accident timeline."""

    timestamp: str
    description: str


class PartyDetail(BaseModel):
    """Information about parties involved in the accident."""

    party: Literal["self", "other"]
    at_fault: bool


class AccidentReport(BaseModel):
    """Complete accident analysis report."""

    timeline: list[TimelineDetail]
    parties: list[PartyDetail]
    resolution: Literal["self-at-fault", "other-at-fault", "both_at_fault", "no-fault"]
    resolution_details: str


class UploadResult(BaseModel):
    """Result of file upload to Gemini."""

    file_id: str
    file_name: str


class AnalysisResult(BaseModel):
    """Result of video analysis workflow."""

    file_id: str
    report: AccidentReport
