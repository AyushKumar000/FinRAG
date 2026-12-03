from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.rag_service import RAGService


app = FastAPI(
    title="FinRAG API",
    description="Financial document intelligence API",
    version="1.0.0"
)


rag_service = RAGService()


class QueryRequest(BaseModel):

    question: str

def build_display_sources(results):
    grouped = {}

    for i, source in enumerate(results, start=1):
        chunk = source["chunk"]
        metadata = chunk["metadata"]

        key = (
            metadata["company"],
            metadata["year"],
            metadata["page"]
        )

        if key not in grouped:
            grouped[key] = {
                "company": metadata["company"],
                "document": metadata["document_type"],
                "year": metadata["year"],
                "section": metadata["section"],
                "page": metadata["page"],
                "source_url": metadata.get("source_url"),
                "source_numbers": []
            }

        grouped[key]["source_numbers"].append(i)

    return list(grouped.values())


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


@app.post("/query")
def query(request: QueryRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    result = rag_service.answer_question(question)

    sources = build_display_sources(
        result["sources"]
    )

    return {
    "answer": result["answer"],
    "sources": sources,
    "citation_validation": result["citation_validation"],
    "query_type": result.get("query_type")
    }