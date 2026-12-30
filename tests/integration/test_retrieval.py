from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

from app.core.config import settings
from app.services.retriever_service import get_retriever


class FakeEmbeddings(Embeddings):

    vectors = {
        "wifi": [1.0, 0.0],
        "network": [0.8, 0.6],
        "router": [0.6, 0.8],
        "cake": [0.0, 1.0],
        "unrelated": [-1.0, 0.0]
    }

    def embed_documents(self, texts):
        return [self.vectors[text] for text in texts]

    def embed_query(self, text):
        return self.vectors[text]


def test_top_k_and_threshold(tmp_path, monkeypatch):
    store = Chroma(
        collection_name="test_retrieval",
        persist_directory=str(tmp_path),
        embedding_function=FakeEmbeddings(),
        collection_configuration={
            "hnsw": {"space": "cosine"}
        },
        relevance_score_fn=lambda d: max(0.0, min(1.0, 1 - d))
    )

    store.add_texts(
        texts=["wifi", "network", "router", "cake", "wifi"],
        ids=["1", "2", "3", "4", "5"],
        metadatas=[
            {"page": 51},
            {"page": 52},
            {"page": 53},
            {"page": 54},
            {"page": 8}
        ]
    )

    monkeypatch.setattr(
        "app.services.retriever_service.get_vector_store",
        lambda: store
    )

    monkeypatch.setattr(settings, "retriever_top_k", 2)
    monkeypatch.setattr(settings, "retriever_score_threshold", 0.45)

    retriever = get_retriever()

    documents = retriever.invoke("wifi")

    assert len(documents) == 2

    assert [doc.page_content for doc in documents] == [
        "wifi",
        "network"
    ]

    assert retriever.invoke("unrelated") == []
    assert all(16 <= doc.metadata["page"] <= 194 for doc in documents)
