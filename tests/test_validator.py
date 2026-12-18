import pandas as pd
import pytest

from src.validator import (
    find_duplicate_records,
    find_missing_records,
    find_name_mismatches,
)


def test_find_missing_records_returns_ids_absent_from_target():
    source = pd.DataFrame({"customer_id": [1, 2, 3, None]})
    target = pd.DataFrame({"id": [1, 3, None]})

    assert find_missing_records(source, target) == {2}


def test_find_missing_records_reports_missing_schema_column():
    source = pd.DataFrame({"id": [1]})
    target = pd.DataFrame({"id": [1]})

    with pytest.raises(ValueError, match="Source data is missing.*customer_id"):
        find_missing_records(source, target)


def test_find_duplicate_records_returns_all_rows_in_duplicate_groups():
    source = pd.DataFrame(
        {
            "customer_id": [1, 2, 3, 4, 5],
            "email": ["same@example.com", "unique@example.com", "same@example.com",
                      "another@example.com", "another@example.com"],
        }
    )

    duplicates = find_duplicate_records(source)

    assert set(duplicates["customer_id"]) == {1, 3, 4, 5}


def test_find_duplicate_records_does_not_group_blank_or_missing_emails():
    source = pd.DataFrame({"email": ["", None, "   ", "person@example.com"]})

    assert find_duplicate_records(source).empty


def test_find_duplicate_records_requires_email_column():
    with pytest.raises(ValueError, match="Source data is missing.*email"):
        find_duplicate_records(pd.DataFrame({"customer_id": [1]}))


def test_find_name_mismatches_ignores_missing_target_records():
    source = pd.DataFrame({"customer_id": [1, 2, 3], "name": ["Ada", "Lin", "Grace"]})
    target = pd.DataFrame({"id": [1, 2], "name": ["Ada", "Lin"]})

    assert find_name_mismatches(source, target) == []


def test_find_name_mismatches_returns_only_different_names():
    source = pd.DataFrame({"customer_id": [1, 2, 3], "name": ["Ada", "Lin", "Grace"]})
    target = pd.DataFrame({"id": [1, 2, 3], "name": ["Ada", "Ling", "Grace"]})

    assert find_name_mismatches(source, target) == [2]


def test_find_name_mismatches_uses_first_duplicate_target_id():
    source = pd.DataFrame({"customer_id": [1], "name": ["Ada"]})
    target = pd.DataFrame({"id": [1, 1], "name": ["Ada", "Different"]})

    assert find_name_mismatches(source, target) == []


def test_find_name_mismatches_reports_missing_schema_columns():
    source = pd.DataFrame({"customer_id": [1]})
    target = pd.DataFrame({"id": [1], "name": ["Ada"]})

    with pytest.raises(ValueError, match="Source data is missing.*name"):
        find_name_mismatches(source, target)
