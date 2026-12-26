from enum import Enum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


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


class FindingSource(str, Enum):
    GEMINI = "gemini"
    SEMGREP = "semgrep"
    GITLEAKS = "gitleaks"


class FindingLineType(str, Enum):
    SOURCE = "source"
    PATCH = "patch"


class CommonFinding(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    source: FindingSource
    file: str = Field(min_length=1)
    line: int = Field(gt=0, strict=True)
    line_type: FindingLineType
    category: FindingCategory
    message: str = Field(min_length=1)
    severity: FindingSeverity | None = None
    rule_id: str | None = Field(default=None, min_length=1)
    suggestion: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)] | None = None
