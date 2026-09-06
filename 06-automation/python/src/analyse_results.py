"""
analyse_results.py

Generate dissertation-ready statistical tables and figures from the
processed experimental datasets produced by parse_results.py.

The analysis intentionally operates on structured datasets generated
from the original experimental evidence. This maintains traceability
between raw evidence, processed measurements, statistical analysis,
tables, and dissertation figures.

Author: Willian Amaral
Project: Hybrid Data Centre-to-Cloud Connectivity Dissertation
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


# ---------------------------------------------------------------------
# Repository paths
# ---------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[3]

PROCESSED_DIR = (
    REPO_ROOT
    / "07-testing"
    / "results"
    / "processed"
)

TABLES_DIR = (
    REPO_ROOT
    / "07-testing"
    / "results"
    / "tables"
)

CHARTS_DIR = (
    REPO_ROOT
    / "07-testing"
    / "results"
    / "charts"
)

TABLES_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

CHARTS_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ---------------------------------------------------------------------
# General validation helpers
# ---------------------------------------------------------------------

def load_processed_csv(
    filename: str,
    required_columns: list[str],
) -> pd.DataFrame:
    """
    Load a processed CSV dataset and validate its required structure.

    Raises:
        FileNotFoundError:
            If the expected processed dataset does not exist.

        ValueError:
            If the dataset is empty or required columns are missing.
    """

    file_path = PROCESSED_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {file_path}"
        )

    df = pd.read_csv(file_path)

    if df.empty:
        raise ValueError(
            f"Processed dataset is empty: {file_path}"
        )

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{filename} is missing required columns: "
            f"{', '.join(missing_columns)}"
        )

    return df


def coefficient_of_variation(
    series: pd.Series,
) -> float:
    """
    Return the sample coefficient of variation as a percentage.

    CV = sample standard deviation / mean * 100
    """

    mean = series.mean()

    if mean == 0:
        return float("nan")

    return (
        series.std(ddof=1)
        / mean
        * 100
    )


def safe_percentage(
    numerator: float,
    denominator: float,
) -> float:
    """Return a percentage while protecting against division by zero."""

    if denominator == 0:
        return float("nan")

    return (
        numerator
        / denominator
        * 100
    )


# ---------------------------------------------------------------------
# Latency analysis
# ---------------------------------------------------------------------

def analyse_latency() -> pd.DataFrame:
    """
    Generate descriptive statistics for repeated latency experiments.

    Statistics include:
    - number of runs;
    - mean;
    - median;
    - sample standard deviation;
    - minimum;
    - maximum;
    - range;
    - coefficient of variation;
    - aggregate packet loss;
    - highest observed RTT.
    """

    df = load_processed_csv(
        "latency.csv",
        [
            "tunnel",
            "run",
            "packets_transmitted",
            "packets_received",
            "packet_loss_pct",
            "min_ms",
            "avg_ms",
            "max_ms",
            "mdev_ms",
        ],
    )

    records = []

    for tunnel, group in df.groupby(
        "tunnel",
        sort=True,
    ):

        values = group["avg_ms"]

        packets_transmitted = (
            group["packets_transmitted"].sum()
        )

        packets_received = (
            group["packets_received"].sum()
        )

        packets_lost = (
            packets_transmitted
            - packets_received
        )

        overall_packet_loss = safe_percentage(
            packets_lost,
            packets_transmitted,
        )

        records.append(
            {
                "tunnel": tunnel,
                "n_runs": len(values),

                "mean_avg_latency_ms":
                    values.mean(),

                "median_avg_latency_ms":
                    values.median(),

                "std_dev_ms":
                    values.std(ddof=1),

                "min_run_average_ms":
                    values.min(),

                "max_run_average_ms":
                    values.max(),

                "range_ms":
                    values.max()
                    - values.min(),

                "coefficient_variation_pct":
                    coefficient_of_variation(
                        values
                    ),

                "packets_transmitted":
                    packets_transmitted,

                "packets_received":
                    packets_received,

                "packets_lost":
                    packets_lost,

                "overall_packet_loss_pct":
                    overall_packet_loss,

                "highest_observed_rtt_ms":
                    group["max_ms"].max(),
            }
        )

    summary = pd.DataFrame(
        records
    )

    numeric_columns = (
        summary
        .select_dtypes(
            include="number"
        )
        .columns
    )

    summary[numeric_columns] = (
        summary[numeric_columns]
        .round(3)
    )

    output_file = (
        TABLES_DIR
        / "latency-statistical-summary.csv"
    )

    summary.to_csv(
        output_file,
        index=False,
    )

    return df


def latency_run_chart(
    df: pd.DataFrame,
) -> None:
    """
    Plot average round-trip latency for each experimental run.
    """

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    for tunnel, group in df.groupby(
        "tunnel",
        sort=True,
    ):

        group = group.sort_values(
            "run"
        )

        ax.plot(
            group["run"],
            group["avg_ms"],
            marker="o",
            linewidth=2,
            label=tunnel,
        )

    ax.set_title(
        "Repeated Average Latency Across "
        "AWS Site-to-Site VPN Tunnels"
    )

    ax.set_xlabel(
        "Experimental Run"
    )

    ax.set_ylabel(
        "Average Round-Trip Time (ms)"
    )

    ax.set_xticks(
        sorted(
            df["run"].unique()
        )
    )

    ax.grid(
        True,
        alpha=0.3,
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR
        / "latency-by-run.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR
        / "latency-by-run.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


def latency_boxplot(
    df: pd.DataFrame,
) -> None:
    """
    Visualise dispersion of run-average latency measurements.
    """

    tunnels = sorted(
        df["tunnel"].unique()
    )

    data = [
        df.loc[
            df["tunnel"] == tunnel,
            "avg_ms",
        ]
        for tunnel in tunnels
    ]

    fig, ax = plt.subplots(
        figsize=(7, 5.5)
    )

    ax.boxplot(
        data,
        labels=tunnels,
        showmeans=True,
    )

    ax.set_title(
        "Distribution of Run-Average "
        "Latency by VPN Tunnel"
    )

    ax.set_xlabel(
        "VPN Tunnel"
    )

    ax.set_ylabel(
        "Average Round-Trip Time (ms)"
    )

    ax.grid(
        True,
        axis="y",
        alpha=0.3,
    )

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR
        / "latency-distribution.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR
        / "latency-distribution.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


# ---------------------------------------------------------------------
# Throughput analysis
# ---------------------------------------------------------------------

def analyse_throughput() -> pd.DataFrame:
    """
    Generate descriptive statistics for repeated TCP throughput tests.

    Measurements are analysed separately by:
    - tunnel;
    - transfer size.
    """

    df = load_processed_csv(
        "throughput.csv",
        [
            "tunnel",
            "run",
            "transfer_mib",
            "sent_mib",
            "time_seconds",
            "throughput_mbps",
        ],
    )

    records = []

    grouped = df.groupby(
        [
            "transfer_mib",
            "tunnel",
        ],
        sort=True,
    )

    for (
        transfer_mib,
        tunnel,
    ), group in grouped:

        values = (
            group[
                "throughput_mbps"
            ]
        )

        records.append(
            {
                "transfer_mib":
                    transfer_mib,

                "tunnel":
                    tunnel,

                "n_runs":
                    len(values),

                "mean_throughput_mbps":
                    values.mean(),

                "median_throughput_mbps":
                    values.median(),

                "std_dev_mbps":
                    values.std(ddof=1),

                "min_throughput_mbps":
                    values.min(),

                "max_throughput_mbps":
                    values.max(),

                "range_mbps":
                    values.max()
                    - values.min(),

                "coefficient_variation_pct":
                    coefficient_of_variation(
                        values
                    ),
            }
        )

    summary = pd.DataFrame(
        records
    )

    numeric_columns = (
        summary
        .select_dtypes(
            include="number"
        )
        .columns
    )

    summary[numeric_columns] = (
        summary[numeric_columns]
        .round(3)
    )

    summary.to_csv(
        TABLES_DIR
        / "throughput-statistical-summary.csv",
        index=False,
    )

    return df


def throughput_chart(
    df: pd.DataFrame,
    transfer_mib: int,
) -> None:
    """
    Plot repeated throughput measurements for one transfer size.
    """

    subset = df[
        df["transfer_mib"]
        == transfer_mib
    ].copy()

    if subset.empty:
        raise ValueError(
            f"No throughput records found "
            f"for {transfer_mib} MiB transfers."
        )

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    for tunnel, group in subset.groupby(
        "tunnel",
        sort=True,
    ):

        group = group.sort_values(
            "run"
        )

        ax.plot(
            group["run"],
            group["throughput_mbps"],
            marker="o",
            linewidth=2,
            label=tunnel,
        )

    ax.set_title(
        f"Repeated TCP Throughput - "
        f"{transfer_mib} MiB Transfer"
    )

    ax.set_xlabel(
        "Experimental Run"
    )

    ax.set_ylabel(
        "Throughput (Mbps)"
    )

    ax.set_xticks(
        sorted(
            subset["run"].unique()
        )
    )

    ax.grid(
        True,
        alpha=0.3,
    )

    ax.legend()

    fig.tight_layout()

    filename = (
        f"throughput-"
        f"{transfer_mib}"
        f"mib-by-run"
    )

    fig.savefig(
        CHARTS_DIR
        / f"{filename}.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR
        / f"{filename}.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


def throughput_mean_chart(
    df: pd.DataFrame,
) -> None:
    """
    Compare mean throughput by VPN tunnel and transfer size.

    Error bars represent sample standard deviation.
    """

    summary = (
        df
        .groupby(
            [
                "transfer_mib",
                "tunnel",
            ]
        )["throughput_mbps"]
        .agg(
            [
                "mean",
                "std",
            ]
        )
        .reset_index()
    )

    transfer_sizes = sorted(
        summary[
            "transfer_mib"
        ].unique()
    )

    tunnels = sorted(
        summary[
            "tunnel"
        ].unique()
    )

    x_positions = list(
        range(
            len(transfer_sizes)
        )
    )

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    width = 0.35

    tunnel_count = len(tunnels)

    for index, tunnel in enumerate(
        tunnels
    ):

        subset = (
            summary[
                summary["tunnel"]
                == tunnel
            ]
            .set_index(
                "transfer_mib"
            )
            .reindex(
                transfer_sizes
            )
        )

        offset = (
            index
            - (tunnel_count - 1) / 2
        ) * width

        positions = [
            x + offset
            for x in x_positions
        ]

        ax.bar(
            positions,
            subset["mean"],
            width=width,
            yerr=subset["std"],
            capsize=5,
            label=tunnel,
        )

    ax.set_title(
        "Mean TCP Throughput by "
        "Tunnel and Transfer Size"
    )

    ax.set_xlabel(
        "Transfer Size (MiB)"
    )

    ax.set_ylabel(
        "Mean Throughput (Mbps)"
    )

    ax.set_xticks(
        x_positions
    )

    ax.set_xticklabels(
        [
            str(size)
            for size
            in transfer_sizes
        ]
    )

    ax.grid(
        True,
        axis="y",
        alpha=0.3,
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR
        / "throughput-mean-comparison.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR
        / "throughput-mean-comparison.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


# ---------------------------------------------------------------------
# UDP jitter and packet-loss analysis
# ---------------------------------------------------------------------

UDP_EXPECTED_TUNNELS = (
    "Tunnel1",
    "Tunnel2",
)

UDP_EXPECTED_TARGET_RATES = (
    10,
    50,
    100,
)

UDP_EXPECTED_RUNS = (
    1,
    2,
    3,
    4,
    5,
)


def summarise_udp_jitter(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Generate descriptive statistics for the controlled UDP experiment.

    The official experimental design requires:

        2 tunnels x 3 target rates x 5 runs = 30 measurements.

    Analysis is descriptive rather than inferential. Repeated runs are
    treated as a sample of observable network behaviour, therefore
    sample standard deviation (ddof=1) is used.

    Receiver-side measurements provide:
    - achieved throughput;
    - jitter;
    - packet loss.
    """

    required_columns = {
        "tunnel",
        "target_mbps",
        "run",
        "measured_mbps",
        "jitter_ms",
        "lost_packets",
        "total_packets",
        "packet_loss_percent",
    }

    missing_columns = (
        required_columns
        - set(df.columns)
    )

    if missing_columns:
        raise ValueError(
            "jitter.csv is missing required columns: "
            + ", ".join(
                sorted(
                    missing_columns
                )
            )
        )

    data = df.copy()

    numeric_columns = [
        "target_mbps",
        "run",
        "measured_mbps",
        "jitter_ms",
        "lost_packets",
        "total_packets",
        "packet_loss_percent",
    ]

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="raise",
        )

    if data[numeric_columns].isna().any().any():
        raise ValueError(
            "UDP dataset contains missing numeric values."
        )

    expected_experiments = {
        (
            tunnel,
            target_mbps,
            run,
        )
        for tunnel in UDP_EXPECTED_TUNNELS
        for target_mbps in UDP_EXPECTED_TARGET_RATES
        for run in UDP_EXPECTED_RUNS
    }

    actual_experiments = {
        (
            row.tunnel,
            int(row.target_mbps),
            int(row.run),
        )
        for row in data.itertuples(
            index=False
        )
    }

    if len(data) != 30:
        raise ValueError(
            "UDP analysis requires exactly 30 measurements."
        )

    if len(actual_experiments) != 30:
        raise ValueError(
            "UDP dataset contains duplicate experimental runs."
        )

    if actual_experiments != expected_experiments:
        raise ValueError(
            "UDP dataset does not match the expected "
            "2 x 3 x 5 experimental matrix."
        )

    if (data["measured_mbps"] < 0).any():
        raise ValueError(
            "UDP measured throughput cannot be negative."
        )

    if (data["jitter_ms"] < 0).any():
        raise ValueError(
            "UDP jitter cannot be negative."
        )

    if (data["lost_packets"] < 0).any():
        raise ValueError(
            "UDP lost packet count cannot be negative."
        )

    if (data["total_packets"] < 0).any():
        raise ValueError(
            "UDP total packet count cannot be negative."
        )

    if (
        data["lost_packets"]
        > data["total_packets"]
    ).any():
        raise ValueError(
            "UDP lost packets cannot exceed total packets."
        )

    records = []

    grouped = data.groupby(
        [
            "target_mbps",
            "tunnel",
        ],
        sort=True,
    )

    for (
        target_mbps,
        tunnel,
    ), group in grouped:

        throughput = group[
            "measured_mbps"
        ]

        jitter = group[
            "jitter_ms"
        ]

        lost_packets = (
            group["lost_packets"]
            .sum()
        )

        total_packets = (
            group["total_packets"]
            .sum()
        )

        aggregate_packet_loss = safe_percentage(
            lost_packets,
            total_packets,
        )

        mean_throughput = (
            throughput.mean()
        )

        throughput_attainment = safe_percentage(
            mean_throughput,
            float(target_mbps),
        )

        records.append(
            {
                "tunnel":
                    tunnel,

                "target_mbps":
                    int(target_mbps),

                "n_runs":
                    len(group),

                "mean_measured_mbps":
                    mean_throughput,

                "median_measured_mbps":
                    throughput.median(),

                "std_dev_measured_mbps":
                    throughput.std(
                        ddof=1
                    ),

                "min_measured_mbps":
                    throughput.min(),

                "max_measured_mbps":
                    throughput.max(),

                "throughput_range_mbps":
                    (
                        throughput.max()
                        - throughput.min()
                    ),

                "throughput_cv_pct":
                    coefficient_of_variation(
                        throughput
                    ),

                "mean_target_attainment_pct":
                    throughput_attainment,

                "mean_jitter_ms":
                    jitter.mean(),

                "median_jitter_ms":
                    jitter.median(),

                "std_dev_jitter_ms":
                    jitter.std(
                        ddof=1
                    ),

                "min_jitter_ms":
                    jitter.min(),

                "max_jitter_ms":
                    jitter.max(),

                "jitter_range_ms":
                    (
                        jitter.max()
                        - jitter.min()
                    ),

                "jitter_cv_pct":
                    coefficient_of_variation(
                        jitter
                    ),

                "total_packets":
                    int(
                        total_packets
                    ),

                "lost_packets":
                    int(
                        lost_packets
                    ),

                "aggregate_packet_loss_pct":
                    aggregate_packet_loss,

                "max_run_packet_loss_pct":
                    group[
                        "packet_loss_percent"
                    ].max(),
            }
        )

    summary = pd.DataFrame(
        records
    )

    numeric_summary_columns = (
        summary
        .select_dtypes(
            include="number"
        )
        .columns
    )

    summary[
        numeric_summary_columns
    ] = (
        summary[
            numeric_summary_columns
        ]
        .round(4)
    )

    return summary


