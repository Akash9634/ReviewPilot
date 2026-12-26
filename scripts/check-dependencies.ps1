$scanner = Get-Command osv-scanner -CommandType Application -ErrorAction SilentlyContinue
if (-not $scanner) {
    Write-Error "OSV-Scanner is unavailable on PATH. See README.md for installation." -ErrorAction Continue
    exit 127
}

$repositoryRoot = Split-Path -Parent $PSScriptRoot
$scanArguments = @(
    'scan'
    'source'
    '--no-resolve'
    '--lockfile=./backend/requirements.txt'
    '--lockfile=requirements.txt:./backend/requirements-dev.txt'
)

Push-Location -LiteralPath $repositoryRoot
try {
    & $scanner.Source @scanArguments
    $scanExitCode = $LASTEXITCODE
} finally {
    Pop-Location
}

exit $scanExitCode
