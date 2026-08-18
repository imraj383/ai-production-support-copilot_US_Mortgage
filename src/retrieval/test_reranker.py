import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root / "src" / "retrieval"))
sys.path.insert(0, str(project_root / "src" / "ingestion"))

from ingestion.build_vector_db import chunks

from retrieval.retriever import vector_search

from generation.context_builder import (
    build_context
)

from generation.llm import (
    generate_answer
)

from retrieval.BM25_retriever import (
    BM25Retriever
)

from retrieval.hybrid_retriever import (
    HybridRetriever
)

from retrieval.multi_query_search import (
    multi_query_search
)

from retrieval.reranker import (
    rerank_documents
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

candidates = multi_query_search(
    original_query=query,
    hybrid_retriever=hybrid,
    k=20,
    candidate_k=10
)

print("\n")
print("=" * 80)
print("RETRIEVED CANDIDATES")
print("=" * 80)

for index, doc in enumerate(
    candidates,
    start=1
):

    print(
        f"\n{index}.",
        doc.metadata.get(
            "source",
            "Unknown"
        )
    )

reranked = rerank_documents(
    query=query,
    documents=candidates,
    top_k=5
)


print(
    "\nContext for LLM:\n"
)

print("\n")
print("=" * 80)
print("RERANKED RESULTS")
print("=" * 80)

for index, doc in enumerate(
    reranked,
    start=1
):

    print(
        "\n" + "-" * 80
    )

    print(
        "Final Rank:",
        index
    )

    print(
        "Rerank Score:",
        doc.metadata.get(
            "rerank_score"
        )
    )

    print(
        "Source:",
        doc.metadata.get(
            "source",
            "Unknown"
        )
    )

    print(
        "Content:"
    )

    print(
        doc.page_content[:800]
    )

# ============================================================
# BUILD CONTEXT + CITATIONS
# ============================================================

context, citations = build_context(
    reranked
)


# ============================================================
# Display Context
# ============================================================

print("\n")
print("=" * 80)
print("CONTEXT FOR LLM")
print("=" * 80)

print(
    context
)


# ============================================================
# Generate Answer
# ============================================================

answer = generate_answer(
    context,
    query
)

# ============================================================
# Display Answer
# ============================================================

print("\n")
print("=" * 80)
print("FINAL ANSWER")
print("=" * 80)

print(
    answer
)


# ============================================================
# Display Citation Mapping
# ============================================================

print("\n")
print("=" * 80)
print("CITATION SOURCES")
print("=" * 80)


for citation in citations:

    print(
        f"[{citation['citation_id']}] "
        f"{citation['source']} "
        f"(chunk: {citation['chunk_id']})"
    )