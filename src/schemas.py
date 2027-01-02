from pydantic import BaseModel, Field
from enum import Enum
from decimal import Decimal

class BaseDocument(BaseModel):
    supplier: str | None
    buyer: str | None
    po_number: str | None
    document_date: str | None


class BaseLineItem(BaseModel):
    product: str | None
    unit: str | None


class PurchaseOrderItem(BaseLineItem):
    ordered_quantity: float | None
    unit_price: float | None
    amount: float | None


class GoodsReceiptItem(BaseLineItem):
    ordered_quantity: float | None
    accepted_quantity: float | None


class InvoiceItem(BaseLineItem):
    billed_quantity: float | None
    unit_price: float | None
    amount: float | None

class PurchaseOrder(BaseDocument):
    currency: str | None
    items: list[PurchaseOrderItem]
    total_amount: float | None


class GoodsReceipt(BaseDocument):
    grn_number: str | None
    items: list[GoodsReceiptItem]
    remarks: str | None


class Invoice(BaseDocument):
    invoice_number: str | None
    currency: str | None
    items: list[InvoiceItem]
    total_amount: float | None


class ReconciliationStatus(str, Enum):

    MATCHED = "MATCHED"

    REVIEW_REQUIRED = "REVIEW_REQUIRED"


class IssueCode(str, Enum):

    PO_MISMATCH = "PO_MISMATCH"

    SUPPLIER_MISMATCH = "SUPPLIER_MISMATCH"

    BUYER_MISMATCH = "BUYER_MISMATCH"

    PRODUCT_MISMATCH = "PRODUCT_MISMATCH"

    UNIT_MISMATCH = "UNIT_MISMATCH"

    QUANTITY_MISMATCH = "QUANTITY_MISMATCH"

    PRICE_MISMATCH = "PRICE_MISMATCH"

    ARITHMETIC_ERROR = "ARITHMETIC_ERROR"

    CURRENCY_MISMATCH = "CURRENCY_MISMATCH"

    MISSING_DATA = "MISSING_DATA"

    INVALID_VALUE = "INVALID_VALUE"


class ReconciliationIssue(BaseModel):

    code: IssueCode

    message: str

    expected: str | None = None

    actual: str | None = None

    product: str | None = None


class ReconciliationResult(BaseModel):

    po_number: str | None

    invoice_number: str | None

    supplier: str | None

    status: ReconciliationStatus

    currency: str | None

    invoice_total: Decimal | None

    expected_payable: Decimal | None

    amount_difference: Decimal | None

    issues: list[ReconciliationIssue] = Field(
        default_factory=list
    )

class WorkflowResult(BaseModel):

    reconciliation: ReconciliationResult

    explanation: str

    explanation_generated_by_llm: bool