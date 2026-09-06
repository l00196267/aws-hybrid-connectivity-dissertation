# ============================================================
# AWS Hybrid Connectivity Dissertation
# Sprint 7 - Repeated Automated Failover Test
# ============================================================

$ErrorActionPreference = "Stop"

$Repo = (
    Resolve-Path (
        Join-Path `
            $PSScriptRoot `
            "..\.."
    )
).Path

$EvidenceDir = Join-Path `
    $Repo `
    "10-evidence\connectivity\sprint-07\repeated-tests"

New-Item `
    -ItemType Directory `
    -Force `
    -Path $EvidenceDir | Out-Null


# ------------------------------------------------------------
# Lab variables
# ------------------------------------------------------------

$UbuntuUser = "willian"

$UbuntuHost = "192.168.200.128"

$AwsPrivateEc2 = "10.10.2.188"

$SourceIp = "192.168.200.128"

$Iterations = 5


Write-Host ""
Write-Host "============================================================"
Write-Host " Sprint 7 - Repeated Automated VPN Failover Test"
Write-Host "============================================================"
Write-Host ""

Write-Host "Ubuntu CGW  : $UbuntuHost"
Write-Host "AWS EC2     : $AwsPrivateEc2"
Write-Host "Iterations  : $Iterations"
Write-Host "Evidence    : $EvidenceDir"
Write-Host ""


# ------------------------------------------------------------
# Helper function
# ------------------------------------------------------------

function Invoke-Ubuntu {

    param (
        [Parameter(Mandatory = $true)]
        [string]$Command
    )

    ssh "$UbuntuUser@$UbuntuHost" $Command
}


# ------------------------------------------------------------
# Verify starting state
# ------------------------------------------------------------

Write-Host "Checking initial VPN state..." -ForegroundColor Cyan

Invoke-Ubuntu @"
sudo ipsec statusall | grep -E \
'Tunnel1\[[0-9]+\]: ESTABLISHED|Tunnel1\{[0-9]+\}:  INSTALLED|Tunnel2\[[0-9]+\]: ESTABLISHED|Tunnel2\{[0-9]+\}:  INSTALLED'

ip route | grep 10.10.0.0/16

ip route get $AwsPrivateEc2 from $SourceIp
"@


Write-Host ""
Write-Host "Starting repeated failover experiment..." -ForegroundColor Green


# ------------------------------------------------------------
# Test loop
# ------------------------------------------------------------

for ($i = 1; $i -le $Iterations; $i++) {

    $Run = "{0:D2}" -f $i

    $EvidenceFile = Join-Path `
        $EvidenceDir `
        "S7-repeat-$Run.txt"


    Write-Host ""
    Write-Host "============================================================"
    Write-Host " TEST RUN $Run / $Iterations"
    Write-Host "============================================================"


    $RemoteCommand = @"

echo "============================================================"
echo "Sprint 7 - Repeated Failover Test - Run $Run"
echo "============================================================"

date -u

echo
echo "--- BASELINE ---"

sudo ipsec statusall | grep -E \
'Tunnel1\[[0-9]+\]: ESTABLISHED|Tunnel1\{[0-9]+\}:  INSTALLED|Tunnel2\[[0-9]+\]: ESTABLISHED|Tunnel2\{[0-9]+\}:  INSTALLED'

echo
echo "--- Baseline routes ---"

ip route | grep 10.10.0.0/16

echo
echo "--- Baseline selected path ---"

ip route get $AwsPrivateEc2 from $SourceIp


echo
echo "--- BASELINE CONNECTIVITY ---"

ping -I $SourceIp -c 10 -W 1 $AwsPrivateEc2


echo
echo "============================================================"
echo "FAILURE TRIGGER"
echo "============================================================"

date -u

sudo ipsec down Tunnel1


sleep 1


echo
echo "--- POST-FAILURE STATE ---"

date -u

sudo ipsec statusall | grep -E \
'Tunnel1\[[0-9]+\]: ESTABLISHED|Tunnel1\{[0-9]+\}:  INSTALLED|Tunnel2\[[0-9]+\]: ESTABLISHED|Tunnel2\{[0-9]+\}:  INSTALLED'

echo
echo "--- Post-failure route ---"

ip route | grep 10.10.0.0/16

echo
echo "--- Post-failure selected path ---"

ip route get $AwsPrivateEc2 from $SourceIp


echo
echo "--- FAILOVER CONNECTIVITY ---"

ping -I $SourceIp -c 20 -i 0.2 -W 1 $AwsPrivateEc2


echo
echo "============================================================"
echo "RECOVERY / FAILBACK"
echo "============================================================"

date -u

sudo ipsec up Tunnel1


sleep 3


echo
echo "--- FINAL VPN STATE ---"

sudo ipsec statusall | grep -E \
'Tunnel1\[[0-9]+\]: ESTABLISHED|Tunnel1\{[0-9]+\}:  INSTALLED|Tunnel2\[[0-9]+\]: ESTABLISHED|Tunnel2\{[0-9]+\}:  INSTALLED'

echo
echo "--- Final routes ---"

ip route | grep 10.10.0.0/16

echo
echo "--- Final selected path ---"

ip route get $AwsPrivateEc2 from $SourceIp


echo
echo "--- FINAL CONNECTIVITY ---"

ping -I $SourceIp -c 10 -W 1 $AwsPrivateEc2


echo
echo "============================================================"
echo "END RUN $Run"
echo "============================================================"

date -u

"@


    ssh "$UbuntuUser@$UbuntuHost" $RemoteCommand |
        Tee-Object -FilePath $EvidenceFile


    Write-Host ""
    Write-Host "Evidence saved:" -ForegroundColor Green
    Write-Host $EvidenceFile


    if ($i -lt $Iterations) {

        Write-Host ""
        Write-Host "Waiting 10 seconds before next run..."

        Start-Sleep -Seconds 10
    }
}


Write-Host ""
Write-Host "============================================================"
Write-Host " ALL TESTS COMPLETED"
Write-Host "============================================================"

Write-Host ""

Get-ChildItem $EvidenceDir |
    Select-Object Name, Length, LastWriteTime
