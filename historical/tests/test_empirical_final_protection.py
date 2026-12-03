"""Prospective guards for the already-consumed empirical final-test range."""

import subprocess
import sys

import pytest

from common.seeds import forbid_final


def test_empirical_final_seeds_forbidden_for_nonfinal_work():
    with pytest.raises(ValueError, match="24000-24199"):
        forbid_final(range(24000, 24200), "smoke test")


def test_empirical_final_cli_refuses_without_final_flag(tmp_path):
    out = tmp_path / "must_not_exist.csv"
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "evaluation.evaluate_policies",
            "--scenario",
            "empirical",
            "--seeds",
            "emp_final_test",
            "--out",
            str(out),
        ],
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0
    assert "24000-24199" in proc.stderr
    assert not out.exists()


def test_empirical_final_cli_does_not_overwrite_existing_output(tmp_path):
    out = tmp_path / "frozen.csv"
    out.write_bytes(b"original frozen bytes\n")
    before = out.read_bytes()
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "evaluation.evaluate_policies",
            "--scenario",
            "empirical",
            "--seeds",
            "emp_final_test",
            "--final",
            "--out",
            str(out),
        ],
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0
    assert out.read_bytes() == before
