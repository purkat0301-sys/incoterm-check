# Changelog

## 0.1.0 - 2026-11-30

- `csv`: check a shipments file for unknown or withdrawn codes, a missing named place or port, a sea-only term used with air/road/rail, and CIP/CIF rows without insurance.
- `term`: the same checks on a single term, place, mode and insurance flag.
- `list`: print the eleven 2020 codes and the withdrawn 2010 codes this tool knows.
- `--allow-withdrawn`, `--strict`, `--format json`.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
