"""
Regression tests for the final repeated-recovery harness.

These tests protect the target-provenance correction made after
pre-experiment validation identified that the retained Sprint 7
configuration contained an obsolete AWS private test endpoint.

The historical Sprint 7 script is intentionally preserved as evidence.
The final recovery harness must resolve the active AWS EC2 test target
from the purpose-specific Terraform output instead.

Author: Willian Amaral
Project: AWS Hybrid Connectivity Dissertation
"""

from __future__ import annotations

import re
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]

FINAL_HARNESS = (
    REPO_ROOT
    / "07-testing"
    / "scripts"
    / "final-repeated-recovery.ps1"
)

HISTORICAL_HARNESS = (
    REPO_ROOT
    / "07-testing"
    / "scripts"
    / "sprint-07-repeat-failover.ps1"
)

EC2_OUTPUTS = (
    REPO_ROOT
    / "05-terraform"
    / "environments"
    / "dissertation-lab"
    / "ec2-outputs.tf"
)


def _read(path: Path) -> str:
    """Read a repository text artefact without modifying it."""
    assert path.is_file(), f"Required repository artefact is missing: {path}"
    return path.read_text(
        encoding="utf-8-sig",
    )


def test_final_recovery_uses_declared_terraform_target_output():
    """
    The final recovery harness must obtain its active AWS endpoint from
    the purpose-specific Terraform output rather than discovering or
    copying an address from historical experimental material.
    """
    text = _read(FINAL_HARNESS)

    assert "Get-CurrentAwsPrivateEc2FromTerraform" in text
    assert "test_instance_private_ip" in text

    assert re.search(
        r"terraform\s+`\s*"
        r"\n\s*output\s+`\s*"
        r"\n\s*-raw\s+`\s*"
        r"\n\s*test_instance_private_ip",
        text,
        flags=re.IGNORECASE,
    )


def test_final_recovery_does_not_load_aws_target_from_legacy_config():
    """
    Prevent the stale-target defect from being reintroduced.

    Other retained on-premises settings may still be recovered from the
    historical laboratory configuration, but AwsPrivateEc2 must not be.
    """
    text = _read(FINAL_HARNESS)

    prohibited = re.compile(
        r'\$AwsPrivateEc2\s*=\s*'
        r'Get-LegacyLabValue\s+-Name\s+["\']AwsPrivateEc2["\']',
        flags=re.IGNORECASE,
    )

    assert prohibited.search(text) is None

    assert re.search(
        r"\$AwsPrivateEc2\s*=\s*"
        r"Get-CurrentAwsPrivateEc2FromTerraform\b",
        text,
        flags=re.IGNORECASE,
    )


def test_terraform_declares_recovery_target_contract():
    """
    The Terraform environment must continue to expose the stable output
    contract consumed by the recovery harness.
    """
    text = _read(EC2_OUTPUTS)

    assert re.search(
        r'output\s+"test_instance_private_ip"\s*\{',
        text,
    )

    assert re.search(
        r"value\s*=\s*module\.ec2\.private_ip",
        text,
    )


def test_historical_sprint7_recovery_artefact_is_retained():
    """
    Preserve the earlier Sprint 7 script as historical experimental
    evidence rather than rewriting history to match current infrastructure.
    """
    text = _read(HISTORICAL_HARNESS)

    assert HISTORICAL_HARNESS.is_file()

    assert re.search(
        r'\$AwsPrivateEc2\s*=\s*["\'][^"\']+["\']',
        text,
    )


def test_validation_guard_precedes_remote_execution():
    """
    Validation mode must exit before the final harness begins the remote
    starting-state check or any controlled strongSwan recovery execution.
    """
    text = _read(FINAL_HARNESS)

    validation_marker = text.find(
        'if (-not $Execute)'
    )

    remote_start_marker = text.find(
        'Write-Host "Checking remote starting state..."'
    )

    execute_call_marker = text.find(
        "Test-RemoteHealthyState",
        remote_start_marker,
    )

    assert validation_marker >= 0
    assert remote_start_marker >= 0
    assert execute_call_marker >= 0

    assert validation_marker < remote_start_marker
    assert validation_marker < execute_call_marker

    validation_region = text[
        validation_marker:remote_start_marker
    ]

    assert "exit 0" in validation_region
    assert "No SSH connection made." in validation_region
    assert "No strongSwan restart performed." in validation_region