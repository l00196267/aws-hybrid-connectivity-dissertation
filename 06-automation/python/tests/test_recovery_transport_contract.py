from pathlib import Path


REPO = Path(__file__).resolve().parents[3]

HARNESS = (
    REPO
    / "07-testing"
    / "scripts"
    / "final-repeated-recovery.ps1"
)


def harness_text() -> str:
    return HARNESS.read_text(encoding="utf-8-sig")


def test_native_ssh_stdin_uses_utf8_without_bom():
    text = harness_text()

    assert "$OutputEncoding =" in text
    assert (
        "System.Text.UTF8Encoding($false)"
        in text
    )


def test_native_encoding_is_separate_from_evidence_writer():
    text = harness_text()

    assert "$OutputEncoding =" in text
    assert "$Utf8NoBom =" in text


def test_health_command_removes_leading_unicode_bom():
    text = harness_text()

    assert (
        "$HealthCommand -replace '^\\uFEFF', ''"
        in text
    )


def test_formal_run_command_removes_leading_unicode_bom():
    text = harness_text()

    assert (
        "$RemoteCommand -replace '^\\uFEFF', ''"
        in text
    )


def test_transport_retains_lf_normalisation():
    text = harness_text()

    assert (
        '$HealthCommand = $HealthCommand -replace "`r`n", "`n"'
        in text
    )

    assert (
        '$RemoteCommand = $RemoteCommand -replace "`r`n", "`n"'
        in text
    )


def test_bash_scripts_are_transported_over_ssh_stdin():
    text = harness_text()

    assert text.count('"bash -s"') >= 2
