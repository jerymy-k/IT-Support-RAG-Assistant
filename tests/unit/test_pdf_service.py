import pytest
import pymupdf

from app.services.pdf_service import extract_pdf, clean_text


def test_clean_text():
    text = "  Wi-Fi   settings \u200b\n\n\nNext step  "

    assert clean_text(text) == "Wi-Fi settings\n\nNext step"


def test_extract_pdf(tmp_path):
    pdf_path = tmp_path / "test.pdf"

    with pymupdf.open() as document:
        document.new_page().insert_text((50, 50), "First page")
        document.new_page()
        document.new_page().insert_text((50, 50), "Third page")
        document.save(str(pdf_path))

    pages = extract_pdf(str(pdf_path))

    assert len(pages) == 2
    assert pages[0]["text"] == "First page"
    assert pages[0]["metadata"]["source"] == "test.pdf"
    assert pages[0]["metadata"]["page"] == 1
    assert pages[1]["metadata"]["page"] == 3


def test_missing_pdf(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_pdf(str(tmp_path / "missing.pdf"))


def test_invalid_extension(tmp_path):
    file = tmp_path / "test.txt"
    file.write_text("Test content")

    with pytest.raises(ValueError):
        extract_pdf(str(file))