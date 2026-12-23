from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class FindingCategory(str, Enum):
    BUG = "bug"
    SECURITY = "security"
    PERFORMANCE = "performance"
    MAINTAINABILITY = "maintainability"
    TESTING = "testing"


class FindingSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ReviewFinding(BaseModel):
    file: str = Field(min_length=1)
    line: int = Field(gt=0, strict=True)
    category: FindingCategory
    severity: FindingSeverity
    message: str = Field(min_length=1)
    suggestion: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class ReviewResult(BaseModel):
    findings: list[ReviewFinding]


class CommitReviewResult(BaseModel):
    commit_sha: str = Field(pattern=r"^[0-9a-fA-F]{40}$")
    result: ReviewResult
