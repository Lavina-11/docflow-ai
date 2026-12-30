from pydantic import BaseModel, Field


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