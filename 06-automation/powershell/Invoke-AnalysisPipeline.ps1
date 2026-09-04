param(
    [switch]$SkipParser
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$RepoRoot = (
    Resolve-Path (
        Join-Path $PSScriptRoot "../.."
    )
).Path

Push-Location $RepoRoot

try {

    Write-Host ""
    Write-Host "AWS Hybrid Connectivity Dissertation"
    Write-Host "Automated Analysis Pipeline"
    Write-Host "===================================="

    if (-not $SkipParser) {

        Write-Host ""
        Write-Host "[1/3] Parsing experimental evidence..."

        python `
            "06-automation/python/src/parse_results.py"

        if ($LASTEXITCODE -ne 0) {
            throw "Evidence parser failed."
        }
    }

    Write-Host ""
    Write-Host "[2/3] Analysing experimental results..."

    python `
        "06-automation/python/src/analyse_results.py"

    if ($LASTEXITCODE -ne 0) {
        throw "Statistical analysis failed."
    }

    Write-Host ""
    Write-Host "[3/3] Running automated validation..."

    python -m pytest `
        "06-automation/python/tests" `
        -v

    if ($LASTEXITCODE -ne 0) {
        throw "Automated tests failed."
    }

    Write-Host ""
    Write-Host "Pipeline completed successfully."

}
finally {

    Pop-Location
}
