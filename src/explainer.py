from google import genai

from google.genai import types, errors

from src.config import GEMINI_API_KEY, GEMINI_MODEL, validate_config

from src.schemas import ReconciliationResult, ReconciliationStatus

from src.prompts import EXPLANATION_SYSTEM_PROMPT


def build_fallback_explanation(result: ReconciliationResult) -> str:

    if result.status == ReconciliationStatus.MATCHED:

        return (
            "The documents passed all implemented "
            "reconciliation checks. "
            "Payment authorization remains a separate decision."
        )

    lines = ["The invoice requires manual review."]

    for issue in result.issues:

        lines.append(f"- {issue.message}")

    if result.amount_difference is not None and result.currency is not None:

        lines.append(
            f"Invoice amount minus expected payable: "
            f"{result.currency} "
            f"{result.amount_difference:.2f}."
        )

    return "\n".join(lines)


class ReconciliationExplainer:

    def __init__(self):

        validate_config()

        self.client = genai.Client(api_key=GEMINI_API_KEY)

        self.model = GEMINI_MODEL

    def explain(self, result: ReconciliationResult) -> tuple[str, bool]:

        result_json = result.model_dump_json(indent=2)

        prompt = f"""
        Explain the following reconciliation result.
        <reconciliation_result>
        {result_json}
        </reconciliation_result>
        """

        try:

            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=EXPLANATION_SYSTEM_PROMPT,
                    temperature=0.1,
                    max_output_tokens=1024,
                ),
            )

            explanation = response.text

            if explanation and explanation.strip():

                return explanation.strip(), True

        except errors.APIError:

            pass

        return build_fallback_explanation(result), False
