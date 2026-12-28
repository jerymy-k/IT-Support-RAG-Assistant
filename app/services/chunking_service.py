from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_chunks(
    pages: list[dict],
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> list[dict]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    chunks = []

    for page in pages:
        texts = splitter.split_text(page["text"])

        for index, text in enumerate(texts, start=1):
            chunks.append({
                "text": text,
                "metadata": {
                    **page["metadata"],
                    "chunk_id": f"{page['metadata']['page']}_{index}"
                }
            })

    return chunks