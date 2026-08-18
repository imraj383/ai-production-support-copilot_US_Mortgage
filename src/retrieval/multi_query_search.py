import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root / "src" / "retrieval"))

from collections import defaultdict

from retrieval.multi_query_retriever import (
    generate_multi_queries
)


def multi_query_search(
    original_query,
    hybrid_retriever,
    k=5,
    candidate_k=10,
    rrf_constant=60
):

    # ==========================================
    # Generate queries
    # ==========================================

    generated_queries = (
        generate_multi_queries(
            original_query
        )
    )


    all_queries = [
        original_query
    ]

    for query in generated_queries:

        if query not in all_queries:

            all_queries.append(query)


    print("\nGenerated Queries:")

    for query in all_queries:

        print(
            "-",
            query
        )


    # ==========================================
    # Search each query
    # ==========================================

    scores = defaultdict(float)

    documents = {}

    query_ranks = defaultdict(list)


    for query in all_queries:

        results = hybrid_retriever.search(
            query,
            k=candidate_k,
            candidate_k=candidate_k
        )


        for rank, doc in enumerate(
            results,
            start=1
        ):

            doc_id = (
                doc.metadata.get(
                    "chunk_id"
                )
                or doc.metadata.get(
                    "document_id"
                )
                or doc.page_content[:100]
            )


            documents[doc_id] = doc


            scores[doc_id] += (
                1 /
                (rrf_constant + rank)
            )


            query_ranks[doc_id].append(
                {
                    "query": query,
                    "rank": rank
                }
            )


    # ==========================================
    # Sort
    # ==========================================

    ranked_documents = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )


    # ==========================================
    # Return top K
    # ==========================================

    final_results = []


    for doc_id, score in ranked_documents[:k]:

        doc = documents[doc_id]

        doc.metadata[
            "multi_query_rrf_score"
        ] = score

        doc.metadata[
            "multi_query_ranks"
        ] = query_ranks[doc_id]

        final_results.append(
            doc
        )


    return final_results