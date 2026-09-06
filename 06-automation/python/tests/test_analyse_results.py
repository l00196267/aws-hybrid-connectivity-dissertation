"""
test_analyse_results.py

Unit tests for the statistical analysis functions used by the
AWS Hybrid Connectivity dissertation.

Author: Willian Amaral
Project: Hybrid Data Centre-to-Cloud Connectivity Dissertation
"""

import math
import sys
from pathlib import Path

import pandas as pd
import pytest


# ---------------------------------------------------------------------
# Import project source module
# ---------------------------------------------------------------------

PYTHON_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PYTHON_ROOT / "src"

MODULE_PATH = SRC_DIR / "analyse_results.py"

if MODULE_PATH.exists():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "analyse_results",
        MODULE_PATH,
    )
    if spec is not None and spec.loader is not None:
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        coefficient_of_variation = module.coefficient_of_variation
        safe_percentage = module.safe_percentage
        summarise_udp_jitter = module.summarise_udp_jitter
    else:
        raise ImportError(f"Unable to load module from {MODULE_PATH}")
else:
    sys.path.insert(
        0,
        str(SRC_DIR),
    )

    import importlib

    module = importlib.import_module("analyse_results")
    coefficient_of_variation = module.coefficient_of_variation
    safe_percentage = module.safe_percentage
    summarise_udp_jitter = module.summarise_udp_jitter


# ---------------------------------------------------------------------
# coefficient_of_variation()
# ---------------------------------------------------------------------

def test_coefficient_of_variation_basic():
    """
    Confirm that coefficient of variation uses sample standard deviation.
    """

    series = pd.Series(
        [
            10.0,
            20.0,
            30.0,
        ]
    )

    result = coefficient_of_variation(
        series
    )

    expected_mean = series.mean()

    expected_std = series.std(
        ddof=1
    )

    expected = (
        expected_std
        / expected_mean
        * 100
    )

    assert result == pytest.approx(
        expected
    )


def test_coefficient_of_variation_zero_mean():
    """
    A zero mean must not cause division by zero.
    """

    series = pd.Series(
        [
            -1.0,
            0.0,
            1.0,
        ]
    )

    result = coefficient_of_variation(
        series
    )

    assert math.isnan(
        result
    )


def test_coefficient_of_variation_identical_values():
    """
    Identical values should produce zero variation.
    """

    series = pd.Series(
        [
            25.0,
            25.0,
            25.0,
            25.0,
        ]
    )

    result = coefficient_of_variation(
        series
    )

    assert result == pytest.approx(
        0.0
    )


# ---------------------------------------------------------------------
# safe_percentage()
# ---------------------------------------------------------------------

def test_safe_percentage_basic():
    """
    Confirm normal percentage calculation.
    """

    result = safe_percentage(
        25,
        100,
    )

    assert result == pytest.approx(
        25.0
    )


def test_safe_percentage_fraction():
    """
    Confirm percentage calculation for fractional values.
    """

    result = safe_percentage(
        1,
        4,
    )

    assert result == pytest.approx(
        25.0
    )


def test_safe_percentage_zero_denominator():
    """
    Division by zero must safely produce NaN.
    """

    result = safe_percentage(
        10,
        0,
    )

    assert math.isnan(
        result
    )


def test_safe_percentage_zero_numerator():
    """
    A zero numerator with valid denominator should return zero.
    """

    result = safe_percentage(
        0,
        100,
    )

    assert result == pytest.approx(
        0.0
    )


# ---------------------------------------------------------------------
# Dissertation-specific statistical behaviour
# ---------------------------------------------------------------------

def test_sample_standard_deviation_is_used():
    """
    Confirm the analysis uses sample rather than population deviation.

    Repeated experimental runs represent a sample of possible network
    behaviour, therefore ddof=1 is appropriate for descriptive analysis.
    """

    series = pd.Series(
        [
            40.0,
            42.0,
            44.0,
            46.0,
            48.0,
        ]
    )

    sample_std = series.std(
        ddof=1
    )

    population_std = series.std(
        ddof=0
    )

    result = coefficient_of_variation(
        series
    )

    expected_sample_cv = (
        sample_std
        / series.mean()
        * 100
    )

    population_cv = (
        population_std
        / series.mean()
        * 100
    )

    assert result == pytest.approx(
        expected_sample_cv
    )

    assert result != pytest.approx(
        population_cv
    )


def test_packet_loss_percentage_logic():
    """
    Validate the aggregate packet-loss formula used by latency analysis.
    """

    transmitted = 1000
    received = 997

    lost = (
        transmitted
        - received
    )

    result = safe_percentage(
        lost,
        transmitted,
    )

    assert lost == 3

    assert result == pytest.approx(
        0.3
    )


def test_vpn_cost_percentage_logic():
    """
    Validate the percentage calculation used in VPC cost analysis.
    """

    vpn_cost = 9.85
    total_vpc_cost = 11.81

    result = safe_percentage(
        vpn_cost,
        total_vpc_cost,
    )

    assert result == pytest.approx(
        83.4039,
        rel=1e-4,
    )


# ---------------------------------------------------------------------
# DataFrame statistical behaviour
# ---------------------------------------------------------------------