def analyse_udp_jitter() -> tuple[
    pd.DataFrame,
    pd.DataFrame,
]:
    """
    Load the processed UDP dataset and write its statistical summary.
    """

    df = load_processed_csv(
        "jitter.csv",
        [
            "tunnel",
            "target_mbps",
            "run",
            "measured_mbps",
            "jitter_ms",
            "lost_packets",
            "total_packets",
            "packet_loss_percent",
        ],
    )

    summary = summarise_udp_jitter(
        df
    )

    summary.to_csv(
        TABLES_DIR
        / "udp-jitter-statistical-summary.csv",
        index=False,
    )

    return (
        df,
        summary,
    )


def udp_jitter_mean_chart(
    summary: pd.DataFrame,
) -> None:
    """
    Plot mean receiver-side jitter with sample standard deviation.
    """

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    for tunnel, group in summary.groupby(
        "tunnel",
        sort=True,
    ):

        group = group.sort_values(
            "target_mbps"
        )

        ax.errorbar(
            group["target_mbps"],
            group["mean_jitter_ms"],
            yerr=group["std_dev_jitter_ms"],
            marker="o",
            linewidth=2,
            capsize=5,
            label=tunnel,
        )

    ax.set_title(
        "Mean UDP Jitter by Target Rate and VPN Tunnel"
    )

    ax.set_xlabel(
        "Target UDP Rate (Mbps)"
    )

    ax.set_ylabel(
        "Mean Receiver-Side Jitter (ms)"
    )

    ax.set_xticks(
        list(
            UDP_EXPECTED_TARGET_RATES
        )
    )

    ax.grid(
        True,
        alpha=0.3,
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR
        / "udp-jitter-mean-comparison.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR
        / "udp-jitter-mean-comparison.svg",
        bbox_inches="tight",
    )

    plt.close(
        fig
    )


