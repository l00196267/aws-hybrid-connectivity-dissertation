"""Validate the retained experimental datasets without changing them.

The baseline checks describe the reviewed experiment, not requirements for
future experiments. Source hashes identify the bytes used for the report.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

BASELINE = "bc3fe26e4c718a6e90b835ebe6886e781bc8b129"
PROCESSED = "07-testing/results/processed"
UDP_DIR = "10-evidence/performance/sprint-17/udp-jitter"
UDP_MANIFEST = UDP_DIR + "/S17-UDP-SANITIZATION-MANIFEST.csv"
PERFORMANCE = "10-evidence/performance/sprint-10/"
OPERATIONS = "10-evidence/operations/sprint-11/"
TUNNELS = ("Tunnel1", "Tunnel2")
RATES = (10, 50, 100)
LOSS_TOLERANCE = Decimal("0.000001")  # Absolute percentage points.

# Field types: text, integer, number, date. Numeric values use Decimal so
# validation does not introduce floating-point rounding or accept NaN.
SCHEMAS = {
    "latency.csv": (
        "tunnel:text run:integer packets_transmitted:integer "
        "packets_received:integer packet_loss_pct:number min_ms:number "
        "avg_ms:number max_ms:number mdev_ms:number",
        ("tunnel", "run"), 10,
    ),
    "throughput.csv": (
        "tunnel:text run:integer transfer_mib:integer sent_mib:number "
        "time_seconds:number throughput_mbps:number",
        ("tunnel", "transfer_mib", "run"), 16,
    ),
    "jitter.csv": (
        "tunnel:text target_mbps:integer run:integer measured_mbps:number "
        "jitter_ms:number lost_packets:integer total_packets:integer "
        "packet_loss_percent:number",
        ("tunnel", "target_mbps", "run"), 30,
    ),
    "recovery.csv": (
        "experiment:text packets_transmitted:integer packets_received:integer "
        "packets_lost:integer packet_loss_pct:number probe_interval_ms:integer "
        "observed_data_plane_interruption_s:number "
        "complete_dual_tunnel_recovery_s:number",
        ("experiment",), 1,
    ),
    "cost.csv": (
        "service:text cost_usd:number unit:text period_start:date period_end:date",
        ("service", "period_start", "period_end"), 7,
    ),
    "vpc-cost.csv": (
        "usage_type:text cost_usd:number unit:text period_start:date period_end:date",
        ("usage_type", "period_start", "period_end"), 16,
    ),
}
SCHEMAS = {
    name: (tuple(field.split(":") for field in definition.split()), key, count)
    for name, (definition, key, count) in SCHEMAS.items()
}

SOURCES = {
    "latency.csv": (
        PERFORMANCE + "S10-002-tunnel1-repeated-latency.txt",
        PERFORMANCE + "S10-003-tunnel2-repeated-latency.txt",
    ),
    "throughput.csv": tuple(
        PERFORMANCE + name for name in (
            "S10-015-tunnel1-repeated-throughput.txt",
            "S10-016-tunnel2-repeated-throughput.txt",
            "S10-019-tunnel1-256mb-throughput.txt",
            "S10-020-tunnel2-256mb-throughput.txt",
        )
    ),
    "recovery.csv": (OPERATIONS + "S11-012-strongswan-recovery-analysis.txt",),
    "cost.csv": (OPERATIONS + "S11-015-august-cost-by-service.json",),
    "vpc-cost.csv": (OPERATIONS + "S11-017-vpc-cost-by-usage-type.json",),
}
UDP_FILENAME = re.compile(r"Tunnel([12])_(10|50|100)Mbps_run(0[1-5])\.json")
SHA256 = re.compile(r"[0-9a-f]{64}")


class DatasetError(ValueError):
    """A dataset or its retained evidence failed a contract check."""


def _fail(name: str, detail: str) -> None:
    raise DatasetError(f"{name}: {detail}")


def _value(name: str, row_number: int, field: str, kind: str, raw: str):
    label = f"row {row_number}, {field}"
    if raw is None or not raw.strip():
        _fail(name, f"{label}: missing value")
    raw = raw.strip()
    if kind == "text":
        return raw
    if kind == "date":
        try:
            parsed = date.fromisoformat(raw)
        except ValueError:
            _fail(name, f"{label}: invalid ISO date")
        if parsed.isoformat() != raw:
            _fail(name, f"{label}: expected YYYY-MM-DD")
        return raw
    if kind == "integer":
        if not re.fullmatch(r"[0-9]+", raw):
            _fail(name, f"{label}: expected a nonnegative integer")
        return int(raw)
    try:
        value = Decimal(raw)
    except InvalidOperation:
        _fail(name, f"{label}: invalid numeric value")
    if not value.is_finite():
        _fail(name, f"{label}: non-finite numeric value")
    return value


def _nonnegative(name, row, *fields):
    for field in fields:
        if row[field] < 0:
            _fail(name, f"{field}: negative value")


def _positive(name, row, *fields):
    for field in fields:
        if row[field] <= 0:
            _fail(name, f"{field}: expected a positive value")


def _percentage(name, row, field):
    if not 0 <= row[field] <= 100:
        _fail(name, f"{field}: outside 0-100 percent")


def _packet_loss(name, row, total, lost, percent):
    if row[lost] > row[total]:
        _fail(name, "lost packets exceed total packets")
    expected = (
        Decimal(100) * row[lost] / row[total]
        if row[total] else Decimal(0)
    )
    if abs(row[percent] - expected) > LOSS_TOLERANCE:
        _fail(name, f"{percent}: inconsistent with packet counts")


def _check_row(name, row):
    if "tunnel" in row and row["tunnel"] not in TUNNELS:
        _fail(name, "unexpected tunnel label")
    if "run" in row:
        _positive(name, row, "run")
    if name == "latency.csv":
        _positive(name, row, "packets_transmitted")
        _nonnegative(name, row, "packets_received", "min_ms", "avg_ms",
                     "max_ms", "mdev_ms")
        _percentage(name, row, "packet_loss_pct")
        if row["packets_received"] > row["packets_transmitted"]:
            _fail(name, "received packets exceed transmitted packets")
        expected_loss = row["packets_transmitted"] - row["packets_received"]
        if abs(row["packet_loss_pct"] -
               Decimal(100) * expected_loss / row["packets_transmitted"]) > LOSS_TOLERANCE:
            _fail(name, "packet_loss_pct: inconsistent with packet counts")
        if not row["min_ms"] <= row["avg_ms"] <= row["max_ms"]:
            _fail(name, "RTT min/avg/max ordering is invalid")
    elif name == "throughput.csv":
        _positive(name, row, "transfer_mib", "time_seconds")
        _nonnegative(name, row, "sent_mib", "throughput_mbps")
    elif name == "jitter.csv":
        _positive(name, row, "target_mbps")
        _nonnegative(name, row, "measured_mbps", "jitter_ms",
                     "lost_packets", "total_packets")
        _percentage(name, row, "packet_loss_percent")
        _packet_loss(name, row, "total_packets", "lost_packets",
                     "packet_loss_percent")
    elif name == "recovery.csv":
        _positive(name, row, "packets_transmitted", "probe_interval_ms")
        _nonnegative(name, row, "packets_received", "packets_lost",
                     "observed_data_plane_interruption_s",
                     "complete_dual_tunnel_recovery_s")
        _percentage(name, row, "packet_loss_pct")
        if row["packets_received"] + row["packets_lost"] != row["packets_transmitted"]:
            _fail(name, "recovery packet accounting is inconsistent")
        _packet_loss(name, row, "packets_transmitted", "packets_lost",
                     "packet_loss_pct")
    else:
        _nonnegative(name, row, "cost_usd")
        if row["unit"] != "USD":
            _fail(name, "cost unit must be USD")
        if row["period_start"] >= row["period_end"]:
            _fail(name, "cost reporting period is invalid")


def _check_baseline(name, rows, expected_count):
    if len(rows) != expected_count:
        _fail(name, f"baseline requires {expected_count} rows, found {len(rows)}")
    if name == "latency.csv":
        expected = {(t, r) for t in TUNNELS for r in range(1, 6)}
        observed = {(r["tunnel"], r["run"]) for r in rows}
    elif name == "throughput.csv":
        expected = {
            (t, size, run)
            for t in TUNNELS
            for size, count in ((64, 5), (256, 3))
            for run in range(1, count + 1)
        }
        observed = {(r["tunnel"], r["transfer_mib"], r["run"]) for r in rows}
    elif name == "jitter.csv":
        expected = {
            (t, rate, run)
            for t in TUNNELS for rate in RATES for run in range(1, 6)
        }
        observed = {(r["tunnel"], r["target_mbps"], r["run"]) for r in rows}
    elif name == "recovery.csv":
        expected = {"strongSwan controlled restart"}
        observed = {r["experiment"] for r in rows}
    else:
        return
    if observed != expected:
        _fail(name, "baseline experiment matrix is incomplete or unexpected")


def read_dataset(path: Path, name: str, baseline: bool = True) -> list[dict]:
    """Return typed rows after checking the complete CSV contract."""
    if name not in SCHEMAS:
        _fail(name, "unknown dataset")
    definition, key, expected_count = SCHEMAS[name]
    fields = [field for field, _ in definition]
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != fields:
                _fail(name, "CSV columns do not match the documented schema")
            rows = []
            seen = set()
            for number, raw in enumerate(reader, start=2):
                if None in raw:
                    _fail(name, f"row {number}: unexpected extra fields")
                row = {
                    field: _value(name, number, field, kind, raw[field])
                    for field, kind in definition
                }
                identity = tuple(row[field] for field in key)
                if identity in seen:
                    _fail(name, f"row {number}: duplicate natural key")
                seen.add(identity)
                _check_row(name, row)
                rows.append(row)
    except (OSError, UnicodeError, csv.Error) as exc:
        _fail(name, f"cannot read CSV ({type(exc).__name__})")
    if not rows:
        _fail(name, "empty dataset")
    if baseline:
        _check_baseline(name, rows, expected_count)
    return rows


def _repository_file(root: Path, relative: str) -> Path:
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        _fail("provenance", "invalid relative source path")
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
        _fail("provenance", f"source missing or outside repository: {relative}")
    return resolved


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _source_entry(root: Path, relative: str) -> dict:
    return {"path": relative, "sha256": _sha256(_repository_file(root, relative))}


def _udp_sources(root: Path) -> list[dict]:
    """Verify the published manifest without reading private raw captures."""
    path = _repository_file(root, UDP_MANIFEST)
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {"file", "tunnel", "target_mbps", "run", "sanitized_sha256"}
            if not required.issubset(reader.fieldnames or []):
                _fail("UDP manifest", "required columns are missing")
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        _fail("UDP manifest", f"cannot read manifest ({type(exc).__name__})")
    expected = {
        (t, rate, run)
        for t in TUNNELS for rate in RATES for run in range(1, 6)
    }
    seen = set()
    sources = [_source_entry(root, UDP_MANIFEST)]
    for row in rows:
        filename = row.get("file", "")
        match = UDP_FILENAME.fullmatch(filename or "")
        if match is None:
            _fail("UDP manifest", "unexpected published filename")
        key = ("Tunnel" + match.group(1), int(match.group(2)), int(match.group(3)))
        if key in seen:
            _fail("UDP manifest", "duplicate experiment")
        seen.add(key)
        try:
            declared = (row["tunnel"], int(row["target_mbps"]), int(row["run"]))
        except (TypeError, ValueError):
            _fail("UDP manifest", "invalid experiment identifier")
        if declared != key:
            _fail("UDP manifest", "filename and experiment identifier disagree")
        expected_hash = row.get("sanitized_sha256", "")
        if SHA256.fullmatch(expected_hash or "") is None:
            _fail("UDP manifest", "invalid published SHA256")
        relative = UDP_DIR + "/" + filename
        entry = _source_entry(root, relative)
        if entry["sha256"] != expected_hash:
            _fail("UDP manifest", f"published SHA256 mismatch: {filename}")
        sources.append(entry)
    if seen != expected or len(rows) != 30:
        _fail("UDP manifest", "incomplete published experiment matrix")
    published = {p.name for p in _repository_file(root, UDP_MANIFEST).parent.glob("*.json")}
    if published != {p["path"].rsplit("/", 1)[-1] for p in sources[1:]}:
        _fail("UDP manifest", "published JSON inventory differs from manifest")
    return sources


def validate_repository(root: Path, baseline: bool = True) -> dict:
    """Validate all six datasets and return a deterministic provenance report."""
    root = Path(root).resolve()
    datasets = []
    for name in SCHEMAS:
        relative = PROCESSED + "/" + name
        path = _repository_file(root, relative)
        rows = read_dataset(path, name, baseline=baseline)
        sources = (
            _udp_sources(root) if name == "jitter.csv"
            else [_source_entry(root, p) for p in SOURCES[name]]
        )
        datasets.append({
            "name": name,
            "rows": len(rows),
            "sha256": _sha256(path),
            "sources": sources,
        })
    return {
        "schema_version": 1,
        "reviewed_baseline": BASELINE,
        "baseline_checks": baseline,
        "hash_policy": "SHA256 of exact file bytes in the validated checkout",
        "datasets": datasets,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--no-baseline", action="store_true",
                        help="Validate structure without the historical sample matrix")
    parser.add_argument("--manifest", action="store_true",
                        help="Print provenance JSON to stdout; write no files")
    args = parser.parse_args(argv)
    try:
        report = validate_repository(args.repo, baseline=not args.no_baseline)
    except DatasetError as exc:
        print(f"DATASET VALIDATION FAILED: {exc}", file=sys.stderr)
        return 1
    if args.manifest:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for dataset in report["datasets"]:
            print(f"PASS - {dataset['name']}: {dataset['rows']} rows")
        print("DATASET VALIDATION: PASSED")
        print("Source provenance: verified; no files written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
