
from decimal import Decimal

from src.schemas import (
    IssueCode,
    ReconciliationStatus,
    ReconciliationIssue,
    ReconciliationResult
)


def main():

    issue = ReconciliationIssue(
        code=IssueCode.PRICE_MISMATCH,
        message="Invoice price differs from PO price.",
        expected="45",
        actual="48",
        product="Sodium Hydroxide"
    )

    result = ReconciliationResult(
        po_number="PO-504",
        invoice_number="INV-304",
        supplier="Bharat Chemicals Ltd.",
        status=ReconciliationStatus.REVIEW_REQUIRED,
        currency="INR",
        invoice_total=Decimal("48000"),
        expected_payable=Decimal("42750"),
        amount_difference=Decimal("5250"),
        issues=[issue]
    )

    print(result.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
