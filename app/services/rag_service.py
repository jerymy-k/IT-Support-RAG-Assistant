from langchain_core.output_parsers import StrOutputParser

from app.core.prompts import RAG_PROMPT
from app.services.retriever_service import get_retriever
from app.services.llm_service import get_llm


def generate_answer(question: str) -> dict:
    documents = get_retriever().invoke(question)

    if not documents:
        return {
            "answer": "No relevant information found in the handbook.",
            "sources": []
        }

    context = "\n\n".join(
        f"Source: {doc.metadata['source']}\n"
        f"PDF page: {doc.metadata['page']}\n"
        f"{doc.page_content}"
        for doc in documents
    )

    chain = RAG_PROMPT | get_llm() | StrOutputParser()

    answer = chain.invoke({
        "context": context,
        "question": question
    })

    return {
        "answer": answer,
        "sources": [doc.metadata for doc in documents]
    }
