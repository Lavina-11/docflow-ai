
from pathlib import Path

from google import genai
from google.genai import types, errors
from pydantic import BaseModel

from src.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    validate_config
)

from src.schemas import (
    PurchaseOrder,
    GoodsReceipt,
    Invoice
)

from src.prompts import (
    EXTRACTION_SYSTEM_PROMPT,
    get_extraction_prompt
)


DOCUMENT_SCHEMAS = {
    "purchase_order": PurchaseOrder,
    "goods_receipt": GoodsReceipt,
    "invoice": Invoice
}


class ExtractionError(Exception):
    pass


class DocumentExtractor:

    def __init__(self):

        validate_config()

        self.client = genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(
                    attempts=4,
                    initial_delay=2.0,
                    exp_base=2.0,
                    max_delay=15.0,
                    http_status_codes=[
                        408, 429, 500, 502, 503, 504
                    ]
                )
            )
        )

        self.model = GEMINI_MODEL


    def extract(
        self,
        pdf_path: str | Path,
        document_type: str
    ) -> BaseModel:

        if document_type not in DOCUMENT_SCHEMAS:
            raise ExtractionError(
                f"Unsupported document type: {document_type}"
            )

        schema = DOCUMENT_SCHEMAS[document_type]

        pdf_path = Path(pdf_path)

        if not pdf_path.is_file():
            raise ExtractionError(
                f"File not found: {pdf_path.name}"
            )

        if pdf_path.suffix.lower() != ".pdf":
            raise ExtractionError(
                "Only PDF documents are supported."
            )

        try:
            pdf_bytes = pdf_path.read_bytes()

        except OSError as exc:
            raise ExtractionError(
                f"Unable to read {pdf_path.name}"
            ) from exc

        if not pdf_bytes.startswith(b"%PDF-"):
            raise ExtractionError(
                "The uploaded file is not a valid PDF."
            )

        pdf_part = types.Part.from_bytes(
            data=pdf_bytes,
            mime_type="application/pdf"
        )

        prompt = get_extraction_prompt(document_type)

        try:

            response = self.client.models.generate_content(
                model=self.model,
                contents=[pdf_part, prompt],
                config=types.GenerateContentConfig(
                    system_instruction=EXTRACTION_SYSTEM_PROMPT,
                    temperature=0.1,
                    response_mime_type="application/json",
                    response_schema=schema
                )
            )

        except errors.APIError as exc:

            if exc.code == 429:
                message = "Gemini rate limit or quota exceeded."

            elif exc.code == 503:
                message = "Gemini is temporarily unavailable."

            else:
                message = f"Gemini API error: {exc.code}"

            raise ExtractionError(message) from exc

        if not isinstance(response.parsed, schema):
            raise ExtractionError(
                f"Invalid structured response for {document_type}."
            )

        return response.parsed
