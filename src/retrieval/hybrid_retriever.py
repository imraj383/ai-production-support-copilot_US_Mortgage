from collections import defaultdict


class HybridRetriever:

    def __init__(
        self,
        vector_retriever,
        bm25_retriever,
        rrf_constant=60
    ):

        self.vector_retriever = vector_retriever
        self.bm25_retriever = bm25_retriever

        self.rrf_constant = rrf_constant

    def search(
        self,
        query,
        k=5,
        candidate_k=10
    ):

        # =========================================
        # 1. Vector Search
        # =========================================

        vector_results = self.vector_retriever(
            query,
            candidate_k
        )


        # =========================================
        # 2. BM25 Search
        # =========================================

        bm25_results = self.bm25_retriever.search(
            query,
            k=candidate_k
        )


        # =========================================
        # 3. Storage for RRF
        # =========================================

        scores = defaultdict(float)

        documents = {}

        ranking_info = defaultdict(
            lambda: {
                "vector_rank": None,
                "bm25_rank": None
            }
        )


        # =========================================
        # 4. Process Vector Results
        # =========================================

        for rank, doc in enumerate(
            vector_results,
            start=1
        ):

            doc_id = self._get_document_id(doc)

            documents[doc_id] = doc

            ranking_info[doc_id][
                "vector_rank"
            ] = rank

            scores[doc_id] += (
                1 /
                (self.rrf_constant + rank)
            )


        # =========================================
        # 5. Process BM25 Results
        # =========================================

        for rank, doc in enumerate(
            bm25_results,
            start=1
        ):

            doc_id = self._get_document_id(doc)

            documents[doc_id] = doc

            ranking_info[doc_id][
                "bm25_rank"
            ] = rank

            scores[doc_id] += (
                1 /
                (self.rrf_constant + rank)
            )


        # =========================================
        # 6. Sort by RRF score
        # =========================================

        ranked_documents = sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True
        )


        # =========================================
        # 7. Return Top K
        # =========================================

        final_results = []

        for doc_id, score in ranked_documents[:k]:

            doc = documents[doc_id]

            doc.metadata["rrf_score"] = score

            doc.metadata["vector_rank"] = (
                ranking_info[doc_id]["vector_rank"]
            )

            doc.metadata["bm25_rank"] = (
                ranking_info[doc_id]["bm25_rank"]
            )

            final_results.append(doc)

        return final_results


    def _get_document_id(self, doc):

        metadata = doc.metadata

        if "chunk_id" in metadata:
            return metadata["chunk_id"]

        if "document_id" in metadata:
            return metadata["document_id"]

        source = metadata.get(
            "source",
            metadata.get(
                "file_name",
                "unknown"
            )
        )

        content_preview = (
            doc.page_content[:100]
        )

        return f"{source}:{content_preview}"