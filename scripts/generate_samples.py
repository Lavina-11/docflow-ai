import json
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

from src.config import BASE_DIR

SAMPLES_DIR = BASE_DIR / "data" / "samples"

styles = getSampleStyleSheet()


def create_pdf(filename, title, details, table_data, footer, output_dir=SAMPLES_DIR):
    output_dir.mkdir(parents=True, exist_ok=True)

    filepath = output_dir/ filename

    doc = SimpleDocTemplate(str(filepath), pagesize=A4)

    elements = []

    elements.append(Paragraph(title, styles["Title"]))

    elements.append(Spacer(1, 20))

    for detail in details:
        elements.append(Paragraph(detail, styles["Normal"]))

        elements.append(Spacer(1, 6))

    elements.append(Spacer(1, 15))

    table = Table(table_data)

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )

    elements.append(table)

    elements.append(Spacer(1, 20))
    elements.append(Paragraph(footer, styles["Normal"]))
    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph("Synthetic document for testing purpose", styles["Normal"])
    )

    doc.build(elements)

    print(f"Generated: {filepath.name}")


SCENARIOS = {
    "perfect_match": {
        "ordered": 1000,
        "accepted": 1000,
        "billed": 1000,
        "po_price": 45,
        "invoice_price": 45,
        "invoice_total": 45000,
        "expected_issues": []
    },

    "quantity_mismatch": {
        "ordered": 1000,
        "accepted": 950,
        "billed": 1000,
        "po_price": 45,
        "invoice_price": 45,
        "invoice_total": 45000,
        "expected_issues": ["QUANTITY_MISMATCH"]
    },

    "price_mismatch": {
        "ordered": 1000,
        "accepted": 1000,
        "billed": 1000,
        "po_price": 45,
        "invoice_price": 48,
        "invoice_total": 48000,
        "expected_issues": ["PRICE_MISMATCH"]
    },

    "combined_mismatch": {
        "ordered": 1000,
        "accepted": 950,
        "billed": 1000,
        "po_price": 45,
        "invoice_price": 48,
        "invoice_total": 48000,
        "expected_issues": [
            "QUANTITY_MISMATCH",
            "PRICE_MISMATCH"
        ]
    },

    "arithmetic_error": {
        "ordered": 1000,
        "accepted": 1000,
        "billed": 1000,
        "po_price": 45,
        "invoice_price": 45,
        "invoice_total": 50000,
        "expected_issues": ["ARITHMETIC_ERROR"]
    },

    "valid_partial_delivery": {
        "ordered": 1000,
        "accepted": 950,
        "billed": 950,
        "po_price": 45,
        "invoice_price": 45,
        "invoice_total": 42750,
        "expected_issues": []
    }
}


def generate_scenario(name, data, index):

    output_dir = SAMPLES_DIR / name
    output_dir.mkdir(parents=True, exist_ok=True)

    po_number = f"PO-{500 + index}"
    grn_number = f"GRN-{800 + index}"
    invoice_number = f"INV-{300 + index}"

    po_total = data["ordered"] * data["po_price"]

    invoice_line_amount = (
        data["billed"] * data["invoice_price"]
    )

    common_details = [
        "Buyer: ABC Chemical Industries",
        "Supplier: Bharat Chemicals Ltd."
    ]


    create_pdf(
        filename="purchase_order.pdf",
        title="PURCHASE ORDER",

        details=common_details + [
            f"PO Number: {po_number}",
            "Order Date: 20 December 2026",
            "Currency: INR"
        ],

        table_data=[
            ["Product", "Qty (kg)", "Rate/kg", "Amount"],
            [
                "Sodium Hydroxide",
                data["ordered"],
                data["po_price"],
                po_total
            ]
        ],

        footer=f"Total Order Value: INR {po_total}",
        output_dir=output_dir
    )

    create_pdf(
        filename="goods_receipt.pdf",
        title="GOODS RECEIPT NOTE",

        details=common_details + [
            f"GRN Number: {grn_number}",
            f"PO Reference: {po_number}",
            "Receipt Date: 24 December 2026"
        ],

        table_data=[
            ["Product", "Ordered (kg)", "Accepted (kg)"],
            [
                "Sodium Hydroxide",
                data["ordered"],
                data["accepted"]
            ]
        ],

        footer="Remarks: Goods inspected and recorded.",
        output_dir=output_dir
    )


    create_pdf(
        filename="invoice.pdf",
        title="INVOICE",

        details=common_details + [
            f"Invoice Number: {invoice_number}",
            f"PO Reference: {po_number}",
            "Invoice Date: 25 December 2026",
            "Currency: INR"
        ],

        table_data=[
            ["Product", "Qty (kg)", "Rate/kg", "Amount"],
            [
                "Sodium Hydroxide",
                data["billed"],
                data["invoice_price"],
                invoice_line_amount
            ]
        ],

        footer=f"Total Invoice Amount: INR {data['invoice_total']}",
        output_dir=output_dir
    )


    ground_truth = {
        "scenario": name,
        "po_number": po_number,
        "grn_number": grn_number,
        "invoice_number": invoice_number,
        "supplier": "Bharat Chemicals Ltd.",
        "buyer": "ABC Chemical Industries",
        "product": "Sodium Hydroxide",
        "unit": "kg",
        "currency": "INR",
        **data,
        "po_total": po_total,
        "invoice_line_amount": invoice_line_amount,
        "expected_payable": (
            data["accepted"] * data["po_price"]
        ),
        "expected_status": (
            "REVIEW_REQUIRED"
            if data["expected_issues"]
            else "MATCHED"
        )
    }

    with open(
        output_dir / "ground_truth.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(ground_truth, file, indent=4)



    create_pdf(
        filename="purchase_order.pdf",
        title="PURCHASE ORDER",
        details=[
            "Buyer: ABC Chemical Industries",
            "Supplier: Bharat Chemicals Ltd.",
            "PO Number: PO-501",
            "Order Date: 20 December 2026",
            "Currency: INR",
        ],
        table_data=[
            ["Product", "Qty (kg)", "Rate/kg", "Amount"],
            ["Sodium Hydroxide", "1000", "45", "45000"],
        ],
        footer="Total Order Value: INR 45,000",
    )
    
    create_pdf(
        filename="goods_receipt.pdf",

        title="GOODS RECEIPT NOTE",

        details=[
            "Buyer: ABC Chemical Industries",
            "Supplier: Bharat Chemicals Ltd.",
            "GRN Number: GRN-801",
            "PO Reference: PO-501",
            "Receipt Date: 24 December 2026"
        ],

        table_data=[
            ["Product", "Ordered (kg)", "Accepted (kg)"],
            ["Sodium Hydroxide", "1000", "950"]
        ],

        footer="Remarks: Partial delivery received."
    )

    create_pdf(
        filename="invoice.pdf",

        title="INVOICE",

        details=[
            "Supplier: Bharat Chemicals Ltd.",
            "Buyer: ABC Chemical Industries",
            "Invoice Number: INV-301",
            "PO Reference: PO-501",
            "Invoice Date: 25 December 2026",
            "Currency: INR"
        ],

        table_data=[
            ["Product", "Qty (kg)", "Rate/kg", "Amount"],
            ["Sodium Hydroxide", "1000", "48", "48000"]
        ],

        footer="Total Invoice Amount: INR 48,000"
    )

def main():

    for index, (name, data) in enumerate(
        SCENARIOS.items(),
        start=1
    ):
        print(f"\nGenerating scenario: {name}")

        generate_scenario(name, data, index)

    print("\nAll test scenarios generated successfully.")


if __name__ == "__main__":
    main()