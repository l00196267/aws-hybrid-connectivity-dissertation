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

UDP_EVIDENCE_DIR = (
    REPO_ROOT
    / "10-evidence"
    / "performance"
    / "sprint-17"
    / "udp-jitter"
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
# UDP jitter and packet-loss parser
# ---------------------------------------------------------------------

UDP_FILENAME_PATTERN = re.compile(
    r"^(Tunnel[12])_(10|50|100)Mbps_run(0[1-5])\.json$"
)


def _udp_numeric_field(
    summary: dict,
    field_name: str,
    file_path: Path,
) -> float:
    """Return one required numeric iperf3 UDP summary field."""

    if field_name not in summary:
        raise ValueError(
            f"{file_path.name}: missing UDP field "
            f"'{field_name}'."
        )

    value = summary[field_name]

    if isinstance(value, bool) or not isinstance(
        value,
        (int, float),
    ):
        raise ValueError(
            f"{file_path.name}: UDP field "
            f"'{field_name}' is not numeric."
        )

    return float(value)


def parse_udp_jitter(
    directory: Path,
    require_complete: bool = True,
) -> pd.DataFrame:
    """
    Parse iperf3 UDP JSON evidence.

    Receiver-side ``end.sum_received`` is treated as the authoritative
    source for throughput, jitter and packet-loss measurements.

    Expected filenames follow:

        Tunnel1_10Mbps_run01.json
        Tunnel2_100Mbps_run05.json

    With ``require_complete=True`` the complete experimental matrix is
    required:

        2 tunnels x 3 target rates x 5 runs = 30 measurements.
    """

    directory = Path(directory)

    if not directory.exists():
        raise ValueError(
            f"UDP evidence directory does not exist: {directory}"
        )

    if not directory.is_dir():
        raise ValueError(
            f"UDP evidence path is not a directory: {directory}"
        )

    json_files = sorted(
        directory.rglob("*.json")
    )

    if not json_files:
        raise ValueError(
            "No UDP JSON evidence files were found."
        )

    records = []
    seen_experiments = set()

    for file_path in json_files:

        match = UDP_FILENAME_PATTERN.fullmatch(
            file_path.name
        )

        if match is None:
            raise ValueError(
                "Unexpected UDP evidence filename: "
                f"{file_path.name}"
            )

        tunnel = match.group(1)
        target_mbps = int(match.group(2))
        run = int(match.group(3))

        experiment_key = (
            tunnel,
            target_mbps,
            run,
        )

        if experiment_key in seen_experiments:
            raise ValueError(
                "Duplicate UDP experiment detected: "
                f"{experiment_key}"
            )

        seen_experiments.add(
            experiment_key
        )

        try:
            with file_path.open(
                "r",
                encoding="utf-8",
            ) as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"{file_path.name}: invalid JSON."
            ) from exc

        if not isinstance(data, dict):
            raise ValueError(
                f"{file_path.name}: JSON root must be an object."
            )

        if data.get("error"):
            raise ValueError(
                f"{file_path.name}: iperf3 reported an error."
            )

        end = data.get("end")

        if not isinstance(
            end,
            dict,
        ):
            raise ValueError(
                f"{file_path.name}: missing iperf3 end section."
            )

        summary = end.get(
            "sum_received"
        )

        if not isinstance(
            summary,
            dict,
        ):
            raise ValueError(
                f"{file_path.name}: missing "
                "end.sum_received section."
            )

        bits_per_second = _udp_numeric_field(
            summary,
            "bits_per_second",
            file_path,
        )

        jitter_ms = _udp_numeric_field(
            summary,
            "jitter_ms",
            file_path,
        )

        lost_packets = _udp_numeric_field(
            summary,
            "lost_packets",
            file_path,
        )

        total_packets = _udp_numeric_field(
            summary,
            "packets",
            file_path,
        )

        packet_loss_percent = _udp_numeric_field(
            summary,
            "lost_percent",
            file_path,
        )

        if bits_per_second < 0:
            raise ValueError(
                f"{file_path.name}: negative throughput."
            )

        if jitter_ms < 0:
            raise ValueError(
                f"{file_path.name}: negative jitter."
            )

        if lost_packets < 0:
            raise ValueError(
                f"{file_path.name}: negative lost packet count."
            )

        if total_packets < 0:
            raise ValueError(
                f"{file_path.name}: negative packet count."
            )

        if not lost_packets.is_integer():
            raise ValueError(
                f"{file_path.name}: lost packet count "
                "must be an integer."
            )

        if not total_packets.is_integer():
            raise ValueError(
                f"{file_path.name}: packet count "
                "must be an integer."
            )

        if lost_packets > total_packets:
            raise ValueError(
                f"{file_path.name}: lost packets exceed "
                "total packets."
            )

        if not 0 <= packet_loss_percent <= 100:
            raise ValueError(
                f"{file_path.name}: packet-loss percentage "
                "outside 0-100 range."
            )

        records.append(
            {
                "tunnel": tunnel,
                "target_mbps": target_mbps,
                "run": run,
                "measured_mbps": (
                    bits_per_second / 1_000_000
                ),
                "jitter_ms": jitter_ms,
                "lost_packets": int(
                    lost_packets
                ),
                "total_packets": int(
                    total_packets
                ),
                "packet_loss_percent": (
                    packet_loss_percent
                ),
            }
        )

    if require_complete:

        expected_experiments = {
            (
                tunnel,
                target_mbps,
                run,
            )
            for tunnel in (
                "Tunnel1",
                "Tunnel2",
            )
            for target_mbps in (
                10,
                50,
                100,
            )
            for run in range(
                1,
                6,
            )
        }

        missing = (
            expected_experiments
            - seen_experiments
        )

        unexpected = (
            seen_experiments
            - expected_experiments
        )

        if (
            len(records) != 30
            or missing
            or unexpected
        ):
            raise ValueError(
                "Incomplete UDP experiment dataset. "
                f"records={len(records)}, "
                f"missing={len(missing)}, "
                f"unexpected={len(unexpected)}"
            )

    dataframe = pd.DataFrame(
        records
    )

    dataframe = dataframe.sort_values(
        by=[
            "tunnel",
            "target_mbps",
            "run",
        ],
        ignore_index=True,
    )

    return dataframe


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

    # UDP jitter and packet loss -------------------------------------

    jitter = parse_udp_jitter(
        UDP_EVIDENCE_DIR,
        require_complete=True,
    )

    jitter.to_csv(
        OUTPUT_DIR / "jitter.csv",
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
    print(f"UDP jitter records:   {len(jitter)}")
    print(f"Recovery records:   {len(recovery)}")
    print(f"Cost records:       {len(cost)}")
    print(f"VPC cost records:   {len(vpc_cost)}")

    print()
    print(f"Output directory: {OUTPUT_DIR}")
    print("Parsing completed.")


if __name__ == "__main__":
    main()