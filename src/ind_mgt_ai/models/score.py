from enum import Enum
from typing import Optional

from pydantic import BaseModel


class ReadinessLevel(str, Enum):
    ready = "ready"
    needs_review = "needs_review"
    major_gaps = "major_gaps"


class DimensionScore(BaseModel):
    dimension: str
    score: float  # or int if always whole numbers
    maxScore: float
    justification: str
    recommendations: list[str]


class DocumentAssessment(BaseModel):
    documentName: str
    documentType: str
    dimensions: dict[str, DimensionScore]  # or use a custom class below
    weightedScore: float
    maxPossibleScore: float
    readinessLevel: ReadinessLevel


# Optional: Use a strict dimensions object instead of a dict
class DocumentDimensions(BaseModel):
    completeness: DimensionScore
    correctness: DimensionScore
    structure: DimensionScore
    linkage: DimensionScore
    technicalValidation: DimensionScore


class DocumentAssessmentStrict(BaseModel):
    documentName: str
    documentType: str
    dimensions: DocumentDimensions
    weightedScore: float
    maxPossibleScore: float
    readinessLevel: ReadinessLevel


class GapScoringResponse(BaseModel):
    success: bool
    assessments: list[DocumentAssessment]  # or DocumentAssessmentStrict
    submissionReadinessIndex: float
    overallReadinessLevel: ReadinessLevel
    recommendations: list[str]
    timestamp: str  # consider using datetime if ISO format
    modelUsed: Optional[str] = None
    cached: Optional[bool] = None
    cacheTimestamp: Optional[str] = None
