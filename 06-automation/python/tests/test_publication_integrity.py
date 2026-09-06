"""
Integration tests for the publication-ready experimental evidence.

These tests sit above the individual parser and calculation unit tests.
I added them to confirm that the evidence retained in the repository can
still reproduce the datasets and UDP statistical results used in the
dissertation.

The intention is to protect the evidence chain:

sanitized iperf3 JSON
    -> manifest integrity
    -> Python parser
    -> committed jitter.csv
    -> statistical analysis
    -> committed statistical summary

Author: Willian Amaral
Project: AWS Hybrid Connectivity Dissertation
"""

import csv
import hashlib
import sys
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal


# ---------------------------------------------------------------------
# Repository paths
# ---------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[3]

PYTHON_ROOT = (
    REPO_ROOT
    / "06-automation"
    / "python"
)

SRC_DIR = (
    PYTHON_ROOT
    / "src"
)

for candidate in (
    SRC_DIR,
    PYTHON_ROOT,
):
    if (
        candidate.exists()
        and str(candidate) not in sys.path
    ):
        sys.path.insert(
            0,
            str(candidate),
        )


from parse_results import parse_udp_jitter  # noqa: E402
from analyse_results import summarise_udp_jitter  # noqa: E402


UDP_EVIDENCE_DIR = (
    REPO_ROOT
    / "10-evidence"
    / "performance"
    / "sprint-17"
    / "udp-jitter"
)

UDP_MANIFEST = (
    UDP_EVIDENCE_DIR
    / "S17-UDP-SANITIZATION-MANIFEST.csv"
)

COMMITTED_JITTER_CSV = (
    REPO_ROOT
    / "07-testing"
    / "results"
    / "processed"
    / "jitter.csv"
)

COMMITTED_UDP_SUMMARY = (
    REPO_ROOT
    / "07-testing"
    / "results"
    / "tables"
    / "udp-jitter-statistical-summary.csv"
)


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

def _read_manifest():
    """
    Read the publication manifest without changing repository evidence.
    """

    with UDP_MANIFEST.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as handle:

        return list(
            csv.DictReader(
                handle
            )
        )


def _sha256(file_path):
    """
    Return the SHA256 digest for one retained evidence file.
    """

    digest = hashlib.sha256()

    with file_path.open(
        "rb"
    ) as handle:

        for block in iter(
            lambda: handle.read(
                1024 * 1024
            ),
            b"",
        ):
            digest.update(
                block
            )

    return digest.hexdigest()


def _sort_udp_frame(df):
    """
    Apply the deterministic order used for dataset comparison.
    """

    return (
        df.sort_values(
            [
                "tunnel",
                "target_mbps",
                "run",
            ]
        )
        .reset_index(
            drop=True
        )
    )


# ---------------------------------------------------------------------
# Publication evidence integrity
# ---------------------------------------------------------------------

def test_udp_public_evidence_manifest_integrity():
    """
    Confirm that the 30 publication JSON files still match the SHA256
    values recorded when the sanitised dataset was created.

    This protects the public evidence from unnoticed modification after
    the experimental collection and sanitisation stages.
    """

    rows = _read_manifest()

    assert len(rows) == 30

    manifest_files = {
        row["file"]
        for row in rows
    }

    public_json_files = {
        path.name
        for path in UDP_EVIDENCE_DIR.glob(
            "*.json"
        )
    }

    assert public_json_files == manifest_files

    for row in rows:

        evidence_file = (
            UDP_EVIDENCE_DIR
            / row["file"]
        )

        assert evidence_file.is_file()

        observed_sha256 = _sha256(
            evidence_file
        )

        assert (
            observed_sha256
            == row[
                "sanitized_sha256"
            ]
        )


def test_udp_public_evidence_complete_matrix():
    """
    Confirm that the publication dataset contains the exact experimental
    matrix used for the dissertation:

    2 tunnels x 3 offered rates x 5 repeated runs = 30 observations.
    """

    rows = _read_manifest()

    observed = {
        (
            row["tunnel"],
            int(
                row["target_mbps"]
            ),
            int(
                row["run"]
            ),
        )
        for row in rows
    }

    expected = {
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

    assert observed == expected
    assert len(observed) == 30


# ---------------------------------------------------------------------
# Parser reproducibility
# ---------------------------------------------------------------------

def test_udp_parser_reproduces_committed_jitter_csv():
    """
    Re-run the UDP parser against the publication JSON evidence and
    confirm that it reproduces the committed jitter.csv dataset.

    This validates the evidence-to-dataset stage rather than testing only
    a synthetic parser example.
    """

    observed = parse_udp_jitter(
        UDP_EVIDENCE_DIR,
        require_complete=True,
    )

    expected = pd.read_csv(
        COMMITTED_JITTER_CSV
    )

    observed = _sort_udp_frame(
        observed
    )

    expected = _sort_udp_frame(
        expected
    )

    assert list(
        observed.columns
    ) == list(
        expected.columns
    )

    assert_frame_equal(
        observed,
        expected,
        check_dtype=False,
        check_exact=False,
        rtol=1e-12,
        atol=1e-12,
    )


# ---------------------------------------------------------------------
# Statistical-analysis reproducibility
# ---------------------------------------------------------------------

def test_udp_analysis_reproduces_committed_summary():
    """
    Re-run the UDP statistical analysis from the committed processed
    dataset and confirm that it reproduces the published statistical
    summary used for Results and Analysis.

    This validates the dataset-to-finding stage of the evidence chain.
    """

    dataset = pd.read_csv(
        COMMITTED_JITTER_CSV
    )

    observed = summarise_udp_jitter(
        dataset
    )

    expected = pd.read_csv(
        COMMITTED_UDP_SUMMARY
    )

    sort_columns = [
        "tunnel",
        "target_mbps",
    ]

    observed = (
        observed.sort_values(
            sort_columns
        )
        .reset_index(
            drop=True
        )
    )

    expected = (
        expected.sort_values(
            sort_columns
        )
        .reset_index(
            drop=True
        )
    )

    observed = observed[
        expected.columns
    ]

    assert_frame_equal(
        observed,
        expected,
        check_dtype=False,
        check_exact=False,
        rtol=1e-9,
        atol=1e-9,
    )
