from pathlib import Path

from pypdf import PdfReader


class OCRResult:
    def __init__(self, pages: list[dict]) -> None:
        self.pages = pages

    @property
    def text(self) -> str:
        return "\n\n".join(page["text"] for page in self.pages if page.get("text"))


class OCRService:
    supported_image_types = {"image/png", "image/jpeg", "image/jpg", "image/tiff", "image/bmp"}

    def extract_text(self, *, path: Path, content_type: str) -> OCRResult:
        if content_type == "application/pdf":
            return self._extract_pdf_text(path)
        if content_type.startswith("text/"):
            text = path.read_text(encoding="utf-8", errors="ignore")
            return OCRResult([{"page_number": 1, "text": text, "confidence": 1.0, "raw": {}}])
        if content_type in self.supported_image_types:
            return OCRResult(
                [
                    {
                        "page_number": 1,
                        "text": "",
                        "confidence": None,
                        "raw": {"note": "Image OCR provider is not configured in this POC foundation."},
                    }
                ]
            )
        return OCRResult(
            [
                {
                    "page_number": 1,
                    "text": "",
                    "confidence": None,
                    "raw": {"note": f"Unsupported content type for OCR: {content_type}"},
                }
            ]
        )

    def _extract_pdf_text(self, path: Path) -> OCRResult:
        reader = PdfReader(str(path))
        pages = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            pages.append(
                {
                    "page_number": index,
                    "text": text.strip(),
                    "confidence": 1.0 if text.strip() else None,
                    "raw": {},
                }
            )
        return OCRResult(pages or [{"page_number": 1, "text": "", "confidence": None, "raw": {}}])
