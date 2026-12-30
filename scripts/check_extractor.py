from src.config import BASE_DIR

from src.extractor import DocumentExtractor, ExtractionError


def main():

    extractor = DocumentExtractor()

    sample_dir = BASE_DIR / "data" / "samples" / "combined_mismatch"

    documents = {
        "purchase_order": "purchase_order.pdf",
        "goods_receipt": "goods_receipt.pdf",
        "invoice": "invoice.pdf",
    }

    for document_type, filename in documents.items():

        print(f"\nExtracting {document_type}...")

        try:

            result = extractor.extract(
                pdf_path=sample_dir / filename, document_type=document_type
            )

            print("Object type:", type(result))

            print(result.model_dump_json(indent=4))

        except ExtractionError as exc:

            print(f"Extraction failed: {exc}")

    try:
        extractor.extract("nonexistent.pdf", "invoice")

    except ExtractionError as exc:
        print(f"Test result: {exc}")


if __name__ == "__main__":
    main()
