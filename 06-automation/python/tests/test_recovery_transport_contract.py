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


def test_byte_exact_transport_is_present():
    text = harness_text()

    assert "function Invoke-SshBashScript" in text
    assert "System.Text.UTF8Encoding(" in text
    assert "StandardInput.BaseStream.Write(" in text
    assert "StandardInput.BaseStream.Flush()" in text


def test_old_native_pipeline_transport_is_absent():
    text = harness_text()

    assert "$HealthCommand |" not in text
    assert "$RemoteCommand |" not in text


def test_transport_normalises_line_endings_and_strips_unicode_bom():
    text = harness_text()

    assert '"`r`n"' in text
    assert '"`n"' in text
    assert "'^\\uFEFF'" in text


def test_health_check_uses_exact_status_command():
    text = harness_text()

    assert (
        "sudo -n /usr/sbin/ipsec statusall"
        in text
    )

    assert (
        "STATUS=$(sudo ipsec statusall)"
        not in text
    )


def test_formal_restart_is_exact_and_noninteractive():
    text = harness_text()

    assert (
        "sudo -n /usr/bin/systemctl restart __SERVICE__"
        in text
    )

    assert (
        "sudo systemctl restart __SERVICE__"
        not in text
    )


def test_restart_permission_has_noninteractive_preflight():
    text = harness_text()

    assert (
        "sudo -n -l /usr/bin/systemctl restart __SERVICE__"
        in text
    )


def test_health_and_formal_execution_use_shared_transport():
    text = harness_text()

    assert text.count(
        "Invoke-SshBashScript"
    ) >= 3


def test_remote_stderr_is_not_silently_accepted():
    text = harness_text()

    assert "REMOTE_STDERR_PRESENT=TRUE" in text
    assert "emitted remote stderr" in text
