"""
parse_results.py

Parse experimental evidence from the AWS hybrid-connectivity dissertation
and convert selected raw text evidence into structured CSV datasets.

The parser intentionally reads the original experimental evidence rather
than embedding measured results directly in the analysis code.

Author: Willian Amaral
Project: Hybrid Data Centre-to-Cloud Connectivity Dissertation
"""

from pathlib import Path
import re

import pandas as pd
import json

# ---------------------------------------------------------------------
# Repository paths
# ---------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[3]

PERFORMANCE_DIR = (
    REPO_ROOT / "10-evidence" / "performance" / "sprint-10"
)

OPERATIONS_DIR = (
    REPO_ROOT / "10-evidence" / "operations" / "sprint-11"
)

OUTPUT_DIR = (
    REPO_ROOT / "07-testing" / "results" / "processed"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------
# Latency parser
# ---------------------------------------------------------------------

def parse_latency(file_path: Path, tunnel: str) -> pd.DataFrame:
    """Parse repeated Linux ping summary statistics."""

    text = file_path.read_text(encoding="utf-8", errors="replace")

    run_pattern = re.compile(
        r"RUN\s+(\d+).*?"
        r"(\d+)\s+packets transmitted,\s+"
        r"(\d+)\s+received,\s+"
        r"([\d.]+)%\s+packet loss.*?"
        r"rtt min/avg/max/mdev = "
        r"([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+)\s+ms",
        re.DOTALL,
    )

    records = []

    for match in run_pattern.finditer(text):
        records.append(
            {
                "tunnel": tunnel,
                "run": int(match.group(1)),
                "packets_transmitted": int(match.group(2)),
                "packets_received": int(match.group(3)),
                "packet_loss_pct": float(match.group(4)),
                "min_ms": float(match.group(5)),
                "avg_ms": float(match.group(6)),
                "max_ms": float(match.group(7)),
                "mdev_ms": float(match.group(8)),
            }
        )

    return pd.DataFrame(records)


# ---------------------------------------------------------------------
# Throughput parser
# ---------------------------------------------------------------------

def parse_throughput(
    file_path: Path,
    tunnel: str,
    transfer_mib: int,
) -> pd.DataFrame:
    """Parse repeated TCP throughput measurements."""

    text = file_path.read_text(encoding="utf-8", errors="replace")

    run_pattern = re.compile(
        r"RUN\s+(\d+).*?"
        r"Sent\s+:\s+([\d.]+)\s+MiB.*?"
        r"Time\s+:\s+([\d.]+)\s+seconds.*?"
        r"Throughput\s+:\s+([\d.]+)\s+Mbps",
        re.DOTALL,
    )

    records = []

    for match in run_pattern.finditer(text):
        records.append(
            {
                "tunnel": tunnel,
                "run": int(match.group(1)),
                "transfer_mib": transfer_mib,
                "sent_mib": float(match.group(2)),
                "time_seconds": float(match.group(3)),
                "throughput_mbps": float(match.group(4)),
            }
        )

    return pd.DataFrame(records)


# ---------------------------------------------------------------------
# Recovery parser
# ---------------------------------------------------------------------

def parse_recovery(file_path: Path) -> pd.DataFrame:
    """Parse the controlled strongSwan restart recovery experiment."""

    text = file_path.read_text(encoding="utf-8", errors="replace")

    transmitted = re.search(
        r"(\d+)\s+packets transmitted", text
    )

    received = re.search(
        r"(\d+)\s+packets received", text
    )

    lost = re.search(
        r"(\d+)\s+packets lost", text
    )

    loss_pct = re.search(
        r"([\d.]+)%\s+packet loss", text
    )

    probe_interval = re.search(
        r"Probe interval:\s*(\d+)\s*ms", text
    )

    data_interruption = re.search(
        r"approximately\s+([\d.]+)\s+seconds", text
    )

    complete_recovery = re.search(
        r"Approximate complete dual-tunnel recovery:\s*"
        r"([\d.]+)\s+seconds",
        text,
    )

    record = {
        "experiment": "strongSwan controlled restart",
        "packets_transmitted": (
            int(transmitted.group(1)) if transmitted else None
        ),
        "packets_received": (
            int(received.group(1)) if received else None
        ),
        "packets_lost": (
            int(lost.group(1)) if lost else None
        ),
        "packet_loss_pct": (
            float(loss_pct.group(1)) if loss_pct else None
        ),
        "probe_interval_ms": (
            int(probe_interval.group(1)) if probe_interval else None
        ),
        "observed_data_plane_interruption_s": (
            float(data_interruption.group(1))
            if data_interruption
            else None
        ),
        "complete_dual_tunnel_recovery_s": (
            float(complete_recovery.group(1))
            if complete_recovery
            else None
        ),
    }

    return pd.DataFrame([record])


# ---------------------------------------------------------------------
# Cost parser
# ---------------------------------------------------------------------

def parse_cost_json(
    file_path: Path,
    category_column: str,
    include_zero: bool = False,
) -> pd.DataFrame:
    """Parse AWS Cost Explorer grouped JSON evidence."""

    with file_path.open(
        "r",
        encoding="utf-16",
    ) as file:
        data = json.load(file)

    records = []

    for result in data.get("ResultsByTime", []):

        period = result.get("TimePeriod", {})

        start_date = period.get("Start")
        end_date = period.get("End")

        for group in result.get("Groups", []):

            keys = group.get("Keys", [])

            if not keys:
                continue

            category = keys[0]

            metric = (
                group
                .get("Metrics", {})
                .get("UnblendedCost", {})
            )

            amount = float(
                metric.get("Amount", 0)
            )

            unit = metric.get(
                "Unit",
                "USD",
            )

            if not include_zero and amount == 0:
                continue

            records.append(
                {
                    category_column: category,
                    "cost_usd": amount,
                    "unit": unit,
                    "period_start": start_date,
                    "period_end": end_date,
                }
            )

    return pd.DataFrame(records)

# ---------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------

def main() -> None:

    print("AWS Hybrid Connectivity - Evidence Parser")
    print("=" * 50)

    # Latency ---------------------------------------------------------

    latency_t1 = parse_latency(
        PERFORMANCE_DIR / "S10-002-tunnel1-repeated-latency.txt",
        "Tunnel1",
    )

    latency_t2 = parse_latency(
        PERFORMANCE_DIR / "S10-003-tunnel2-repeated-latency.txt",
        "Tunnel2",
    )

    latency = pd.concat(
        [latency_t1, latency_t2],
        ignore_index=True,
    )

    latency.to_csv(
        OUTPUT_DIR / "latency.csv",
        index=False,
    )

    # 64 MiB throughput ----------------------------------------------

    throughput_t1 = parse_throughput(
        PERFORMANCE_DIR / "S10-015-tunnel1-repeated-throughput.txt",
        "Tunnel1",
        64,
    )

    throughput_t2 = parse_throughput(
        PERFORMANCE_DIR / "S10-016-tunnel2-repeated-throughput.txt",
        "Tunnel2",
        64,
    )

    # 256 MiB throughput ---------------------------------------------

    throughput_256_t1 = parse_throughput(
        PERFORMANCE_DIR / "S10-019-tunnel1-256mb-throughput.txt",
        "Tunnel1",
        256,
    )

    throughput_256_t2 = parse_throughput(
        PERFORMANCE_DIR / "S10-020-tunnel2-256mb-throughput.txt",
        "Tunnel2",
        256,
    )

    throughput = pd.concat(
        [
            throughput_t1,
            throughput_t2,
            throughput_256_t1,
            throughput_256_t2,
        ],
        ignore_index=True,
    )

    throughput.to_csv(
        OUTPUT_DIR / "throughput.csv",
        index=False,
    )

    # Recovery --------------------------------------------------------

    recovery = parse_recovery(
        OPERATIONS_DIR / "S11-012-strongswan-recovery-analysis.txt"
    )

    recovery.to_csv(
        OUTPUT_DIR / "recovery.csv",
        index=False,
    )

    # Cost ------------------------------------------------------------

    # Cost ------------------------------------------------------------

    cost = parse_cost_json(
        OPERATIONS_DIR / "S11-015-august-cost-by-service.json",
        "service",
    )

    cost.to_csv(
        OUTPUT_DIR / "cost.csv",
        index=False,
    )

    vpc_cost = parse_cost_json(
        OPERATIONS_DIR / "S11-017-vpc-cost-by-usage-type.json",
        "usage_type",
    )

    vpc_cost.to_csv(
        OUTPUT_DIR / "vpc-cost.csv",
        index=False,
    )
    # Validation ------------------------------------------------------

    print(f"Latency records:    {len(latency)}")
    print(f"Throughput records: {len(throughput)}")
    print(f"Recovery records:   {len(recovery)}")
    print(f"Cost records:       {len(cost)}")
    print(f"VPC cost records:   {len(vpc_cost)}")

    print()
    print(f"Output directory: {OUTPUT_DIR}")
    print("Parsing completed.")


if __name__ == "__main__":
    main()