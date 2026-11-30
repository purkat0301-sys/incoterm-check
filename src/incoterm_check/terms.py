"""Incoterms 2020 codes and the structural checks this tool can make.

Incoterms(R) is a trademark of the International Chamber of Commerce (ICC).
This table is a compact, independently written description of the eleven 2020
codes and of four withdrawn 2010 codes. It is not a substitute for the official
ICC rules and does not reproduce their text.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Term:
    code: str
    year: int
    transport: str  # "any" or "water"
    place_kind: str  # "place" or "port"
    place_leg: str  # "departure" or "arrival"
    insurance: str  # "required" or "not_in_term"
    successor: str | None = None  # for withdrawn codes
    withdrawn: bool = False


# Eleven Incoterms 2020 codes.
TERMS_2020: dict[str, Term] = {
    "EXW": Term("EXW", 2020, "any", "place", "departure", "not_in_term"),
    "FCA": Term("FCA", 2020, "any", "place", "departure", "not_in_term"),
    "CPT": Term("CPT", 2020, "any", "place", "arrival", "not_in_term"),
    "CIP": Term("CIP", 2020, "any", "place", "arrival", "required"),
    "DAP": Term("DAP", 2020, "any", "place", "arrival", "not_in_term"),
    "DPU": Term("DPU", 2020, "any", "place", "arrival", "not_in_term"),
    "DDP": Term("DDP", 2020, "any", "place", "arrival", "not_in_term"),
    "FAS": Term("FAS", 2020, "water", "port", "departure", "not_in_term"),
    "FOB": Term("FOB", 2020, "water", "port", "departure", "not_in_term"),
    "CFR": Term("CFR", 2020, "water", "port", "arrival", "not_in_term"),
    "CIF": Term("CIF", 2020, "water", "port", "arrival", "required"),
}

# Withdrawn 2010 codes still seen on older documents.
TERMS_WITHDRAWN: dict[str, Term] = {
    "DAT": Term("DAT", 2010, "any", "place", "arrival", "not_in_term", successor="DPU", withdrawn=True),
    "DAF": Term("DAF", 2010, "any", "place", "arrival", "not_in_term", withdrawn=True),
    "DES": Term("DES", 2010, "water", "port", "arrival", "not_in_term", withdrawn=True),
    "DEQ": Term("DEQ", 2010, "water", "port", "arrival", "not_in_term", withdrawn=True),
    "DDU": Term("DDU", 2010, "any", "place", "arrival", "not_in_term", withdrawn=True),
}

ALL_TERMS: dict[str, Term] = {**TERMS_2020, **TERMS_WITHDRAWN}

# Common misspellings and phrases mapped to a 2020 code (or withdrawn).
ALIASES: dict[str, str] = {
    "FREE CARRIER": "FCA",
    "FREE ON BOARD": "FOB",
    "FREE ALONGSIDE SHIP": "FAS",
    "COST AND FREIGHT": "CFR",
    "COST INSURANCE AND FREIGHT": "CIF",
    "COST, INSURANCE AND FREIGHT": "CIF",
    "CARRIAGE PAID TO": "CPT",
    "CARRIAGE AND INSURANCE PAID TO": "CIP",
    "DELIVERED AT PLACE": "DAP",
    "DELIVERED AT PLACE UNLOADED": "DPU",
    "DELIVERED AT TERMINAL": "DAT",
    "DELIVERED DUTY PAID": "DDP",
    "DELIVERED DUTY UNPAID": "DDU",
    "EX WORKS": "EXW",
    "EX-WORKS": "EXW",
    "EXWORKS": "EXW",
}


def normalize_code(raw: str) -> str:
    s = " ".join(raw.strip().upper().replace("_", " ").split())
    s = s.replace(".", "")
    if s in ALL_TERMS:
        return s
    if s in ALIASES:
        return ALIASES[s]
    # "FOB SHANGHAI" -> FOB if the first token is a code
    first = s.split(" ", 1)[0] if s else ""
    if first in ALL_TERMS:
        return first
    return s
