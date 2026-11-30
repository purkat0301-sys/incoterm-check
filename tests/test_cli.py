import json
from pathlib import Path

from incoterm_check.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"


def test_term_ok(capsys):
    assert main(["term", "FOB", "--place", "Shanghai", "--mode", "sea"]) == 0
    out = capsys.readouterr().out
    assert "0 error(s)" in out


def test_term_fails():
    assert main(["term", "FOB", "--mode", "air"]) == 1


def test_csv_example_errors():
    assert main(["csv", str(EX / "shipments.csv")]) == 1


def test_csv_clean():
    assert main(["csv", str(EX / "shipments-clean.csv")]) == 0


def test_csv_json(capsys):
    assert main(["csv", str(EX / "shipments.csv"), "--format", "json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["rows"] == 6
    assert data["errors"] >= 1
    codes = {f["code"] for f in data["findings"]}
    assert "water-term-wrong-mode" in codes
    assert "withdrawn-term" in codes
    assert "missing-place" in codes
    assert "insurance-required" in codes


def test_allow_withdrawn_still_flags(capsys):
    # DAT is withdrawn; with --allow-withdrawn it becomes a warning
    rc = main(["csv", str(EX / "shipments.csv"), "--allow-withdrawn", "--format", "json"])
    data = json.loads(capsys.readouterr().out)
    withdrawn = [f for f in data["findings"] if f["code"] == "withdrawn-term"]
    assert withdrawn and all(f["level"] == "warning" for f in withdrawn)
    # other errors remain, so exit is still 1
    assert rc == 1


def test_strict_warnings():
    # a file with only a withdrawn term + place, allowed, should be 0 unless --strict
    assert main(["term", "DAT", "--place", "Rotterdam", "--allow-withdrawn"]) == 0
    assert main(["term", "DAT", "--place", "Rotterdam", "--allow-withdrawn", "--strict"]) == 1


def test_list(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "FOB" in out and "DAT" in out and "withdrawn" in out


def test_list_json(capsys):
    assert main(["list", "--format", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert {r["code"] for r in data} >= {"EXW", "FOB", "DAT", "DPU"}


def test_missing_file():
    assert main(["csv", "/no/such/shipments.csv"]) == 2


def test_no_code_column(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("a,b\n1,2\n")
    assert main(["csv", str(p)]) == 2


def test_custom_columns(tmp_path, capsys):
    p = tmp_path / "x.csv"
    p.write_text("rule,city,how\nFOB,Ningbo,sea\n")
    assert main(["csv", str(p), "--code-col", "rule", "--place-col", "city", "--mode-col", "how"]) == 0
