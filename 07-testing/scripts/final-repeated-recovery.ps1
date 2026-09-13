[CmdletBinding()]
param(
    [switch]$Execute,
    [switch]$PreflightOnly,
    [ValidateRange(1,20)][int]$Iterations = 5,
    [ValidateRange(20,1000)][int]$ProbeCount = 300,
    [ValidateRange(1,30)][int]$BaselineSeconds = 5,
    [ValidateRange(5,120)][int]$RecoveryTimeoutSeconds = 30,
    [ValidateRange(0,120)][int]$BetweenRunSeconds = 30
)

$ErrorActionPreference = "Stop"

if ($PSScriptRoot) {
    $Repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
}
else {
    $RepoRaw = & git rev-parse --show-toplevel
    if ($LASTEXITCODE -ne 0 -or -not $RepoRaw) {
        throw "Unable to determine repository root."
    }
    $Repo = $RepoRaw.Trim()
}

$LegacyConfigPath = Join-Path $Repo "07-testing\scripts\sprint-07-repeat-failover.ps1"
$EvidenceDir = Join-Path $Repo "10-evidence\reliability\final-recovery"

$ProbeIntervalSeconds = 0.2
$PollIntervalSeconds = 0.25
$StrongSwanService = "strongswan-starter"

function Get-LegacyLabValue {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    if (-not (Test-Path -LiteralPath $LegacyConfigPath -PathType Leaf)) {
        throw "Historical lab configuration script is missing."
    }

    $Text = [IO.File]::ReadAllText(
        $LegacyConfigPath,
        [Text.Encoding]::UTF8
    )

    $Pattern = '(?m)^\$' + [regex]::Escape($Name) + '\s*=\s*"([^"]+)"\s*$'
    $Match = [regex]::Match($Text, $Pattern)

    if (-not $Match.Success) {
        throw "Unable to recover required lab value: $Name"
    }

    return $Match.Groups[1].Value
}

function Get-CurrentAwsPrivateEc2FromTerraform {

    $TfEnv =
        Join-Path `
            $Repo `
            "05-terraform\environments\dissertation-lab"

    if (-not (Test-Path -LiteralPath $TfEnv -PathType Container)) {
        throw "Terraform dissertation environment is unavailable."
    }

    if (-not (Get-Command terraform -ErrorAction SilentlyContinue)) {
        throw "Terraform executable is unavailable."
    }

    Push-Location -LiteralPath $TfEnv

    try {
        $PreviousPreference =
            $ErrorActionPreference

        $ErrorActionPreference =
            "Continue"

        try {
            $Raw = @(
                & terraform `
                    output `
                    -raw `
                    test_instance_private_ip `
                    2>$null
            )

            $ExitCode =
                $LASTEXITCODE
        }
        finally {
            $ErrorActionPreference =
                $PreviousPreference
        }
    }
    finally {
        Pop-Location
    }

    if ($ExitCode -ne 0) {
        throw "Unable to resolve current EC2 target from Terraform output."
    }

    $PrivateIp =
        ($Raw -join "`n").Trim()

    if ([string]::IsNullOrWhiteSpace($PrivateIp)) {
        throw "Terraform EC2 target output is empty."
    }

    $Parsed =
        $null

    if (
        -not [Net.IPAddress]::TryParse(
            $PrivateIp,
            [ref]$Parsed
        )
    ) {
        throw "Terraform EC2 target output is not a valid IPv4 address."
    }

    if (
        $Parsed.AddressFamily -ne
        [Net.Sockets.AddressFamily]::InterNetwork
    ) {
        throw "Terraform EC2 target output is not IPv4."
    }

    return $PrivateIp
}

function Assert-IPv4 {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Value,

        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    $Parsed = $null

    if (-not [Net.IPAddress]::TryParse($Value, [ref]$Parsed)) {
        throw "Invalid IPv4 value: $Name"
    }

    if ($Parsed.AddressFamily -ne [Net.Sockets.AddressFamily]::InterNetwork) {
        throw "Expected IPv4 value: $Name"
    }
}

