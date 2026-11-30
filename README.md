> **Need to check a column of Incoterms codes before a shipment goes out? Start here.**
> incoterm-check reads a shipments CSV (or a single term), confirms the code is an Incoterms 2020 rule, and flags a missing named place or port, a sea-only term used with air or road, withdrawn 2010 codes, and CIP/CIF rows that have no cargo insurance.

<div align="center">

# incoterm-check

**Catch a bad Incoterms code in a spreadsheet, not at the border.**

[![CI](https://github.com/purkat0301-sys/incoterm-check/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/incoterm-check/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/csv.svg" alt="incoterm-check csv on a made-up shipments file, reporting a sea term used with air, CIF without insurance, withdrawn DAT, and a missing place" width="900">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A typo (`F0B`), a withdrawn 2010 code (`DAT`, `DDU`) or a `FOB` row whose mode is `air` will pass a visual glance of a spreadsheet. incoterm-check is a small, offline CLI for that structural check. It is **not** a substitute for the official ICC rules, and it does not tell you who should pay duty or when risk passes.

Incoterms® is a trademark of the International Chamber of Commerce (ICC). This tool uses only the published 2020 code list and a few structural facts (which codes are sea / inland-waterway only, which require a named place or port, which require cargo insurance). It does not reproduce official rule text.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/incoterm-check

incoterm-check csv shipments.csv
incoterm-check term FOB --place Shanghai --mode sea
incoterm-check list
```

The CSV command looks for columns named `incoterm` / `term`, `place` / `port`, `mode` / `transport`, and `insurance`. Override them with `--code-col`, `--place-col`, `--mode-col`, `--insurance-col`.

## What it checks

| Code | Level | Meaning |
|---|---|---|
| `missing-term`, `unknown-term` | error | Empty, or not a 2020 or withdrawn 2010 code (aliases such as `Free on board` are accepted) |
| `withdrawn-term` | error (warning with `--allow-withdrawn`) | `DAT`, `DAF`, `DES`, `DEQ` or `DDU`. `DAT` names `DPU` as the 2020 successor |
| `missing-place` | error | Every code needs a named place or, for FAS/FOB/CFR/CIF, a named port |
| `water-term-wrong-mode` | error | FAS, FOB, CFR or CIF used with a non-water mode (`air`, `road`, `truck`, `rail`, ...) |
| `insurance-required` | error | CIP or CIF with insurance set to no / 0 / empty-like values |
| `insurance-unrecognised` | warning | CIP or CIF with an insurance value the tool does not treat as yes or no |

`--strict` fails the run on warnings too. `--format json` is available. Exit codes: `0` clean, `1` errors (or warnings with `--strict`), `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/incoterm-check
- run: incoterm-check csv shipments.csv
```

## Limitations

- The official ICC text is the authority for what a term means in a contract. This tool only checks codes and a few fields around them.
- It does not know whether "Paris" is a port, and it does not geocode the place. Sea-only terms are flagged only when a mode column says something other than sea / water.
- Insurance is only checked when a column is present and the term is CIP or CIF. A missing column is not treated as "no insurance".
- The alias list is short. A free-text clause that buries the code in a sentence may not be parsed.
- Tested on made-up tables, not on a live shipment book.

## Compared with other options

A GitHub search on 2026-11-30 found no dedicated Incoterms CSV linter under this name. ERP and logistics systems validate terms in their own screens; incoterm-check is a local file check you can run in CI. The ICC publication remains the reference.

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

Related: [landed-cost](https://github.com/purkat0301-sys/landed-cost) for freight and duty maths on a costed shipment.

## License

MIT, see [LICENSE](LICENSE).
