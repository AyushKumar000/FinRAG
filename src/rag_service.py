from src.embedder import create_query_embedding

from src.vector_store import (
    load_faiss_index,
    search
)

from src.keyword_search import (
    search_bm25
)

from src.hybrid_search import (
    reciprocal_rank_fusion
)

from src.reranker import (
    rerank
)

from src.context_builder import (
    build_context
)

from src.llm import (
    generate_answer
)

from src.storage import (
    load_chunks,
    load_bm25
)

from src.citation_validator import (
    validate_citations
)

from src.query_router import (
    route_query
)


class RAGService:

    # ========================================================
    # Initialization
    # ========================================================

    def __init__(self):

        print(
            "Loading RAG indexes..."
        )

        self.faiss_index = load_faiss_index(
            "data/index/faiss.index"
        )

        self.chunks = load_chunks(
            "data/index/chunks.json"
        )

        self.bm25_index = load_bm25(
            "data/index/bm25.pkl"
        )

        print(
            "RAG system ready."
        )


    # ========================================================
    # Retrieval
    # ========================================================

    def retrieve(
        self,
        query,
        top_k=5
    ):

        # ----------------------------------------------------
        # Query embedding
        # ----------------------------------------------------

        query_embedding = create_query_embedding(
            query
        )


        # ----------------------------------------------------
        # Semantic search
        # ----------------------------------------------------

        semantic_results = search(

            self.faiss_index,

            query_embedding,

            self.chunks,

            top_k=10
        )


        # ----------------------------------------------------
        # Keyword search
        # ----------------------------------------------------

        keyword_results = search_bm25(

            self.bm25_index,

            query,

            self.chunks,

            top_k=10
        )


        # ----------------------------------------------------
        # Reciprocal Rank Fusion
        # ----------------------------------------------------

        hybrid_results = reciprocal_rank_fusion(

            semantic_results,

            keyword_results
        )


        # ----------------------------------------------------
        # Cross Encoder Reranking
        #
        # Keep chunks independently.
        # Multiple chunks can come from the same page.
        # ----------------------------------------------------

        reranked_results = rerank(

            query,

            hybrid_results[:20],

            top_k=top_k
        )


        return reranked_results


    # ========================================================
    # Answer Question
    # ========================================================

    def answer_question(
        self,
        query
    ):

        # ----------------------------------------------------
        # Step 1:
        #
        # Ask the LLM whether the query belongs to our
        # document knowledge base.
        #
        # If irrelevant, the SAME LLM already generated
        # the response.
        # ----------------------------------------------------

        routing_result = route_query(
            query
        )


        is_relevant = routing_result[
            "relevant"
        ]


        # ----------------------------------------------------
        # Debug logging
        # ----------------------------------------------------

        print(
            f"Query relevant: {is_relevant}"
        )


        # ====================================================
        # IRRELEVANT QUERY
        # ====================================================

        if not is_relevant:

            return {

                "answer": routing_result[
                    "response"
                ],

                "sources": [],

                "citation_validation": {
                    "valid": True,
                    "citations": [],
                    "invalid": []
                },

                "query_type": "NOT_RELEVANT"
            }


        # ====================================================
        # RELEVANT QUERY
        # ====================================================

        results = self.retrieve(
            query,
            top_k=5
        )


        # ----------------------------------------------------
        # Build context
        # ----------------------------------------------------

        context = build_context(
            results
        )


        # ----------------------------------------------------
        # Generate grounded answer
        # ----------------------------------------------------

        answer = generate_answer(

            query,

            context
        )


        # ----------------------------------------------------
        # Validate citations
        # ----------------------------------------------------

        citation_validation = (
            validate_citations(
                answer,
                len(results)
            )
        )


        # ----------------------------------------------------
        # Return
        # ----------------------------------------------------

        return {

            "answer": answer,

            "sources": results,

            "citation_validation":
                citation_validation,

            "query_type": "RELEVANT"
        }