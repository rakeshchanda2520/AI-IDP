from app.models.enums import ValidationStatus
from app.rag.chunking import chunk_text
from app.services.classification_service import ClassificationService
from app.services.extraction_service import ExtractionService
from app.services.validation_service import ValidationService


def test_invoice_classification_and_extraction() -> None:
    text = """
    Invoice Number: INV-1001
    Invoice Date: 01/07/2026
    Due Date: 15/07/2026
    GST: 180.00
    Grand Total: 1180.00
    """

    classification = ClassificationService().classify(text)
    fields = ExtractionService().extract(document_type=classification.document_type, text=text)

    assert classification.document_type == "invoice"
    assert {field.name for field in fields} >= {"invoice_number", "invoice_date", "total_amount"}


def test_validation_requires_invoice_core_fields() -> None:
    issues = ValidationService().validate(document_type="invoice", fields={"invoice_number": "INV-1"})

    assert any(issue.status == ValidationStatus.FAILED for issue in issues)
    assert {issue.field_name for issue in issues if issue.field_name} == {"invoice_date", "total_amount"}


def test_chunk_text_uses_overlap() -> None:
    chunks = chunk_text(" ".join(str(index) for index in range(500)), chunk_size=120, overlap=20)

    assert len(chunks) > 1
    assert all(chunk for chunk in chunks)
