"""Validation helpers for comparing source and target customer datasets."""

import pandas as pd


def _require_columns(frame: pd.DataFrame, required: set[str], label: str) -> None:
    """Raise a readable error when an input frame does not match the expected schema."""
    missing = required.difference(frame.columns)
    if missing:
        columns = ", ".join(sorted(missing))
        raise ValueError(f"{label} data is missing required column(s): {columns}")


def find_missing_records(source_df: pd.DataFrame, target_df: pd.DataFrame) -> set:
    """Return source customer IDs that do not exist in the target dataset."""
    _require_columns(source_df, {"customer_id"}, "Source")
    _require_columns(target_df, {"id"}, "Target")

    source_ids = set(source_df["customer_id"].dropna())
    target_ids = set(target_df["id"].dropna())
    return source_ids - target_ids


def find_duplicate_records(source_df: pd.DataFrame) -> pd.DataFrame:
    """Return every row in a repeated, non-empty email group.

    Null or blank emails are not treated as duplicates: they represent missing
    contact data, not one shared email address.
    """
    _require_columns(source_df, {"email"}, "Source")

    has_email = source_df["email"].notna() & source_df["email"].astype(str).str.strip().ne("")
    duplicate_mask = has_email & source_df["email"].duplicated(keep=False)
    return source_df.loc[duplicate_mask].copy()


def find_name_mismatches(source_df: pd.DataFrame, target_df: pd.DataFrame) -> list:
    """Return IDs whose names differ between source and target.

    When the target contains duplicate IDs, the first target row is used, matching
    the behaviour of the original implementation. Duplicate target IDs should be
    reviewed separately before treating this comparison as authoritative.
    """
    _require_columns(source_df, {"customer_id", "name"}, "Source")
    _require_columns(target_df, {"id", "name"}, "Target")

    target_names = (
        target_df.drop_duplicates(subset="id", keep="first")
        .set_index("id")["name"]
    )
    matched = source_df["customer_id"].isin(target_names.index)
    candidates = source_df.loc[matched, ["customer_id", "name"]]
    target_values = candidates["customer_id"].map(target_names)
    mismatch_mask = candidates["name"].ne(target_values)
    return candidates.loc[mismatch_mask, "customer_id"].tolist()
