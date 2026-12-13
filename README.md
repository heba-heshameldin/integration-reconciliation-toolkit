# ReconCheck

Compare ERP and POS CSV exports by business key with decimal tolerances and duplicate detection.

Python 3.10+ · MIT · Local processing · No runtime dependencies

## Interactive preview

Download and extract the repository, then run `python ui.py` from its root.
Open the printed loopback URL if your browser does not launch. The example runs immediately. Paste text or select two UTF-8 files up to 5 MB each, choose **Compare**, and download the JSON report. **Load example** restores the sample. Stop with Ctrl+C.

The viewer uses temporary files on your machine and the same Python comparison engine as the CLI. Use the CLI for automation. The viewer runs from source and is not installed by pip.

## Try it

A sale can have the correct total and still carry the wrong tax. This fixture also reuses invoice 001 across two stores. Compare both parts of the key to avoid false matches.

```sh
python -m pip install .
reconcheck examples/pos.csv examples/erp.csv --key store --key id:ref --amount total:gross --amount tax --tolerance 0.01
```

Expected exit **1**. [Full JSON report](examples/report.json)

| Store / invoice | Finding |
| --- | --- |
| A / 001 | Matched |
| A / 002 | Tax is 2 lower in ERP |
| A / 003 | Two POS rows, comparison skipped |
| B / 001 | Missing from ERP |
| B / 004 | Missing from POS |

Repeat `--key` and `--amount` for additional columns. Use source:target when names differ. The inclusive absolute tolerance applies separately to each amount. Delta is target minus source. Counts are in source, target order. Matched keys are counted and omitted from issues.

## Operating limits

Use UTF-8 comma-separated files with unique headers and one row per business key. Keys are case-sensitive strings trimmed at both ends. Leading zeros are significant. Compare one currency at a time or include currency in the key. No FX conversion, tax calculation or aggregation. Decimal inputs support 40 digits with exponents from -20 to 20. Both files must fit in memory.

Exit 0 means agreement, 1 means differences, 2 means invalid input. Redirect stdout to a local JSON file for review. Reports contain keys and amounts. Keep them private.

[Contributing and tests](CONTRIBUTING.md) · [MIT](LICENSE)
