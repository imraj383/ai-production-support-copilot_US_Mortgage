from pathlib import Path
import sys

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

from retrieval.query_rewriter import rewrite_query


from ingestion.build_vector_db import (
    vector_db,
    chunks
)

from retrieval.retriever import vector_search

from retrieval.BM25_retriever import (
    BM25Retriever
)

from retrieval.hybrid_retriever import (
    HybridRetriever
)


# ==================================================
# 1. Create BM25 index
# ==================================================

bm25 = BM25Retriever(
    chunks
)


# ==================================================
# 2. Create Hybrid Retriever
# ==================================================

hybrid = HybridRetriever(
    vector_retriever=vector_search,
    bm25_retriever=bm25
)


# ==================================================
# 3. User Query
# ==================================================

query = input(
    "Enter your query: "
).strip()

# ==========================================
# Query Rewriting
# ==========================================

rewritten_query = rewrite_query(
    query
)


print("\nOriginal Query:")
print(query)

print("\nRewritten Query:")
print(rewritten_query)

# ==================================================
# 4. Hybrid Search
# ==================================================

results = hybrid.search(
    rewritten_query,
    k=5,
    candidate_k=10
)


# ==================================================
# 5. Display Results
# ==================================================

print("\n")
print("=" * 80)
print("HYBRID SEARCH RESULTS")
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
        "Chunk ID:",
        doc.metadata.get(
            "chunk_id",
            "Unknown"
        )
    )

    print(
        "Vector Rank:",
        doc.metadata.get(
            "vector_rank"
        )
    )

    print(
        "BM25 Rank:",
        doc.metadata.get(
            "bm25_rank"
        )
    )

    print(
        "RRF Score:",
        doc.metadata.get(
            "rrf_score"
        )
    )

    print("\nContent:")

    print(
        doc.page_content[:700]
    )