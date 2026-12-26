from pydantic import BaseModel, Field, TypeAdapter, ValidationError


class GitleaksLocation(BaseModel):
    file: str = Field(validation_alias="File")
    start_line: int = Field(gt=0, strict=True, validation_alias="StartLine")
    end_line: int = Field(gt=0, strict=True, validation_alias="EndLine")
    rule_id: str | None = Field(default=None, min_length=1, validation_alias="RuleID")


_GITLEAKS_LOCATIONS = TypeAdapter(list[GitleaksLocation])


def redact_gitleaks_findings(patch: str, report_json: str | bytes, *, file: str) -> str:
    """Redact lines using a report from scanning this exact patch as one file."""
    return redact_gitleaks_locations(
        patch, parse_gitleaks_locations(report_json), file=file, is_patch=True,
    )


def parse_gitleaks_locations(report_json: str | bytes) -> list[GitleaksLocation]:
    try:
        return _GITLEAKS_LOCATIONS.validate_json(report_json)
    except ValidationError:
        raise ValueError("Invalid Gitleaks JSON report") from None


def redact_gitleaks_locations(
    code: str, findings: list[GitleaksLocation], *, file: str, is_patch: bool,
) -> str:
    lines = code.split("\n")
    line_count = len(lines)
    if not lines[-1]:
        line_count -= 1

    for finding in findings:
        if finding.file != file:
            raise ValueError("Gitleaks finding refers to a different file")
        if not finding.start_line <= finding.end_line <= line_count:
            raise ValueError("Gitleaks finding is outside the patch")

        for index in range(finding.start_line - 1, finding.end_line):
            line = lines[index]
            if is_patch and not line.startswith(("+", "-", " ")):
                raise ValueError("Gitleaks finding overlaps a patch header or marker")
            prefix = line[0] if is_patch else ""
            carriage_return = "\r" if line.endswith("\r") else ""
            lines[index] = f"{prefix}[REDACTED]{carriage_return}"

    return "\n".join(lines)
