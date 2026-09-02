"""
analyse_results.py

Generate dissertation-ready statistical tables and figures from the
processed experimental datasets produced by parse_results.py.

Project:
Hybrid Data Centre-to-Cloud Connectivity Dissertation
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


REPO_ROOT = Path(__file__).resolve().parents[3]

PROCESSED_DIR = (
    REPO_ROOT / "07-testing" / "results" / "processed"
)

TABLES_DIR = (
    REPO_ROOT / "07-testing" / "results" / "tables"
)

CHARTS_DIR = (
    REPO_ROOT / "07-testing" / "results" / "charts"
)

TABLES_DIR.mkdir(parents=True, exist_ok=True)
CHARTS_DIR.mkdir(parents=True, exist_ok=True)


def coefficient_of_variation(series: pd.Series) -> float:
    """Return sample coefficient of variation as a percentage."""

    mean = series.mean()

    if mean == 0:
        return float("nan")

    return (series.std(ddof=1) / mean) * 100


def analyse_latency() -> pd.DataFrame:
    """Generate descriptive statistics for repeated latency runs."""

    df = pd.read_csv(PROCESSED_DIR / "latency.csv")

    records = []

    for tunnel, group in df.groupby("tunnel"):

        values = group["avg_ms"]

        records.append(
            {
                "tunnel": tunnel,
                "n_runs": len(values),
                "mean_avg_latency_ms": values.mean(),
                "median_avg_latency_ms": values.median(),
                "std_dev_ms": values.std(ddof=1),
                "min_run_average_ms": values.min(),
                "max_run_average_ms": values.max(),
                "range_ms": values.max() - values.min(),
                "coefficient_variation_pct":
                    coefficient_of_variation(values),
                "packets_transmitted":
                    group["packets_transmitted"].sum(),
                "packets_received":
                    group["packets_received"].sum(),
                "overall_packet_loss_pct":
                    (
                        1
                        - group["packets_received"].sum()
                        / group["packets_transmitted"].sum()
                    )
                    * 100,
                "highest_observed_rtt_ms":
                    group["max_ms"].max(),
            }
        )

    summary = pd.DataFrame(records)

    numeric_columns = summary.select_dtypes(include="number").columns
    summary[numeric_columns] = summary[numeric_columns].round(3)

    summary.to_csv(
        TABLES_DIR / "latency-statistical-summary.csv",
        index=False,
    )

    return df


def latency_run_chart(df: pd.DataFrame) -> None:
    """Plot average latency for each experimental run."""

    fig, ax = plt.subplots(figsize=(9, 5.5))

    for tunnel, group in df.groupby("tunnel"):
        ax.plot(
            group["run"],
            group["avg_ms"],
            marker="o",
            linewidth=2,
            label=tunnel,
        )

    ax.set_title(
        "Repeated Average Latency Across AWS Site-to-Site VPN Tunnels"
    )

    ax.set_xlabel("Experimental Run")
    ax.set_ylabel("Average Round-Trip Time (ms)")
    ax.set_xticks(sorted(df["run"].unique()))
    ax.grid(True, alpha=0.3)
    ax.legend()

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR / "latency-by-run.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR / "latency-by-run.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


def latency_boxplot(df: pd.DataFrame) -> None:
    """Visualise dispersion of run-average latency measurements."""

    tunnels = sorted(df["tunnel"].unique())

    data = [
        df.loc[df["tunnel"] == tunnel, "avg_ms"]
        for tunnel in tunnels
    ]

    fig, ax = plt.subplots(figsize=(7, 5.5))

    ax.boxplot(
        data,
        labels=tunnels,
        showmeans=True,
    )

    ax.set_title(
        "Distribution of Run-Average Latency by VPN Tunnel"
    )

    ax.set_xlabel("VPN Tunnel")
    ax.set_ylabel("Average Round-Trip Time (ms)")
    ax.grid(True, axis="y", alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR / "latency-distribution.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR / "latency-distribution.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


def analyse_throughput() -> pd.DataFrame:
    """Generate statistics for repeated TCP throughput tests."""

    df = pd.read_csv(PROCESSED_DIR / "throughput.csv")

    records = []

    grouped = df.groupby(
        ["transfer_mib", "tunnel"]
    )

    for (transfer_mib, tunnel), group in grouped:

        values = group["throughput_mbps"]

        records.append(
            {
                "transfer_mib": transfer_mib,
                "tunnel": tunnel,
                "n_runs": len(values),
                "mean_throughput_mbps": values.mean(),
                "median_throughput_mbps": values.median(),
                "std_dev_mbps": values.std(ddof=1),
                "min_throughput_mbps": values.min(),
                "max_throughput_mbps": values.max(),
                "range_mbps": values.max() - values.min(),
                "coefficient_variation_pct":
                    coefficient_of_variation(values),
            }
        )

    summary = pd.DataFrame(records)

    numeric_columns = summary.select_dtypes(include="number").columns
    summary[numeric_columns] = summary[numeric_columns].round(3)

    summary.to_csv(
        TABLES_DIR / "throughput-statistical-summary.csv",
        index=False,
    )

    return df



def throughput_chart(
    df: pd.DataFrame,
    transfer_mib: int,
) -> None:
    """Plot repeated throughput measurements for one transfer size."""

    subset = df[df["transfer_mib"] == transfer_mib]

    fig, ax = plt.subplots(figsize=(9, 5.5))

    for tunnel, group in subset.groupby("tunnel"):
        ax.plot(
            group["run"],
            group["throughput_mbps"],
            marker="o",
            linewidth=2,
            label=tunnel,
        )

    ax.set_title(
        f"Repeated TCP Throughput — {transfer_mib} MiB Transfer"
    )

    ax.set_xlabel("Experimental Run")
    ax.set_ylabel("Throughput (Mbps)")
    ax.set_xticks(sorted(subset["run"].unique()))
    ax.grid(True, alpha=0.3)
    ax.legend()

    fig.tight_layout()

    filename = f"throughput-{transfer_mib}mib-by-run"

    fig.savefig(
        CHARTS_DIR / f"{filename}.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR / f"{filename}.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


def throughput_mean_chart(df: pd.DataFrame) -> None:
    """Compare mean throughput by tunnel and transfer size."""

    summary = (
        df.groupby(["transfer_mib", "tunnel"])
        ["throughput_mbps"]
        .agg(["mean", "std"])
        .reset_index()
    )

    transfer_sizes = sorted(
        summary["transfer_mib"].unique()
    )

    tunnels = sorted(
        summary["tunnel"].unique()
    )

    x_positions = range(len(transfer_sizes))

    fig, ax = plt.subplots(figsize=(9, 5.5))

    width = 0.35

    for index, tunnel in enumerate(tunnels):

        subset = (
            summary[summary["tunnel"] == tunnel]
            .set_index("transfer_mib")
            .reindex(transfer_sizes)
        )

        positions = [
            x + (index - 0.5) * width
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
        "Mean TCP Throughput by Tunnel and Transfer Size"
    )

    ax.set_xlabel("Transfer Size (MiB)")
    ax.set_ylabel("Mean Throughput (Mbps)")
    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(
        [str(size) for size in transfer_sizes]
    )

    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR / "throughput-mean-comparison.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR / "throughput-mean-comparison.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


def analyse_recovery() -> pd.DataFrame:
    """Prepare restart and recovery measurements for presentation."""

    df = pd.read_csv(
        PROCESSED_DIR / "recovery.csv"
    )

    df.to_csv(
        TABLES_DIR / "recovery-summary.csv",
        index=False,
    )

    return df


def recovery_chart(df: pd.DataFrame) -> None:
    """Compare data-plane interruption with complete tunnel recovery."""

    data_plane = (
        df.loc[
            0,
            "observed_data_plane_interruption_s",
        ]
    )

    full_recovery = (
        df.loc[
            0,
            "complete_dual_tunnel_recovery_s",
        ]
    )

    labels = [
        "Observed data-plane\ninterruption",
        "Complete dual-tunnel\nrecovery",
    ]

    values = [
        data_plane,
        full_recovery,
    ]

    fig, ax = plt.subplots(figsize=(7.5, 5.5))

    bars = ax.bar(
        labels,
        values,
    )

    ax.set_title(
        "Customer Gateway Restart — Recovery Characteristics"
    )

    ax.set_ylabel("Time (seconds)")
    ax.grid(True, axis="y", alpha=0.3)

    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value,
            f"{value:.1f} s",
            ha="center",
            va="bottom",
        )

    fig.tight_layout()

    fig.savefig(
        CHARTS_DIR / "recovery-comparison.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        CHARTS_DIR / "recovery-comparison.svg",
        bbox_inches="tight",
    )

    plt.close(fig)

def analyse_cost(cost_df, vpc_cost_df, tables_dir, charts_dir):
    """Generate AWS service and VPC cost analysis."""

    # ------------------------------------------------------------
    # AWS service-level cost analysis
    # ------------------------------------------------------------

    cost = cost_df.copy()
    cost["cost_usd"] = pd.to_numeric(cost["cost_usd"])

    total_including_tax = cost["cost_usd"].sum()

    technical_cost = cost[
        cost["service"].str.lower() != "tax"
    ].copy()

    total_technical = technical_cost["cost_usd"].sum()

    technical_cost["percentage_of_technical_cost"] = (
        technical_cost["cost_usd"]
        / total_technical
        * 100
    )

    technical_cost = technical_cost.sort_values(
        "cost_usd",
        ascending=False,
    )

    technical_cost.to_csv(
        tables_dir / "cost-service-summary.csv",
        index=False,
    )

    # ------------------------------------------------------------
    # Service cost chart
    # ------------------------------------------------------------

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.barh(
        technical_cost["service"],
        technical_cost["cost_usd"],
    )

    ax.set_xlabel("Cost (USD)")
    ax.set_ylabel("AWS Service")
    ax.set_title("AWS Experimental Cost by Service")

    ax.invert_yaxis()

    fig.tight_layout()

    fig.savefig(
        charts_dir / "cost-service-breakdown.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        charts_dir / "cost-service-breakdown.svg",
        bbox_inches="tight",
    )

    plt.close(fig)

    # ------------------------------------------------------------
    # VPC cost analysis
    # ------------------------------------------------------------

    vpc = vpc_cost_df.copy()
    vpc["cost_usd"] = pd.to_numeric(vpc["cost_usd"])

    total_vpc = vpc["cost_usd"].sum()

    vpc["percentage_of_vpc_cost"] = (
        vpc["cost_usd"]
        / total_vpc
        * 100
    )

    vpc = vpc.sort_values(
        "cost_usd",
        ascending=False,
    )

    vpc.to_csv(
        tables_dir / "vpc-cost-summary.csv",
        index=False,
    )

    # Only material cost categories are useful in the figure.
    material_vpc = vpc[
        vpc["cost_usd"] >= 0.001
    ].copy()

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.barh(
        material_vpc["usage_type"],
        material_vpc["cost_usd"],
    )

    ax.set_xlabel("Cost (USD)")
    ax.set_ylabel("VPC Usage Type")
    ax.set_title("Amazon VPC Cost Breakdown")

    ax.invert_yaxis()

    fig.tight_layout()

    fig.savefig(
        charts_dir / "vpc-cost-breakdown.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        charts_dir / "vpc-cost-breakdown.svg",
        bbox_inches="tight",
    )

    plt.close(fig)

    # ------------------------------------------------------------
    # Console summary
    # ------------------------------------------------------------

    vpn_row = vpc[
        vpc["usage_type"].str.contains(
            "VPN-Usage-Hours",
            regex=False,
        )
    ]

    if not vpn_row.empty:
        vpn_cost = vpn_row.iloc[0]["cost_usd"]
        vpn_percentage = (
            vpn_cost / total_vpc * 100
        )
    else:
        vpn_cost = float("nan")
        vpn_percentage = float("nan")

    print()
    print("Cost Analysis")
    print("-" * 50)
    print(
        f"Total including tax:     ${total_including_tax:.2f}"
    )
    print(
        f"Technical cost excl tax: ${total_technical:.2f}"
    )
    print(
        f"VPC total:               ${total_vpc:.2f}"
    )
    print(
        f"VPN hourly cost:          ${vpn_cost:.2f}"
    )
    print(
        f"VPN share of VPC cost:    {vpn_percentage:.1f}%"
    )

def main() -> None:

    print("AWS Hybrid Connectivity - Statistical Analysis")
    print("=" * 55)

    # ------------------------------------------------------------
    # Latency analysis
    # ------------------------------------------------------------

    latency = analyse_latency()

    latency_run_chart(latency)
    latency_boxplot(latency)

    # ------------------------------------------------------------
    # Throughput analysis
    # ------------------------------------------------------------

    throughput = analyse_throughput()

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

    # ------------------------------------------------------------
    # Recovery analysis
    # ------------------------------------------------------------

    recovery = analyse_recovery()

    recovery_chart(
        recovery
    )

    # ------------------------------------------------------------
    # Cost analysis
    # ------------------------------------------------------------

    cost = pd.read_csv(
        PROCESSED_DIR / "cost.csv"
    )

    vpc_cost = pd.read_csv(
        PROCESSED_DIR / "vpc-cost.csv"
    )

    analyse_cost(
        cost,
        vpc_cost,
        TABLES_DIR,
        CHARTS_DIR,
    )

    # ------------------------------------------------------------
    # Output locations
    # ------------------------------------------------------------

    print()
    print("Statistical tables:")
    print(TABLES_DIR)

    print()
    print("Dissertation figures:")
    print(CHARTS_DIR)

    print()
    print("Analysis completed successfully.")


if __name__ == "__main__":
    main()