function Invoke-SshBashScript {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Script
    )

    $Ssh =
        Get-Command `
            ssh.exe `
            -ErrorAction Stop

    if (
        [string]::IsNullOrWhiteSpace(
            $env:ComSpec
        )
    ) {
        throw "Windows command processor is unavailable."
    }

    $Normalized =
        $Script.Replace(
            "`r`n",
            "`n"
        ).Replace(
            "`r",
            "`n"
        )

    $Normalized =
        $Normalized -replace '^\uFEFF', ''

    $Utf8NoBom =
        New-Object `
            System.Text.UTF8Encoding(
                $false
            )

    $Bytes =
        $Utf8NoBom.GetBytes(
            $Normalized
        )

    if ($Bytes.Length -eq 0) {
        throw "Remote Bash script is empty."
    }

    if (
        $Bytes.Length -ge 3 -and
        $Bytes[0] -eq 0xEF -and
        $Bytes[1] -eq 0xBB -and
        $Bytes[2] -eq 0xBF
    ) {
        throw "Remote Bash payload unexpectedly contains a UTF-8 BOM."
    }

    $TempFile =
        Join-Path `
            ([IO.Path]::GetTempPath()) `
            (
                "atu-recovery-ssh-" +
                [Guid]::NewGuid().ToString("N") +
                ".sh"
            )

    try {
        [IO.File]::WriteAllBytes(
            $TempFile,
            $Bytes
        )

        $DiskBytes =
            [IO.File]::ReadAllBytes(
                $TempFile
            )

        if (
            $DiskBytes.Length -ge 3 -and
            $DiskBytes[0] -eq 0xEF -and
            $DiskBytes[1] -eq 0xBB -and
            $DiskBytes[2] -eq 0xBF
        ) {
            throw "Temporary SSH payload unexpectedly contains a UTF-8 BOM."
        }

        $Target =
            "$UbuntuUser@$UbuntuHost"

        $CommandLine =
            '""' +
            $Ssh.Source +
            '" -T ' +
            '-o BatchMode=yes ' +
            '-o ConnectTimeout=10 ' +
            '-o LogLevel=ERROR ' +
            $Target +
            ' "bash -s" < "' +
            $TempFile +
            '""'

        $Psi =
            New-Object `
                System.Diagnostics.ProcessStartInfo

        $Psi.FileName =
            $env:ComSpec

        $Psi.Arguments =
            "/d /s /c " +
            $CommandLine

        $Psi.UseShellExecute =
            $false

        $Psi.CreateNoWindow =
            $true

        $Psi.RedirectStandardOutput =
            $true

        $Psi.RedirectStandardError =
            $true

        $Process =
            New-Object `
                System.Diagnostics.Process

        $Process.StartInfo =
            $Psi

        [void]$Process.Start()

        $StdoutTask =
            $Process.StandardOutput.ReadToEndAsync()

        $StderrTask =
            $Process.StandardError.ReadToEndAsync()

        $Process.WaitForExit()

        return [pscustomobject]@{
            ExitCode = $Process.ExitCode
            Stdout   = $StdoutTask.Result
            Stderr   = $StderrTask.Result
        }
    }
    finally {
        Remove-Item `
            -LiteralPath $TempFile `
            -Force `
            -ErrorAction SilentlyContinue
    }
}

function Get-HealthCommand {
    $Template = @'
set -u
sudo -n /usr/sbin/ipsec statusall >/dev/null 2>&1 || exit 20
sudo -n -l /usr/bin/systemctl restart __SERVICE__ >/dev/null 2>&1 || exit 28
/usr/bin/systemctl is-active --quiet __SERVICE__ || exit 21
STATUS=$(sudo -n /usr/sbin/ipsec statusall)
echo "$STATUS" | grep -Eq 'Tunnel1\[[0-9]+\]: ESTABLISHED' || exit 22
echo "$STATUS" | grep -Eq 'Tunnel1\{[0-9]+\}:  INSTALLED' || exit 23
echo "$STATUS" | grep -Eq 'Tunnel2\[[0-9]+\]: ESTABLISHED' || exit 24
echo "$STATUS" | grep -Eq 'Tunnel2\{[0-9]+\}:  INSTALLED' || exit 25
ROUTE=$(ip route get __DST__ from __SRC__ 2>/dev/null || true)
echo "$ROUTE" | grep -q ' dev Tunnel1 ' || exit 26
ping -n -I __SRC__ -c 5 -i 0.2 -W 1 __DST__ >/dev/null || exit 27
printf 'REMOTE_HEALTH=PASS\n'
'@

    return $Template.
        Replace("__SERVICE__", $StrongSwanService).
        Replace("__DST__", $AwsPrivateEc2).
        Replace("__SRC__", $SourceIp)
}

