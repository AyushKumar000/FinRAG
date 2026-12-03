# FinRAG – Financial Document Intelligence & Q&A System

**An AI-powered financial document analysis system built using Retrieval-Augmented Generation (RAG), hybrid search, and LLMs to answer questions from SEC 10-K filings with source-backed responses.**

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.12-blue?logo=python](https://img.shields.io/badge/Python-3.12-blue?logo=python)" />   \<img src="[https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)" />   \<img src="[https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit)" />   \<img src="[https://img.shields.io/badge/FAISS-Vector_Search-green](https://img.shields.io/badge/FAISS-Vector_Search-green)" />   \<img src="[https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker](https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker)" />   \<img src="[https://img.shields.io/badge/LLM-Groq-orange](https://img.shields.io/badge/LLM-Groq-orange)" /> \</p>

---

## 1. Overview

Financial reports such as SEC 10-K filings contain extensive information about a company's financial performance, business operations, risk factors, and management discussions.

Extracting specific information from these lengthy documents manually can be time-consuming. General-purpose LLMs can also generate inaccurate answers when responding to financial questions without access to the relevant source documents.

**FinRAG** addresses this problem by implementing a domain-specific Retrieval-Augmented Generation pipeline that retrieves relevant information from financial filings and uses an LLM to generate grounded, citation-backed responses.

The system currently works with the 2025 annual 10-K filings of:

- JPMorgan Chase
- Bank of America
- Goldman Sachs

Users can ask natural-language questions, retrieve relevant financial information, and trace generated answers back to their original document sources.

## 2. Key Features

- **Financial Document Processing:** Extracts and processes information from SEC 10-K PDF filings.
- **Intelligent Chunking:** Splits documents into manageable overlapping text chunks while retaining document metadata.
- **Semantic Search:** Uses Sentence Transformers embeddings and FAISS for similarity-based retrieval.
- **Keyword Search:** Uses BM25 to retrieve documents based on exact terminology and keyword matches.
- **Hybrid Retrieval:** Combines semantic and keyword search results using Reciprocal Rank Fusion (RRF).
- **Cross-Encoder Reranking:** Reranks retrieved candidates based on query-document relevance.
- **Context-Grounded Generation:** Generates responses using retrieved financial document evidence.
- **Source Citations:** Associates responses with company, filing year, section, page, chunk ID, and SEC filing URL.
- **Citation Validation:** Checks whether generated source references correspond to available sources.
- **Query Routing:** Identifies whether a query can reasonably be answered from the indexed financial documents before executing retrieval.
- **REST API:** Exposes the RAG pipeline through FastAPI.
- **Interactive Interface:** Provides a Streamlit-based interface for financial question answering.
- **Docker Support:** Containerizes the frontend and backend for reproducible deployment.

## 3. System Architecture

```mermaid
flowchart TD
    A[SEC 10-K PDF Filings] --> B[Document Loader]
    B --> C[Text Cleaning]
    C --> D[Section Detection]
    D --> E[Text Chunking]
    E --> F[Metadata Enrichment]
    F --> G[Embedding Generation]
    G --> H[FAISS Vector Index]
    F --> I[BM25 Keyword Index]

    J[User Query] --> K[Streamlit Frontend]
    K --> L[FastAPI Backend]
    L --> M[RAGService]
    M --> N[LLM Query Router]

    N -->|Relevant| O[Semantic Search]
    N -->|Relevant| P[Keyword Search]

    H --> O
    I --> P

    O --> Q[Reciprocal Rank Fusion]
    P --> Q
    Q --> R[Cross-Encoder Reranking]
    R --> S[Context Builder]
    S --> T[Groq LLM]
    T --> U[Answer + Citations]
    U --> V[Citation Validation]
    V --> K

    N -->|Not Relevant| W[Scope-aware Response]
    W --> K
```

## 4. RAG Pipeline

FinRAG uses a multi-stage retrieval and generation pipeline.

### A. Document Ingestion

- Loads SEC 10-K PDF documents using `pypdf`.
- Extracts text page by page.
- Cleans unnecessary whitespace and unwanted characters.
- Detects financial report sections such as Risk Factors, Business, and Management's Discussion and Analysis.
- Preserves metadata including company, year, document type, page number, and section.

### B. Chunking

Documents are divided into smaller overlapping chunks using `RecursiveCharacterTextSplitter`.

Current configuration:

| Parameter     |           Value |
| ------------- | --------------: |
| Chunk Size    | 1000 characters |
| Chunk Overlap |  200 characters |

Each chunk retains its original document metadata and a unique chunk ID.

### C. Embedding Generation

Uses the `all-MiniLM-L6-v2` Sentence Transformer model to convert text chunks into dense numerical vectors.

These embeddings capture semantic relationships between text passages, enabling retrieval based on meaning rather than exact keyword matching.

### D. Hybrid Retrieval

FinRAG combines two retrieval approaches:

**1. Semantic Search – FAISS**

- Uses dense vector embeddings.
- Retrieves semantically similar chunks.
- Uses normalized vectors with inner-product similarity, equivalent to cosine similarity.

**2. Keyword Search – BM25**

- Uses lexical matching to identify relevant chunks.
- Helps retrieve exact financial terminology, abbreviations, and numerical expressions.

**3. Reciprocal Rank Fusion (RRF)**

Combines the ranked results from both retrieval systems.

The RRF score is calculated as:

`RRF(d) = Σ 1 / (k + rank(d))`

This helps combine different retrieval rankings without directly comparing their raw scores.

### E. Cross-Encoder Reranking

The hybrid retrieval stage produces candidate chunks.

A Cross-Encoder evaluates the query and each candidate chunk together to estimate their relevance.

Model: `cross-encoder/ms-marco-MiniLM-L-6-v2`

The highest-ranked chunks are selected as context for the LLM.

### F. Context Construction and Generation

The selected chunks are formatted with their metadata and passed to the LLM.

The generation prompt instructs the model to:

- Use only the retrieved source information.
- Avoid unsupported factual claims.
- Generate citations using the provided source numbers.
- Acknowledge when the documents do not contain sufficient information.

The response is generated through Groq using `openai/gpt-oss-120b`.

### G. Citation Validation

A citation validator checks whether the source numbers referenced in the generated answer exist among the retrieved sources.

It helps identify invalid source references before presenting the response.

*Note: The current implementation validates citation references at the source-number level; it does not independently establish semantic support for every claim.*

### H. Query Routing

Before retrieval, an LLM-based query router determines whether a question is reasonably answerable using the indexed financial filings.

- Relevant queries proceed through the RAG pipeline.
- Irrelevant or unsupported queries receive an appropriate scope-aware response.

This prevents unrelated questions from unnecessarily triggering document retrieval and generation.

## 5. Technology Stack

| Technology               | Purpose                                 |
| ------------------------ | --------------------------------------- |
| Python                   | Core application and RAG implementation |
| PyPDF                    | PDF text extraction                     |
| LangChain Text Splitters | Recursive text chunking                 |
| Sentence Transformers    | Text embeddings and reranking           |
| FAISS                    | Vector similarity search                |
| BM25 (rank-bm25)         | Keyword-based retrieval                 |
| Groq API                 | LLM inference                           |
| GPT-OSS 120B             | Answer generation                       |
| GPT-OSS 20B              | Query routing                           |
| FastAPI                  | Backend REST API                        |
| Streamlit                | Interactive frontend                    |
| Docker                   | Application containerization            |
| Docker Compose           | Local multi-container orchestration     |

## 6. Project Structure

```text
FinRAG/
│
├── api/
│   ├── __init__.py
│   └── main.py
│
├── src/
│   ├── __init__.py
│   ├── document_loader.py
│   ├── chunker.py
│   ├── embedder.py
│   ├── vector_store.py
│   ├── keyword_search.py
│   ├── hybrid_search.py
│   ├── reranker.py
│   ├── context_builder.py
│   ├── citation_validator.py
│   ├── llm.py
│   ├── query_router.py
│   ├── storage.py
│   └── rag_service.py
│
├── data/
│   ├── documents/
│   └── index/
│       ├── faiss.index
│       ├── bm25.pkl
│       └── chunks.json
│
├── evaluation/
│   ├── questions.json
│   ├── retrieval_metrics.py
│   ├── evaluate_retrieval.py
│   └── inspect_chunks.py
│
├── Dockerfile.api
├── Dockerfile.streamlit
├── docker-compose.yml
├── streamlit_app.py
├── index.py
├── requirements.txt
├── .dockerignore
├── .gitignore
└── .env
```

## 7. Getting Started

### Prerequisites

- Python 3.12
- Docker Desktop and Docker Compose (for containerized execution)
- Groq API key
- Required SEC filing PDFs and generated indexes

### 1. Clone the repository

```bash
git clone https://github.com/AyushKumar000/FinRAG.git
cd FinRAG
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

### 5. Prepare document indexes

Ensure the required financial PDFs are present in `data/documents/`.

Run:

```bash
python index.py
```

This generates the FAISS vector index, BM25 index, and chunk metadata.

If the prebuilt index files are already available, this step can be skipped.

### 6. Start the FastAPI backend

```bash
uvicorn api.main:app --reload
```

API documentation:

`http://localhost:8000/docs`

### 7. Start the Streamlit frontend

Open another terminal:

```bash
streamlit run streamlit_app.py
```

Open:

`http://localhost:8501`

## 8. Running with Docker

FinRAG supports running the frontend and backend as separate Docker containers.

Ensure Docker Desktop is running.

Build and start the application:

```bash
docker compose up --build
```

Access the application:

| Component          | URL                                                      |
| ------------------ | -------------------------------------------------------- |
| Streamlit Frontend | [http://localhost:8501](http://localhost:8501)           |
| FastAPI Backend    | [http://localhost:8000](http://localhost:8000)           |
| API Documentation  | [http://localhost:8000/docs](http://localhost:8000/docs) |

Useful commands:

```bash
# Start containers in background
docker compose up -d

# View running containers
docker compose ps

# View logs
docker compose logs -f

# Stop containers
docker compose down
```

## 9. API Endpoints

### Health Check

`GET /health`

Checks whether the backend application is running.

### Query Financial Documents

`POST /query`

Example request:

```json
{
  "question": "What are the major risk factors reported by JPMorgan in its 2025 10-K?"
}
```

The response contains:

- Generated answer.
- Retrieved source metadata.
- Citation validation result.
- Query classification.

## 10. Example Questions

Try asking FinRAG questions such as:

- What were JPMorgan's major risk factors in 2025?
- What factors affected Bank of America's financial performance?
- Explain Goldman Sachs' major business segments.
- Compare the risk factors reported by JPMorgan and Goldman Sachs.
- What information did Bank of America report about its credit loss provisions?

## 11. Engineering Decisions

Some important decisions behind the implementation:

| Challenge                                              | Engineering Decision                       |
| ------------------------------------------------------ | ------------------------------------------ |
| Semantic search may miss exact terminology             | Combined FAISS with BM25                   |
| Different retrieval scores are not directly comparable | Used Reciprocal Rank Fusion                |
| Initial retrieval may contain less relevant chunks     | Added Cross-Encoder reranking              |
| LLMs can produce unsupported answers                   | Restricted generation to retrieved context |
| Answers need to be traceable                           | Added source metadata and citations        |
| Invalid citations may be generated                     | Added citation reference validation        |
| Unrelated questions waste retrieval resources          | Implemented LLM-based query routing        |
| Frontend and backend have different responsibilities   | Separated Streamlit and FastAPI            |

## 12. Current Scope and Future Improvements

The current system implements document ingestion, hybrid retrieval, reranking, grounded answer generation, citation reference validation, query routing, and a separate frontend/backend architecture.

Potential future improvements:

- Quantitative retrieval evaluation using Recall\@K, Precision\@K, and MRR.
- Answer faithfulness and citation correctness evaluation.
- Semantic citation verification.
- Automated document ingestion and index versioning.
- Support for additional financial reports and companies.
- Automated testing and performance benchmarking.

## 13. Learning Outcomes

Through FinRAG, I explored and implemented:

- End-to-end Retrieval-Augmented Generation architecture.
- Dense and sparse information retrieval.
- Vector databases and similarity search.
- Reciprocal Rank Fusion and Cross-Encoder reranking.
- LLM prompting and grounded generation.
- Citation handling and query classification.
- REST API development with FastAPI.
- Frontend-backend integration with Streamlit.
- Docker-based application packaging and orchestration.

---

## Author

**Ayush Kumar**


[GitHub](https://github.com/AyushKumar000)

---

*FinRAG is an educational financial-document intelligence project. Its responses should be verified against the original SEC filings before being used for financial or investment decisions.*
