Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$patterns = @(
    '\.local-secrets/',
    '\.terraform/',
    '\.tfstate($|\.)',
    '\.tfplan($|\.)',
    '\.tfvars$',
    '\.tfvars\.json$',
    '__pycache__/',
    '\.pytest_cache/',
    '\.pem$',
    '\.key$',
    '\.pfx$',
    '\.p12$'
)

$trackedFiles = @(
    git ls-files
)

$violations = @()

foreach ($file in $trackedFiles) {

    foreach ($pattern in $patterns) {

        if ($file -match $pattern) {

            $violations += $file
            break
        }
    }
}

$violations = @(
    $violations |
    Sort-Object -Unique
)

if ($violations.Count -gt 0) {

    Write-Host ""
    Write-Host "Repository safety validation FAILED."
    Write-Host ""
    Write-Host "Forbidden tracked files were detected:"
    Write-Host ""

    foreach ($violation in $violations) {
        Write-Host "  $violation"
    }

    exit 1
}

Write-Host ""
Write-Host "Repository safety validation PASSED."
Write-Host "No forbidden tracked files were detected."

exit 0