#!/usr/bin/env python3
"""Rebuild the reviewed dissertation results in a disposable Git checkout.

Only the new checkout is written. The source checkout supplies a pinned
commit and published reference data. No AWS, Terraform, Git push, or
repository cleanup commands are used.
"""
from __future__ import annotations

import argparse
import hashlib
import types
import json
import site
import os
import re
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

PROCESSED = "07-testing/results/processed"
TABLES = "07-testing/results/tables"
CHARTS = "07-testing/results/charts"
SRC = "06-automation/python/src"
SCRIPTS = ("validate_dataset.py", "audit_statistics.py",
           "parse_results.py", "analyse_results.py")
PNG = (
    "latency-by-run.png", "throughput-mean-comparison.png",
    "recovery-comparison.png", "cost-service-breakdown.png",
    "vpc-cost-breakdown.png", "udp-jitter-mean-comparison.png",
    "udp-throughput-mean-comparison.png", "udp-packet-loss-comparison.png",
)
REVISION = re.compile(r"[0-9a-f]{40}\Z")


class RebuildError(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise RebuildError(message)


def command(args, cwd, env=None, log_dir=None, label=None):
    result = subprocess.run(args, cwd=str(cwd), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=300)
    if log_dir is not None:
        require(label is not None and re.fullmatch(r"[a-z_]+", label) is not None,
                "Invalid stage log label")
        (log_dir / (label + ".stdout.log")).write_bytes(result.stdout)
        (log_dir / (label + ".stderr.log")).write_bytes(result.stderr)
    if result.returncode:
        raise RebuildError("Command failed: " + str(args[0]) +
                           " (exit " + str(result.returncode) + ")")
    return result.stdout


def git(root, *args, env=None):
    return command(["git", *args], root, env)


def git_text(root, *args, env=None):
    return git(root, *args, env=env).decode("utf-8", errors="strict").strip()


def unchanged(root, paths):
    result = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *paths],
                            cwd=str(root), stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    require(result.returncode == 0, "Reviewed inputs have local changes")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    return sha256(path.read_bytes())


def safe_file(root, relative):
    root = root.resolve(strict=True)
    path = root / relative
    require(path.is_file() and not path.is_symlink(),
            "Missing or unsafe file: " + relative)
    require(path.resolve(strict=True).is_relative_to(root),
            "File escapes checkout: " + relative)
    return path


def module_from(root, name):
    path = safe_file(root, SRC + "/" + name + ".py")
    module = types.ModuleType("_rebuild_" + name)
    module.__file__ = str(path)
    # Compile directly to avoid creating __pycache__ in the snapshot.
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def typed_dataset(root, validator, name):
    return validator.read_dataset(
        safe_file(root, PROCESSED + "/" + name), name, baseline=True)


def compare_datasets(original, rebuilt, validator):
    totals = {"rows": 0, "numeric_fields": 0, "fields": 0}
    for name, (fields, keys, count) in validator.SCHEMAS.items():
        def index(root):
            result = {}
            for row in typed_dataset(root, validator, name):
                key = tuple(row[field] for field in keys)
                require(key not in result, name + ": duplicate key")
                result[key] = row
            return result
        left, right = index(original), index(rebuilt)
        require(left.keys() == right.keys(), name + ": natural keys differ")
        require(len(left) == count, name + ": unexpected baseline count")
        for key, row in left.items():
            for field, kind in fields:
                require(row[field] == right[key][field],
                        name + ": value mismatch in " + field)
                totals["fields"] += 1
                if kind in ("integer", "number"):
                    totals["numeric_fields"] += 1
            totals["rows"] += 1
    require(totals == {"rows": 80, "numeric_fields": 400, "fields": 549},
            "Unexpected reviewed dataset totals")
    return totals


def compare_tables(original, rebuilt, audit, validator):
    data = {name: typed_dataset(rebuilt, validator, name)
            for name in validator.SCHEMAS}
    expected, _ = audit.expected_tables(data)
    totals = {"rows": 0, "numeric_fields": 0, "fields": 0}
    for name, expected_rows in expected.items():
        original_rows = audit.read_summary(safe_file(original, TABLES + "/" + name))
        rebuilt_rows = audit.read_summary(safe_file(rebuilt, TABLES + "/" + name))
        # Both must independently agree with the recorded precision policy.
        audit.compare_table(name, original_rows, expected_rows)
        audit.compare_table(name, rebuilt_rows, expected_rows)
        keys = audit.TABLE_KEYS[name]
        def index(rows):
            result = {}
            for row in rows:
                key = tuple(row[field] for field in keys)
                require(key not in result, name + ": duplicate key")
                result[key] = row
            return result
        left, right = index(original_rows), index(rebuilt_rows)
        require(left.keys() == right.keys(), name + ": summary keys differ")
        require(len(left) == len(expected_rows), name + ": summary count differs")
        for key, row in left.items():
            for field, expected_value in expected_rows[0].items():
                a, b = row[field], right[key][field]
                if isinstance(expected_value, (int, Decimal)):
                    require(audit.D(a) == audit.D(b),
                            name + ": numerical mismatch in " + field)
                    totals["numeric_fields"] += 1
                elif expected_value is None:
                    require(a.strip().lower() in ("", "nan") and
                            b.strip().lower() in ("", "nan"),
                            name + ": missing-value mismatch")
                else:
                    require(a == b, name + ": value mismatch in " + field)
                totals["fields"] += 1
            totals["rows"] += 1
    require(totals == {"rows": 35, "numeric_fields": 239, "fields": 340},
            "Unexpected reviewed summary totals")
    return totals


