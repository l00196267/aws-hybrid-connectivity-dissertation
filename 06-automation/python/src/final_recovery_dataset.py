"""
Build the final repeated-recovery dataset from the five validated raw runs.

The module reads the original sanitized evidence directly. It does not
embed experimental result rows in the publication pipeline.

Author: Willian Amaral
Project: AWS Hybrid Connectivity Dissertation
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pandas as pd


REPO_ROOT = Path(__file__).resolve().parents[3]

RAW_DIR = (
    REPO_ROOT
    / "10-evidence"
    / "reliability"
    / "final-recovery"
)

PROCESSED_FILE = (
    REPO_ROOT
    / "07-testing"
    / "results"
    / "processed"
    / "recovery-final.csv"
)

SUMMARY_FILE = (
    REPO_ROOT
    / "07-testing"
    / "results"
    / "tables"
    / "recovery-final-statistical-summary.csv"
)

MANIFEST_FILE = (
    RAW_DIR
    / "recovery-final-manifest.json"
)

EXPERIMENT_REVISION = (
    "950e8742f6754da0bc17ebb05dde1f992afbdea5"
)

EXPECTED_FILENAMES = [
    f"recovery-run-{run:02d}.txt"
    for run in range(1, 6)
]

IPV4_LITERAL = re.compile(
    r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)"
)

POLL_PATTERN = re.compile(
    r"^POLL_EPOCH=(?P<epoch>[0-9.]+)"
    r"\s+ATTEMPT=(?P<attempt>\d+)"
    r"\s+T1_IKE=(?P<t1i>[01])"
    r"\s+T1_CHILD=(?P<t1c>[01])"
    r"\s+T2_IKE=(?P<t2i>[01])"
    r"\s+T2_CHILD=(?P<t2c>[01])$",
    re.MULTILINE,
)

REPLY_PATTERN = re.compile(
    r"^\[(?P<epoch>[0-9.]+)\]\s+"
    r"\d+\s+bytes from \[AWS-PRIVATE-EC2\]:"
    r"\s+icmp_seq=(?P<seq>\d+)\b",
    re.MULTILINE,
)

PING_SUMMARY_PATTERN = re.compile(
    r"^(?P<tx>\d+)\s+packets transmitted,\s+"
    r"(?P<rx>\d+)\s+(?:packets\s+)?received,.*?"
    r"(?P<loss>[0-9.]+)%\s+packet loss",
    re.MULTILINE,
)


def _single_field(text: str, name: str) -> str:
    pattern = re.compile(
        rf"^{re.escape(name)}=(.*)$",
        re.MULTILINE,
    )
    matches = pattern.findall(text)

    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly one {name} field; "
            f"found {len(matches)}."
        )

    return matches[0].strip()


def _integer_field(text: str, name: str) -> int:
    value = _single_field(text, name)

    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(
            f"{name} is not an integer."
        ) from exc


def _float_field(text: str, name: str) -> float:
    value = _single_field(text, name)

    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(
            f"{name} is not numeric."
        ) from exc


def _sha256(path: Path) -> str:
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def _longest_missing_sequence(
    received_sequences: set[int],
    probe_count: int,
) -> tuple[int, int, int]:
    longest_count = 0
    longest_start = 0
    longest_end = 0

    current_count = 0
    current_start = 0

    for sequence in range(
        1,
        probe_count + 1,
    ):
        if sequence not in received_sequences:

            if current_count == 0:
                current_start = sequence

            current_count += 1

            if current_count > longest_count:
                longest_count = current_count
                longest_start = current_start
                longest_end = sequence

        else:
            current_count = 0
            current_start = 0

    return (
        longest_count,
        longest_start,
        longest_end,
    )


def parse_recovery_run(file_path: Path) -> dict:
    filename_match = re.fullmatch(
        r"recovery-run-(\d{2})\.txt",
        file_path.name,
    )

    if filename_match is None:
        raise ValueError(
            f"Unexpected recovery filename: {file_path.name}"
        )

    expected_run = int(
        filename_match.group(1)
    )

    text = file_path.read_text(
        encoding="utf-8",
        errors="strict",
    )

    if not text.strip():
        raise ValueError(
            f"{file_path.name}: empty evidence file."
        )

    if IPV4_LITERAL.search(text):
        raise ValueError(
            f"{file_path.name}: literal IPv4 address retained."
        )

    run = _integer_field(
        text,
        "RUN",
    )

    if run != expected_run:
        raise ValueError(
            f"{file_path.name}: RUN field does not "
            "match filename."
        )

    probe_interval_s = _float_field(
        text,
        "PROBE_INTERVAL_SECONDS",
    )

    probe_count = _integer_field(
        text,
        "PROBE_COUNT",
    )

    baseline_s = _float_field(
        text,
        "BASELINE_SECONDS",
    )

    poll_interval_s = _float_field(
        text,
        "CONTROL_PLANE_POLL_SECONDS",
    )

    recovery_timeout_s = _float_field(
        text,
        "RECOVERY_TIMEOUT_SECONDS",
    )

    if (
        abs(probe_interval_s - 0.2) > 1e-12
        or probe_count != 300
        or abs(baseline_s - 5.0) > 1e-12
        or abs(poll_interval_s - 0.25) > 1e-12
        or abs(recovery_timeout_s - 30.0) > 1e-12
    ):
        raise ValueError(
            f"{file_path.name}: protocol mismatch."
        )

    required_pre = (
        "TUNNEL1_IKE",
        "TUNNEL1_CHILD",
        "TUNNEL2_IKE",
        "TUNNEL2_CHILD",
    )

    for field in required_pre:
        if _integer_field(text, field) != 1:
            raise ValueError(
                f"{file_path.name}: unhealthy pre-state {field}."
            )

    pre_route = _single_field(
        text,
        "PRE_SELECTED_DEVICE",
    )

    if pre_route != "Tunnel1":
        raise ValueError(
            f"{file_path.name}: pre-run route is not Tunnel1."
        )

    restart_exit_code = _integer_field(
        text,
        "RESTART_EXIT_CODE",
    )

    restart_stderr_bytes = _integer_field(
        text,
        "RESTART_STDERR_BYTES",
    )

    if restart_exit_code != 0:
        raise ValueError(
            f"{file_path.name}: restart failed."
        )

    if restart_stderr_bytes < 0:
        raise ValueError(
            f"{file_path.name}: invalid restart stderr byte count."
        )

    forbidden_markers = (
        "RESTART_COMMAND=FAILED",
        "REMOTE_STDERR_PRESENT=TRUE",
        "CONTROL_PLANE_RECOVERY=TIMEOUT",
        "PING_PROCESS=FAILED_BEFORE_RESTART",
    )

    for marker in forbidden_markers:
        if marker in text:
            raise ValueError(
                f"{file_path.name}: forbidden marker {marker}."
            )

    ping_exit_code = _integer_field(
        text,
        "PING_EXIT_CODE",
    )

    if ping_exit_code != 0:
        raise ValueError(
            f"{file_path.name}: ping process failed."
        )

    required_final = (
        "FINAL_TUNNEL1_IKE",
        "FINAL_TUNNEL1_CHILD",
        "FINAL_TUNNEL2_IKE",
        "FINAL_TUNNEL2_CHILD",
    )

    final_states = {}

    for field in required_final:
        value = _integer_field(
            text,
            field,
        )

        if value != 1:
            raise ValueError(
                f"{file_path.name}: unhealthy final state {field}."
            )

        final_states[field] = value

    final_route = _single_field(
        text,
        "FINAL_SELECTED_DEVICE",
    )

    if final_route != "Tunnel1":
        raise ValueError(
            f"{file_path.name}: final route is not Tunnel1."
        )

    if text.count("--- END RUN ---") != 1:
        raise ValueError(
            f"{file_path.name}: invalid run-completion marker."
        )

    ping_started = _float_field(
        text,
        "PING_STARTED_EPOCH",
    )

    restart_initiated = _float_field(
        text,
        "RESTART_INITIATED_EPOCH",
    )

    restart_returned = _float_field(
        text,
        "RESTART_RETURNED_EPOCH",
    )

    both_recovered = _float_field(
        text,
        "BOTH_TUNNELS_RECOVERED_EPOCH",
    )

    ping_finished = _float_field(
        text,
        "PING_FINISHED_EPOCH",
    )

    run_end = _float_field(
        text,
        "RUN_END_EPOCH",
    )

    if not (
        ping_started
        < restart_initiated
        <= restart_returned
        <= both_recovered
        <= ping_finished
        <= run_end
    ):
        raise ValueError(
            f"{file_path.name}: invalid temporal ordering."
        )

    observed_baseline_s = (
        restart_initiated
        - ping_started
    )

    if observed_baseline_s < 4.95:
        raise ValueError(
            f"{file_path.name}: baseline below tolerance."
        )

    restart_duration_s = (
        restart_returned
        - restart_initiated
    )

    control_plane_recovery_s = (
        both_recovered
        - restart_initiated
    )

    if not (
        0 <= control_plane_recovery_s <= 31.0
    ):
        raise ValueError(
            f"{file_path.name}: implausible control-plane recovery."
        )

    polls = list(
        POLL_PATTERN.finditer(text)
    )

    if not polls:
        raise ValueError(
            f"{file_path.name}: no recovery polls."
        )

    for index, poll in enumerate(
        polls,
        start=1,
    ):
        if int(
            poll.group("attempt")
        ) != index:
            raise ValueError(
                f"{file_path.name}: non-sequential poll attempts."
            )

    first_healthy_poll = None

    for poll in polls:
        states = (
            poll.group("t1i"),
            poll.group("t1c"),
            poll.group("t2i"),
            poll.group("t2c"),
        )

        if states == (
            "1",
            "1",
            "1",
            "1",
        ):
            first_healthy_poll = float(
                poll.group("epoch")
            )
            break

    if first_healthy_poll is None:
        raise ValueError(
            f"{file_path.name}: no fully healthy recovery poll."
        )

    if abs(
        first_healthy_poll
        - both_recovered
    ) > 0.001:
        raise ValueError(
            f"{file_path.name}: recovery marker does not "
            "match first healthy poll."
        )

    summary = PING_SUMMARY_PATTERN.search(
        text
    )

    if summary is None:
        raise ValueError(
            f"{file_path.name}: ICMP summary unavailable."
        )

    transmitted = int(
        summary.group("tx")
    )

    received = int(
        summary.group("rx")
    )

    reported_loss_pct = float(
        summary.group("loss")
    )

    if transmitted != probe_count:
        raise ValueError(
            f"{file_path.name}: transmitted count mismatch."
        )

    if not 0 <= received <= transmitted:
        raise ValueError(
            f"{file_path.name}: invalid receive count."
        )

    reply_times: dict[int, float] = {}

    for reply in REPLY_PATTERN.finditer(
        text
    ):
        sequence = int(
            reply.group("seq")
        )

        epoch = float(
            reply.group("epoch")
        )

        if not 1 <= sequence <= probe_count:
            raise ValueError(
                f"{file_path.name}: ICMP sequence outside range."
            )

        if sequence in reply_times:
            raise ValueError(
                f"{file_path.name}: duplicate ICMP sequence."
            )

        reply_times[sequence] = epoch

    if len(reply_times) != received:
        raise ValueError(
            f"{file_path.name}: reply-line count differs "
            "from ping summary."
        )

    received_sequences = set(
        reply_times
    )

    missing_sequences = [
        sequence
        for sequence in range(
            1,
            probe_count + 1,
        )
        if sequence not in received_sequences
    ]

    lost = transmitted - received

    if len(missing_sequences) != lost:
        raise ValueError(
            f"{file_path.name}: sequence accounting mismatch."
        )

    calculated_loss_pct = (
        lost
        / transmitted
        * 100.0
    )

    if abs(
        reported_loss_pct
        - calculated_loss_pct
    ) > 0.01:
        raise ValueError(
            f"{file_path.name}: reported and calculated "
            "packet-loss percentages differ."
        )

    (
        longest_missed_probes,
        longest_start,
        longest_end,
    ) = _longest_missing_sequence(
        received_sequences,
        probe_count,
    )

    data_plane_interruption_s = (
        longest_missed_probes
        * probe_interval_s
    )

    loss_interval_associated = True

    if longest_missed_probes > 0:
        left_sequence = longest_start - 1
        right_sequence = longest_end + 1

        if (
            left_sequence < 1
            or right_sequence > probe_count
            or left_sequence not in reply_times
            or right_sequence not in reply_times
        ):
            raise ValueError(
                f"{file_path.name}: loss burst lacks "
                "bounding ICMP replies."
            )

        left_epoch = reply_times[
            left_sequence
        ]

        right_epoch = reply_times[
            right_sequence
        ]

        loss_interval_associated = (
            left_epoch <= both_recovered
            and right_epoch >= restart_initiated
        )

        if not loss_interval_associated:
            raise ValueError(
                f"{file_path.name}: longest ICMP-loss interval "
                "does not overlap the recovery window."
            )

    return {
        "run": run,
        "probe_interval_s": probe_interval_s,
        "probe_count": probe_count,
        "baseline_protocol_s": baseline_s,
        "observed_baseline_s": observed_baseline_s,
        "control_plane_poll_interval_s": poll_interval_s,
        "recovery_timeout_s": recovery_timeout_s,
        "restart_duration_s": restart_duration_s,
        "restart_exit_code": restart_exit_code,
        "restart_stderr_bytes": restart_stderr_bytes,
        "poll_observations": len(polls),
        "packets_transmitted": transmitted,
        "packets_received": received,
        "packets_lost": lost,
        "packet_loss_pct": calculated_loss_pct,
        "longest_missed_probes": longest_missed_probes,
        "data_plane_interruption_s": data_plane_interruption_s,
        "complete_dual_tunnel_recovery_s": control_plane_recovery_s,
        "control_minus_interruption_s": (
            control_plane_recovery_s
            - data_plane_interruption_s
        ),
        "loss_interval_associated_with_recovery": (
            loss_interval_associated
        ),
        "pre_selected_device": pre_route,
        "final_selected_device": final_route,
        "final_tunnel1_ike": final_states[
            "FINAL_TUNNEL1_IKE"
        ],
        "final_tunnel1_child": final_states[
            "FINAL_TUNNEL1_CHILD"
        ],
        "final_tunnel2_ike": final_states[
            "FINAL_TUNNEL2_IKE"
        ],
        "final_tunnel2_child": final_states[
            "FINAL_TUNNEL2_CHILD"
        ],
        "ping_started_epoch": ping_started,
        "run_end_epoch": run_end,
    }


def build_dataset(
    raw_dir: Path = RAW_DIR,
) -> pd.DataFrame:
    files = sorted(
        raw_dir.glob(
            "recovery-run-*.txt"
        )
    )

    if [
        path.name
        for path in files
    ] != EXPECTED_FILENAMES:
        raise ValueError(
            "Final recovery dataset must contain exactly "
            "recovery-run-01.txt through recovery-run-05.txt."
        )

    records = [
        parse_recovery_run(
            path
        )
        for path in files
    ]

    dataframe = pd.DataFrame(
        records
    ).sort_values(
        "run",
        ignore_index=True,
    )

    if dataframe["run"].tolist() != [
        1,
        2,
        3,
        4,
        5,
    ]:
        raise ValueError(
            "Recovery run identifiers are not unique 1-5."
        )

    stabilization = [
        None
    ]

    for index in range(
        1,
        len(dataframe),
    ):
        gap = (
            dataframe.loc[
                index,
                "ping_started_epoch",
            ]
            - dataframe.loc[
                index - 1,
                "run_end_epoch",
            ]
        )

        if gap < 29.5:
            raise ValueError(
                "Between-run stabilization interval "
                "is below protocol tolerance."
            )

        stabilization.append(
            gap
        )

    dataframe[
        "pre_run_stabilization_s"
    ] = stabilization

    return dataframe


def _statistics_row(
    metric: str,
    values: pd.Series,
    resolution_s: float | None,
) -> dict:
    values = values.astype(
        float
    )

    mean = float(
        values.mean()
    )

    sample_sd = float(
        values.std(
            ddof=1
        )
    )

    cv_pct = None

    if abs(mean) > 1e-12:
        cv_pct = (
            sample_sd
            / abs(mean)
            * 100.0
        )

    return {
        "metric": metric,
        "n": len(values),
        "mean": mean,
        "median": float(
            values.median()
        ),
        "sample_sd": sample_sd,
        "minimum": float(
            values.min()
        ),
        "maximum": float(
            values.max()
        ),
        "q1": float(
            values.quantile(
                0.25,
                interpolation="linear",
            )
        ),
        "q3": float(
            values.quantile(
                0.75,
                interpolation="linear",
            )
        ),
        "iqr": float(
            values.quantile(
                0.75,
                interpolation="linear",
            )
            - values.quantile(
                0.25,
                interpolation="linear",
            )
        ),
        "cv_pct": cv_pct,
        "resolution_s": resolution_s,
    }


def summarise_dataset(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    return pd.DataFrame(
        [
            _statistics_row(
                "data_plane_interruption_s",
                dataframe[
                    "data_plane_interruption_s"
                ],
                0.2,
            ),
            _statistics_row(
                "complete_dual_tunnel_recovery_s",
                dataframe[
                    "complete_dual_tunnel_recovery_s"
                ],
                0.25,
            ),
            _statistics_row(
                "control_minus_interruption_s",
                dataframe[
                    "control_minus_interruption_s"
                ],
                None,
            ),
            _statistics_row(
                "packet_loss_pct",
                dataframe[
                    "packet_loss_pct"
                ],
                None,
            ),
        ]
    )


def build_manifest(
    dataframe: pd.DataFrame,
) -> dict:
    raw_files = []

    for filename in EXPECTED_FILENAMES:
        path = RAW_DIR / filename

        raw_files.append(
            {
                "path": path.relative_to(
                    REPO_ROOT
                ).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": _sha256(
                    path
                ),
            }
        )

    derived_files = []

    for path in (
        PROCESSED_FILE,
        SUMMARY_FILE,
    ):
        derived_files.append(
            {
                "path": path.relative_to(
                    REPO_ROOT
                ).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": _sha256(
                    path
                ),
            }
        )

    transmitted = int(
        dataframe[
            "packets_transmitted"
        ].sum()
    )

    received = int(
        dataframe[
            "packets_received"
        ].sum()
    )

    lost = (
        transmitted
        - received
    )

    return {
        "schema_version": 1,
        "dataset": (
            "final repeated strongSwan recovery experiment"
        ),
        "dataset_status": (
            "scientifically_valid"
        ),
        "accepted_runs": 5,
        "excluded_runs_in_final_dataset": 0,
        "experiment_revision": EXPERIMENT_REVISION,
        "protocol": {
            "probe_interval_seconds": 0.2,
            "probe_count_per_run": 300,
            "baseline_seconds": 5,
            "control_plane_poll_seconds": 0.25,
            "recovery_timeout_seconds": 30,
            "between_run_stabilization_seconds": 30,
        },
        "statistics_policy": {
            "standard_deviation": "sample_ddof_1",
            "quartiles": (
                "linear_interpolation_p_times_n_minus_1"
            ),
            "data_plane_metric": (
                "longest_consecutive_missed_replies_"
                "times_probe_interval"
            ),
            "control_plane_metric": (
                "restart_initiated_to_first_poll_with_"
                "both_tunnels_ike_and_child_restored"
            ),
        },
        "aggregate_icmp": {
            "packets_transmitted": transmitted,
            "packets_received": received,
            "packets_lost": lost,
            "packet_loss_pct": (
                lost
                / transmitted
                * 100.0
            ),
        },
        "raw_files": raw_files,
        "derived_files": derived_files,
    }


def write_outputs() -> tuple[
    pd.DataFrame,
    pd.DataFrame,
    dict,
]:
    dataframe = build_dataset()
    summary = summarise_dataset(
        dataframe
    )

    PROCESSED_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    SUMMARY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataframe.to_csv(
        PROCESSED_FILE,
        index=False,
        float_format="%.6f",
        lineterminator="\n",
    )

    summary.to_csv(
        SUMMARY_FILE,
        index=False,
        float_format="%.6f",
        lineterminator="\n",
    )

    manifest = build_manifest(
        dataframe
    )

    MANIFEST_FILE.write_text(
        json.dumps(
            manifest,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )

    return (
        dataframe,
        summary,
        manifest,
    )


def main() -> None:
    dataframe, summary, manifest = (
        write_outputs()
    )

    print(
        "FINAL_RECOVERY_DATASET_ROWS="
        f"{len(dataframe)}"
    )

    print(
        "FINAL_RECOVERY_SUMMARY_ROWS="
        f"{len(summary)}"
    )

    print(
        "FINAL_RECOVERY_RAW_FILES="
        f"{len(manifest['raw_files'])}"
    )

    print(
        "FINAL_RECOVERY_DATASET_STATUS="
        f"{manifest['dataset_status']}"
    )


if __name__ == "__main__":
    main()