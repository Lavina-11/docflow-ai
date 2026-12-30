
from src.schemas import Invoice


def main():

    data = {
        "supplier": "Bharat Chemicals Ltd.",
        "buyer": "ABC Chemical Industries",
        "po_number": "PO-501",
        "document_date": "2026-12-25",
        "invoice_number": "INV-301",
        "currency": "INR",

        "items": [
            {
                "product": "Sodium Hydroxide",
                "unit": "kg",
                "billed_quantity": 1000,
                "unit_price": 48,
                "amount": 48000
            }
        ],

        "total_amount": 48000
    }

    invoice = Invoice.model_validate(data)

    print("Validated invoice:")
    print(invoice.model_dump_json(indent=4))

    print("\nSupplier:", invoice.supplier)

    print("Product:", invoice.items[0].product)

    print("Item type:", type(invoice.items[0]))

    print("\nGenerated JSON Schema:")
    print(Invoice.model_json_schema())


if __name__ == "__main__":
    main()