def udp_throughput_mean_chart(
    summary: pd.DataFrame,
) -> None:
    """
    Compare achieved receiver-side UDP throughput with target rates.
    """

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    for tunnel, group in summary.groupby(
        "tunnel",
        sort=True,
    ):

        group = group.sort_values(
            "target_mbps"
        )

        ax.errorbar(
            group["target_mbps"],
            group["mean_measured_mbps"],
            yerr=group["std_dev_measured_mbps"],
            marker="o",
            linewidth=2,
            capsize=5,
            label=tunnel,
        )

    target_rates = list(
        UDP_EXPECTED_TARGET_RATES
    )

    ax.plot(
        target_rates,
        target_rates,
        linestyle="--",
        linewidth=1.5,
        label="Target rate",
    )

    ax.set_title(
        "Achieved UDP Throughput by Target Rate and VPN Tunnel"
    )

    ax.set_xlabel(
        "Target UDP Rate (Mbps)"
    )

    ax.set_ylabel(
        "Mean Receiver-Side Throughput (Mbps)"
    )

    ax.set_xticks(
        target_rates
    )

    ax.grid(
        True,
        alpha=0.3,
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR
        / "udp-throughput-mean-comparison.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR
        / "udp-throughput-mean-comparison.svg",
        bbox_inches="tight",
    )

    plt.close(
        fig
    )


