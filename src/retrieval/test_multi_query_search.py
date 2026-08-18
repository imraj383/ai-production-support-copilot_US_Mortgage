import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root / "src" / "retrieval"))
sys.path.insert(0, str(project_root / "src" / "ingestion"))

from ingestion.build_vector_db import chunks

from retrieval.retriever import vector_search

from retrieval.BM25_retriever import (
    BM25Retriever
)

from retrieval.hybrid_retriever import (
    HybridRetriever
)

from retrieval.multi_query_search import (
    multi_query_search
)

bm25 = BM25Retriever(
    chunks
)

hybrid = HybridRetriever(
    vector_retriever=vector_search,
    bm25_retriever=bm25
)

query = input(
    "Enter your query: "
).strip()

results = multi_query_search(
    original_query=query,
    hybrid_retriever=hybrid,
    k=5,
    candidate_k=10
)

print("\n")
print("=" * 80)
print("MULTI-QUERY RESULTS")
print("=" * 80)


for index, doc in enumerate(
    results,
    start=1
):

    print("\n" + "-" * 80)

    print(
        f"Rank: {index}"
    )

    print(
        "Source:",
        doc.metadata.get(
            "file_name",
            doc.metadata.get(
                "source",
                "Unknown"
            )
        )
    )

    print(
        "Multi Query RRF:",
        doc.metadata.get(
            "multi_query_rrf_score"
        )
    )

    print(
        "Matched Queries:"
    )

    for item in doc.metadata.get(
        "multi_query_ranks",
        []
    ):

        print(
            f"  Query: {item['query']}"
        )

        print(
            f"  Rank: {item['rank']}"
        )

    print("\nContent:")

    print(
        doc.page_content[:700]
    )

