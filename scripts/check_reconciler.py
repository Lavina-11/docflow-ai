
import json

from decimal import Decimal

from src.config import BASE_DIR

from src.schemas import (
    PurchaseOrder,
    GoodsReceipt,
    Invoice
)

from src.reconciler import reconcile


SAMPLES_DIR = BASE_DIR / "data" / "samples"


def build_documents(data):

    common = {
        "supplier": data["supplier"],
        "buyer": data["buyer"],
        "po_number": data["po_number"]
    }

    po = PurchaseOrder(
        **common,
        document_date="2026-12-20",
        currency=data["currency"],
        total_amount=data["po_total"],
        items=[
            {
                "product": data["product"],
                "unit": data["unit"],
                "ordered_quantity": data["ordered"],
                "unit_price": data["po_price"],
                "amount": data["po_total"]
            }
        ]
    )

    grn = GoodsReceipt(
        **common,
        document_date="2026-12-24",
        grn_number=data["grn_number"],
        remarks="Goods inspected and recorded.",
        items=[
            {
                "product": data["product"],
                "unit": data["unit"],
                "ordered_quantity": data["ordered"],
                "accepted_quantity": data["accepted"]
            }
        ]
    )

    invoice = Invoice(
        **common,
        document_date="2026-12-25",
        invoice_number=data["invoice_number"],
        currency=data["currency"],
        total_amount=data["invoice_total"],
        items=[
            {
                "product": data["product"],
                "unit": data["unit"],
                "billed_quantity": data["billed"],
                "unit_price": data["invoice_price"],
                "amount": data["invoice_line_amount"]
            }
        ]
    )

    return po, grn, invoice


def evaluate_scenario(scenario_dir):

    ground_truth_path = (
        scenario_dir / "ground_truth.json"
    )

    with open(
        ground_truth_path,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    po, grn, invoice = build_documents(data)

    result = reconcile(po, grn, invoice)

    actual_issues = {
        issue.code.value
        for issue in result.issues
    }

    expected_issues = set(
        data["expected_issues"]
    )

    expected_payable = Decimal(
        str(data["expected_payable"])
    )

    expected_difference = (
        Decimal(str(data["invoice_total"]))
        - expected_payable
    )

    checks = {
        "Status": (
            result.status.value
            == data["expected_status"]
        ),

        "Issue codes": (
            actual_issues == expected_issues
        ),

        "Expected payable": (
            result.expected_payable
            == expected_payable
        ),

        "Amount difference": (
            result.amount_difference
            == expected_difference
        )
    }

    passed = all(checks.values())

    print(f"\nScenario: {scenario_dir.name}")

    for check_name, success in checks.items():

        print(
            f"  {check_name}: "
            f"{'PASS' if success else 'FAIL'}"
        )

    if not passed:

        print("\nActual result:")

        print(result.model_dump_json(indent=4))

        print("Expected issues:", expected_issues)

        print("Expected payable:", expected_payable)

        print("Expected difference:", expected_difference)

    return passed


def main():

    scenario_dirs = sorted(
        folder
        for folder in SAMPLES_DIR.iterdir()
        if folder.is_dir()
        and (folder / "ground_truth.json").is_file()
    )

    if not scenario_dirs:

        raise RuntimeError(
            "No evaluation scenarios found."
        )

    total = len(scenario_dirs)

    passed = 0

    for scenario_dir in scenario_dirs:

        if evaluate_scenario(scenario_dir):

            passed += 1

    failed = total - passed

    pass_rate = (passed / total) * 100

    print("\n" + "=" * 40)

    print("RECONCILIATION TEST SUMMARY")

    print("=" * 40)

    print(f"Total scenarios: {total}")

    print(f"Passed: {passed}")

    print(f"Failed: {failed}")

    print(f"Pass rate: {pass_rate:.2f}%")

    if failed:

        raise SystemExit(1)


if __name__ == "__main__":
    main()
