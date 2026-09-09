"""Regression checks for byte-preserving Git checkouts of published UDP evidence."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
UDP_DIR = "10-evidence/performance/sprint-17/udp-jitter"
PATTERN = UDP_DIR + "/*.json"
MANIFEST = UDP_DIR + "/S17-UDP-SANITIZATION-MANIFEST.csv"
RATES = (10, 50, 100)


def run_git(root: Path, *args: str, env=None) -> bytes:
    result = subprocess.run(
        ["git", *args], cwd=root, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    assert result.returncode == 0, (
        "Git command failed: " + " ".join(args[:2]) + "\n"
        + result.stderr.decode("utf-8", errors="replace")
    )
    return result.stdout


def isolated_git_environment(tmp_path: Path):
    env = os.environ.copy()
    for name in list(env):
        if name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                    "GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS",
                    "GIT_CONFIG", "GIT_CONFIG_SYSTEM",
                    "GIT_CONFIG_GLOBAL") or name.startswith(
                        ("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_")
                    ):
            env.pop(name, None)
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_ATTR_NOSYSTEM"] = "1"
    global_config = tmp_path / "empty-gitconfig"
    global_config.write_bytes(b"")
    env["GIT_CONFIG_GLOBAL"] = str(global_config)
    return env


def inventory():
    return {
        f"Tunnel{t}_{rate}Mbps_run{run:02d}.json"
        for t in (1, 2) for rate in RATES for run in range(1, 6)
    }


def read_manifest(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 30
    assert {row["file"] for row in rows} == inventory()
    return rows


def assert_published_bytes(root: Path, revision: str, rows, env=None):
    for row in rows:
        relative = UDP_DIR + "/" + row["file"]
        blob = run_git(root, "cat-file", "blob", revision + ":" + relative, env=env)
        local = (root / relative).read_bytes()
        expected = row["sanitized_sha256"].lower()
        assert hashlib.sha256(blob).hexdigest() == expected, row["file"]
        assert local == blob, row["file"]
        assert hashlib.sha256(local).hexdigest() == expected, row["file"]


def make_fixture(tmp_path: Path, attributes: bool):
    env = isolated_git_environment(tmp_path)
    root = tmp_path / "source"
    root.mkdir()
    run_git(root, "init", "-q", env=env)
    run_git(root, "config", "user.name", "Evidence Fixture", env=env)
    run_git(root, "config", "user.email", "fixture@example.invalid", env=env)
    run_git(root, "config", "core.autocrlf", "false", env=env)
    run_git(root, "config", "core.eol", "lf", env=env)

    if attributes:
        (root / ".gitattributes").write_bytes((ROOT / ".gitattributes").read_bytes())
    rows = []
    directory = root / UDP_DIR
    directory.mkdir(parents=True)
    for t in (1, 2):
        for rate in RATES:
            for run in range(1, 6):
                name = f"Tunnel{t}_{rate}Mbps_run{run:02d}.json"
                payload = (
                    json.dumps({"tunnel": t, "target_mbps": rate,
                                "run": run, "samples": [1, 2, 3]}, indent=2)
                    + "\n"
                ).encode("utf-8")
                (directory / name).write_bytes(payload)
                rows.append({
                    "file": name,
                    "tunnel": str(t),
                    "target_mbps": str(rate),
                    "run": str(run),
                    "raw_sha256": "0" * 64,
                    "sanitized_sha256": hashlib.sha256(payload).hexdigest(),
                })
    with (root / MANIFEST).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    # This ordinary JSON is outside the narrow evidence rule.
    (root / "ordinary.json").write_bytes(b'{"ordinary": true}\n')
    run_git(root, "add", "-A", env=env)
    run_git(root, "commit", "-qm", "Synthetic evidence", env=env)
    revision = run_git(root, "rev-parse", "HEAD", env=env).decode("ascii").strip()
    return root, revision, rows, env


@pytest.mark.parametrize("autocrlf", ["true", "false", "input"])
def test_checkout_preserves_all_30_jsons(tmp_path, autocrlf):
    source, revision, rows, env = make_fixture(tmp_path, attributes=True)
    clone = tmp_path / "clone"
    run_git(tmp_path, "clone", "--no-local", "--no-checkout", "--no-tags",
            str(source), str(clone), env=env)
    run_git(clone, "config", "core.autocrlf", autocrlf, env=env)
    run_git(clone, "config", "core.eol", "crlf", env=env)
    run_git(clone, "checkout", "--detach", revision, env=env)
    assert_published_bytes(clone, revision, rows, env=env)

    # A normal text file must remain outside the protected evidence rule.
    ordinary = (clone / "ordinary.json").read_bytes()
    if autocrlf == "true":
        assert ordinary == b'{"ordinary": true}\r\n'
    else:
        assert ordinary == b'{"ordinary": true}\n'

    result = run_git(clone, "check-attr", "text", "--",
                     UDP_DIR + "/Tunnel1_100Mbps_run01.json", env=env)
    assert result.decode("utf-8").rstrip().endswith(": text: unset")
    run_git(clone, "diff", "--quiet", "HEAD", "--", UDP_DIR, env=env)


def test_missing_attribute_reproduces_windows_failure(tmp_path):
    source, revision, rows, env = make_fixture(tmp_path, attributes=False)
    clone = tmp_path / "clone"
    run_git(tmp_path, "clone", "--no-local", "--no-checkout", "--no-tags",
            str(source), str(clone), env=env)
    run_git(clone, "config", "core.autocrlf", "true", env=env)
    run_git(clone, "checkout", "--detach", revision, env=env)
    relative = UDP_DIR + "/Tunnel1_100Mbps_run01.json"
    blob = run_git(clone, "cat-file", "blob", revision + ":" + relative, env=env)
    assert b"\r\n" not in blob
    assert (clone / relative).read_bytes() == blob.replace(b"\n", b"\r\n")


def test_retained_repository_evidence_matches_manifest():
    """Run against the real checkout; no source files are rewritten."""
    assert (ROOT / ".git").exists()
    assert (ROOT / ".gitattributes").is_file()
    revision = run_git(ROOT, "rev-parse", "HEAD").decode("ascii").strip()
    rows = read_manifest(ROOT / MANIFEST)
    assert_published_bytes(ROOT, revision, rows)
    for row in rows:
        relative = UDP_DIR + "/" + row["file"]
        attribute = run_git(ROOT, "check-attr", "text", "--", relative)
        assert attribute.decode("utf-8").rstrip().endswith(": text: unset")
