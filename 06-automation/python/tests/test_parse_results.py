"""
test_parse_results.py

Unit tests for the experimental evidence parsers used by the
AWS Hybrid Connectivity dissertation.

The tests validate that representative raw evidence is converted into
the expected structured measurements.

Author: Willian Amaral
Project: Hybrid Data Centre-to-Cloud Connectivity Dissertation
"""

import json
import sys
from pathlib import Path

import pytest

# pyright: reportMissingImports=false


# ---------------------------------------------------------------------
# Import project source module
# ---------------------------------------------------------------------

PYTHON_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PYTHON_ROOT / "src"

for candidate in (SRC_DIR, PYTHON_ROOT):
    if candidate.exists() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from parse_results import (  # noqa: E402, F401
    parse_latency,
    parse_throughput,
    parse_recovery,
    parse_cost_json,
    parse_udp_jitter,
)


# ---------------------------------------------------------------------
# Latency parser tests
# ---------------------------------------------------------------------

def test_parse_latency_single_run(tmp_path):
    """
    Confirm that one Linux ping experiment is parsed correctly.
    """

    evidence = """
RUN 1

PING 10.20.1.10 (10.20.1.10) 56(84) bytes of data.

--- 10.20.1.10 ping statistics ---
100 packets transmitted, 100 received, 0% packet loss, time 99142ms
rtt min/avg/max/mdev = 20.100/22.500/27.900/1.250 ms
"""

    file_path = tmp_path / "latency.txt"

    file_path.write_text(
        evidence,
        encoding="utf-8",
    )

    df = parse_latency(
        file_path,
        "Tunnel1",
    )

    assert len(df) == 1

    row = df.iloc[0]

    assert row["tunnel"] == "Tunnel1"
    assert row["run"] == 1
    assert row["packets_transmitted"] == 100
    assert row["packets_received"] == 100
    assert row["packet_loss_pct"] == pytest.approx(0.0)
    assert row["min_ms"] == pytest.approx(20.100)
    assert row["avg_ms"] == pytest.approx(22.500)
    assert row["max_ms"] == pytest.approx(27.900)
    assert row["mdev_ms"] == pytest.approx(1.250)


def test_parse_latency_multiple_runs(tmp_path):
    """
    Confirm repeated ping runs are parsed independently.
    """

    evidence = """
RUN 1

10 packets transmitted, 10 received, 0% packet loss
rtt min/avg/max/mdev = 20.000/21.000/22.000/0.500 ms

RUN 2

10 packets transmitted, 9 received, 10% packet loss
rtt min/avg/max/mdev = 23.000/24.000/25.000/0.750 ms
"""

    file_path = tmp_path / "latency-multiple.txt"

    file_path.write_text(
        evidence,
        encoding="utf-8",
    )

    df = parse_latency(
        file_path,
        "Tunnel2",
    )

    assert len(df) == 2

    assert list(df["run"]) == [
        1,
        2,
    ]

    assert list(df["tunnel"]) == [
        "Tunnel2",
        "Tunnel2",
    ]

    assert df.iloc[0]["avg_ms"] == pytest.approx(21.0)
    assert df.iloc[1]["avg_ms"] == pytest.approx(24.0)

    assert df.iloc[1]["packet_loss_pct"] == pytest.approx(10.0)


# ---------------------------------------------------------------------
# Throughput parser tests
# ---------------------------------------------------------------------

def test_parse_throughput_single_run(tmp_path):
    """
    Confirm TCP throughput evidence is parsed correctly.
    """

    evidence = """
RUN 1

Sent       : 64.00 MiB
Time       : 6.40 seconds
Throughput : 80.00 Mbps
"""

    file_path = tmp_path / "throughput.txt"

    file_path.write_text(
        evidence,
        encoding="utf-8",
    )

    df = parse_throughput(
        file_path,
        "Tunnel1",
        64,
    )

    assert len(df) == 1

    row = df.iloc[0]

    assert row["tunnel"] == "Tunnel1"
    assert row["run"] == 1
    assert row["transfer_mib"] == 64
    assert row["sent_mib"] == pytest.approx(64.0)
    assert row["time_seconds"] == pytest.approx(6.4)
    assert row["throughput_mbps"] == pytest.approx(80.0)


def test_parse_throughput_multiple_runs(tmp_path):
    """
    Confirm repeated throughput measurements are preserved.
    """

    evidence = """
RUN 1

Sent       : 256.00 MiB
Time       : 20.00 seconds
Throughput : 102.40 Mbps

RUN 2

Sent       : 256.00 MiB
Time       : 18.00 seconds
Throughput : 113.78 Mbps
"""

    file_path = tmp_path / "throughput-multiple.txt"

    file_path.write_text(
        evidence,
        encoding="utf-8",
    )

    df = parse_throughput(
        file_path,
        "Tunnel2",
        256,
    )

    assert len(df) == 2

    assert list(df["run"]) == [
        1,
        2,
    ]

    assert all(
        df["transfer_mib"] == 256
    )

    assert df.iloc[0]["throughput_mbps"] == pytest.approx(
        102.40
    )

    assert df.iloc[1]["throughput_mbps"] == pytest.approx(
        113.78
    )


