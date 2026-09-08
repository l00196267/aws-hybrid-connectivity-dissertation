"""Independent arithmetic checks and a read-only repository regression."""
import csv
import json
import os
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
TESTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(TESTS_DIR))
import audit_statistics as audit
import validate_dataset as vd
from test_dataset_contract import synthetic_repository, write_csv


def prepared_data(tmp_path):
    root = synthetic_repository(tmp_path)
    data = {
        name: vd.read_dataset(root / vd.PROCESSED / name, name)
        for name in vd.SCHEMAS
    }
    data["cost.csv"][0]["service"] = "Amazon Virtual Private Cloud"
    data["cost.csv"][-1]["service"] = "Tax"
    for row in data["vpc-cost.csv"]:
        row["cost_usd"] = Decimal("1.25") / 16
    for name in ("cost.csv", "vpc-cost.csv"):
        write_csv(root / vd.PROCESSED / name, data[name])
    expected, _ = audit.expected_tables(data)
    directory = root / audit.TABLES
    directory.mkdir(parents=True, exist_ok=True)
    for name, rows in expected.items():
        write_csv(directory / name, rows)
    return root, data, expected


def test_sample_standard_deviation_and_single_event():
    result = audit.describe([1, 2, 3])
    assert result["mean"] == 2
    assert result["sd"] == 1
    assert audit.describe([7])["sd"] is None


def test_packet_weighting_and_target_attainment(tmp_path):
    _, data, _ = prepared_data(tmp_path)
    result = audit.udp_summary(data["jitter.csv"])
    row = next(r for r in result if r["tunnel"] == "Tunnel1"
               and r["target_mbps"] == 10)
    assert row["aggregate_packet_loss_pct"] == Decimal("0.01")
    assert row["mean_target_attainment_pct"] == Decimal("99")
    assert row["n_runs"] == 5


def test_tcp_transfer_sizes_remain_separate(tmp_path):
    _, data, _ = prepared_data(tmp_path)
    summary = audit.throughput_summary(data["throughput.csv"])
    assert [r["n_runs"] for r in summary] == [5, 5, 3, 3]


def test_recovery_is_not_a_repeated_sample(tmp_path):
    _, data, _ = prepared_data(tmp_path)
    report, _ = audit.expected_tables(data)
    assert len(report["recovery-summary.csv"]) == 1
    assert audit.leave_one_out([Decimal("7")]) is None


def test_leave_one_out_is_descriptive():
    result = audit.leave_one_out([1, 2, 3])
    assert result["min_mean"] == Decimal("1.5")
    assert result["max_mean"] == Decimal("2.5")
    assert result["largest_absolute_shift"] == Decimal("0.5")


def test_all_six_tables_and_340_fields(tmp_path):
    _, data, summaries = prepared_data(tmp_path)
    report = audit.audit_data(data, summaries)
    assert len(report["table_field_checks"]) == 6
    assert report["total_table_fields_checked"] == 340


@pytest.mark.parametrize("field,value", [
    ("mean_avg_latency_ms", "999"),
    ("mean_avg_latency_ms", "NaN"),
    ("n_runs", "5.0001"),
])
def test_changed_statistic_is_rejected(tmp_path, field, value):
    _, data, summaries = prepared_data(tmp_path)
    summaries["latency-statistical-summary.csv"][0][field] = value
    with pytest.raises((audit.AuditError, ValueError)):
        audit.audit_data(data, summaries)


def test_duplicate_summary_key_is_rejected(tmp_path):
    _, data, summaries = prepared_data(tmp_path)
    summaries["latency-statistical-summary.csv"].append(
        summaries["latency-statistical-summary.csv"][0].copy()
    )
    with pytest.raises(audit.AuditError, match="duplicate"):
        audit.audit_data(data, summaries)


def test_different_cost_periods_are_rejected(tmp_path):
    _, data, _ = prepared_data(tmp_path)
    data["cost.csv"][0]["period_end"] = "2026-08-25"
    with pytest.raises(audit.AuditError, match="different reporting periods"):
        audit.expected_tables(data)


def test_overlapping_cost_breakdowns_are_reconciled(tmp_path):
    _, data, _ = prepared_data(tmp_path)
    for row in data["vpc-cost.csv"]:
        row["cost_usd"] = Decimal("1.25") / 16
    _, _, totals = audit.cost_summaries(data["cost.csv"], data["vpc-cost.csv"])
    assert totals["vpc_total_usd"] == Decimal("1.25")
    assert totals["vpn_usage_hours_usd"] == 0


def test_cost_reconciliation_rejects_mismatch(tmp_path):
    _, data, _ = prepared_data(tmp_path)
    data["vpc-cost.csv"][0]["cost_usd"] += Decimal(1)
    with pytest.raises(audit.AuditError, match="reconcile"):
        audit.expected_tables(data)


def git(root, *args):
    result = subprocess.run(
        ["git", *args], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    assert result.returncode == 0, result.stderr.decode("utf-8", errors="replace")
    return result.stdout.decode("utf-8").strip()


def test_unicode_path_and_read_only_cli(tmp_path):
    root, _, _ = prepared_data(tmp_path / "Área de Trabalho")
    git(root, "init", "-q")
    git(root, "config", "user.name", "Audit Fixture")
    git(root, "config", "user.email", "fixture@example.invalid")
    for name in ("analyse_results.py", "parse_results.py"):
        path = root / "06-automation/python/src" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Fixture only\\n", encoding="utf-8")
    # The real validator is the only application source required by this audit.
    validator_source = Path(vd.__file__).read_bytes()
    target = root / "06-automation/python/src/validate_dataset.py"
    target.write_bytes(validator_source)
    git(root, "add", "-A")
    git(root, "commit", "-qm", "Audit fixture")
    before = git(root, "status", "--porcelain")
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    result = subprocess.run(
        [sys.executable, "-B", str(SRC / "audit_statistics.py"),
         "--repo", str(root), "--json"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env
    )
    assert result.returncode == 0, result.stderr.decode("utf-8", errors="replace")
    report = json.loads(result.stdout.decode("utf-8"))
    assert report["total_table_fields_checked"] == 340
    assert report["source_revision"] == git(root, "rev-parse", "HEAD")
    assert git(root, "status", "--porcelain") == before


def test_retained_repository_statistics():
    root = Path(__file__).resolve().parents[3]
    report = audit.audit_repository(root)
    assert len(report["table_field_checks"]) == 6
    assert report["total_table_fields_checked"] == 340
    assert len(report["recovery"]) == 1
