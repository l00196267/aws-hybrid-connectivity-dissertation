"""Isolated regression tests for the evidence-to-table rebuild."""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import rebuild_results as rebuild
TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))
from test_statistical_audit import prepared_data


def git(root, *args):
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def fixture(tmp_path, parser_failure=False, analysis_failure=False):
    """Synthetic evidence and stub writers, with the real validator and auditor."""
    root, data, expected = prepared_data(tmp_path / "fixture-data")
    module_dir = root / rebuild.SRC
    module_dir.mkdir(parents=True, exist_ok=True)
    for name in ("validate_dataset.py", "audit_statistics.py"):
        shutil.copyfile(SRC / name, module_dir / name)

    retained = root / "fixtures"
    shutil.copytree(root / rebuild.PROCESSED, retained / "processed")
    shutil.copytree(root / rebuild.TABLES, retained / "tables")

    parser = """from pathlib import Path
import shutil
root = Path(__file__).resolve().parents[3]
if __FAIL__:
    raise RuntimeError("Synthetic parser failure")
destination = root / "07-testing/results/processed"
destination.mkdir(parents=True, exist_ok=True)
for source in (root / "fixtures/processed").glob("*.csv"):
    shutil.copyfile(source, destination / source.name)
"""
    analysis = """from pathlib import Path
import shutil
root = Path(__file__).resolve().parents[3]
if __FAIL__:
    raise RuntimeError("Synthetic analysis failure")
destination = root / "07-testing/results/tables"
destination.mkdir(parents=True, exist_ok=True)
for source in (root / "fixtures/tables").glob("*.csv"):
    shutil.copyfile(source, destination / source.name)
charts = root / "07-testing/results/charts"
charts.mkdir(parents=True, exist_ok=True)
png = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000b49444154789c636000020000050001a5f645400000000049454e44ae426082")
for name in __PNG__:
    (charts / name).write_bytes(png)
"""
    (module_dir / "parse_results.py").write_text(
        parser.replace("__FAIL__", str(parser_failure)), encoding="utf-8")
    (module_dir / "analyse_results.py").write_text(
        analysis.replace("__FAIL__", str(analysis_failure)).replace("__PNG__", repr(rebuild.PNG)),
        encoding="utf-8")
    (root / ".gitattributes").write_text(
        "10-evidence/performance/sprint-17/udp-jitter/*.json -text\n", encoding="utf-8")
    charts = root / rebuild.CHARTS
    charts.mkdir(parents=True, exist_ok=True)
    (charts / "user.svg").write_text("<svg>protected</svg>\n", encoding="utf-8")
    git(root, "init", "-q")
    git(root, "config", "user.name", "Audit Fixture")
    git(root, "config", "user.email", "fixture@example.invalid")
    git(root, "config", "core.autocrlf", "false")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "Synthetic dissertation baseline")
    git(root, "branch", "-M", "main")
    return root, git(root, "rev-parse", "HEAD")


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_full_rebuild_preserves_unrelated_work(tmp_path):
    root, head = fixture(tmp_path)
    protected = root / rebuild.CHARTS / "user.svg"
    protected.write_text("<svg>my unpublished work</svg>\n", encoding="utf-8")
    (root / "untracked-note.txt").write_text("Do not remove\n", encoding="utf-8")
    before = git(root, "status", "--porcelain")
    original_hash = checksum(protected)
    report_path = rebuild.run_pipeline(root, head, tmp_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["status"] == "passed"
    assert report["datasets"] == {"rows": 80, "numeric_fields": 400, "fields": 549}
    assert report["tables"] == {"rows": 35, "numeric_fields": 239, "fields": 340}
    assert len(report["figures"]) == 8
    assert checksum(protected) == original_hash
    assert git(root, "status", "--porcelain") == before
    assert not (root / ".git" / "index.lock").exists()
    assert report_path.parent != root
    assert report_path.parent.parent == tmp_path


def test_wrong_revision_fails_before_creating_output(tmp_path):
    root, head = fixture(tmp_path)
    parent = tmp_path / "outputs"
    parent.mkdir()
    with pytest.raises(rebuild.RebuildError, match="revision changed"):
        rebuild.run_pipeline(root, "0" * 40, parent)
    assert list(parent.iterdir()) == []


def test_output_parent_inside_repository_is_rejected(tmp_path):
    root, head = fixture(tmp_path)
    with pytest.raises(rebuild.RebuildError, match="outside"):
        rebuild.run_pipeline(root, head, root / rebuild.CHARTS)


@pytest.mark.parametrize("which", ["parser", "analysis"])
def test_failed_stage_keeps_originals_and_a_failure_report(tmp_path, which):
    root, head = fixture(tmp_path, parser_failure=which == "parser",
                         analysis_failure=which == "analysis")
    original = checksum(root / rebuild.PROCESSED / "latency.csv")
    before = git(root, "status", "--porcelain")
    with pytest.raises(rebuild.RebuildError, match="Rebuild failed"):
        rebuild.run_pipeline(root, head, tmp_path)
    reports = list(tmp_path.glob("atu-rebuild-*/rebuild-report.json"))
    assert len(reports) == 1
    report = json.loads(reports[0].read_text(encoding="utf-8"))
    assert report["status"] == "failed"
    assert report["failed_stage"] == (
        "parser_and_datasets" if which == "parser" else "analysis_and_tables")
    assert checksum(root / rebuild.PROCESSED / "latency.csv") == original
    assert git(root, "status", "--porcelain") == before


def test_changed_published_dataset_is_refused(tmp_path):
    root, head = fixture(tmp_path)
    path = root / rebuild.PROCESSED / "latency.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    rows[0]["avg_ms"] = "999"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    before = checksum(path)
    with pytest.raises(rebuild.RebuildError, match="local changes"):
        rebuild.run_pipeline(root, head, tmp_path)
    assert checksum(path) == before


def test_corrupted_published_summary_is_refused(tmp_path):
    root, head = fixture(tmp_path)
    path = root / rebuild.TABLES / "latency-statistical-summary.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    rows[0]["mean_avg_latency_ms"] = "999"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    git(root, "add", "--", rebuild.TABLES)
    git(root, "commit", "-qm", "Synthetic corrupted baseline")
    head = git(root, "rev-parse", "HEAD")
    with pytest.raises(rebuild.RebuildError, match="Rebuild failed"):
        rebuild.run_pipeline(root, head, tmp_path)
    reports = list(tmp_path.glob("atu-rebuild-*/rebuild-report.json"))
    assert len(reports) == 1
    assert json.loads(reports[0].read_text())["failed_stage"] == "published_baseline"


def test_numeric_comparison_rejects_a_changed_value(tmp_path):
    root, head = fixture(tmp_path)
    other = tmp_path / "other"
    shutil.copytree(root, other, ignore=shutil.ignore_patterns(".git"))
    path = other / rebuild.PROCESSED / "latency.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    rows[0]["avg_ms"] = "2.5"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    validator = rebuild.module_from(root, "validate_dataset")
    with pytest.raises(rebuild.RebuildError, match="value mismatch"):
        rebuild.compare_datasets(root, other, validator)


def test_real_repository_rebuild(tmp_path):
    """Run the complete retained-evidence chain in CI, without AWS access."""
    root = Path(__file__).resolve().parents[3]
    head = git(root, "rev-parse", "HEAD")
    report_path = rebuild.run_pipeline(root, head, tmp_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["status"] == "passed"
    assert report["datasets"]["rows"] == 80
    assert report["tables"]["fields"] == 340