# ---------------------------------------------------------------------
# Recovery parser tests
# ---------------------------------------------------------------------

def test_parse_recovery(tmp_path):
    """
    Confirm controlled Customer Gateway restart evidence is parsed.
    """

    evidence = """
Controlled strongSwan restart experiment

100 packets transmitted
98 packets received
2 packets lost
2% packet loss

Probe interval: 200 ms

Observed data-plane interruption was approximately 3.2 seconds.

Approximate complete dual-tunnel recovery: 31.5 seconds
"""

    file_path = tmp_path / "recovery.txt"

    file_path.write_text(
        evidence,
        encoding="utf-8",
    )

    df = parse_recovery(
        file_path
    )

    assert len(df) == 1

    row = df.iloc[0]

    assert row["experiment"] == (
        "strongSwan controlled restart"
    )

    assert row["packets_transmitted"] == 100
    assert row["packets_received"] == 98
    assert row["packets_lost"] == 2

    assert row["packet_loss_pct"] == pytest.approx(
        2.0
    )

    assert row["probe_interval_ms"] == 200

    assert (
        row[
            "observed_data_plane_interruption_s"
        ]
        == pytest.approx(3.2)
    )

    assert (
        row[
            "complete_dual_tunnel_recovery_s"
        ]
        == pytest.approx(31.5)
    )


# ---------------------------------------------------------------------
# Cost Explorer JSON parser tests
# ---------------------------------------------------------------------

def test_parse_cost_json(tmp_path):
    """
    Confirm AWS Cost Explorer grouped JSON is converted correctly.
    """

    data = {
        "ResultsByTime": [
            {
                "TimePeriod": {
                    "Start": "2026-08-01",
                    "End": "2026-09-01",
                },
                "Groups": [
                    {
                        "Keys": [
                            "Amazon Virtual Private Cloud"
                        ],
                        "Metrics": {
                            "UnblendedCost": {
                                "Amount": "11.81",
                                "Unit": "USD",
                            }
                        },
                    },
                    {
                        "Keys": [
                            "Amazon EC2"
                        ],
                        "Metrics": {
                            "UnblendedCost": {
                                "Amount": "3.30",
                                "Unit": "USD",
                            }
                        },
                    },
                ],
            }
        ]
    }

    file_path = tmp_path / "cost.json"

    with file_path.open(
        "w",
        encoding="utf-16",
    ) as file:
        json.dump(
            data,
            file,
        )

    df = parse_cost_json(
        file_path,
        "service",
    )

    assert len(df) == 2

    assert list(df["service"]) == [
        "Amazon Virtual Private Cloud",
        "Amazon EC2",
    ]

    assert df.iloc[0]["cost_usd"] == pytest.approx(
        11.81
    )

    assert df.iloc[1]["cost_usd"] == pytest.approx(
        3.30
    )

    assert df.iloc[0]["unit"] == "USD"

    assert df.iloc[0]["period_start"] == (
        "2026-08-01"
    )

    assert df.iloc[0]["period_end"] == (
        "2026-09-01"
    )


def test_parse_cost_json_excludes_zero_cost(tmp_path):
    """
    Zero-cost categories should be excluded by default.
    """

    data = {
        "ResultsByTime": [
            {
                "TimePeriod": {
                    "Start": "2026-08-01",
                    "End": "2026-09-01",
                },
                "Groups": [
                    {
                        "Keys": [
                            "Amazon VPC"
                        ],
                        "Metrics": {
                            "UnblendedCost": {
                                "Amount": "10.00",
                                "Unit": "USD",
                            }
                        },
                    },
                    {
                        "Keys": [
                            "Zero Cost Service"
                        ],
                        "Metrics": {
                            "UnblendedCost": {
                                "Amount": "0",
                                "Unit": "USD",
                            }
                        },
                    },
                ],
            }
        ]
    }

    file_path = tmp_path / "cost-zero.json"

    with file_path.open(
        "w",
        encoding="utf-16",
    ) as file:
        json.dump(
            data,
            file,
        )

    df = parse_cost_json(
        file_path,
        "service",
    )

    assert len(df) == 1

    assert df.iloc[0]["service"] == (
        "Amazon VPC"
    )


def test_parse_cost_json_include_zero(tmp_path):
    """
    Zero-cost categories can be retained when explicitly requested.
    """

    data = {
        "ResultsByTime": [
            {
                "TimePeriod": {
                    "Start": "2026-08-01",
                    "End": "2026-09-01",
                },
                "Groups": [
                    {
                        "Keys": [
                            "Amazon VPC"
                        ],
                        "Metrics": {
                            "UnblendedCost": {
                                "Amount": "0",
                                "Unit": "USD",
                            }
                        },
                    }
                ],
            }
        ]
    }

    file_path = tmp_path / "cost-include-zero.json"

    with file_path.open(
        "w",
        encoding="utf-16",
    ) as file:
        json.dump(
            data,
            file,
        )

    df = parse_cost_json(
        file_path,
        "service",
        include_zero=True,
    )

    assert len(df) == 1

    assert df.iloc[0]["cost_usd"] == pytest.approx(
        0.0
    )


