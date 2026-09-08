"""Regression tests for the historical dataset contract.

Synthetic fixtures are deliberately separate from the retained measurements.
The repository integration test checks the actual six datasets and sources.
"""
import csv
import hashlib
import importlib.util
import io
import json
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import validate_dataset as vd  # noqa: E402


def write_csv(path, rows, fields=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = fields or list(rows[0])
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def row_for(name):
    if name == "latency.csv":
        return dict(tunnel="Tunnel1", run="1", packets_transmitted="100",
                    packets_received="100", packet_loss_pct="0",
                    min_ms="1", avg_ms="2", max_ms="3", mdev_ms="0.5")
    if name == "throughput.csv":
        return dict(tunnel="Tunnel1", run="1", transfer_mib="64",
                    sent_mib="64", time_seconds="5", throughput_mbps="100")
    if name == "jitter.csv":
        return dict(tunnel="Tunnel1", target_mbps="10", run="1",
                    measured_mbps="9.9", jitter_ms="0.2", lost_packets="1",
                    total_packets="10000", packet_loss_percent="0.01")
    if name == "recovery.csv":
        return dict(experiment="strongSwan controlled restart",
                    packets_transmitted="150", packets_received="147",
                    packets_lost="3", packet_loss_pct="2",
                    probe_interval_ms="200",
                    observed_data_plane_interruption_s="0.6",
                    complete_dual_tunnel_recovery_s="7")
    return dict(**{("service" if name == "cost.csv" else "usage_type"): "example"},
                cost_usd="1.25", unit="USD",
                period_start="2026-08-01", period_end="2026-08-26")


def read_fixture(tmp_path, name, rows, baseline=False):
    path = tmp_path / name
    write_csv(path, rows)
    return vd.read_dataset(path, name, baseline=baseline)


@pytest.mark.parametrize("name", list(vd.SCHEMAS))
def test_valid_schema(name, tmp_path):
    assert len(read_fixture(tmp_path, name, [row_for(name)])) == 1


@pytest.mark.parametrize("name", list(vd.SCHEMAS))
def test_missing_required_value(name, tmp_path):
    row = row_for(name)
    row[next(iter(row))] = ""
    with pytest.raises(vd.DatasetError, match="missing value"):
        read_fixture(tmp_path, name, [row])


@pytest.mark.parametrize("name", list(vd.SCHEMAS))
def test_duplicate_natural_key(name, tmp_path):
    row = row_for(name)
    with pytest.raises(vd.DatasetError, match="duplicate natural key"):
        read_fixture(tmp_path, name, [row, row.copy()])


@pytest.mark.parametrize("name", list(vd.SCHEMAS))
def test_unexpected_column(name, tmp_path):
    row = row_for(name)
    row["unexpected"] = "1"
    with pytest.raises(vd.DatasetError, match="columns"):
        read_fixture(tmp_path, name, [row])


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity", "bad"])
def test_nonfinite_or_invalid_number(value, tmp_path):
    row = row_for("jitter.csv")
    row["jitter_ms"] = value
    with pytest.raises(vd.DatasetError, match="numeric"):
        read_fixture(tmp_path, "jitter.csv", [row])


@pytest.mark.parametrize("value", ["-1", "1.5", "NaN"])
def test_invalid_integer(value, tmp_path):
    row = row_for("jitter.csv")
    row["lost_packets"] = value
    with pytest.raises(vd.DatasetError, match="integer"):
        read_fixture(tmp_path, "jitter.csv", [row])


def test_udp_packet_loss_inconsistency(tmp_path):
    row = row_for("jitter.csv")
    row["packet_loss_percent"] = "0"
    with pytest.raises(vd.DatasetError, match="inconsistent"):
        read_fixture(tmp_path, "jitter.csv", [row])


def test_udp_packet_count_exceeded(tmp_path):
    row = row_for("jitter.csv")
    row["lost_packets"] = "10001"
    with pytest.raises(vd.DatasetError, match="exceed"):
        read_fixture(tmp_path, "jitter.csv", [row])


def test_udp_zero_packet_denominator(tmp_path):
    row = row_for("jitter.csv")
    row.update(lost_packets="0", total_packets="0", packet_loss_percent="0")
    assert read_fixture(tmp_path, "jitter.csv", [row])[0]["total_packets"] == 0


def test_latency_packet_accounting(tmp_path):
    row = row_for("latency.csv")
    row["packets_received"] = "99"
    with pytest.raises(vd.DatasetError, match="inconsistent"):
        read_fixture(tmp_path, "latency.csv", [row])


def test_latency_rtt_order(tmp_path):
    row = row_for("latency.csv")
    row["avg_ms"] = "4"
    with pytest.raises(vd.DatasetError, match="ordering"):
        read_fixture(tmp_path, "latency.csv", [row])


def test_recovery_packet_accounting(tmp_path):
    row = row_for("recovery.csv")
    row["packets_lost"] = "4"
    with pytest.raises(vd.DatasetError, match="accounting"):
        read_fixture(tmp_path, "recovery.csv", [row])


@pytest.mark.parametrize("field,value", [
    ("unit", "EUR"),
    ("period_start", "2026-09-01"),
    ("cost_usd", "-1"),
])
def test_cost_validation(field, value, tmp_path):
    row = row_for("cost.csv")
    row[field] = value
    with pytest.raises(vd.DatasetError):
        read_fixture(tmp_path, "cost.csv", [row])


def test_tcp_natural_key_includes_transfer_size(tmp_path):
    a = row_for("throughput.csv")
    b = dict(a, transfer_mib="256")
    assert len(read_fixture(tmp_path, "throughput.csv", [a, b])) == 2


def test_historical_tcp_matrix_is_not_five_runs_per_size(tmp_path):
    rows = [
        dict(row_for("throughput.csv"), tunnel=t, transfer_mib=str(size), run=str(run))
        for t in vd.TUNNELS
        for size, count in ((64, 5), (256, 3))
        for run in range(1, count + 1)
    ]
    assert len(read_fixture(tmp_path, "throughput.csv", rows, baseline=True)) == 16
    rows[-1]["run"] = "4"
    with pytest.raises(vd.DatasetError, match="matrix"):
        read_fixture(tmp_path, "throughput.csv", rows, baseline=True)


def test_udp_complete_matrix(tmp_path):
    rows = [
        dict(row_for("jitter.csv"), tunnel=t, target_mbps=str(rate), run=str(run))
        for t in vd.TUNNELS for rate in vd.RATES for run in range(1, 6)
    ]
    assert len(read_fixture(tmp_path, "jitter.csv", rows, baseline=True)) == 30
    with pytest.raises(vd.DatasetError, match="30 rows"):
        read_fixture(tmp_path, "jitter.csv", rows[:-1], baseline=True)


def test_baseline_count_is_not_a_universal_schema_rule(tmp_path):
    assert len(read_fixture(tmp_path, "latency.csv", [row_for("latency.csv")])) == 1
    with pytest.raises(vd.DatasetError, match="10 rows"):
        read_fixture(tmp_path, "latency.csv", [row_for("latency.csv")], baseline=True)


def test_source_path_cannot_escape_repository(tmp_path):
    with pytest.raises(vd.DatasetError, match="invalid relative"):
        vd._repository_file(tmp_path, "../outside.txt")


def test_source_symlink_cannot_escape_repository(tmp_path):
    outside = tmp_path.parent / (tmp_path.name + "-outside.txt")
    outside.write_text("fixture", encoding="utf-8")
    link = tmp_path / "external.txt"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks unavailable in this environment")
    try:
        with pytest.raises(vd.DatasetError, match="outside repository"):
            vd._repository_file(tmp_path, "external.txt")
    finally:
        outside.unlink()


def synthetic_repository(tmp_path):
    """Build synthetic data and a complete synthetic provenance inventory."""
    root = tmp_path / "repo"
    for name, (definition, _, count) in vd.SCHEMAS.items():
        rows = []
        for n in range(count):
            row = row_for(name)
            if name == "latency.csv":
                row.update(tunnel=vd.TUNNELS[n // 5], run=str(n % 5 + 1))
            elif name == "throughput.csv":
                groups = [(t, size, r)
                          for t in vd.TUNNELS for size, size_count in ((64, 5), (256, 3))
                          for r in range(1, size_count + 1)]
                t, size, run = groups[n]
                row.update(tunnel=t, transfer_mib=str(size), run=str(run))
            elif name == "jitter.csv":
                t, rate, run = [
                    (t, rate, run)
                    for t in vd.TUNNELS for rate in vd.RATES for run in range(1, 6)
                ][n]
                row.update(tunnel=t, target_mbps=str(rate), run=str(run))
            elif name in ("cost.csv", "vpc-cost.csv"):
                row["service" if name == "cost.csv" else "usage_type"] = "category-" + str(n)
            rows.append(row)
        write_csv(root / vd.PROCESSED / name, rows)

    for paths in vd.SOURCES.values():
        for relative in paths:
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("synthetic source fixture\n", encoding="utf-8")

    directory = root / vd.UDP_DIR
    directory.mkdir(parents=True, exist_ok=True)
    manifest_rows = []
    for t in vd.TUNNELS:
        for rate in vd.RATES:
            for run in range(1, 6):
                filename = f"{t}_{rate}Mbps_run{run:02d}.json"
                path = directory / filename
                path.write_text('{"fixture": true}\n', encoding="utf-8")
                manifest_rows.append({
                    "file": filename, "tunnel": t, "target_mbps": rate,
                    "run": run, "raw_sha256": "0" * 64,
                    "sanitized_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                })
    write_csv(root / vd.UDP_MANIFEST, manifest_rows)
    return root


def test_repository_provenance_and_determinism(tmp_path):
    root = synthetic_repository(tmp_path)
    first = vd.validate_repository(root)
    second = vd.validate_repository(root)
    assert first == second
    assert len(first["datasets"]) == 6
    assert [d["rows"] for d in first["datasets"]] == [10, 16, 30, 1, 7, 16]
    assert len(first["datasets"][2]["sources"]) == 31
    assert all(len(d["sha256"]) == 64 for d in first["datasets"])


def test_provenance_rejects_tampered_published_json(tmp_path):
    root = synthetic_repository(tmp_path)
    path = root / vd.UDP_DIR / "Tunnel1_10Mbps_run01.json"
    path.write_text('{"fixture": false}\n', encoding="utf-8")
    with pytest.raises(vd.DatasetError, match="SHA256 mismatch"):
        vd.validate_repository(root)


def test_provenance_rejects_missing_source(tmp_path):
    root = synthetic_repository(tmp_path)
    (root / vd.SOURCES["latency.csv"][0]).unlink()
    with pytest.raises(vd.DatasetError, match="source missing"):
        vd.validate_repository(root)


def test_provenance_rejects_extra_published_json(tmp_path):
    root = synthetic_repository(tmp_path)
    (root / vd.UDP_DIR / "extra.json").write_text("{}", encoding="utf-8")
    with pytest.raises(vd.DatasetError, match="inventory"):
        vd.validate_repository(root)


def test_cli_manifest_is_valid_json_and_read_only(tmp_path, capsys):
    root = synthetic_repository(tmp_path)
    before = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in root.rglob("*") if p.is_file()}
    assert vd.main(["--repo", str(root), "--manifest"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["schema_version"] == 1
    after = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in root.rglob("*") if p.is_file()}
    assert before == after


def test_cli_returns_failure_for_bad_data(tmp_path, capsys):
    root = synthetic_repository(tmp_path)
    path = root / vd.PROCESSED / "jitter.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    rows[0]["jitter_ms"] = "NaN"
    write_csv(path, rows)
    assert vd.main(["--repo", str(root)]) == 1
    assert "FAILED" in capsys.readouterr().err


def test_retained_repository_baseline():
    """Check the real repository when this suite runs from its own checkout."""
    root = Path(__file__).resolve().parents[3]
    report = vd.validate_repository(root, baseline=True)
    assert len(report["datasets"]) == 6
    assert sum(d["rows"] for d in report["datasets"]) == 80
