#!/usr/bin/env python3
"""Independent, read-only review of the dissertation's statistical tables.

Run from the repository root with --repo pointing to the repository. It checks
the existing dataset contract first, then recalculates the published tables
and reports descriptive sensitivity. It never runs Terraform or AWS commands,
and does not replace datasets, tables, figures or the dissertation draft.
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import types
import json
import statistics
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

BASELINE = "f6ca2bc1362e7af29f9b3015ea6feb00e33eb4f3"  # Reviewed dataset revision.
TABLES = "07-testing/results/tables"


class AuditError(ValueError):
    pass


def D(value):
    if isinstance(value, bool):
        raise AuditError("Boolean is not a numeric observation")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise AuditError("Invalid numeric observation") from None
    if not result.is_finite():
        raise AuditError("Non-finite numeric observation")
    return result


def pct(numerator, denominator):
    denominator = D(denominator)
    return Decimal(100) * D(numerator) / denominator if denominator else None


def describe(values):
    values = [D(x) for x in values]
    if not values:
        raise AuditError("Cannot summarise an empty sample")
    mean = statistics.mean(values)
    sd = statistics.stdev(values) if len(values) > 1 else None
    return {
        "n_runs": len(values),
        "mean": mean,
        "median": statistics.median(values),
        "sd": sd,
        "min": min(values),
        "max": max(values),
        "range": max(values) - min(values),
        "cv": pct(sd, mean) if sd is not None else None,
    }


def group_rows(rows, fields):
    result = {}
    for row in rows:
        key = tuple(row[field] for field in fields)
        result.setdefault(key, []).append(row)
    return result


def latency_summary(rows):
    output = []
    for (tunnel,), group in sorted(group_rows(rows, ("tunnel",)).items()):
        values = describe(r["avg_ms"] for r in group)
        transmitted = sum(r["packets_transmitted"] for r in group)
        received = sum(r["packets_received"] for r in group)
        output.append({
            "tunnel": tunnel, "n_runs": values["n_runs"],
            "mean_avg_latency_ms": values["mean"],
            "median_avg_latency_ms": values["median"],
            "std_dev_ms": values["sd"],
            "min_run_average_ms": values["min"],
            "max_run_average_ms": values["max"],
            "range_ms": values["range"],
            "coefficient_variation_pct": values["cv"],
            "packets_transmitted": transmitted,
            "packets_received": received,
            "packets_lost": transmitted - received,
            "overall_packet_loss_pct": pct(transmitted - received, transmitted),
            "highest_observed_rtt_ms": max(r["max_ms"] for r in group),
        })
    return output


def throughput_summary(rows):
    output = []
    for (size, tunnel), group in sorted(
        group_rows(rows, ("transfer_mib", "tunnel")).items()
    ):
        s = describe(r["throughput_mbps"] for r in group)
        output.append({
            "transfer_mib": size, "tunnel": tunnel, "n_runs": s["n_runs"],
            "mean_throughput_mbps": s["mean"],
            "median_throughput_mbps": s["median"],
            "std_dev_mbps": s["sd"],
            "min_throughput_mbps": s["min"],
            "max_throughput_mbps": s["max"],
            "range_mbps": s["range"],
            "coefficient_variation_pct": s["cv"],
        })
    return output


def udp_summary(rows):
    output = []
    for (rate, tunnel), group in sorted(
        group_rows(rows, ("target_mbps", "tunnel")).items()
    ):
        t = describe(r["measured_mbps"] for r in group)
        j = describe(r["jitter_ms"] for r in group)
        total = sum(r["total_packets"] for r in group)
        lost = sum(r["lost_packets"] for r in group)
        output.append({
            "tunnel": tunnel, "target_mbps": rate, "n_runs": t["n_runs"],
            "mean_measured_mbps": t["mean"],
            "median_measured_mbps": t["median"],
            "std_dev_measured_mbps": t["sd"],
            "min_measured_mbps": t["min"],
            "max_measured_mbps": t["max"],
            "throughput_range_mbps": t["range"],
            "throughput_cv_pct": t["cv"],
            "mean_target_attainment_pct": pct(t["mean"], rate),
            "mean_jitter_ms": j["mean"],
            "median_jitter_ms": j["median"],
            "std_dev_jitter_ms": j["sd"],
            "min_jitter_ms": j["min"],
            "max_jitter_ms": j["max"],
            "jitter_range_ms": j["range"],
            "jitter_cv_pct": j["cv"],
            "total_packets": total, "lost_packets": lost,
            "aggregate_packet_loss_pct": pct(lost, total),
            "max_run_packet_loss_pct": max(r["packet_loss_percent"] for r in group),
        })
    return output


def cost_summaries(cost_rows, vpc_rows):
    periods = {(r["period_start"], r["period_end"])
               for r in cost_rows + vpc_rows}
    if len(periods) != 1:
        raise AuditError("Cost breakdowns have different reporting periods")
    total = sum((r["cost_usd"] for r in cost_rows), Decimal(0))
    technical = [r for r in cost_rows if r["service"].strip().lower() != "tax"]
    technical_total = sum((r["cost_usd"] for r in technical), Decimal(0))
    vpc_total = sum((r["cost_usd"] for r in vpc_rows), Decimal(0))
    if technical_total <= 0 or vpc_total <= 0:
        raise AuditError("Cost denominators must be positive")
    service_vpc = sum((r["cost_usd"] for r in technical
                       if r["service"] == "Amazon Virtual Private Cloud"), Decimal(0))
    if abs(service_vpc - vpc_total) > Decimal("0.00000001"):
        raise AuditError("Service and VPC breakdown totals do not reconcile")
    services = [dict(r, percentage_of_technical_cost=pct(r["cost_usd"], technical_total))
                for r in technical]
    vpc = [dict(r, percentage_of_vpc_cost=pct(r["cost_usd"], vpc_total))
           for r in vpc_rows]
    vpn = sum((r["cost_usd"] for r in vpc_rows
               if "VPN-Usage-Hours" in r["usage_type"]), Decimal(0))
    public_ipv4 = sum((r["cost_usd"] for r in vpc_rows
                       if "PublicIPv4:InUseAddress" in r["usage_type"]), Decimal(0))
    return services, vpc, {
        "period_start": min(p[0] for p in periods),
        "period_end_exclusive": max(p[1] for p in periods),
        "total_including_tax_usd": total,
        "technical_excluding_tax_usd": technical_total,
        "vpc_total_usd": vpc_total,
        "vpn_usage_hours_usd": vpn,
        "vpn_share_of_vpc_pct": pct(vpn, vpc_total),
        "public_ipv4_usd": public_ipv4,
    }


def expected_tables(data):
    cost, vpc, costs = cost_summaries(data["cost.csv"], data["vpc-cost.csv"])
    return {
        "latency-statistical-summary.csv": latency_summary(data["latency.csv"]),
        "throughput-statistical-summary.csv": throughput_summary(data["throughput.csv"]),
        "udp-jitter-statistical-summary.csv": udp_summary(data["jitter.csv"]),
        "recovery-summary.csv": data["recovery.csv"],
        "cost-service-summary.csv": cost,
        "vpc-cost-summary.csv": vpc,
    }, costs


TABLE_KEYS = {
    "latency-statistical-summary.csv": ("tunnel",),
    "throughput-statistical-summary.csv": ("transfer_mib", "tunnel"),
    "udp-jitter-statistical-summary.csv": ("tunnel", "target_mbps"),
    "recovery-summary.csv": ("experiment",),
    "cost-service-summary.csv": ("service", "period_start", "period_end"),
    "vpc-cost-summary.csv": ("usage_type", "period_start", "period_end"),
}
PRECISION = {
    "latency-statistical-summary.csv": 3,
    "throughput-statistical-summary.csv": 3,
    "udp-jitter-statistical-summary.csv": 4,
    "recovery-summary.csv": None,
    "cost-service-summary.csv": 4,
    "vpc-cost-summary.csv": 4,
}


def compare_table(name, observed, expected):
    """Check every field, accounting only for the table's documented rounding."""
    keys = TABLE_KEYS[name]
    if not expected:
        raise AuditError(name + ": empty expected summary")
    columns = list(expected[0])
    if any(list(row) != columns for row in observed):
        raise AuditError(name + ": summary columns differ from the expected schema")
    def identity(row):
        return tuple(str(row[field]) for field in keys)
    expected_by_key = {identity(r): r for r in expected}
    observed_by_key = {}
    for row in observed:
        key = identity(row)
        if key in observed_by_key:
            raise AuditError(name + ": duplicate summary key")
        observed_by_key[key] = row
    if set(observed_by_key) != set(expected_by_key):
        raise AuditError(name + ": missing or unexpected summary groups")
    checks = 0
    precision = PRECISION[name]
    tolerance = (Decimal(5).scaleb(-precision - 1) + Decimal("0.000000001")
                 if precision is not None else Decimal("0"))
    for key, expected_row in expected_by_key.items():
        actual = observed_by_key[key]
        for field, value in expected_row.items():
            if isinstance(value, (int, Decimal)):
                measured = D(actual[field])
                allowed = Decimal(0) if isinstance(value, int) else tolerance
                if abs(measured - D(value)) > allowed:
                    raise AuditError(f"{name}: {key}, {field}: numerical mismatch")
            elif value is None:
                if actual[field].strip().lower() not in ("", "nan"):
                    raise AuditError(f"{name}: {key}, {field}: expected undefined value")
            elif actual[field] != str(value):
                raise AuditError(f"{name}: {key}, {field}: value mismatch")
            checks += 1
    return checks


