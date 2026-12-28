from langchain_text_splitters import RecursiveCharacterTextSplitter
from transformers import AutoTokenizer

def create_chunks(
    pages: list[dict],
    chunk_size: int = 240,
    chunk_overlap: int = 40
) -> list[dict]:

    tokenizer = AutoTokenizer.from_pretrained(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=lambda text: len(tokenizer.tokenize(text))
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