# Data Migration Validation Tool

A small Python project that compares customer records from a source CSV with records returned by a target-system REST API. It identifies missing IDs, duplicate source email addresses and customer-name mismatches, then writes the findings to an Excel workbook.

This repository is a learning/demo project. The included CSV and default API are sample data sources; use a controlled test dataset and an approved target endpoint before adapting the tool to a real migration.

## What it validates

| Check | Meaning |
|---|---|
| Missing records | A source `customer_id` is absent from the target API's `id` values. |
| Duplicate emails | Every source row belonging to a repeated, non-blank email group is reported. |
| Name mismatches | A source and target row with the same ID have different names. |

The validator reports discrepancies. It does not change data in either system.

## Pipeline

```text
Source CSV ──► Load with pandas ──┐
                                  ├──► Validation ──► Excel workbook
Target REST API ──► Fetch JSON ───┘
```

## Project structure

```text
data-migration-validator/
├── data/
│   └── source_customers.csv
├── src/
│   ├── fetch_api.py
│   ├── load_data.py
│   ├── report.py
│   └── validator.py
├── tests/
│   ├── test_io_and_report.py
│   └── test_validator.py
├── .github/workflows/
│   └── tests.yml
├── main.py
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Requirements and setup

Use Python 3.12 and Git.

### Ubuntu / macOS

```bash
git clone https://github.com/rakesh-itnal/data-migration-validator.git
cd data-migration-validator

python3.12 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

### Windows PowerShell

```powershell
git clone https://github.com/rakesh-itnal/data-migration-validator.git
Set-Location data-migration-validator

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

## Run the validation

From the repository root:

```bash
python main.py
```

By default, the script reads `data/source_customers.csv`, requests target records from the configured demo endpoint, and writes `reports/validation_report.xlsx`.

All paths and the target API can be changed through command-line options:

```bash
python main.py \
  --source data/source_customers.csv \
  --target-api-url https://jsonplaceholder.typicode.com/users \
  --report reports/validation_report.xlsx
```

The same settings can be supplied with environment variables:

| Variable | Purpose | Default |
|---|---|---|
| `SOURCE_CSV_PATH` | Source CSV input | `data/source_customers.csv` |
| `TARGET_API_URL` | Target REST endpoint | JSONPlaceholder users endpoint |
| `REPORT_OUTPUT_PATH` | Excel output path | `reports/validation_report.xlsx` |

Command-line options override the environment-variable values.

If the HTTP request fails, the demo adapter uses a small synthetic fallback dataset so that the example can still run offline. The report does not currently label each row with its source, so check the console output and confirm the API was available before interpreting a report as a live migration comparison.

## Excel report

The workbook contains four worksheets:

- **Summary** — count of discrepancies by validation type.
- **Duplicate Records** — every source row involved in a duplicate email group.
- **Missing Records** — source customer IDs not present in the target data.
- **Name Mismatches** — IDs whose source and target names differ.

## Run tests

```bash
python -m pytest -q
```

The tests use temporary files and mocked HTTP responses; they do not need a live target API. GitHub Actions runs the suite on pull requests and branch pushes.

## Limitations

- The example assumes source IDs map to target API `id` values.
- Name comparison is exact; it does not perform fuzzy matching or normalization.
- Duplicate detection is performed on the source email column.
- A missing API request falls back to synthetic sample records. This is intended for a demo, not for production migration sign-off.
- There is no write-back, reconciliation workflow, audit trail, or automatic correction of source/target records.
