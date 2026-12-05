from io import BytesIO
from pypdf import PdfReader

def extract_text(uploaded_file):
    name = uploaded_file.name.lower()
    data = uploaded_file.getvalue()
    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        text = "\n\n".join(pages).strip()
        if not text:
            raise ValueError("No selectable text found. This may be a scanned PDF; OCR is not included in this version.")
        return text
    if name.endswith(".txt"):
        return data.decode("utf-8-sig", errors="replace").strip()
    raise ValueError("Unsupported file type. Upload PDF or TXT.")