def clear_generated(root, relative, suffixes):
    directory = root / relative
    require(directory.is_dir() and not directory.is_symlink(),
            "Missing or unsafe output directory: " + relative)
    for path in directory.iterdir():
        if path.suffix.lower() in suffixes:
            require(path.is_file() and not path.is_symlink(),
                    "Unsafe generated output")
            path.unlink()


def check_figures(root):
    result = {}
    for name in PNG:
        path = safe_file(root, CHARTS + "/" + name)
        data = path.read_bytes()
        require(len(data) > 24 and data.startswith(b"\x89PNG\r\n\x1a\n"),
                "Missing or invalid generated PNG: " + name)
        result[name] = {"sha256": sha256(data), "bytes": len(data)}
    return result


def isolated_environment(work):
    # Do not inherit Git overrides, cloud credentials, or Python import paths.
    allowed = ("PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT",
               "LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH")
    env = {key: value for key, value in os.environ.items()
           if key.upper() in allowed}
    env.update({
        "HOME": str(work), "USERPROFILE": str(work),
        "TMP": str(work), "TEMP": str(work), "TMPDIR": str(work),
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_ATTR_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": str(work / "empty-gitconfig"),
        "GIT_ALLOW_PROTOCOL": "file", "GIT_LFS_SKIP_SMUDGE": "1",
        "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": site.getuserbase(),
        "MPLCONFIGDIR": str(work / "matplotlib"),
        "MPLBACKEND": "Agg",
    })
    (work / "empty-gitconfig").write_bytes(b"")
    (work / "empty-hooks").mkdir()
    return env


