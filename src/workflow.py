
import asyncio

from pathlib import Path

from workflows import Workflow, step

from workflows.events import (
    Event,
    StartEvent,
    StopEvent
)

from src.extractor import DocumentExtractor

from src.reconciler import reconcile

from src.explainer import ReconciliationExplainer

from src.schemas import (
    PurchaseOrder,
    GoodsReceipt,
    Invoice,
    ReconciliationResult,
    WorkflowResult
)


# Custom events

class DocumentsExtractedEvent(Event):

    po: PurchaseOrder
    grn: GoodsReceipt
    invoice: Invoice


class ReconciliationCompletedEvent(Event):

    result: ReconciliationResult


# Main DocFlow workflow

class DocFlowWorkflow(Workflow):

    @staticmethod
    def extract_single_document(
        pdf_path: str | Path,
        document_type: str
    ):

        extractor = DocumentExtractor()

        return extractor.extract(
            pdf_path,
            document_type
        )

    # Step 1: Concurrent document extraction

    @step
    async def extract_documents(
        self,
        ev: StartEvent
    ) -> DocumentsExtractedEvent:

        po_path = Path(ev.po_path)

        grn_path = Path(ev.grn_path)

        invoice_path = Path(ev.invoice_path)

        po, grn, invoice = await asyncio.gather(

            asyncio.to_thread(
                self.extract_single_document,
                po_path,
                "purchase_order"
            ),

            asyncio.to_thread(
                self.extract_single_document,
                grn_path,
                "goods_receipt"
            ),

            asyncio.to_thread(
                self.extract_single_document,
                invoice_path,
                "invoice"
            )
        )

        return DocumentsExtractedEvent(
            po=po,
            grn=grn,
            invoice=invoice
        )

    # Step 2: Deterministic reconciliation

    @step
    async def reconcile_documents(
        self,
        ev: DocumentsExtractedEvent
    ) -> ReconciliationCompletedEvent:

        result = reconcile(
            ev.po,
            ev.grn,
            ev.invoice
        )

        return ReconciliationCompletedEvent(
            result=result
        )

    # Step 3: Generate explanation

    @step
    async def generate_explanation(
        self,
        ev: ReconciliationCompletedEvent
    ) -> StopEvent:

        explainer = ReconciliationExplainer()

        explanation, generated_by_llm = (
            await asyncio.to_thread(
                explainer.explain,
                ev.result
            )
        )

        final_result = WorkflowResult(
            reconciliation=ev.result,
            explanation=explanation,
            explanation_generated_by_llm=generated_by_llm
        )

        return StopEvent(
            result=final_result
        )
