
import csv
import io
import json
import os
from unittest.mock import MagicMock, patch

import pytest

os.environ["RAW_BUCKET"] = "test-raw-bucket"

from handler import process_file, validate_record

# -------------------------------
# Record validation tests
# -------------------------------

def test_valid_customer():
    row = {
        "customer_id": "CUST0001",
        "customer_name": "Customer 1",
        "city": "Bangalore",
        "country": "India",
    }
    assert validate_record("customers", row) is None


def test_customer_missing_id():
    row = {
        "customer_id": "",
        "customer_name": "Customer 1",
        "city": "Bangalore",
        "country": "India",
    }
    assert validate_record("customers", row) == "Missing customer_id"


def test_valid_transaction():
    row = {
        "transaction_id": "TXN00001",
        "customer_id": "CUST0001",
        "amount": "15000.50",
        "currency": "INR",
        "transaction_date": "2026-12-15",
    }
    assert validate_record("sales_transactions", row) is None


def test_invalid_transaction_amount():
    row = {
        "transaction_id": "TXN00001",
        "customer_id": "CUST0001",
        "amount": "-100",
        "currency": "INR",
        "transaction_date": "2026-12-15",
    }
    assert (
        validate_record("sales_transactions", row)
        == "Amount must be greater than zero"
    )


def test_negative_inventory():
    row = {
        "product_id": "PROD0001",
        "warehouse_id": "WH001",
        "quantity": "-10",
        "last_updated": "2026-12-15T10:00:00+00:00",
    }
    assert (
        validate_record("inventory", row)
        == "Quantity cannot be negative"
    )


# -------------------------------
# File processing tests
# -------------------------------

@patch("handler.s3")
def test_process_file_writes_valid_records_to_raw(mock_s3):
    csv_content = (
        "customer_id,customer_name,city,country\n"
        "CUST0001,Customer 1,Bangalore,India\n"
        "CUST0002,Customer 2,Mumbai,India\n"
    )

    mock_s3.get_object.return_value = {
        "Body": MagicMock(
            read=lambda: csv_content.encode("utf-8")
        )
    }

    result = process_file("test-landing-bucket", "customers.csv")

    assert result["valid_records"] == 2
    assert result["rejected_records"] == 0

    mock_s3.put_object.assert_called_once()

    uploaded = mock_s3.put_object.call_args.kwargs

    assert uploaded["Bucket"] == "test-raw-bucket"
    assert uploaded["Key"] == "customers/customers.csv"

    output = uploaded["Body"].decode("utf-8")
    rows = list(csv.DictReader(io.StringIO(output)))

    assert len(rows) == 2
    assert rows[0]["customer_id"] == "CUST0001"


@patch("handler.s3")
def test_process_file_quarantines_invalid_records(mock_s3):
    csv_content = (
        "transaction_id,customer_id,amount,currency,transaction_date\n"
        "TXN00001,CUST0001,15000,INR,2026-12-15\n"
        "TXN00002,CUST0002,-100,INR,2026-12-15\n"
    )

    mock_s3.get_object.return_value = {
        "Body": MagicMock(
            read=lambda: csv_content.encode("utf-8")
        )
    }

    result = process_file(
        "test-landing-bucket",
        "sales_transactions.csv",
    )

    assert result["valid_records"] == 1
    assert result["rejected_records"] == 1
    assert mock_s3.put_object.call_count == 2

    uploaded_objects = {
        call.kwargs["Key"]: call.kwargs
        for call in mock_s3.put_object.call_args_list
    }

    assert (
        "sales_transactions/sales_transactions.csv"
        in uploaded_objects
    )

    quarantine_key = (
        "quarantine/sales_transactions/sales_transactions.csv"
    )
    assert quarantine_key in uploaded_objects

    quarantine_output = uploaded_objects[quarantine_key]["Body"].decode(
        "utf-8"
    )

    rejected_rows = list(
        csv.DictReader(io.StringIO(quarantine_output))
    )

    assert len(rejected_rows) == 1
    assert rejected_rows[0]["transaction_id"] == "TXN00002"
    assert rejected_rows[0]["rejection_reason"] == (
        "Amount must be greater than zero"
    )


@patch("handler.s3")
def test_process_file_quarantines_row_with_missing_column(mock_s3):
    csv_content = (
        "customer_id,customer_name,city,country\n"
        "CUST0001,Customer 1,Bangalore,India\n"
        "CUST0002,Customer 2,Mumbai\n"
    )

    mock_s3.get_object.return_value = {
        "Body": MagicMock(
            read=lambda: csv_content.encode("utf-8")
        )
    }

    result = process_file("test-landing-bucket", "customers.csv")

    assert result["valid_records"] == 1
    assert result["rejected_records"] == 1
    assert mock_s3.put_object.call_count == 2

    uploaded_objects = {
        call.kwargs["Key"]: call.kwargs
        for call in mock_s3.put_object.call_args_list
    }

    quarantine_key = "quarantine/customers/customers.csv"
    quarantine_output = uploaded_objects[quarantine_key]["Body"].decode(
        "utf-8"
    )

    rejected_rows = list(
        csv.DictReader(io.StringIO(quarantine_output))
    )

    assert rejected_rows[0]["customer_id"] == "CUST0002"
    assert "Missing column values: country" in (
        rejected_rows[0]["rejection_reason"]
    )


