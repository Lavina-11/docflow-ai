from decimal import Decimal

from src.schemas import (
    PurchaseOrder,
    GoodsReceipt,
    Invoice,
    IssueCode,
    ReconciliationStatus,
    ReconciliationIssue,
    ReconciliationResult,
)


def normalize(value: str) -> str:

    return " ".join(value.strip().lower().split())


def to_decimal(value: float) -> Decimal:

    return Decimal(str(value))


def add_issue(
    issues: list[ReconciliationIssue],
    code: IssueCode,
    message: str,
    expected=None,
    actual=None,
    product=None,
):

    issues.append(
        ReconciliationIssue(
            code=code,
            message=message,
            expected=(str(expected) if expected is not None else None),
            actual=(str(actual) if actual is not None else None),
            product=product,
        )
    )


def compare_text(issues, field_name, expected, actual, mismatch_code):

    if not expected or not expected.strip() or not actual or not actual.strip():

        add_issue(
            issues, IssueCode.MISSING_DATA, f"Missing {field_name}.", expected, actual
        )

        return False

    if normalize(expected) != normalize(actual):

        add_issue(
            issues, mismatch_code, f"{field_name} does not match.", expected, actual
        )

        return False

    return True


def validate_number(issues, field_name, value):

    if value is None:

        add_issue(issues, IssueCode.MISSING_DATA, f"Missing {field_name}.")

        return False

    number = to_decimal(value)

    if not number.is_finite() or number < 0:

        add_issue(
            issues, IssueCode.INVALID_VALUE, f"Invalid {field_name}.", actual=value
        )

        return False

    return True


def validate_documents(po, grn, invoice, issues):

    checks = [
        ("GRN PO reference", po.po_number, grn.po_number, IssueCode.PO_MISMATCH),
        (
            "Invoice PO reference",
            po.po_number,
            invoice.po_number,
            IssueCode.PO_MISMATCH,
        ),
        ("GRN supplier", po.supplier, grn.supplier, IssueCode.SUPPLIER_MISMATCH),
        (
            "Invoice supplier",
            po.supplier,
            invoice.supplier,
            IssueCode.SUPPLIER_MISMATCH,
        ),
        ("GRN buyer", po.buyer, grn.buyer, IssueCode.BUYER_MISMATCH),
        ("Invoice buyer", po.buyer, invoice.buyer, IssueCode.BUYER_MISMATCH),
        ("Currency", po.currency, invoice.currency, IssueCode.CURRENCY_MISMATCH),
    ]

    valid = True

    for field, expected, actual, code in checks:

        if not compare_text(issues, field, expected, actual, code):
            valid = False

    for field, value in [
        ("Invoice number", invoice.invoice_number),
        ("GRN number", grn.grn_number),
    ]:

        if not value or not value.strip():

            add_issue(issues, IssueCode.MISSING_DATA, f"Missing {field}.")

            valid = False

    return valid


