"""Create an Excel workbook containing the migration validation results."""

from pathlib import Path

import pandas as pd


def generate_report(missing, duplicates, mismatches, output_path: str | Path) -> Path:
    """Write all validation results to the caller-selected workbook path."""
    report_path = Path(output_path).expanduser()
    report_path.parent.mkdir(parents=True, exist_ok=True)

    summary_df = pd.DataFrame(
        {
            "Validation Type": [
                "Missing Records",
                "Duplicate Records",
                "Name Mismatches",
            ],
            "Count": [
                len(missing),
                len(duplicates),
                len(mismatches),
            ],
        }
    )
    missing_df = pd.DataFrame({"Missing Customer IDs": list(missing)})
    mismatch_df = pd.DataFrame({"Name Mismatch Customer IDs": mismatches})

    with pd.ExcelWriter(report_path, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        duplicates.to_excel(writer, sheet_name="Duplicate Records", index=False)
        missing_df.to_excel(writer, sheet_name="Missing Records", index=False)
        mismatch_df.to_excel(writer, sheet_name="Name Mismatches", index=False)

        summary_sheet = writer.sheets["Summary"]
        summary_sheet.column_dimensions["A"].width = 25
        summary_sheet.column_dimensions["B"].width = 10

    print(f"Excel report generated at {report_path}")
    return report_path
