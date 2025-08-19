from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel


class Severity(str, Enum):
    critical = "critical"
    warning = "warning"
    info = "info"


class ComplianceIssue(BaseModel):
    severity: Severity
    issue: str
    description: str
    recommendation: str
    section: str


class OverallStatus(str, Enum):
    complete = "complete"
    incomplete = "incomplete"
    needs_review = "needs_review"


# ComplianceResult model
class ComplianceResult(BaseModel):
    sectionId: str
    isComplete: bool
    completionScore: float  # assuming it can be decimal like 0.85
    issues: list[ComplianceIssue]
    guidanceCompliance: float  # assuming it's a score or percentage
    overallStatus: OverallStatus


class ComplianceTracking(BaseModel):
    documentId: Optional[str] = None
    lastChecked: Optional[datetime]  # ISO format date string


class ECTDSection(BaseModel):
    id: str
    label: str
