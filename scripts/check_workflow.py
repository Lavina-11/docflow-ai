
import asyncio

from workflows import Workflow, step

from workflows.events import (
    Event,
    StartEvent,
    StopEvent
)


class CalculationEvent(Event):

    quantity: int
    unit_price: float


class ProcurementWorkflow(Workflow):

    @step
    async def receive_order(
        self,
        ev: StartEvent
    ) -> CalculationEvent:

        print("Order received")

        return CalculationEvent(
            quantity=ev.quantity,
            unit_price=ev.unit_price
        )

    @step
    async def calculate_amount(
        self,
        ev: CalculationEvent
    ) -> StopEvent:

        print("Calculating amount")

        total = ev.quantity * ev.unit_price

        return StopEvent(
            result={
                "quantity": ev.quantity,
                "unit_price": ev.unit_price,
                "total": total
            }
        )


async def main():

    workflow = ProcurementWorkflow(
        timeout=30,
        verbose=True
    )

    result = await workflow.run(
        quantity=1000,
        unit_price=45
    )

    print("\nFinal result:")

    print(result)


if __name__ == "__main__":
    asyncio.run(main())