def reconcile(
    po: PurchaseOrder, grn: GoodsReceipt, invoice: Invoice
) -> ReconciliationResult:

    issues = []

    expected_payable = None
    invoice_total = None
    amount_difference = None

    documents_valid = validate_documents(po, grn, invoice, issues)

    invoice_total_valid = validate_number(issues, "Invoice total", invoice.total_amount)

    if invoice_total_valid:

        invoice_total = to_decimal(invoice.total_amount)

    if not (len(po.items) == 1 and len(grn.items) == 1 and len(invoice.items) == 1):

        add_issue(
            issues,
            IssueCode.INVALID_VALUE,
            "Exactly one line item per document is " "required in the current version.",
        )

    else:

        po_item = po.items[0]
        grn_item = grn.items[0]
        inv_item = invoice.items[0]

        item_checks = [
            (
                "GRN product",
                po_item.product,
                grn_item.product,
                IssueCode.PRODUCT_MISMATCH,
            ),
            (
                "Invoice product",
                po_item.product,
                inv_item.product,
                IssueCode.PRODUCT_MISMATCH,
            ),
            ("GRN unit", po_item.unit, grn_item.unit, IssueCode.UNIT_MISMATCH),
            ("Invoice unit", po_item.unit, inv_item.unit, IssueCode.UNIT_MISMATCH),
        ]

        items_valid = True

        for field, expected, actual, code in item_checks:

            if not compare_text(issues, field, expected, actual, code):
                items_valid = False

        numeric_fields = [
            ("PO quantity", po_item.ordered_quantity),
            ("GRN ordered quantity", grn_item.ordered_quantity),
            ("Accepted quantity", grn_item.accepted_quantity),
            ("Billed quantity", inv_item.billed_quantity),
            ("PO price", po_item.unit_price),
            ("Invoice price", inv_item.unit_price),
            ("PO line amount", po_item.amount),
            ("Invoice line amount", inv_item.amount),
            ("PO total", po.total_amount),
        ]

        numbers_valid = True

        for field, value in numeric_fields:

            if not validate_number(issues, field, value):
                numbers_valid = False

        if documents_valid and items_valid and numbers_valid and invoice_total_valid:

            ordered = to_decimal(po_item.ordered_quantity)

            grn_ordered = to_decimal(grn_item.ordered_quantity)

            accepted = to_decimal(grn_item.accepted_quantity)

            billed = to_decimal(inv_item.billed_quantity)

            po_price = to_decimal(po_item.unit_price)
            inv_price = to_decimal(inv_item.unit_price)

            product = po_item.product

            if grn_ordered != ordered:

                add_issue(
                    issues,
                    IssueCode.QUANTITY_MISMATCH,
                    "GRN ordered quantity differs from PO.",
                    ordered,
                    grn_ordered,
                    product,
                )

            if accepted > ordered:

                add_issue(
                    issues,
                    IssueCode.QUANTITY_MISMATCH,
                    "Accepted quantity exceeds ordered quantity.",
                    ordered,
                    accepted,
                    product,
                )

            if billed > accepted:

                add_issue(
                    issues,
                    IssueCode.QUANTITY_MISMATCH,
                    "Billed quantity exceeds accepted quantity.",
                    accepted,
                    billed,
                    product,
                )

            if billed > ordered and billed <= accepted:

                add_issue(
                    issues,
                    IssueCode.QUANTITY_MISMATCH,
                    "Billed quantity exceeds ordered quantity.",
                    ordered,
                    billed,
                    product,
                )

            if inv_price != po_price:

                add_issue(
                    issues,
                    IssueCode.PRICE_MISMATCH,
                    "Invoice price differs from PO price.",
                    po_price,
                    inv_price,
                    product,
                )

            arithmetic_checks = [
                ("PO line amount", ordered * po_price, to_decimal(po_item.amount)),
                ("PO total", to_decimal(po_item.amount), to_decimal(po.total_amount)),
                (
                    "Invoice line amount",
                    billed * inv_price,
                    to_decimal(inv_item.amount),
                ),
                ("Invoice total", to_decimal(inv_item.amount), invoice_total),
            ]

            for field, calculated, printed in arithmetic_checks:

                if calculated != printed:

                    add_issue(
                        issues,
                        IssueCode.ARITHMETIC_ERROR,
                        f"Incorrect {field}.",
                        calculated,
                        printed,
                        product,
                    )

            eligible_quantity = min(ordered, accepted, billed)

            expected_payable = eligible_quantity * po_price

            amount_difference = invoice_total - expected_payable

    status = (
        ReconciliationStatus.REVIEW_REQUIRED if issues else ReconciliationStatus.MATCHED
    )

    return ReconciliationResult(
        po_number=po.po_number,
        invoice_number=invoice.invoice_number,
        supplier=invoice.supplier,
        status=status,
        currency=invoice.currency,
        invoice_total=invoice_total,
        expected_payable=expected_payable,
        amount_difference=amount_difference,
        issues=issues,
    )
