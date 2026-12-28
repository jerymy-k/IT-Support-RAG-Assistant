#extraction
import pymupdf
from pathlib import Path

def extract_pdf(file_path: str) -> list[dict]:
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    pages = []

    with pymupdf.open(file_path) as document:
        for index, page in enumerate(document, start=1):
            text = clean_text(page.get_text())

            if not text:
                continue

            pages.append({
                "text": text,
                "metadata": {
                    "source": Path(file_path).name,
                    "page": index
                }
        })

    return pages


#cleaning
import re
import unicodedata

def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)

    text = text.replace("\u200b", "")
    text = text.replace("\ufeff", "")

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()