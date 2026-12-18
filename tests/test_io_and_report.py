import pandas as pd
import pytest
import requests

from src import fetch_api
from src import report


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


def test_fetch_api_uses_configured_url_and_returns_records(monkeypatch):
    requested = []
    monkeypatch.setattr(
        fetch_api.requests,
        "get",
        lambda url, timeout: requested.append((url, timeout))
        or FakeResponse([{"id": 7, "name": "Ada"}]),
    )

    result = fetch_api.fetch_api_data("https://example.test/customers")

    assert requested == [("https://example.test/customers", 10)]
    assert result.to_dict("records") == [{"id": 7, "name": "Ada"}]


def test_fetch_api_rejects_non_array_response(monkeypatch):
    monkeypatch.setattr(
        fetch_api.requests,
        "get",
        lambda url, timeout: FakeResponse({"id": 7, "name": "Ada"}),
    )

    with pytest.raises(ValueError, match="JSON array"):
        fetch_api.fetch_api_data("https://example.test/customers")


def test_fetch_api_uses_demo_fixture_only_when_request_fails(monkeypatch):
    def raise_connection_error(url, timeout):
        raise requests.ConnectionError("offline")

    monkeypatch.setattr(fetch_api.requests, "get", raise_connection_error)

    result = fetch_api.fetch_api_data("https://example.test/customers")

    assert list(result.columns) == ["id", "name"]
    assert not result.empty


def test_generate_report_writes_to_configured_destination(tmp_path):
    duplicates = pd.DataFrame(
        {
            "customer_id": [1, 2],
            "email": ["same@example.com", "same@example.com"],
        }
    )
    output_path = tmp_path / "custom" / "validation.xlsx"

    created_path = report.generate_report(
        missing={3},
        duplicates=duplicates,
        mismatches=[2],
        output_path=output_path,
    )

    assert created_path == output_path
    assert output_path.exists()

    workbook = pd.ExcelFile(output_path)
    assert workbook.sheet_names == [
        "Summary",
        "Duplicate Records",
        "Missing Records",
        "Name Mismatches",
    ]
    summary = pd.read_excel(output_path, sheet_name="Summary")
    assert summary["Count"].tolist() == [1, 2, 1]
