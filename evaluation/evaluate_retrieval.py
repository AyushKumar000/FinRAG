import json

from src.rag_service import RAGService
from evaluation.retrieval_metrics import (
    recall_at_k,
    precision_at_k
)


# Initialize RAG system once
rag_service = RAGService()


# Load evaluation questions
with open(
    "evaluation/questions.json",
    "r",
    encoding="utf-8"
) as file:
    questions = json.load(file)


total_recall = 0
total_precision = 0


# Evaluate every question
for item in questions:

    result = rag_service.answer_question(
        item["question"]
    )

    retrieved_ids = [
        source["chunk"]["id"]
        for source in result["sources"]
    ]

    relevant_ids = item.get(
        "relevant_chunk_ids",
        []
    )

    recall = recall_at_k(
        retrieved_ids,
        relevant_ids,
        k=5
    )

    precision = precision_at_k(
        retrieved_ids,
        relevant_ids,
        k=5
    )

    total_recall += recall
    total_precision += precision

    print(
        f"\nQuestion: {item['question']}"
    )

    print(
        f"Recall@5: {recall:.2f}"
    )

    print(
        f"Precision@5: {precision:.2f}"
    )


# Calculate averages
count = len(questions)


print("\n========================")

print(
    f"Average Recall@5: "
    f"{total_recall / count:.2f}"
)

print(
    f"Average Precision@5: "
    f"{total_precision / count:.2f}"
)