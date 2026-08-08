import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ExtractedValue:
    name: str
    value_text: str | None = None
    value_json: dict[str, Any] | list[Any] | None = None
    confidence: float | None = None
    source_page: int | None = 1


class ExtractionService:
    def extract(self, *, document_type: str | None, text: str) -> list[ExtractedValue]:
        if document_type == "invoice":
            return self._extract_invoice(text)
        if document_type == "contract":
            return self._extract_contract(text)
        if document_type == "resume":
            return self._extract_resume(text)
        return []

    def _extract_invoice(self, text: str) -> list[ExtractedValue]:
        fields = [
            ExtractedValue(
                "invoice_number",
                self._first_match(text, [r"invoice\s*(?:no|number|#)\s*[:\-]?\s*([A-Z0-9\-\/]+)"]),
                confidence=0.72,
            ),
            ExtractedValue(
                "invoice_date",
                self._first_match(text, [r"invoice\s*date\s*[:\-]?\s*([0-9]{1,2}[\/\-.][0-9]{1,2}[\/\-.][0-9]{2,4})"]),
                confidence=0.68,
            ),
            ExtractedValue(
                "due_date",
                self._first_match(text, [r"due\s*date\s*[:\-]?\s*([0-9]{1,2}[\/\-.][0-9]{1,2}[\/\-.][0-9]{2,4})"]),
                confidence=0.68,
            ),
            ExtractedValue(
                "total_amount",
                self._first_match(
                    text,
                    [r"(?:total|amount due|grand total)\s*[:\-]?\s*(?:rs\.?|inr|usd|\$)?\s*([0-9,]+(?:\.[0-9]{2})?)"],
                ),
                confidence=0.7,
            ),
            ExtractedValue(
                "tax_amount",
                self._first_match(
                    text, [r"(?:gst|vat|tax)\s*[:\-]?\s*(?:rs\.?|inr|usd|\$)?\s*([0-9,]+(?:\.[0-9]{2})?)"]
                ),
                confidence=0.62,
            ),
        ]
        return [field for field in fields if field.value_text]

    def _extract_contract(self, text: str) -> list[ExtractedValue]:
        fields = [
            ExtractedValue(
                "effective_date",
                self._first_match(text, [r"effective\s*date\s*[:\-]?\s*([A-Za-z0-9, /\-.]+)"]),
                confidence=0.62,
            ),
            ExtractedValue(
                "expiration_date",
                self._first_match(text, [r"(?:expiration|expiry)\s*date\s*[:\-]?\s*([A-Za-z0-9, /\-.]+)"]),
                confidence=0.62,
            ),
            ExtractedValue(
                "governing_law", self._first_match(text, [r"governing\s*law\s*[:\-]?\s*([A-Za-z ,]+)"]), confidence=0.58
            ),
        ]
        return [field for field in fields if field.value_text]

    def _extract_resume(self, text: str) -> list[ExtractedValue]:
        email = self._first_match(text, [r"([A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,})"])
        skills_match = self._first_match(text, [r"skills\s*[:\-]?\s*(.+)"])
        fields = [ExtractedValue("email", email, confidence=0.85)] if email else []
        if skills_match:
            skills = [skill.strip() for skill in re.split(r",|\|", skills_match) if skill.strip()]
            fields.append(ExtractedValue("skills", value_json=skills, confidence=0.55))
        return fields

    @staticmethod
    def _first_match(text: str, patterns: list[str]) -> str | None:
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
