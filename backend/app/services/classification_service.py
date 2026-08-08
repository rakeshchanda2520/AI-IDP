from dataclasses import dataclass


@dataclass(frozen=True)
class ClassificationResult:
    document_type: str
    confidence: float


class ClassificationService:
    def classify(self, text: str) -> ClassificationResult:
        normalized = text.lower()
        scores = {
            "invoice": self._score(normalized, ["invoice", "invoice number", "total amount", "tax", "due date"]),
            "contract": self._score(
                normalized,
                ["agreement", "contract", "effective date", "termination", "governing law"],
            ),
            "resume": self._score(normalized, ["resume", "curriculum vitae", "skills", "education", "experience"]),
            "receipt": self._score(normalized, ["receipt", "payment", "subtotal", "change", "cashier"]),
        }
        document_type, score = max(scores.items(), key=lambda item: item[1])
        if score == 0:
            return ClassificationResult("unknown", 0.2)
        return ClassificationResult(document_type, min(0.95, 0.45 + score * 0.1))

    @staticmethod
    def _score(text: str, keywords: list[str]) -> int:
        return sum(1 for keyword in keywords if keyword in text)