def run_pipeline(repo, expected_head, output_parent=None):
    repo = Path(repo).resolve(strict=True)
    require(REVISION.fullmatch(expected_head) is not None,
            "A full 40-character commit SHA is required")
    require(Path(git_text(repo, "rev-parse", "--show-toplevel")).resolve() == repo,
            "Use the repository root")
    require(git_text(repo, "branch", "--show-current") == "main",
            "Expected main branch")
    require(git_text(repo, "rev-parse", "HEAD") == expected_head,
            "Repository revision changed")
    require((repo / ".git").is_dir(), "Expected an ordinary Git checkout")
    paths = [SRC + "/" + name for name in SCRIPTS]
    paths += [PROCESSED, TABLES, ".gitattributes",
              "10-evidence/performance/sprint-17/udp-jitter"]
    # Verify the selected source revision, not a mixture of local edits.
    unchanged(repo, paths)
    source_validator = module_from(repo, "validate_dataset")
    unchanged(repo, sorted({
        relative for sources in source_validator.SOURCES.values()
        for relative in sources
    }))
    for name in SCRIPTS:
        safe_file(repo, SRC + "/" + name)
    status_before = git(repo, "status", "--porcelain=v1", "-z", "-uall")
    protected = {}
    for relative in (PROCESSED, TABLES, CHARTS):
        directory = repo / relative
        require(directory.is_dir() and not directory.is_symlink(),
                "Missing or unsafe results directory")
        for path in directory.iterdir():
            if path.is_file():
                protected[str(path.relative_to(repo))] = file_hash(path)
    for relative in (
        "08-dissertation/drafts/DraftWillian Amaral Dissertation (1).docx",
        "10-evidence/writing/sprint-13/S13-007-statistical-analysis-summary.txt",
    ):
        path = repo / relative
        if path.exists():
            protected[relative] = file_hash(safe_file(repo, relative))
    require(not git(repo, "diff", "--cached", "--name-only"),
            "Staging area is not empty")

    parent = Path(output_parent or tempfile.gettempdir()).resolve(strict=True)
    require(parent.is_dir() and not parent.is_relative_to(repo),
            "Output parent must be outside the source repository")
    work = Path(tempfile.mkdtemp(prefix="atu-rebuild-", dir=str(parent))).resolve()
    report = {"schema_version": 1, "source_revision": expected_head,
              "status": "incomplete", "completed_stages": []}
    report_path = work / "rebuild-report.json"
    def save():
        report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n",
                               encoding="utf-8")
    def stage(name):
        report["completed_stages"].append(name)
        save()
        print("PASS - " + name, flush=True)

    save()
    try:
        env = isolated_environment(work)
        # A shallow local-file transport avoids copying unrelated Git history.
        copy = work / "repository"
        git(repo, "-c", "protocol.file.allow=always",
            "-c", "core.hooksPath=" + str(work / "empty-hooks"),
            "clone", "--no-local", "--no-checkout", "--no-tags",
            "--single-branch", "--branch", "main", "--depth", "1",
            "--config", "core.autocrlf=false", "--config", "core.eol=lf",
            repo.as_uri(), str(copy), env=env)
        git(copy, "checkout", "--detach", expected_head, env=env)
        require(git_text(copy, "rev-parse", "HEAD", env=env) == expected_head,
                "Snapshot revision mismatch")
        stage("isolated_checkout")

        validator = module_from(copy, "validate_dataset")
        audit = module_from(copy, "audit_statistics")
        # The source is read but never passed to a writing script.
        original_provenance = validator.validate_repository(repo, baseline=True)
        original_data = {name: typed_dataset(repo, validator, name)
                         for name in validator.SCHEMAS}
        original_tables = {name: audit.read_summary(safe_file(repo, TABLES + "/" + name))
                           for name in audit.TABLE_KEYS}
        original_audit = audit.audit_data(original_data, original_tables)
        require(original_audit["total_table_fields_checked"] == 340,
                "Published statistical baseline differs")
        validator.validate_repository(copy, baseline=True)
        compare_datasets(repo, copy, validator)
        report["source_provenance"] = original_provenance
        stage("published_baseline")

        # Check dependencies before removing any generated files.
        command([sys.executable, "-B", "-c",
                 "import pandas, dateutil, matplotlib"],
                copy, env, work, "dependencies")

        # Delete only generated outputs inside the newly created checkout.
        clear_generated(copy, PROCESSED, {".csv"})
        command([sys.executable, "-B", str(copy / SRC / "parse_results.py")],
                copy, env, work, "parser")
        validator.validate_repository(copy, baseline=True)
        report["datasets"] = compare_datasets(repo, copy, validator)
        report["dataset_files"] = {
            name: file_hash(safe_file(copy, PROCESSED + "/" + name))
            for name in validator.SCHEMAS
        }
        stage("parser_and_datasets")

        clear_generated(copy, TABLES, {".csv"})
        clear_generated(copy, CHARTS, {".png", ".svg"})
        command([sys.executable, "-B", str(copy / SRC / "analyse_results.py")],
                copy, env, work, "analysis")
        report["tables"] = compare_tables(repo, copy, audit, validator)
        report["table_files"] = {
            name: file_hash(safe_file(copy, TABLES + "/" + name))
            for name in audit.TABLE_KEYS
        }
        report["figures"] = check_figures(copy)
        stage("analysis_and_tables")

        unchanged(copy, [SRC + "/" + name for name in SCRIPTS])
        require(git_text(repo, "rev-parse", "HEAD") == expected_head,
                "Original repository revision changed")
        require(git(repo, "status", "--porcelain=v1", "-z", "-uall") == status_before,
                "Original working-tree status changed")
        # Recheck all published outputs, not just Git's status information.
        require(validator.validate_repository(repo, baseline=True) == original_provenance,
                "Original published datasets changed")
        for name in audit.TABLE_KEYS:
            require(audit.read_summary(safe_file(repo, TABLES + "/" + name))
                    == original_tables[name], "Original published table changed")
        for relative, expected_hash in protected.items():
            require(file_hash(safe_file(repo, relative)) == expected_hash,
                    "Protected source file changed")
        report["status"] = "passed"
        stage("source_preservation")
        return report_path
    except Exception as exc:
        report["status"] = "failed"
        report["failed_stage"] = (
            ["isolated_checkout", "published_baseline", "parser_and_datasets",
             "analysis_and_tables", "source_preservation"]
            [min(len(report["completed_stages"]), 4)]
        )
        report["error_type"] = type(exc).__name__
        save()
        raise RebuildError("Rebuild failed at " + report["failed_stage"] +
                           "; retained report and local stage logs: " +
                           str(report_path)) from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--expected-head", required=True)
    parser.add_argument("--output-parent", type=Path)
    args = parser.parse_args(argv)
    try:
        path = run_pipeline(args.repo, args.expected_head, args.output_parent)
    except (RebuildError, OSError, UnicodeError, ValueError) as exc:
        print("REBUILD FAILED: " + str(exc), file=sys.stderr)
        return 1
    print("REBUILD: PASSED")
    print("Report: " + str(path))
    print("Original repository: no output files replaced")
    return 0


if __name__ == "__main__":
    sys.exit(main())