def read_summary(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def leave_one_out(values):
    values = [D(v) for v in values]
    if len(values) < 2:
        return None
    original = statistics.mean(values)
    means = [statistics.mean(values[:i] + values[i+1:]) for i in range(len(values))]
    return {
        "min_mean": min(means),
        "max_mean": max(means),
        "largest_absolute_shift": max(abs(m - original) for m in means),
    }


def sensitivity(data):
    """Descriptive robustness checks, not confidence intervals or significance tests."""
    result = {}
    for name, group_fields, metric in (
        ("latency.csv", ("tunnel",), "avg_ms"),
        ("throughput.csv", ("transfer_mib", "tunnel"), "throughput_mbps"),
        ("jitter.csv", ("target_mbps", "tunnel"), "measured_mbps"),
        ("jitter.csv", ("target_mbps", "tunnel"), "jitter_ms"),
    ):
        for key, group in sorted(group_rows(data[name], group_fields).items()):
            result[f"{name}:{metric}:{'/'.join(map(str, key))}"] = leave_one_out(
                r[metric] for r in group
            )
    return result


def differences(summary, key_field, metric):
    grouped = group_rows(summary, (key_field,))
    result = {}
    for (key,), rows in sorted(grouped.items()):
        by_tunnel = {r["tunnel"]: r for r in rows}
        if set(by_tunnel) != {"Tunnel1", "Tunnel2"}:
            raise AuditError("Tunnel comparison requires both tunnels")
        a, b = by_tunnel["Tunnel1"], by_tunnel["Tunnel2"]
        result[str(key)] = {
            "tunnel2_minus_tunnel1": D(b[metric]) - D(a[metric]),
            "tunnel2_over_tunnel1_pct": pct(b[metric], a[metric]),
        }
    return result


def audit_data(data, summaries):
    expected, costs = expected_tables(data)
    checks = {
        name: compare_table(name, summaries[name], rows)
        for name, rows in expected.items()
    }
    latency = expected["latency-statistical-summary.csv"]
    throughput = expected["throughput-statistical-summary.csv"]
    udp = expected["udp-jitter-statistical-summary.csv"]
    recovery = data["recovery.csv"]
    return {
        "reviewed_baseline": BASELINE,
        "table_field_checks": checks,
        "total_table_fields_checked": sum(checks.values()),
        "comparison_policy": "descriptive; no independence, normality or pairing assumed",
        "latency": latency,
        "tcp": throughput,
        "udp": udp,
        "recovery": recovery,
        "costs": costs,
        "latency_difference_ms": latency[1]["mean_avg_latency_ms"] - latency[0]["mean_avg_latency_ms"],
        "tcp_differences": differences(throughput, "transfer_mib", "mean_throughput_mbps"),
        "udp_differences": differences(udp, "target_mbps", "mean_measured_mbps"),
        "leave_one_out": sensitivity(data),
        "limitations": [
            "Latency summaries describe run averages, not individual-packet percentiles.",
            "Run numbers do not establish paired or simultaneous measurements.",
            "Small samples and sequential testing do not justify causal or population claims.",
            "Recovery contains one controlled event, so no recovery-time confidence interval is estimated.",
            "Packet loss is aggregated by packet counts, not by averaging run percentages.",
            "Cost breakdowns overlap; the VPC total is not added to the service total.",
            "The reporting period is not a measured VPN uptime or a monthly cost forecast.",
        ],
    }


def audit_repository(root):
    root = Path(root).resolve()
    if not root.is_dir():
        raise AuditError("Repository directory not found")
    def git(*args):
        result = subprocess.run(["git", *args], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if result.returncode != 0:
            raise AuditError("Git baseline check failed: " + args[0])
        return result.stdout.decode("utf-8", errors="strict").strip()
    if Path(git("rev-parse", "--show-toplevel")).resolve() != root:
        raise AuditError("Use the repository root")
    revision = git("rev-parse", "HEAD")
    inputs = [
        *("07-testing/results/processed/" + name for name in
          ("latency.csv", "throughput.csv", "jitter.csv", "recovery.csv",
           "cost.csv", "vpc-cost.csv")),
        *("07-testing/results/tables/" + name for name in TABLE_KEYS),
        "06-automation/python/src/validate_dataset.py",
        "06-automation/python/src/analyse_results.py",
        "06-automation/python/src/parse_results.py",
    ]
    result = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *inputs],
                            cwd=root, capture_output=True, text=True)
    if result.returncode != 0:
        raise AuditError("Reviewed analysis inputs have local changes; inspect them before auditing")
    validator_path = root / "06-automation/python/src/validate_dataset.py"
    if not validator_path.is_file():
        raise AuditError("Dataset validator missing from the repository")
    # Compile from bytes rather than importing a source file: no __pycache__
    # is created in the user's working tree.
    module = types.ModuleType("_dissertation_dataset_validator")
    module.__file__ = str(validator_path)
    exec(compile(validator_path.read_bytes(), str(validator_path), "exec"), module.__dict__)
    module.validate_repository(root, baseline=True)
    data = {
        name: module.read_dataset(root / module.PROCESSED / name, name, baseline=True)
        for name in module.SCHEMAS
    }
    summaries = {name: read_summary(root / TABLES / name) for name in TABLE_KEYS}
    report = audit_data(data, summaries)
    report["source_revision"] = revision
    return report


def json_default(value):
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError(type(value).__name__)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--json", action="store_true", help="Print the full audit as JSON")
    args = parser.parse_args(argv)
    sys.dont_write_bytecode = True
    try:
        report = audit_repository(args.repo)
    except (AuditError, ValueError, OSError, UnicodeError, csv.Error) as exc:
        print("STATISTICAL AUDIT FAILED: " + str(exc), file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, default=json_default))
    else:
        for name, count in report["table_field_checks"].items():
            print(f"PASS - {name}: {count} fields checked")
        print("STATISTICAL AUDIT: PASSED")
        print("All six published summaries agree with independent calculations.")
        print("No repository files written. No AWS commands executed.")
        print("The report is descriptive; no inferential claim has been established.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