def udp_packet_loss_chart(
    summary: pd.DataFrame,
) -> None:
    """
    Plot aggregate receiver-side packet loss for each experiment group.
    """

    target_rates = sorted(
        summary[
            "target_mbps"
        ].unique()
    )

    tunnels = sorted(
        summary[
            "tunnel"
        ].unique()
    )

    x_positions = list(
        range(
            len(
                target_rates
            )
        )
    )

    width = 0.35

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    tunnel_count = len(
        tunnels
    )

    for index, tunnel in enumerate(
        tunnels
    ):

        subset = (
            summary[
                summary["tunnel"]
                == tunnel
            ]
            .set_index(
                "target_mbps"
            )
            .reindex(
                target_rates
            )
        )

        offset = (
            index
            - (
                tunnel_count
                - 1
            ) / 2
        ) * width

        positions = [
            x + offset
            for x in x_positions
        ]

        ax.bar(
            positions,
            subset[
                "aggregate_packet_loss_pct"
            ],
            width=width,
            label=tunnel,
        )

    ax.set_title(
        "Aggregate UDP Packet Loss by Target Rate and VPN Tunnel"
    )

    ax.set_xlabel(
        "Target UDP Rate (Mbps)"
    )

    ax.set_ylabel(
        "Aggregate Packet Loss (%)"
    )

    ax.set_xticks(
        x_positions
    )

    ax.set_xticklabels(
        [
            str(rate)
            for rate
            in target_rates
        ]
    )

    ax.grid(
        True,
        axis="y",
        alpha=0.3,
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR
        / "udp-packet-loss-comparison.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR
        / "udp-packet-loss-comparison.svg",
        bbox_inches="tight",
    )

    plt.close(
        fig
    )


