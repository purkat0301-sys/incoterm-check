# How incoterm-check was checked

There is no machine-readable official oracle for these structural checks: the ICC does not publish the rule book as a test suite, and this project does not copy official text.

What was checked:

- Unit tests for each finding code, including aliases (`Free on board`, `Ex Works`, `FOB Shanghai`), withdrawn terms, sea-only terms with `air` / `truck`, and CIP/CIF insurance flags. 20 tests on Python 3.10-3.13 (CI matrix).
- The made-up files in `examples/` are replayed in CI and must match `examples/*.out.txt`.
- `incoterm-check list` includes all eleven 2020 codes (EXW, FCA, CPT, CIP, DAP, DPU, DDP, FAS, FOB, CFR, CIF) and the withdrawn 2010 codes DAT, DAF, DES, DEQ, DDU.

What this does **not** prove: that a passing row is a correctly used Incoterms rule in a contract, or that a named place is a valid port.
