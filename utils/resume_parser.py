from io import BytesIO

from docx import Document
from pypdf import PdfReader


# Keep prompts manageable by limiting resume text sent to the AI.
MAX_RESUME_CHARS = 12_000


# Remove blank lines and extra whitespace so extracted resume text is cleaner.
def clean_text(text: str) -> str:
    lines = (line.strip() for line in text.splitlines())
    cleaned = "\n".join(line for line in lines if line)
    return " ".join(cleaned.split())


def parse_pdf(data: bytes) -> str:
    # PdfReader processes in-memory bytes; no uploaded resume is saved to disk.
    reader = PdfReader(BytesIO(data))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def parse_docx(data: bytes) -> str:
    # Document processes DOCX paragraphs from in-memory bytes.
    document = Document(BytesIO(data))
    parts = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join(parts)


def parse_resume(data: bytes, filename: str) -> str:
    # Select extraction logic from the file name and reject unsupported formats.
    lower_name = filename.lower()
    if lower_name.endswith(".pdf"):
        text = parse_pdf(data)
    elif lower_name.endswith(".docx"):
        text = parse_docx(data)
    else:
        raise ValueError("Resume format must be PDF or DOCX.")

    text = clean_text(text)
    if len(text) > MAX_RESUME_CHARS:
        text = text[:MAX_RESUME_CHARS].rsplit(" ", 1)[0]
    return text


def resume_too_short(text: str) -> bool:
    # Fewer than 50 characters usually indicates an empty or scanned/unreadable resume.
    return len(text.strip()) < 50