# ---------------------------------------------------------------------
# UDP jitter and packet-loss parser tests
# ---------------------------------------------------------------------

def _write_udp_json(
    file_path,
    bits_per_second=10_000_000,
    jitter_ms=0.125,
    lost_packets=0,
    packets=9000,
    lost_percent=0.0,
):
    """
    Write representative iperf3 UDP receiver-side JSON evidence.
    """

    data = {
        "start": {},
        "intervals": [],
        "end": {
            "sum_received": {
                "seconds": 10.0,
                "bytes": 12_500_000,
                "bits_per_second": bits_per_second,
                "jitter_ms": jitter_ms,
                "lost_packets": lost_packets,
                "packets": packets,
                "lost_percent": lost_percent,
                "sender": False,
            }
        },
    }

    file_path.write_text(
        json.dumps(data),
        encoding="utf-8",
    )


def test_parse_udp_jitter_single_run(tmp_path):
    """
    Confirm one receiver-side UDP measurement is parsed correctly.
    """

    file_path = (
        tmp_path
        / "Tunnel1_10Mbps_run01.json"
    )

    _write_udp_json(
        file_path,
        bits_per_second=9_990_000,
        jitter_ms=0.119,
        lost_packets=0,
        packets=9171,
        lost_percent=0.0,
    )

    df = parse_udp_jitter(
        tmp_path,
        require_complete=False,
    )

    assert len(df) == 1

    row = df.iloc[0]

    assert row["tunnel"] == "Tunnel1"
    assert row["target_mbps"] == 10
    assert row["run"] == 1

    assert row["measured_mbps"] == pytest.approx(
        9.99
    )

    assert row["jitter_ms"] == pytest.approx(
        0.119
    )

    assert row["lost_packets"] == 0
    assert row["total_packets"] == 9171

    assert row["packet_loss_percent"] == pytest.approx(
        0.0
    )


def test_parse_udp_jitter_rejects_bad_filename(tmp_path):
    """
    Reject UDP evidence that does not follow the experiment naming scheme.
    """

    file_path = (
        tmp_path
        / "udp-result.json"
    )

    _write_udp_json(
        file_path
    )

    with pytest.raises(
        ValueError,
        match="Unexpected UDP evidence filename",
    ):
        parse_udp_jitter(
            tmp_path,
            require_complete=False,
        )


def test_parse_udp_jitter_rejects_iperf_error(tmp_path):
    """
    Reject iperf3 JSON that explicitly reports an execution error.
    """

    file_path = (
        tmp_path
        / "Tunnel1_10Mbps_run01.json"
    )

    file_path.write_text(
        json.dumps(
            {
                "error": "simulated iperf3 failure"
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="iperf3 reported an error",
    ):
        parse_udp_jitter(
            tmp_path,
            require_complete=False,
        )


def test_parse_udp_jitter_requires_receiver_summary(tmp_path):
    """
    Receiver-side summary is mandatory for jitter and packet loss.
    """

    file_path = (
        tmp_path
        / "Tunnel2_50Mbps_run03.json"
    )

    file_path.write_text(
        json.dumps(
            {
                "start": {},
                "end": {
                    "sum": {}
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="end.sum_received",
    ):
        parse_udp_jitter(
            tmp_path,
            require_complete=False,
        )


def test_parse_udp_jitter_rejects_duplicate_run(tmp_path):
    """
    Reject duplicate tunnel/rate/run combinations.
    """

    first_directory = (
        tmp_path
        / "first"
    )

    second_directory = (
        tmp_path
        / "second"
    )

    first_directory.mkdir()
    second_directory.mkdir()

    filename = (
        "Tunnel1_10Mbps_run01.json"
    )

    _write_udp_json(
        first_directory
        / filename
    )

    _write_udp_json(
        second_directory
        / filename
    )

    with pytest.raises(
        ValueError,
        match="Duplicate UDP experiment",
    ):
        parse_udp_jitter(
            tmp_path,
            require_complete=False,
        )


def test_parse_udp_jitter_complete_dataset(tmp_path):
    """
    Accept the complete 2-tunnel x 3-rate x 5-run experiment matrix.
    """

    for tunnel in (
        "Tunnel1",
        "Tunnel2",
    ):

        for target_mbps in (
            10,
            50,
            100,
        ):

            for run in range(
                1,
                6,
            ):

                filename = (
                    f"{tunnel}_"
                    f"{target_mbps}Mbps_"
                    f"run{run:02d}.json"
                )

                _write_udp_json(
                    tmp_path
                    / filename,
                    bits_per_second=(
                        target_mbps
                        * 1_000_000
                    ),
                )

    df = parse_udp_jitter(
        tmp_path
    )

    assert len(df) == 30

    assert set(
        df["tunnel"]
    ) == {
        "Tunnel1",
        "Tunnel2",
    }

    assert set(
        df["target_mbps"]
    ) == {
        10,
        50,
        100,
    }

    assert set(
        df["run"]
    ) == {
        1,
        2,
        3,
        4,
        5,
    }