# ---------------------------------------------------------------------
# Recovery analysis
# ---------------------------------------------------------------------

def analyse_recovery() -> pd.DataFrame:
    """
    Prepare Customer Gateway restart and recovery measurements.
    """

    df = load_processed_csv(
        "recovery.csv",
        [
            "experiment",
            "packets_transmitted",
            "packets_received",
            "packets_lost",
            "packet_loss_pct",
            "probe_interval_ms",
            "observed_data_plane_interruption_s",
            "complete_dual_tunnel_recovery_s",
        ],
    )

    df.to_csv(
        TABLES_DIR
        / "recovery-summary.csv",
        index=False,
    )

    return df


def recovery_chart(
    df: pd.DataFrame,
) -> None:
    """
    Compare observed data-plane interruption with complete
    dual-tunnel recovery after a Customer Gateway restart.
    """

    data_plane = df.loc[
        df.index[0],
        "observed_data_plane_interruption_s",
    ]

    full_recovery = df.loc[
        df.index[0],
        "complete_dual_tunnel_recovery_s",
    ]

    if pd.isna(data_plane):
        raise ValueError(
            "Data-plane interruption measurement "
            "is missing from recovery.csv."
        )

    if pd.isna(full_recovery):
        raise ValueError(
            "Complete dual-tunnel recovery measurement "
            "is missing from recovery.csv."
        )

    labels = [
        "Observed data-plane\ninterruption",
        "Complete dual-tunnel\nrecovery",
    ]

    values = [
        data_plane,
        full_recovery,
    ]

    fig, ax = plt.subplots(
        figsize=(7.5, 5.5)
    )

    bars = ax.bar(
        labels,
        values,
    )

    ax.set_title(
        "Customer Gateway Restart - "
        "Recovery Characteristics"
    )

    ax.set_ylabel(
        "Time (seconds)"
    )

    ax.grid(
        True,
        axis="y",
        alpha=0.3,
    )

    for bar, value in zip(
        bars,
        values,
    ):

        ax.text(
            bar.get_x()
            + bar.get_width() / 2,
            value,
            f"{value:.1f} s",
            ha="center",
            va="bottom",
        )

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR
        / "recovery-comparison.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR
        / "recovery-comparison.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


