from io import BytesIO
from pathlib import Path

from docx import Document as DocxDocument


def extract_upload(filename: str, payload: bytes) -> tuple[str, list[tuple[int | None, str]]]:
    """Extract text and page-aware chunks from supported civic documents."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        content = payload.decode("utf-8", errors="replace")
        return content, [(None, content)]
    if suffix == ".pdf":
        import fitz

        try:
            pdf = fitz.open(stream=payload, filetype="pdf")
            pages = [(index + 1, page.get_text()) for index, page in enumerate(pdf)]
        except Exception as error:
            raise ValueError("The PDF could not be read; the file may be corrupt") from error
        return "\n".join(text for _, text in pages), pages
    if suffix == ".docx":
        try:
            document = DocxDocument(BytesIO(payload))
        except Exception as error:
            raise ValueError("The DOCX could not be read; the file may be corrupt") from error
        content = "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())
        return content, [(None, content)]
    raise ValueError("Supported document types are PDF, DOCX, and TXT")