@patch("handler.s3")
def test_process_file_quarantines_row_with_extra_column(mock_s3):
    csv_content = (
        "customer_id,customer_name,city,country\n"
        "CUST0001,Customer 1,Bangalore,India\n"
        "CUST0002,Customer 2,Mumbai,India,UnexpectedValue\n"
    )

    mock_s3.get_object.return_value = {
        "Body": MagicMock(
            read=lambda: csv_content.encode("utf-8")
        )
    }

    result = process_file("test-landing-bucket", "customers.csv")

    assert result["valid_records"] == 1
    assert result["rejected_records"] == 1

    uploaded_objects = {
        call.kwargs["Key"]: call.kwargs
        for call in mock_s3.put_object.call_args_list
    }

    quarantine_key = "quarantine/customers/customers.csv"
    quarantine_output = uploaded_objects[quarantine_key]["Body"].decode(
        "utf-8"
    )

    rejected_rows = list(
        csv.DictReader(io.StringIO(quarantine_output))
    )

    assert rejected_rows[0]["customer_id"] == "CUST0002"
    assert rejected_rows[0]["extra_columns"] == '["UnexpectedValue"]'
    assert "Unexpected extra columns" in (
        rejected_rows[0]["rejection_reason"]
    )


@patch("handler.s3")
def test_process_file_quarantines_row_with_missing_and_extra_columns(
    mock_s3,
):
    csv_content = (
        "customer_id,customer_name,city,country\n"
        "CUST0001,Customer 1,Bangalore,India\n"
        "CUST0002,Customer 2,Mumbai,India,UnexpectedValue\n"
        "CUST0003,Customer 3,Delhi\n"
    )

    mock_s3.get_object.return_value = {
        "Body": MagicMock(
            read=lambda: csv_content.encode("utf-8")
        )
    }

    result = process_file("test-landing-bucket", "customers.csv")

    assert result["valid_records"] == 1
    assert result["rejected_records"] == 2

    uploaded_objects = {
        call.kwargs["Key"]: call.kwargs
        for call in mock_s3.put_object.call_args_list
    }

    quarantine_key = "quarantine/customers/customers.csv"
    quarantine_output = uploaded_objects[quarantine_key]["Body"].decode(
        "utf-8"
    )

    rejected_rows = list(
        csv.DictReader(io.StringIO(quarantine_output))
    )

    assert len(rejected_rows) == 2
    assert rejected_rows[0]["extra_columns"] == '["UnexpectedValue"]'
    assert "Unexpected extra columns" in (
        rejected_rows[0]["rejection_reason"]
    )
    assert "Missing column values: country" in (
        rejected_rows[1]["rejection_reason"]
    )


@patch("handler.process_file")
def test_lambda_handler_returns_only_failed_messages(mock_process_file):
    from handler import lambda_handler

    mock_process_file.side_effect = [
        None,
        Exception("Simulated S3 processing failure"),
    ]

    event = {
        "Records": [
            {
                "messageId": "msg-success",
                "body": (
                    '{"Records":[{"s3":{"bucket":{"name":"landing"},'
                    '"object":{"key":"customers.csv"}}}]}'
                ),
            },
            {
                "messageId": "msg-failure",
                "body": (
                    '{"Records":[{"s3":{"bucket":{"name":"landing"},'
                    '"object":{"key":"sales_transactions.csv"}}}]}'
                ),
            },
        ]
    }

    result = lambda_handler(event, None)

    assert result == {
        "batchItemFailures": [
            {"itemIdentifier": "msg-failure"}
        ]
    }

    assert mock_process_file.call_count == 2


@patch("handler.s3")
def test_process_file_rejects_duplicate_csv_headers(mock_s3):
    csv_content = (
        "customer_id,customer_id,city,country\n"
        "CUST0001,CUST0002,Bangalore,India\n"
    )

    mock_s3.get_object.return_value = {
        "Body": MagicMock(
            read=lambda: csv_content.encode("utf-8")
        )
    }

    with pytest.raises(ValueError, match="Invalid CSV schema"):
        process_file("test-landing-bucket", "customers.csv")

    mock_s3.put_object.assert_not_called()


@patch("handler.s3")
def test_process_file_rejects_unsupported_file_type(mock_s3):
    with pytest.raises(ValueError, match="Unsupported file type"):
        process_file("test-landing-bucket", "customers.json")

    mock_s3.get_object.assert_not_called()


@patch("handler.process_file")
def test_lambda_handler_ignores_s3_test_notification(mock_process_file):
    from handler import lambda_handler

    event = {
        "Records": [{
            "messageId": "msg-test",
            "body": json.dumps({"Event": "s3:TestEvent"}),
        }]
    }

    result = lambda_handler(event, None)

    assert result == {"batchItemFailures": []}
    mock_process_file.assert_not_called()


@patch("handler.process_file")
def test_lambda_handler_ignores_non_creation_events(mock_process_file):
    from handler import lambda_handler

    event = {
        "Records": [{
            "messageId": "msg-delete",
            "body": json.dumps({
                "Records": [{
                    "eventName": "ObjectRemoved:Delete",
                    "s3": {
                        "bucket": {"name": "test-landing-bucket"},
                        "object": {"key": "customers.csv"},
                    },
                }]
            }),
        }]
    }

    result = lambda_handler(event, None)

    assert result == {"batchItemFailures": []}
    mock_process_file.assert_not_called()

def test_customer_with_missing_name():
    row = {
        "customer_id": "CUST001",
        "customer_name": None,
        "city": "Bangalore",
        "country": "India",
    }

    assert validate_record("customers", row) == "Missing customer_name"


def test_customer_with_blank_id():
    row = {
        "customer_id": "   ",
        "customer_name": "Test Customer",
        "city": "Bangalore",
        "country": "India",
    }

    assert validate_record("customers", row) == "Missing customer_id"
