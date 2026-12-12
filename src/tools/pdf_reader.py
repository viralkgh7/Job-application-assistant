from pypdf import PdfReader


def read_resume(file) -> str:
    """`file` is a path or a file-like object holding a PDF."""
    text = "\n".join(page.extract_text() or "" for page in PdfReader(file).pages)
    if not text.strip():
        raise ValueError("No text found. Scanned PDFs need OCR; export a text PDF instead.")
    return text
