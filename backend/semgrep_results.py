from pydantic import AliasPath, BaseModel, Field, ValidationError


class SemgrepFinding(BaseModel):
    rule_id: str = Field(min_length=1, validation_alias="check_id")
    file: str = Field(min_length=1, validation_alias="path")
    line: int = Field(gt=0, strict=True, validation_alias=AliasPath("start", "line"))
    severity: str = Field(min_length=1, validation_alias=AliasPath("extra", "severity"))
    message: str = Field(min_length=1, validation_alias=AliasPath("extra", "message"))


class _SemgrepPaths(BaseModel):
    scanned: list[str]


class _SemgrepReport(BaseModel):
    results: list[SemgrepFinding]
    errors: list[object]
    paths: _SemgrepPaths | None = None


def parse_semgrep_results(
    report_json: str | bytes, *, expected_paths: set[str] | None = None,
) -> list[SemgrepFinding]:
    """Return findings from a complete Semgrep JSON report."""
    try:
        report = _SemgrepReport.model_validate_json(report_json)
    except ValidationError:
        raise ValueError("Invalid Semgrep JSON report") from None

    if report.errors:
        raise ValueError("Semgrep reported scan errors")

    if expected_paths is not None:
        scanned = {path.removeprefix("./") for path in report.paths.scanned} if report.paths else set()
        if not expected_paths.issubset(scanned):
            raise ValueError("Semgrep did not scan every requested source file")

    return report.results
