
import csv
import io
import json
import logging
import os
from datetime import date
from urllib.parse import unquote_plus

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client("s3")

RAW_BUCKET = os.environ["RAW_BUCKET"]

SCHEMAS = {
    "customers": {
        "customer_id",
        "customer_name",
        "city",
        "country",
    },
    "sales_transactions": {
        "transaction_id",
        "customer_id",
        "amount",
        "currency",
        "transaction_date",
    },
    "inventory": {
        "product_id",
        "warehouse_id",
        "quantity",
        "last_updated",
    },
}

def is_blank(value):
    """Return True when a CSV value is missing or contains only whitespace."""
    return not isinstance(value, str) or not value.strip()


def validate_record(dataset, row):
    """Validate an individual record."""

    if dataset == "customers":
        if is_blank(row.get("customer_id")):
            return "Missing customer_id"

        if is_blank(row.get("customer_name")):
            return "Missing customer_name"

    elif dataset == "sales_transactions":
        if is_blank(row.get("transaction_id")):
            return "Missing transaction_id"

        if is_blank(row.get("customer_id")):
            return "Missing customer_id"

        try:
            amount = float(row["amount"])
            if amount <= 0:
                return "Amount must be greater than zero"
        except (ValueError, TypeError, KeyError):
            return "Invalid amount"

        if row.get("currency") not in {"INR", "USD", "EUR"}:
            return "Unsupported currency"

        try:
            date.fromisoformat(row["transaction_date"])
        except (ValueError, TypeError, KeyError):
            return "Invalid transaction_date"

    elif dataset == "inventory":
        if is_blank(row.get("product_id")):
            return "Missing product_id"

        try:
            quantity = int(row["quantity"])
            if quantity < 0:
                return "Quantity cannot be negative"
        except (ValueError, TypeError, KeyError):
            return "Invalid quantity"

    else:
        return f"Unsupported dataset: {dataset}"

    return None


def process_file(bucket, key):
    """Read a Landing CSV, validate records and write outputs."""

    filename = key.rsplit("/", 1)[-1]

    if not filename.lower().endswith(".csv"):
        raise ValueError(f"Unsupported file type: {filename}")

    dataset = filename[:-4]

    if dataset not in SCHEMAS:
        raise ValueError(f"Unsupported dataset: {dataset}")

    response = s3.get_object(
        Bucket=bucket,
        Key=key,
    )

    content = response["Body"].read().decode("utf-8-sig")

    reader = csv.DictReader(
        io.StringIO(content),
        restkey="_extra_columns",
        restval=None,
    )

    headers = reader.fieldnames

    if (
        not headers
        or len(headers) != len(set(headers))
        or set(headers) != SCHEMAS[dataset]
    ):
        raise ValueError(f"Invalid CSV schema for {dataset}")

    valid_rows = []
    rejected_rows = []

    for line_number, row in enumerate(reader, start=2):
        extra_columns = row.pop("_extra_columns", None)

        missing_columns = [
            column
            for column in headers
            if row.get(column) is None
        ]

        reasons = []

        if missing_columns:
            reasons.append(
                f"Missing column values: {', '.join(missing_columns)}"
            )

        if extra_columns:
            reasons.append("Unexpected extra columns")

        if not reasons:
            validation_error = validate_record(dataset, row)

            if validation_error:
                reasons.append(validation_error)

        if reasons:
            rejected_rows.append({
                **row,
                "extra_columns": (
                    json.dumps(extra_columns)
                    if extra_columns
                    else ""
                ),
                "rejection_reason": "; ".join(reasons),
                "source_line": line_number,
            })
        else:
            valid_rows.append(row)


    # Write valid records to the Raw zone.
    if valid_rows:
        output = io.StringIO()

        writer = csv.DictWriter(
            output,
            fieldnames=list(headers),
        )

        writer.writeheader()
        writer.writerows(valid_rows)

        s3.put_object(
            Bucket=RAW_BUCKET,
            Key=f"{dataset}/{filename}",
            Body=output.getvalue().encode("utf-8"),
            ContentType="text/csv",
            Metadata={
                "source-bucket": bucket,
                "source-key": key,
            },
        )

    # Write rejected records to the Quarantine prefix.
    if rejected_rows:
        output = io.StringIO()

        quarantine_headers = (
            list(headers)
            + ["extra_columns", "rejection_reason", "source_line"]
        )

        writer = csv.DictWriter(
            output,
            fieldnames=quarantine_headers,
        )

        writer.writeheader()
        writer.writerows(rejected_rows)

        s3.put_object(
            Bucket=RAW_BUCKET,
            Key=f"quarantine/{dataset}/{filename}",
            Body=output.getvalue().encode("utf-8"),
            ContentType="text/csv",
            Metadata={
                "source-bucket": bucket,
                "source-key": key,
            },
        )

    result = {
        "dataset": dataset,
        "source_bucket": bucket,
        "source_key": key,
        "valid_records": len(valid_rows),
        "rejected_records": len(rejected_rows),
    }

    logger.info(json.dumps(result))

    return result


def lambda_handler(event, context):
    """Process S3 notifications delivered through SQS."""

    batch_item_failures = []

    for message in event.get("Records", []):
        message_id = message["messageId"]

        try:
            s3_event = json.loads(message["body"])

            # Ignore S3 test notifications.
            if "Event" in s3_event:
                logger.info("Ignoring S3 test notification")
                continue

            records = s3_event.get("Records", [])

            if not records:
                raise ValueError("S3 notification contains no records")

            for record in records:
                event_name = record.get("eventName", "")

                # Only process object creation events.
                if event_name and not event_name.startswith(
                    "ObjectCreated:"
                ):
                    logger.info(
                        "Ignoring unsupported S3 event: %s",
                        event_name,
                    )
                    continue

                bucket = record["s3"]["bucket"]["name"]
                key = unquote_plus(
                    record["s3"]["object"]["key"]
                )

                process_file(bucket, key)

        except Exception:
            logger.exception(
                "Failed to process SQS message: %s",
                message_id,
            )

            batch_item_failures.append({
                "itemIdentifier": message_id
            })

    return {
        "batchItemFailures": batch_item_failures
    }
