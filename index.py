import os

from src.document_loader import load_pdf
from src.chunker import create_chunks
from src.embedder import create_embeddings

from src.vector_store import (
    create_faiss_index,
    save_faiss_index
)

from src.keyword_search import (
    create_bm25_index
)

from src.storage import (
    save_chunks,
    save_bm25
)


INDEX_DIR = "data/index"

os.makedirs(
    INDEX_DIR,
    exist_ok=True
)


documents = [

    {
        "path": "data/documents/jpmorgan_2025_10k.pdf",
        "company": "JPMorgan Chase",
        "year": 2025,
        "source_url": "https://jpmorganchaseco.gcs-web.com/static-files/a672aa50-ee93-45fc-9005-516b1c80b6ba"
    },

    {
        "path": "data/documents/boa_2025_10k.pdf",
        "company": "Bank of America",
        "year": 2025,
        "source_url": "https://investor.bankofamerica.com/regulatory-and-other-filings/select-sec-filings/content/0000070858-26-000157/0000070858-26-000157.pdf"
    },

    {
        "path": "data/documents/goldman_2025_10k.pdf",
        "company": "Goldman Sachs",
        "year": 2025,
        "source_url": "https://www.goldmansachs.com/investor-relations/financials/10k/2025/2025-10-k.pdf"
    }
]


all_chunks = []


for document in documents:

    print(
        f"Loading {document['company']}..."
    )

    pages = load_pdf(
        document["path"],
        company=document["company"],
        year=document["year"],
        source_url=document["source_url"]
    )

    chunks = create_chunks(pages)

    all_chunks.extend(chunks)


print(
    f"Total chunks: {len(all_chunks)}"
)


print("Creating embeddings...")

embeddings = create_embeddings(
    all_chunks
)


print("Creating FAISS index...")

faiss_index = create_faiss_index(
    embeddings
)


print("Creating BM25 index...")

bm25_index = create_bm25_index(
    all_chunks
)


print("Saving indexes...")


save_faiss_index(
    faiss_index,
    f"{INDEX_DIR}/faiss.index"
)


save_chunks(
    all_chunks,
    f"{INDEX_DIR}/chunks.json"
)


save_bm25(
    bm25_index,
    f"{INDEX_DIR}/bm25.pkl"
)


print("Indexing completed successfully.")