import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root / "src" / "retrieval"))

from retrieval.multi_query_retriever import (
    generate_multi_queries
)


query = input(
    "Enter your query: "
).strip()


queries = generate_multi_queries(
    query
)


print("\n")
print("=" * 80)
print("GENERATED QUERIES")
print("=" * 80)


for index, q in enumerate(
    queries,
    start=1
):

    print(
        f"\nQuery {index}: {q}"
    )