# ---------------------------------------------------------------------
# Cost analysis
# ---------------------------------------------------------------------

def analyse_cost(
    cost_df: pd.DataFrame,
    vpc_cost_df: pd.DataFrame,
    tables_dir: Path,
    charts_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Generate AWS service-level and Amazon VPC cost analysis.

    Tax is excluded from technical infrastructure cost calculations.
    """

    # -----------------------------------------------------------------
    # AWS service-level cost analysis
    # -----------------------------------------------------------------

    required_cost_columns = {
        "service",
        "cost_usd",
    }

    missing_cost_columns = (
        required_cost_columns
        - set(cost_df.columns)
    )

    if missing_cost_columns:
        raise ValueError(
            "cost.csv is missing required columns: "
            + ", ".join(
                sorted(
                    missing_cost_columns
                )
            )
        )

    cost = cost_df.copy()

    cost["cost_usd"] = pd.to_numeric(
        cost["cost_usd"],
        errors="raise",
    )

    total_including_tax = (
        cost["cost_usd"].sum()
    )

    technical_cost = cost[
        cost["service"]
        .astype(str)
        .str.strip()
        .str.lower()
        != "tax"
    ].copy()

    total_technical = (
        technical_cost[
            "cost_usd"
        ].sum()
    )

    if total_technical == 0:
        technical_cost[
            "percentage_of_technical_cost"
        ] = float("nan")
    else:
        technical_cost[
            "percentage_of_technical_cost"
        ] = (
            technical_cost["cost_usd"]
            / total_technical
            * 100
        )

    technical_cost = (
        technical_cost
        .sort_values(
            "cost_usd",
            ascending=False,
        )
        .reset_index(
            drop=True
        )
    )

    numeric_columns = (
        technical_cost
        .select_dtypes(
            include="number"
        )
        .columns
    )

    technical_cost[
        numeric_columns
    ] = (
        technical_cost[
            numeric_columns
        ]
        .round(4)
    )

    technical_cost.to_csv(
        tables_dir
        / "cost-service-summary.csv",
        index=False,
    )

    # -----------------------------------------------------------------
    # AWS service cost chart
    # -----------------------------------------------------------------

    if not technical_cost.empty:

        fig, ax = plt.subplots(
            figsize=(10, 6)
        )

        ax.barh(
            technical_cost[
                "service"
            ],
            technical_cost[
                "cost_usd"
            ],
        )

        ax.set_xlabel(
            "Cost (USD)"
        )

        ax.set_ylabel(
            "AWS Service"
        )

        ax.set_title(
            "AWS Experimental Cost by Service"
        )

        ax.invert_yaxis()

        ax.grid(
            True,
            axis="x",
            alpha=0.3,
        )

        fig.tight_layout()

        fig.savefig(
            charts_dir
            / "cost-service-breakdown.png",
            dpi=300,
            bbox_inches="tight",
        )

        fig.savefig(
            charts_dir
            / "cost-service-breakdown.svg",
            bbox_inches="tight",
        )

        plt.close(fig)

    # -----------------------------------------------------------------
    # Amazon VPC cost analysis
    # -----------------------------------------------------------------

    required_vpc_columns = {
        "usage_type",
        "cost_usd",
    }

    missing_vpc_columns = (
        required_vpc_columns
        - set(vpc_cost_df.columns)
    )

    if missing_vpc_columns:
        raise ValueError(
            "vpc-cost.csv is missing required columns: "
            + ", ".join(
                sorted(
                    missing_vpc_columns
                )
            )
        )

    vpc = vpc_cost_df.copy()

    vpc["cost_usd"] = pd.to_numeric(
        vpc["cost_usd"],
        errors="raise",
    )

    total_vpc = (
        vpc[
            "cost_usd"
        ].sum()
    )

    if total_vpc == 0:
        vpc[
            "percentage_of_vpc_cost"
        ] = float("nan")
    else:
        vpc[
            "percentage_of_vpc_cost"
        ] = (
            vpc["cost_usd"]
            / total_vpc
            * 100
        )

    vpc = (
        vpc
        .sort_values(
            "cost_usd",
            ascending=False,
        )
        .reset_index(
            drop=True
        )
    )

    numeric_columns = (
        vpc
        .select_dtypes(
            include="number"
        )
        .columns
    )

    vpc[
        numeric_columns
    ] = (
        vpc[
            numeric_columns
        ]
        .round(4)
    )

    vpc.to_csv(
        tables_dir
        / "vpc-cost-summary.csv",
        index=False,
    )

    # -----------------------------------------------------------------
    # Amazon VPC cost chart
    # -----------------------------------------------------------------

    material_vpc = vpc[
        vpc["cost_usd"]
        >= 0.001
    ].copy()

    if not material_vpc.empty:

        fig, ax = plt.subplots(
            figsize=(9, 5)
        )

        ax.barh(
            material_vpc[
                "usage_type"
            ],
            material_vpc[
                "cost_usd"
            ],
        )

        ax.set_xlabel(
            "Cost (USD)"
        )

        ax.set_ylabel(
            "VPC Usage Type"
        )

        ax.set_title(
            "Amazon VPC Cost Breakdown"
        )

        ax.invert_yaxis()

        ax.grid(
            True,
            axis="x",
            alpha=0.3,
        )

        fig.tight_layout()

        fig.savefig(
            charts_dir
            / "vpc-cost-breakdown.png",
            dpi=300,
            bbox_inches="tight",
        )

        fig.savefig(
            charts_dir
            / "vpc-cost-breakdown.svg",
            bbox_inches="tight",
        )

        plt.close(fig)

    # -----------------------------------------------------------------
    # VPN-specific cost
    # -----------------------------------------------------------------

    vpn_row = vpc[
        vpc["usage_type"]
        .astype(str)
        .str.contains(
            "VPN-Usage-Hours",
            regex=False,
            na=False,
        )
    ]

    if not vpn_row.empty:

        vpn_cost = (
            vpn_row[
                "cost_usd"
            ].sum()
        )

        vpn_percentage = (
            safe_percentage(
                vpn_cost,
                total_vpc,
            )
        )

    else:

        vpn_cost = float(
            "nan"
        )

        vpn_percentage = float(
            "nan"
        )

    # -----------------------------------------------------------------
    # Console summary
    # -----------------------------------------------------------------

    print()
    print(
        "Cost Analysis"
    )

    print(
        "-" * 50
    )

    print(
        f"Total including tax:     "
        f"${total_including_tax:.2f}"
    )

    print(
        f"Technical cost excl tax: "
        f"${total_technical:.2f}"
    )

    print(
        f"VPC total:               "
        f"${total_vpc:.2f}"
    )

    print(
        f"VPN usage-hours cost:     "
        f"${vpn_cost:.2f}"
    )

    print(
        f"VPN share of VPC cost:    "
        f"{vpn_percentage:.1f}%"
    )

    return (
        technical_cost,
        vpc,
    )


# ---------------------------------------------------------------------
# Main analysis pipeline
# ---------------------------------------------------------------------

def main() -> None:
    """
    Execute the complete statistical analysis pipeline.
    """

    print(
        "AWS Hybrid Connectivity - "
        "Statistical Analysis"
    )

    print(
        "=" * 55
    )

    # -----------------------------------------------------------------
    # Latency analysis
    # -----------------------------------------------------------------

    print()
    print(
        "Analysing latency..."
    )

    latency = (
        analyse_latency()
    )

    latency_run_chart(
        latency
    )

    latency_boxplot(
        latency
    )

    # -----------------------------------------------------------------
    # Throughput analysis
    # -----------------------------------------------------------------

    print(
        "Analysing throughput..."
    )

    throughput = (
        analyse_throughput()
    )

    throughput_chart(
        throughput,
        64,
    )

    throughput_chart(
        throughput,
        256,
    )

    throughput_mean_chart(
        throughput
    )

    # -----------------------------------------------------------------
    # UDP jitter and packet-loss analysis
    # -----------------------------------------------------------------

    print(
        "Analysing UDP jitter and packet loss..."
    )

    (
        udp_jitter,
        udp_summary,
    ) = analyse_udp_jitter()

    udp_jitter_mean_chart(
        udp_summary
    )

    udp_throughput_mean_chart(
        udp_summary
    )

    udp_packet_loss_chart(
        udp_summary
    )

    # -----------------------------------------------------------------
    # Recovery analysis
    # -----------------------------------------------------------------

    print(
        "Analysing recovery..."
    )

    recovery = (
        analyse_recovery()
    )

    recovery_chart(
        recovery
    )

    # -----------------------------------------------------------------
    # Cost analysis
    # -----------------------------------------------------------------

    print(
        "Analysing AWS cost..."
    )

    cost = load_processed_csv(
        "cost.csv",
        [
            "service",
            "cost_usd",
        ],
    )

    vpc_cost = load_processed_csv(
        "vpc-cost.csv",
        [
            "usage_type",
            "cost_usd",
        ],
    )

    analyse_cost(
        cost,
        vpc_cost,
        TABLES_DIR,
        CHARTS_DIR,
    )

    # -----------------------------------------------------------------
    # Output locations
    # -----------------------------------------------------------------

    print()
    print(
        "Statistical tables:"
    )

    print(
        TABLES_DIR
    )

    print()

    print(
        "Dissertation figures:"
    )

    print(
        CHARTS_DIR
    )

    print()

    print(
        "Analysis completed successfully."
    )


if __name__ == "__main__":
    main()