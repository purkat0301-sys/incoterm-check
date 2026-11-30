"""Check one shipment or a CSV of shipments."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable

from .terms import ALL_TERMS, TERMS_2020, normalize_code

WATER_MODES = frozenset({"sea", "ocean", "water", "inland-waterway", "inland_waterway", "barge", "maritime"})
NON_WATER_MODES = frozenset({"air", "road", "truck", "rail", "railage", "courier", "mail", "multimodal", "land"})
YES = frozenset({"1", "y", "yes", "true", "t", "x", "covered", "included"})
NO = frozenset({"0", "n", "no", "false", "f", "none", "missing", "uncovered", "excluded", ""})

DEFAULT_COLS = {
    "code": ("incoterm", "incoterms", "term", "terms", "inco_term", "inco"),
    "place": ("place", "named_place", "port", "named_port", "location", "dest", "destination", "city"),
    "mode": ("mode", "transport", "transport_mode", "shipment_mode", "modality"),
    "insurance": ("insurance", "insured", "has_insurance", "cargo_insurance"),
}


@dataclass(frozen=True)
class Finding:
    row: int  # 1-based data row, 0 for a single --term check
    code: str
    level: str  # "error" or "warning"
    message: str
    field: str = ""

    def line(self) -> str:
        loc = f"row {self.row}" if self.row else "input"
        bit = f"{self.field}: " if self.field else ""
        return f"{loc}: {self.level}: {self.code}: {bit}{self.message}"


def _blank(s: str | None) -> bool:
    return s is None or str(s).strip() == ""


def _pick_col(headers: list[str], aliases: tuple[str, ...], explicit: str | None) -> str | None:
    if explicit:
        if explicit in headers:
            return explicit
        lower = {h.lower(): h for h in headers}
        return lower.get(explicit.lower())
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def check_one(
    term: str,
    place: str = "",
    mode: str = "",
    insurance: str = "",
    *,
    allow_withdrawn: bool = False,
    row: int = 0,
) -> list[Finding]:
    found: list[Finding] = []
    if _blank(term):
        return [Finding(row, "missing-term", "error", "no Incoterms code was given", "term")]
    raw = term.strip()
    norm = normalize_code(raw)
    info = ALL_TERMS.get(norm)
    if info is None:
        found.append(Finding(row, "unknown-term", "error", f"{raw!r} is not a recognised Incoterms 2020 or withdrawn 2010 code", "term"))
        return found
    if info.withdrawn:
        succ = f"; the 2020 successor is {info.successor}" if info.successor else ""
        level = "warning" if allow_withdrawn else "error"
        found.append(Finding(row, "withdrawn-term", level, f"{info.code} was withdrawn in 2020{succ}", "term"))
        if not allow_withdrawn:
            return found
    if _blank(place):
        kind = "named port" if info.place_kind == "port" else "named place"
        found.append(Finding(row, "missing-place", "error", f"{info.code} needs a {kind} of {info.place_leg}", "place"))
    mode_n = (mode or "").strip().lower().replace(" ", "-")
    if mode_n and info.transport == "water" and mode_n in NON_WATER_MODES:
        found.append(
            Finding(
                row,
                "water-term-wrong-mode",
                "error",
                f"{info.code} is a sea / inland-waterway term, but the mode is {mode_n!r}",
                "mode",
            )
        )
    if not _blank(insurance) and info.insurance == "required":
        ins = insurance.strip().lower()
        if ins in NO:
            found.append(
                Finding(
                    row,
                    "insurance-required",
                    "error",
                    f"{info.code} requires cargo insurance, but insurance is {insurance.strip()!r}",
                    "insurance",
                )
            )
        elif ins not in YES and ins not in NO:
            found.append(
                Finding(
                    row,
                    "insurance-unrecognised",
                    "warning",
                    f"insurance value {insurance.strip()!r} was not recognised as yes or no; CIP and CIF require insurance",
                    "insurance",
                )
            )
    return found


def _open(path: Path):
    data = path.read_bytes()
    if data.startswith(b"\xff\xfe"):
        text = data.decode("utf-16")
    elif data.startswith(b"\xfe\xff"):
        text = data.decode("utf-16")
    else:
        text = data.decode("utf-8-sig")
    return io.StringIO(text)


def check_csv(
    path: Path,
    *,
    code_col: str | None = None,
    place_col: str | None = None,
    mode_col: str | None = None,
    insurance_col: str | None = None,
    allow_withdrawn: bool = False,
) -> tuple[list[Finding], int, dict[str, str | None]]:
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise ValueError(f"{path}: no header row")
        headers = list(reader.fieldnames)
        cols = {
            "code": _pick_col(headers, DEFAULT_COLS["code"], code_col),
            "place": _pick_col(headers, DEFAULT_COLS["place"], place_col),
            "mode": _pick_col(headers, DEFAULT_COLS["mode"], mode_col),
            "insurance": _pick_col(headers, DEFAULT_COLS["insurance"], insurance_col),
        }
        if cols["code"] is None:
            raise ValueError(
                f"{path}: no Incoterms column (tried {', '.join(DEFAULT_COLS['code'])}; use --code-col)"
            )
        findings: list[Finding] = []
        n = 0
        for i, rec in enumerate(reader, start=1):
            n += 1
            findings.extend(
                check_one(
                    rec.get(cols["code"] or "", "") or "",
                    rec.get(cols["place"] or "", "") or "" if cols["place"] else "",
                    rec.get(cols["mode"] or "", "") or "" if cols["mode"] else "",
                    rec.get(cols["insurance"] or "", "") or "" if cols["insurance"] else "",
                    allow_withdrawn=allow_withdrawn,
                    row=i,
                )
            )
        return findings, n, cols


def known_codes() -> list[str]:
    return list(TERMS_2020) + list(ALL_TERMS.keys() - TERMS_2020.keys())


def findings_to_dicts(items: Iterable[Finding]) -> list[dict]:
    return [asdict(x) for x in items]
