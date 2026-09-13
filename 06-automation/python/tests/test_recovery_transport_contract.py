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


def test_transport_uses_file_backed_binary_payload():
    text = harness_text()

    assert "function Invoke-SshBashScript" in text
    assert "[IO.File]::WriteAllBytes(" in text
    assert "[IO.File]::ReadAllBytes(" in text
    assert "System.Text.UTF8Encoding(" in text
    assert "$env:ComSpec" in text
    assert '"bash -s" < "' in text


def test_process_standardinput_transport_is_completely_removed():
    text = harness_text()

    assert "StandardInput.BaseStream" not in text
    assert "RedirectStandardInput" not in text
    assert "$HealthCommand |" not in text
    assert "$RemoteCommand |" not in text


def test_transport_contains_explicit_utf8_bom_guards():
    text = harness_text()

    assert "$Bytes[0] -eq 0xEF" in text
    assert "$Bytes[1] -eq 0xBB" in text
    assert "$Bytes[2] -eq 0xBF" in text

    assert "$DiskBytes[0] -eq 0xEF" in text
    assert "$DiskBytes[1] -eq 0xBB" in text
    assert "$DiskBytes[2] -eq 0xBF" in text


def test_transport_normalises_line_endings_and_strips_unicode_bom():
    text = harness_text()

    assert '"`r`n"' in text
    assert '"`n"' in text
    assert "'^\\uFEFF'" in text


def test_health_check_uses_exact_status_command():
    text = harness_text()

    assert "sudo -n /usr/sbin/ipsec statusall" in text
    assert "STATUS=$(sudo ipsec statusall)" not in text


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


def test_preflight_only_mode_exists_and_exits_before_formal_run_loop():
    text = harness_text()

    assert "[switch]$PreflightOnly" in text
    assert "PREFLIGHT_ONLY=PASS" in text

    preflight = text.index(
        "if ($PreflightOnly)"
    )

    run_loop = text.index(
        "for ($i = 1; $i -le $Iterations; $i++)"
    )

    assert preflight < run_loop

    region = text[preflight:run_loop]

    assert "exit 0" in region
    assert "STRONGSWAN_RESTARTED=FALSE" in region
    assert "FORMAL_RECOVERY_RUNS_CREATED=0" in region


def test_remote_stderr_is_still_fatal():
    text = harness_text()

    assert (
        "Remote starting-state validation emitted stderr."
        in text
    )

    assert "REMOTE_STDERR_PRESENT=TRUE" in text
    assert "emitted remote stderr" in text

def test_successful_restart_stderr_is_isolated_from_ssh_stderr():
    text = harness_text()

    assert 'RESTART_STDERR_FILE=' in text

    assert (
        'sudo -n /usr/bin/systemctl restart __SERVICE__ \\\n'
        '    2>"$RESTART_STDERR_FILE"'
        in text
    )

    assert "RESTART_RC=$?" in text
    assert "RESTART_EXIT_CODE=%s" in text
    assert "RESTART_STDERR_BYTES=%s" in text


def test_restart_stderr_is_not_silently_discarded_or_exposed():
    text = harness_text()

    assert 'wc -c < "$RESTART_STDERR_FILE"' in text

    assert (
        'cat "$RESTART_STDERR_FILE"'
        not in text
    )

    assert (
        'rm -f \\\n'
        '        "$PING_FILE" \\\n'
        '        "$RESTART_STDERR_FILE"'
        in text
    )


def test_restart_failure_is_still_fatal():
    text = harness_text()

    assert 'if [ "$RESTART_RC" -ne 0 ]; then' in text
    assert "RESTART_COMMAND=FAILED" in text
    assert "exit 34" in text


def test_non_restart_remote_stderr_remains_fatal():
    text = harness_text()

    assert (
        'throw "Run $Run emitted remote stderr. Evidence retained for review."'
        in text
    )

    assert (
        'throw "Remote starting-state validation emitted stderr."'
        in text
    )
