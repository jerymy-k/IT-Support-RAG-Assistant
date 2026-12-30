import argparse

from app.services.pdf_service import extract_pdf
from app.services.chunking_service import create_chunks
from app.services.vector_store_service import index_chunks


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--pdf",
        default="data/The IT Support Handbook.pdf"
    )

    args = parser.parse_args()

    pages = extract_pdf(args.pdf)
    chunks = create_chunks(pages)

    if not chunks:
        raise RuntimeError("No chunks extracted from PDF")

    ids = index_chunks(chunks)

    print(f"Pages: {len(pages)}")
    print(f"Indexed chunks: {len(ids)}")


if __name__ == "__main__":
    main()