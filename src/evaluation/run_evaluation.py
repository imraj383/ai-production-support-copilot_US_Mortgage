import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root / "src" / "retrieval"))
sys.path.insert(0, str(project_root / "src" / "ingestion"))
import json
import os


# ============================================================
# Retrieval
# ============================================================

from retrieval.retriever import (
    vector_search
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


# ============================================================
# Ingestion
# ============================================================

from ingestion.build_vector_db import (
    chunks
)


# ============================================================
# Retrieval Evaluation Metrics
# ============================================================

from evaluation.retrieval_metrics import (
    hit_rate,
    recall_at_k,
    reciprocal_rank
)


# ============================================================
# Generation Evaluation Metrics
# ============================================================

from evaluation.generation_metrics import (
    evaluate_faithfulness,
    evaluate_answer_relevance
)


# ============================================================
# Context Builder
# ============================================================

from generation.context_builder import (
    build_context
)


# ============================================================
# LLM
# ============================================================

from generation.llm import (
    generate_answer
)


# ============================================================
# Load Evaluation Questions
# ============================================================

with open(
    os.path.join(os.path.dirname(__file__), "questions.json"),
    "r",
    encoding="utf-8"
) as file:

    questions = json.load(file)


# ============================================================
# Initialize BM25
# ============================================================

bm25 = BM25Retriever(
    chunks
)


# ============================================================
# Initialize Hybrid Retriever
# ============================================================

hybrid = HybridRetriever(
    vector_retriever=vector_search,
    bm25_retriever=bm25
)


# ============================================================
# Store Evaluation Results
# ============================================================

results = []


# ============================================================
# Run Evaluation
# ============================================================

for item in questions:

    query = item["question"]

    ground_truth = item["ground_truth"]

    expected_sources = (
        item["expected_sources"]
    )

    print(
        "\n" + "=" * 80
    )

    print(
        "Question:",
        query
    )

    print(
        "=" * 80
    )


    # ========================================================
    # 1. Multi Query + Hybrid Retrieval
    # ========================================================

    candidates = multi_query_search(
        original_query=query,
        hybrid_retriever=hybrid,
        k=20,
        candidate_k=10
    )


    # ========================================================
    # 2. Reranking
    # ========================================================

    reranked = rerank_documents(
        query=query,
        documents=candidates,
        top_k=5
    )


    # ========================================================
    # 3. Retrieval Evaluation
    # ========================================================

    hit = hit_rate(
        reranked,
        expected_sources
    )

    recall = recall_at_k(
        reranked,
        expected_sources
    )

    mrr = reciprocal_rank(
        reranked,
        expected_sources
    )


    # ========================================================
    # 4. Build Context + Citations
    # ========================================================

    context, citations = build_context(
        reranked
    )


    # ========================================================
    # 5. Generate Answer
    # ========================================================

    answer = generate_answer(
        context,
        query
    )


    # ========================================================
    # 6. Evaluate Faithfulness
    # ========================================================

    faithfulness = evaluate_faithfulness(
        context=context,
        answer=answer
    )


    # ========================================================
    # 7. Evaluate Answer Relevance
    # ========================================================

    relevance = evaluate_answer_relevance(
        question=query,
        answer=answer
    )


    # ========================================================
    # Extract Scores
    # ========================================================

    faithfulness_score = None
    faithfulness_reason = None

    if faithfulness:

        faithfulness_score = (
            faithfulness.get("score")
        )

        faithfulness_reason = (
            faithfulness.get("reason")
        )


    relevance_score = None
    relevance_reason = None

    if relevance:

        relevance_score = (
            relevance.get("score")
        )

        relevance_reason = (
            relevance.get("reason")
        )


    # ========================================================
    # Store Result
    # ========================================================

    results.append({

        "id":
            item["id"],

        "question":
            query,

        # ----------------------------
        # Retrieval Metrics
        # ----------------------------

        "hit_rate":
            hit,

        "recall_at_5":
            recall,

        "mrr":
            mrr,

        # ----------------------------
        # Generated Answer
        # ----------------------------

        "answer":
            answer,

        # ----------------------------
        # Generation Metrics
        # ----------------------------

        "faithfulness_score":
            faithfulness_score,

        "faithfulness_reason":
            faithfulness_reason,

        "answer_relevance_score":
            relevance_score,

        "answer_relevance_reason":
            relevance_reason,

        # ----------------------------
        # Citation Mapping
        # ----------------------------

        "citations":
            citations
    })


    # ========================================================
    # Display Current Result
    # ========================================================

    print(
        "\nAnswer:"
    )

    print(
        answer
    )

    print(
        "\nRetrieval Metrics:"
    )

    print(
        "Hit Rate:",
        hit
    )

    print(
        "Recall@5:",
        recall
    )

    print(
        "MRR:",
        mrr
    )

    print(
        "\nGeneration Metrics:"
    )

    print(
        "Faithfulness:",
        faithfulness_score
    )

    print(
        "Answer Relevance:",
        relevance_score
    )


# ============================================================
# Calculate Average Retrieval Metrics
# ============================================================

average_hit = (
    sum(
        item["hit_rate"]
        for item in results
    )
    / len(results)
)


average_recall = (
    sum(
        item["recall_at_5"]
        for item in results
    )
    / len(results)
)


average_mrr = (
    sum(
        item["mrr"]
        for item in results
    )
    / len(results)
)


# ============================================================
# Calculate Average Generation Metrics
# ============================================================

faithfulness_scores = [
    item["faithfulness_score"]
    for item in results
    if item["faithfulness_score"]
    is not None
]


relevance_scores = [
    item["answer_relevance_score"]
    for item in results
    if item["answer_relevance_score"]
    is not None
]


average_faithfulness = (
    sum(faithfulness_scores)
    / len(faithfulness_scores)
    if faithfulness_scores
    else 0
)


average_relevance = (
    sum(relevance_scores)
    / len(relevance_scores)
    if relevance_scores
    else 0
)


# ============================================================
# Print Final Evaluation
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "FINAL RAG EVALUATION"
)

print(
    "=" * 80
)


print(
    "\nRetrieval Performance"
)

print(
    "Hit Rate:",
    round(
        average_hit,
        3
    )
)

print(
    "Recall@5:",
    round(
        average_recall,
        3
    )
)

print(
    "MRR:",
    round(
        average_mrr,
        3
    )
)


print(
    "\nGeneration Performance"
)

print(
    "Faithfulness:",
    round(
        average_faithfulness,
        3
    )
)

print(
    "Answer Relevance:",
    round(
        average_relevance,
        3
    )
)


# ============================================================
# Save Results
# ============================================================

with open(
    os.path.join(os.path.dirname(__file__), "results.json"),
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        {
            "summary": {

                "hit_rate":
                    round(
                        average_hit,
                        3
                    ),

                "recall_at_5":
                    round(
                        average_recall,
                        3
                    ),

                "mrr":
                    round(
                        average_mrr,
                        3
                    ),

                "faithfulness":
                    round(
                        average_faithfulness,
                        3
                    ),

                "answer_relevance":
                    round(
                        average_relevance,
                        3
                    )
            },

            "results":
                results
        },

        file,

        indent=2
    )


print(
    "\nEvaluation results saved to:"
)

print(
    "evaluation/results.json"
)

