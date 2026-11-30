"""Command line for incoterm-check."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .check import check_csv, check_one, known_codes
from .terms import ALL_TERMS, TERMS_2020


def _print_text(findings, n_rows: int) -> None:
    errors = sum(1 for f in findings if f.level == "error")
    warnings = sum(1 for f in findings if f.level == "warning")
    print(f"{n_rows} shipment(s): {errors} error(s), {warnings} warning(s)")
    for f in findings:
        print(f"  {f.line()}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="incoterm-check",
        description="Check Incoterms 2020 codes and required named places on a shipment CSV or a single term.",
    )
    p.add_argument("--version", action="version", version=f"incoterm-check {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("csv", help="check a shipments CSV")
    c.add_argument("file")
    c.add_argument("--code-col")
    c.add_argument("--place-col")
    c.add_argument("--mode-col")
    c.add_argument("--insurance-col")
    c.add_argument("--allow-withdrawn", action="store_true", help="treat withdrawn 2010 codes as warnings, not errors")
    c.add_argument("--strict", action="store_true", help="exit 1 on warnings as well as errors")
    c.add_argument("--format", choices=("text", "json"), default="text")

    t = sub.add_parser("term", help="check a single term, place, mode and insurance flag")
    t.add_argument("term")
    t.add_argument("--place", default="")
    t.add_argument("--mode", default="")
    t.add_argument("--insurance", default="")
    t.add_argument("--allow-withdrawn", action="store_true")
    t.add_argument("--strict", action="store_true")
    t.add_argument("--format", choices=("text", "json"), default="text")

    l = sub.add_parser("list", help="print the codes this tool knows")
    l.add_argument("--format", choices=("text", "json"), default="text")

    a = p.parse_args(argv)
    if a.cmd == "list":
        rows = [
            {
                "code": k,
                "year": v.year,
                "transport": v.transport,
                "place": f"{v.place_kind} of {v.place_leg}",
                "insurance": v.insurance,
                "withdrawn": v.withdrawn,
                "successor": v.successor,
            }
            for k, v in ALL_TERMS.items()
        ]
        if a.format == "json":
            json.dump(rows, sys.stdout, indent=2)
            sys.stdout.write("\n")
        else:
            print("code  year  transport  place              insurance     status")
            for r in rows:
                status = "withdrawn" + (f" -> {r['successor']}" if r["successor"] else "") if r["withdrawn"] else "2020"
                print(f"{r['code']:<5} {r['year']}  {r['transport']:<10} {r['place']:<18} {r['insurance']:<13} {status}")
        return 0
    try:
        if a.cmd == "term":
            findings = check_one(a.term, a.place, a.mode, a.insurance, allow_withdrawn=a.allow_withdrawn)
            n = 1
        else:
            findings, n, _cols = check_csv(
                Path(a.file),
                code_col=a.code_col,
                place_col=a.place_col,
                mode_col=a.mode_col,
                insurance_col=a.insurance_col,
                allow_withdrawn=a.allow_withdrawn,
            )
    except (OSError, ValueError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.format == "json":
        json.dump(
            {
                "rows": n,
                "errors": sum(1 for f in findings if f.level == "error"),
                "warnings": sum(1 for f in findings if f.level == "warning"),
                "findings": [f.__dict__ for f in findings],
            },
            sys.stdout,
            indent=2,
        )
        sys.stdout.write("\n")
    else:
        _print_text(findings, n)
    errors = any(f.level == "error" for f in findings)
    warnings = any(f.level == "warning" for f in findings)
    if errors or (a.strict and warnings):
        return 1
    return 0
