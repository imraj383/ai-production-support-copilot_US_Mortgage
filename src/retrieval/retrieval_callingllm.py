import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root / "src" / "generation"))
sys.path.insert(0, str(project_root / "src" / "ingestion"))

from ingestion.build_vector_db import vector_db

from generation.context_builder import (
    build_context
)

from generation.llm import (
    generate_answer
)


# ============================================================
# 1. Get user query
# ============================================================

input_text = input(
    "Enter your query: "
)

query = input_text.strip()


# ============================================================
# 2. Retrieve documents
# ============================================================

results = vector_db.similarity_search(
    query,
    k=5
)


# ============================================================
# 3. Build context + citations
# ============================================================

context, citations = build_context(
    results
)


print(
    "\nContext for LLM:\n"
)

print(context)


# ============================================================
# 4. Generate answer
# ============================================================

answer = generate_answer(
    context,
    query
)


print(
    "\nAnswer:\n"
)

print(answer)


# ============================================================
# 5. Display citation mapping
# ============================================================

print(
    "\nCitation Sources:\n"
)

for citation in citations:

    print(
        f"[{citation['citation_id']}] "
        f"{citation['source']} "
        f"(chunk: {citation['chunk_id']})"
    )