function Test-RemoteHealthyState {
    $HealthCommand =
        Get-HealthCommand

    $Result =
        Invoke-SshBashScript `
            -Script $HealthCommand

    if ($Result.ExitCode -ne 0) {
        throw "Remote starting-state validation failed."
    }

    if (
        -not [string]::IsNullOrWhiteSpace(
            $Result.Stderr
        )
    ) {
        throw "Remote starting-state validation emitted stderr."
    }

    $Output =
        @(
            $Result.Stdout -split "`r?`n" |
            Where-Object {
                -not [string]::IsNullOrWhiteSpace($_)
            }
        )

    if ($Output -notcontains "REMOTE_HEALTH=PASS") {
        throw "Remote health confirmation was not returned."
    }
}

function Get-RemoteRunCommand {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Run,

        [Parameter(Mandatory = $true)]
        [int]$MaxAttempts
    )

    $Template = @'
set -u

RUN="__RUN__"
PING_FILE="/tmp/atu-final-recovery-${RUN}-ping.txt"
RESTART_STDERR_FILE="/tmp/atu-final-recovery-${RUN}-restart-stderr.txt"

rm -f \
    "$PING_FILE" \
    "$RESTART_STDERR_FILE"

cleanup_run_files() {
    rm -f \
        "$PING_FILE" \
        "$RESTART_STDERR_FILE"
}

trap cleanup_run_files EXIT

printf '============================================================\n'
printf 'Final Repeated Recovery Experiment - Run %s\n' "$RUN"
printf '============================================================\n'
printf 'RUN=%s\n' "$RUN"
printf 'PROBE_INTERVAL_SECONDS=0.2\n'
printf 'PROBE_COUNT=__PROBE_COUNT__\n'
printf 'BASELINE_SECONDS=__BASELINE_SECONDS__\n'
printf 'CONTROL_PLANE_POLL_SECONDS=0.25\n'
printf 'RECOVERY_TIMEOUT_SECONDS=__RECOVERY_TIMEOUT__\n'

printf '%s\n' '--- PRE-RESTART STATE ---'
printf 'SERVICE_ACTIVE='
if /usr/bin/systemctl is-active --quiet __SERVICE__; then
    printf '1\n'
else
    printf '0\n'
    exit 31
fi

STATUS=$(sudo -n /usr/sbin/ipsec statusall)

T1_IKE=0
T1_CHILD=0
T2_IKE=0
T2_CHILD=0

echo "$STATUS" | grep -Eq 'Tunnel1\[[0-9]+\]: ESTABLISHED' && T1_IKE=1
echo "$STATUS" | grep -Eq 'Tunnel1\{[0-9]+\}:  INSTALLED' && T1_CHILD=1
echo "$STATUS" | grep -Eq 'Tunnel2\[[0-9]+\]: ESTABLISHED' && T2_IKE=1
echo "$STATUS" | grep -Eq 'Tunnel2\{[0-9]+\}:  INSTALLED' && T2_CHILD=1

printf 'TUNNEL1_IKE=%s\n' "$T1_IKE"
printf 'TUNNEL1_CHILD=%s\n' "$T1_CHILD"
printf 'TUNNEL2_IKE=%s\n' "$T2_IKE"
printf 'TUNNEL2_CHILD=%s\n' "$T2_CHILD"

[ "$T1_IKE$T1_CHILD$T2_IKE$T2_CHILD" = "1111" ] || exit 32

ROUTE=$(ip route get __DST__ from __SRC__ 2>/dev/null || true)
SELECTED_DEVICE=$(printf '%s\n' "$ROUTE" | sed -n 's/.* dev \([^ ]*\).*/\1/p' | head -n 1)

printf 'PRE_SELECTED_DEVICE=%s\n' "${SELECTED_DEVICE:-unknown}"

[ "$SELECTED_DEVICE" = "Tunnel1" ] || exit 33

ping -D -n -I __SRC__ -c __PROBE_COUNT__ -i 0.2 -W 1 __DST__ >"$PING_FILE" 2>&1 &
PING_PID=$!

printf 'PING_STARTED_EPOCH='
date -u +%s.%N

sleep __BASELINE_SECONDS__

if ! kill -0 "$PING_PID" >/dev/null 2>&1; then
    printf 'PING_PROCESS=FAILED_BEFORE_RESTART\n'
    wait "$PING_PID" >/dev/null 2>&1 || true
    exit 39
fi

printf '%s\n' '--- CONTROLLED RESTART ---'
printf 'RESTART_INITIATED_EPOCH='
date -u +%s.%N

sudo -n /usr/bin/systemctl restart __SERVICE__ \
    2>"$RESTART_STDERR_FILE"

RESTART_RC=$?

RESTART_STDERR_BYTES=$(
    wc -c < "$RESTART_STDERR_FILE" |
        tr -d ' '
)

printf 'RESTART_EXIT_CODE=%s\n' "$RESTART_RC"
printf 'RESTART_STDERR_BYTES=%s\n' "$RESTART_STDERR_BYTES"

if [ "$RESTART_RC" -ne 0 ]; then
    printf 'RESTART_COMMAND=FAILED\n'
    kill "$PING_PID" >/dev/null 2>&1 || true
    wait "$PING_PID" >/dev/null 2>&1 || true
    exit 34
fi

printf 'RESTART_RETURNED_EPOCH='
date -u +%s.%N

if /usr/bin/systemctl is-active --quiet __SERVICE__; then
    printf 'SERVICE_AFTER_RESTART=active\n'
else
    printf 'SERVICE_AFTER_RESTART=inactive\n'
    kill "$PING_PID" >/dev/null 2>&1 || true
    wait "$PING_PID" >/dev/null 2>&1 || true
    exit 35
fi

printf '%s\n' '--- CONTROL-PLANE RECOVERY POLLING ---'

ATTEMPT=0
RECOVERED=0

while [ "$ATTEMPT" -lt "__MAX_ATTEMPTS__" ]; do
    ATTEMPT=$((ATTEMPT + 1))

    STATUS=$(sudo -n /usr/sbin/ipsec statusall 2>/dev/null || true)

    T1_IKE=0
    T1_CHILD=0
    T2_IKE=0
    T2_CHILD=0

    echo "$STATUS" | grep -Eq 'Tunnel1\[[0-9]+\]: ESTABLISHED' && T1_IKE=1
    echo "$STATUS" | grep -Eq 'Tunnel1\{[0-9]+\}:  INSTALLED' && T1_CHILD=1
    echo "$STATUS" | grep -Eq 'Tunnel2\[[0-9]+\]: ESTABLISHED' && T2_IKE=1
    echo "$STATUS" | grep -Eq 'Tunnel2\{[0-9]+\}:  INSTALLED' && T2_CHILD=1

    NOW=$(date -u +%s.%N)

    printf 'POLL_EPOCH=%s ATTEMPT=%s T1_IKE=%s T1_CHILD=%s T2_IKE=%s T2_CHILD=%s\n' \
        "$NOW" "$ATTEMPT" "$T1_IKE" "$T1_CHILD" "$T2_IKE" "$T2_CHILD"

    if [ "$T1_IKE$T1_CHILD$T2_IKE$T2_CHILD" = "1111" ]; then
        printf 'BOTH_TUNNELS_RECOVERED_EPOCH=%s\n' "$NOW"
        RECOVERED=1
        break
    fi

    sleep 0.25
done

if [ "$RECOVERED" -ne 1 ]; then
    printf 'CONTROL_PLANE_RECOVERY=TIMEOUT\n'
    wait "$PING_PID" >/dev/null 2>&1 || true
    sed \
        -e 's/__DST__/[AWS-PRIVATE-EC2]/g' \
        -e 's/__SRC__/[CGW-PRIVATE-IP]/g' \
        "$PING_FILE"
    rm -f "$PING_FILE"
    exit 36
fi

wait "$PING_PID"
PING_EXIT=$?

printf 'PING_EXIT_CODE=%s\n' "$PING_EXIT"
printf 'PING_FINISHED_EPOCH='
date -u +%s.%N

printf '%s\n' '--- FINAL STATE ---'

STATUS=$(sudo -n /usr/sbin/ipsec statusall)

T1_IKE=0
T1_CHILD=0
T2_IKE=0
T2_CHILD=0

echo "$STATUS" | grep -Eq 'Tunnel1\[[0-9]+\]: ESTABLISHED' && T1_IKE=1
echo "$STATUS" | grep -Eq 'Tunnel1\{[0-9]+\}:  INSTALLED' && T1_CHILD=1
echo "$STATUS" | grep -Eq 'Tunnel2\[[0-9]+\]: ESTABLISHED' && T2_IKE=1
echo "$STATUS" | grep -Eq 'Tunnel2\{[0-9]+\}:  INSTALLED' && T2_CHILD=1

printf 'FINAL_TUNNEL1_IKE=%s\n' "$T1_IKE"
printf 'FINAL_TUNNEL1_CHILD=%s\n' "$T1_CHILD"
printf 'FINAL_TUNNEL2_IKE=%s\n' "$T2_IKE"
printf 'FINAL_TUNNEL2_CHILD=%s\n' "$T2_CHILD"

ROUTE=$(ip route get __DST__ from __SRC__ 2>/dev/null || true)
SELECTED_DEVICE=$(printf '%s\n' "$ROUTE" | sed -n 's/.* dev \([^ ]*\).*/\1/p' | head -n 1)

printf 'FINAL_SELECTED_DEVICE=%s\n' "${SELECTED_DEVICE:-unknown}"

printf '%s\n' '--- SANITIZED CONTINUOUS ICMP ---'
sed \
    -e 's/__DST__/[AWS-PRIVATE-EC2]/g' \
    -e 's/__SRC__/[CGW-PRIVATE-IP]/g' \
    "$PING_FILE"

rm -f "$PING_FILE"

printf '%s\n' '--- END RUN ---'
printf 'RUN_END_EPOCH='
date -u +%s.%N

[ "$T1_IKE$T1_CHILD$T2_IKE$T2_CHILD" = "1111" ] || exit 37
[ "$SELECTED_DEVICE" = "Tunnel1" ] || exit 38

exit 0
'@

    return $Template.
        Replace("__RUN__", $Run).
        Replace("__PROBE_COUNT__", [string]$ProbeCount).
        Replace("__BASELINE_SECONDS__", [string]$BaselineSeconds).
        Replace("__RECOVERY_TIMEOUT__", [string]$RecoveryTimeoutSeconds).
        Replace("__MAX_ATTEMPTS__", [string]$MaxAttempts).
        Replace("__SERVICE__", $StrongSwanService).
        Replace("__DST__", $AwsPrivateEc2).
        Replace("__SRC__", $SourceIp)
}

$UbuntuUser = Get-LegacyLabValue -Name "UbuntuUser"
$UbuntuHost = Get-LegacyLabValue -Name "UbuntuHost"
$AwsPrivateEc2 = Get-CurrentAwsPrivateEc2FromTerraform
$SourceIp = Get-LegacyLabValue -Name "SourceIp"

if ($UbuntuUser -notmatch '^[A-Za-z0-9._-]+$') {
    throw "Historical Ubuntu user value contains unexpected characters."
}

Assert-IPv4 -Value $UbuntuHost -Name "UbuntuHost"
Assert-IPv4 -Value $AwsPrivateEc2 -Name "AwsPrivateEc2"
Assert-IPv4 -Value $SourceIp -Name "SourceIp"

Write-Host ""
Write-Host "============================================================"
Write-Host " Final Repeated Recovery Experiment"
Write-Host "============================================================"
Write-Host ""
Write-Host "Iterations:              $Iterations"
Write-Host "Probe count per run:     $ProbeCount"
Write-Host "Probe interval:          $ProbeIntervalSeconds seconds"
Write-Host "Baseline before restart: $BaselineSeconds seconds"
Write-Host "Recovery timeout:        $RecoveryTimeoutSeconds seconds"
Write-Host "Between-run wait:        $BetweenRunSeconds seconds"
Write-Host "On-premises settings:     retained Sprint 7 laboratory config"
Write-Host "AWS EC2 target:           resolved from current Terraform state"
Write-Host "Sensitive/address values are not printed."

if ($Execute -and $PreflightOnly) {
    throw "Execute and PreflightOnly cannot be used together."
}

if (-not $Execute -and -not $PreflightOnly) {
    Write-Host ""
    Write-Host "VALIDATION MODE ONLY"
    Write-Host "No SSH connection made."
    Write-Host "No strongSwan restart performed."
    Write-Host "Use -PreflightOnly for a read-only remote health check."
    Write-Host "Use -Execute only for the controlled experiment."
    exit 0
}

Write-Host ""
Write-Host "Checking remote starting state..."

Test-RemoteHealthyState

Write-Host "PASS - remote starting state"

if ($PreflightOnly) {
    Write-Host "PREFLIGHT_ONLY=PASS"
    Write-Host "REMOTE_STDERR_EMPTY=TRUE"
    Write-Host "STRONGSWAN_RESTARTED=FALSE"
    Write-Host "FORMAL_RECOVERY_RUNS_CREATED=0"
    exit 0
}

New-Item `
    -ItemType Directory `
    -Path $EvidenceDir `
    -Force | Out-Null

$ExistingEvidence = @(
    Get-ChildItem `
        -LiteralPath $EvidenceDir `
        -Filter "recovery-run-*.txt" `
        -File `
        -ErrorAction SilentlyContinue
)

if ($ExistingEvidence.Count -gt 0) {
    throw "Refusing to overwrite historical evidence."
}

for ($i = 1; $i -le $Iterations; $i++) {
    $Run = "{0:D2}" -f $i
    $EvidenceFile = Join-Path $EvidenceDir "recovery-run-$Run.txt"

    Write-Host ""
    Write-Host "============================================================"
    Write-Host " RUN $Run / $Iterations"
    Write-Host "============================================================"

    Test-RemoteHealthyState

    $MaxAttempts = [int][math]::Ceiling(
        $RecoveryTimeoutSeconds / $PollIntervalSeconds
    )

    $RemoteCommand =
        Get-RemoteRunCommand `
            -Run $Run `
            -MaxAttempts $MaxAttempts

    $Result =
        Invoke-SshBashScript `
            -Script $RemoteCommand

    $RemoteExit =
        $Result.ExitCode

    $Output =
        @(
            $Result.Stdout -split "`r?`n" |
            Where-Object {
                -not [string]::IsNullOrWhiteSpace($_)
            }
        )

    if (
        -not [string]::IsNullOrWhiteSpace(
            $Result.Stderr
        )
    ) {
        $Output +=
            "REMOTE_STDERR_PRESENT=TRUE"
    }
    $Utf8NoBom = New-Object System.Text.UTF8Encoding($false)

    [IO.File]::WriteAllText(
        $EvidenceFile,
        (($Output -join "`n") + "`n"),
        $Utf8NoBom
    )

    if ($RemoteExit -ne 0) {
        throw "Run $Run failed with remote exit code $RemoteExit. Evidence retained for review."
    }

    if (
        -not [string]::IsNullOrWhiteSpace(
            $Result.Stderr
        )
    ) {
        throw "Run $Run emitted remote stderr. Evidence retained for review."
    }

    $EvidenceText = [IO.File]::ReadAllText(
        $EvidenceFile,
        [Text.Encoding]::UTF8
    )

    $RequiredMarkers = @(
        "RESTART_INITIATED_EPOCH=",
        "RESTART_RETURNED_EPOCH=",
        "BOTH_TUNNELS_RECOVERED_EPOCH=",
        "PING_FINISHED_EPOCH=",
        "FINAL_TUNNEL1_IKE=1",
        "FINAL_TUNNEL1_CHILD=1",
        "FINAL_TUNNEL2_IKE=1",
        "FINAL_TUNNEL2_CHILD=1",
        "FINAL_SELECTED_DEVICE=Tunnel1",
        "--- SANITIZED CONTINUOUS ICMP ---",
        "--- END RUN ---"
    )

    foreach ($Marker in $RequiredMarkers) {
        if (-not $EvidenceText.Contains($Marker)) {
            throw "Run $Run is missing required evidence marker: $Marker"
        }
    }

    if (
        $EvidenceText.Contains($UbuntuHost) -or
        $EvidenceText.Contains($AwsPrivateEc2) -or
        $EvidenceText.Contains($SourceIp)
    ) {
        throw "Run $Run publication evidence contains an unsanitized lab address."
    }

    Write-Host "PASS - run $Run evidence captured and sanitized"

    if ($i -lt $Iterations) {
        Write-Host "Waiting $BetweenRunSeconds seconds for stabilization..."
        Start-Sleep -Seconds $BetweenRunSeconds
    }
}

Write-Host ""
Write-Host "============================================================"
Write-Host " EXPERIMENT COMPLETED"
Write-Host "============================================================"
Write-Host ""
Write-Host "Runs captured: $Iterations"
Write-Host "Evidence directory: 10-evidence/reliability/final-recovery"
Write-Host "No AWS API calls were made by this harness."
Write-Host "The deliberate disruption was limited to the local strongSwan service."