def test_latency_mean_calculation():
    """
    Validate arithmetic mean calculation for representative latency runs.
    """

    values = pd.Series(
        [
            20.0,
            22.0,
            24.0,
            26.0,
            28.0,
        ]
    )

    assert values.mean() == pytest.approx(
        24.0
    )


def test_latency_range_calculation():
    """
    Validate latency range calculation.
    """

    values = pd.Series(
        [
            18.0,
            20.0,
            21.0,
            25.0,
        ]
    )

    result = (
        values.max()
        - values.min()
    )

    assert result == pytest.approx(
        7.0
    )


def test_throughput_mean_calculation():
    """
    Validate mean TCP throughput calculation.
    """

    values = pd.Series(
        [
            80.0,
            82.0,
            84.0,
            86.0,
            88.0,
        ]
    )

    assert values.mean() == pytest.approx(
        84.0
    )
# ---------------------------------------------------------------------
# UDP statistical-analysis tests
# ---------------------------------------------------------------------

def _representative_udp_dataframe():
    """
    Build the complete synthetic 2 x 3 x 5 UDP experiment matrix.
    """

    records = []

    for tunnel_index, tunnel in enumerate(
        (
            "Tunnel1",
            "Tunnel2",
        )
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

                measured_mbps = (
                    target_mbps
                    - 0.10
                    - (run * 0.01)
                    - (tunnel_index * 0.005)
                )

                jitter_ms = (
                    0.10
                    + (target_mbps / 1000)
                    + (run * 0.01)
                    + (tunnel_index * 0.005)
                )

                lost_packets = (
                    1
                    if (
                        target_mbps == 100
                        and run == 5
                    )
                    else 0
                )

                total_packets = 10000

                packet_loss_percent = (
                    lost_packets
                    / total_packets
                    * 100
                )

                records.append(
                    {
                        "tunnel":
                            tunnel,

                        "target_mbps":
                            target_mbps,

                        "run":
                            run,

                        "measured_mbps":
                            measured_mbps,

                        "jitter_ms":
                            jitter_ms,

                        "lost_packets":
                            lost_packets,

                        "total_packets":
                            total_packets,

                        "packet_loss_percent":
                            packet_loss_percent,
                    }
                )

    return pd.DataFrame(
        records
    )


def test_udp_summary_complete_matrix():
    """
    Complete 30-run dataset should produce six statistical groups.
    """

    df = _representative_udp_dataframe()

    summary = summarise_udp_jitter(
        df
    )

    assert len(df) == 30
    assert len(summary) == 6

    assert set(
        summary["tunnel"]
    ) == {
        "Tunnel1",
        "Tunnel2",
    }

    assert set(
        summary["target_mbps"]
    ) == {
        10,
        50,
        100,
    }

    assert (
        summary["n_runs"]
        == 5
    ).all()


def test_udp_summary_uses_sample_standard_deviation():
    """
    UDP summary must use sample standard deviation (ddof=1).
    """

    df = _representative_udp_dataframe()

    summary = summarise_udp_jitter(
        df
    )

    source = df[
        (
            df["tunnel"]
            == "Tunnel1"
        )
        &
        (
            df["target_mbps"]
            == 10
        )
    ]

    result = summary[
        (
            summary["tunnel"]
            == "Tunnel1"
        )
        &
        (
            summary["target_mbps"]
            == 10
        )
    ].iloc[0]

    expected = (
        source["jitter_ms"]
        .std(
            ddof=1
        )
    )

    assert result[
        "std_dev_jitter_ms"
    ] == pytest.approx(
        expected,
        abs=1e-4,
    )


def test_udp_summary_aggregate_packet_loss():
    """
    Aggregate packet loss must use packet counts across all five runs.
    """

    df = _representative_udp_dataframe()

    summary = summarise_udp_jitter(
        df
    )

    result = summary[
        (
            summary["tunnel"]
            == "Tunnel1"
        )
        &
        (
            summary["target_mbps"]
            == 100
        )
    ].iloc[0]

    expected = (
        1
        / 50000
        * 100
    )

    assert result[
        "lost_packets"
    ] == 1

    assert result[
        "total_packets"
    ] == 50000

    assert result[
        "aggregate_packet_loss_pct"
    ] == pytest.approx(
        expected,
        abs=1e-4,
    )


def test_udp_summary_target_attainment():
    """
    Throughput attainment expresses achieved mean as target percentage.
    """

    df = _representative_udp_dataframe()

    summary = summarise_udp_jitter(
        df
    )

    source = df[
        (
            df["tunnel"]
            == "Tunnel2"
        )
        &
        (
            df["target_mbps"]
            == 50
        )
    ]

    result = summary[
        (
            summary["tunnel"]
            == "Tunnel2"
        )
        &
        (
            summary["target_mbps"]
            == 50
        )
    ].iloc[0]

    expected = (
        source[
            "measured_mbps"
        ].mean()
        / 50
        * 100
    )

    assert result[
        "mean_target_attainment_pct"
    ] == pytest.approx(
        expected,
        abs=1e-4,
    )


def test_udp_summary_rejects_incomplete_matrix():
    """
    Missing experimental runs must cause the analysis to fail loudly.
    """

    df = (
        _representative_udp_dataframe()
        .iloc[:-1]
        .copy()
    )

    with pytest.raises(
        ValueError,
        match="exactly 30 measurements",
    ):
        summarise_udp_jitter(
            df
        )
