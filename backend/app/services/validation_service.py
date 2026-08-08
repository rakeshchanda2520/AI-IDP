from dataclasses import dataclass

from app.models.enums import ValidationStatus


@dataclass(frozen=True)
class ValidationIssue:
    rule_code: str
    status: ValidationStatus
    message: str
    field_name: str | None = None


class ValidationService:
    required_fields = {
        "invoice": ["invoice_number", "invoice_date", "total_amount"],
        "contract": ["effective_date"],
        "resume": ["email"],
    }

    def validate(self, *, document_type: str | None, fields: dict[str, object]) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        for field_name in self.required_fields.get(document_type or "", []):
            if not fields.get(field_name):
                issues.append(
                    ValidationIssue(
                        rule_code="required_field",
                        field_name=field_name,
                        status=ValidationStatus.FAILED,
                        message=f"Required field '{field_name}' was not extracted.",
                    )
                )
        if not issues:
            issues.append(
                ValidationIssue(
                    rule_code="document_validation",
                    status=ValidationStatus.PASSED,
                    message="Document passed POC validation rules.",
                )
            )
        return issues
