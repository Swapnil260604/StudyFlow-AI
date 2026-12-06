import io

from pypdf import PdfReader


def extract_text_from_file(uploaded_file) -> str:
    """Extract plain text from an uploaded PDF or TXT file."""
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")

    if file_name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(uploaded_file.getvalue()))
        pages_text = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages_text.append(f"--- Page {index} ---\n{text}")
        return "\n\n".join(pages_text)

    raise ValueError("Unsupported file format. Please upload a PDF or TXT file.")
