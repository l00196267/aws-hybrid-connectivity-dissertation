"""Regression tests for the final repeated-recovery dataset."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest


PYTHON_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PYTHON_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(
        0,
        str(SRC_DIR),
    )

from final_recovery_dataset import (  # noqa: E402
    EXPECTED_FILENAMES,
    MANIFEST_FILE,
    RAW_DIR,
    build_dataset,
    build_manifest,
    summarise_dataset,
)


def test_final_recovery_has_exactly_five_valid_runs():
    dataframe = build_dataset()

    assert dataframe["run"].tolist() == [
        1,
        2,
        3,
        4,
        5,
    ]

    assert len(dataframe) == 5


def test_final_recovery_exact_observed_measurements():
    dataframe = build_dataset()

    assert dataframe[
        "data_plane_interruption_s"
    ].tolist() == pytest.approx(
        [
            0.6,
            0.2,
            0.2,
            0.6,
            0.2,
        ],
        abs=1e-9,
    )

    assert dataframe[
        "complete_dual_tunnel_recovery_s"
    ].tolist() == pytest.approx(
        [
            0.792561,
            0.539565,
            0.547045,
            0.846930,
            0.516976,
        ],
        abs=1e-6,
    )

    assert dataframe[
        "poll_observations"
    ].tolist() == [
        2,
        2,
        2,
        3,
        2,
    ]


def test_final_recovery_packet_accounting():
    dataframe = build_dataset()

    assert dataframe[
        "packets_transmitted"
    ].tolist() == [
        300,
        300,
        300,
        300,
        300,
    ]

    assert dataframe[
        "packets_received"
    ].tolist() == [
        297,
        299,
        299,
        297,
        299,
    ]

    assert dataframe[
        "packets_lost"
    ].tolist() == [
        3,
        1,
        1,
        3,
        1,
    ]

    assert (
        dataframe[
            "packets_transmitted"
        ].sum()
        == 1500
    )

    assert (
        dataframe[
            "packets_received"
        ].sum()
        == 1491
    )

    assert (
        dataframe[
            "packets_lost"
        ].sum()
        == 9
    )


def test_final_recovery_operational_contract():
    dataframe = build_dataset()

    assert (
        dataframe[
            "restart_exit_code"
        ]
        == 0
    ).all()

    assert (
        dataframe[
            "restart_stderr_bytes"
        ]
        == 156
    ).all()

    assert (
        dataframe[
            "loss_interval_associated_with_recovery"
        ]
    ).all()

    assert (
        dataframe[
            "pre_selected_device"
        ]
        == "Tunnel1"
    ).all()

    assert (
        dataframe[
            "final_selected_device"
        ]
        == "Tunnel1"
    ).all()

    for column in (
        "final_tunnel1_ike",
        "final_tunnel1_child",
        "final_tunnel2_ike",
        "final_tunnel2_child",
    ):
        assert (
            dataframe[column]
            == 1
        ).all()


def test_final_recovery_stabilization():
    dataframe = build_dataset()

    observed = (
        dataframe[
            "pre_run_stabilization_s"
        ]
        .dropna()
        .tolist()
    )

    assert observed == pytest.approx(
        [
            32.437319,
            32.365041,
            33.943531,
            32.337358,
        ],
        abs=1e-6,
    )

    assert all(
        value >= 29.5
        for value in observed
    )


def test_final_recovery_statistics_match_scientific_validation():
    dataframe = build_dataset()
    summary = summarise_dataset(
        dataframe
    ).set_index(
        "metric"
    )

    data = summary.loc[
        "data_plane_interruption_s"
    ]

    assert data["n"] == 5
    assert data["mean"] == pytest.approx(
        0.360000,
        abs=1e-6,
    )
    assert data["median"] == pytest.approx(
        0.200000,
        abs=1e-6,
    )
    assert data["sample_sd"] == pytest.approx(
        0.219089,
        abs=1e-6,
    )
    assert data["minimum"] == pytest.approx(
        0.200000,
        abs=1e-6,
    )
    assert data["maximum"] == pytest.approx(
        0.600000,
        abs=1e-6,
    )
    assert data["q1"] == pytest.approx(
        0.200000,
        abs=1e-6,
    )
    assert data["q3"] == pytest.approx(
        0.600000,
        abs=1e-6,
    )

    control = summary.loc[
        "complete_dual_tunnel_recovery_s"
    ]

    assert control["n"] == 5
    assert control["mean"] == pytest.approx(
        0.648615,
        abs=1e-6,
    )
    assert control["median"] == pytest.approx(
        0.547045,
        abs=1e-6,
    )
    assert control["sample_sd"] == pytest.approx(
        0.157787,
        abs=1e-6,
    )
    assert control["minimum"] == pytest.approx(
        0.516976,
        abs=1e-6,
    )
    assert control["maximum"] == pytest.approx(
        0.846930,
        abs=1e-6,
    )

    delta = summary.loc[
        "control_minus_interruption_s"
    ]

    assert delta["mean"] == pytest.approx(
        0.288615,
        abs=1e-6,
    )

    loss = summary.loc[
        "packet_loss_pct"
    ]

    assert loss["mean"] == pytest.approx(
        0.600000,
        abs=1e-6,
    )


def test_final_recovery_manifest_is_deterministic_and_complete():
    dataframe = build_dataset()

    first = build_manifest(
        dataframe
    )

    second = build_manifest(
        dataframe
    )

    assert first == second

    assert first[
        "accepted_runs"
    ] == 5

    assert first[
        "excluded_runs_in_final_dataset"
    ] == 0

    assert first[
        "dataset_status"
    ] == "scientifically_valid"

    assert [
        Path(item["path"]).name
        for item in first["raw_files"]
    ] == EXPECTED_FILENAMES

    assert first[
        "aggregate_icmp"
    ][
        "packets_transmitted"
    ] == 1500

    assert first[
        "aggregate_icmp"
    ][
        "packets_received"
    ] == 1491

    assert first[
        "aggregate_icmp"
    ][
        "packets_lost"
    ] == 9

    for item in first["raw_files"]:
        path = (
            Path(__file__).resolve().parents[3]
            / item["path"]
        )

        assert path.stat().st_size == item[
            "bytes"
        ]

        assert hashlib.sha256(
            path.read_bytes()
        ).hexdigest() == item[
            "sha256"
        ]