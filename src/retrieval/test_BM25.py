import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root / "src" / "retrieval"))

from ingestion.loader import load_documents
from ingestion.splitter import split_documents

from BM25_retriever import BM25Retriever


# --------------------------------------------------
# 1. Load documents
# --------------------------------------------------

documents = load_documents(
    str(project_root / "data" / "documents")
)

print(
    f"Documents loaded: {len(documents)}"
)


# --------------------------------------------------
# 2. Split documents
# --------------------------------------------------

chunks = split_documents(
    documents,
    chunk_size=800,
    chunk_overlap=100
)

print(
    f"Chunks created: {len(chunks)}"
)


# --------------------------------------------------
# 3. Create BM25 index
# --------------------------------------------------

bm25 = BM25Retriever(chunks)


# --------------------------------------------------
# 4. Search
# --------------------------------------------------

#query = "MQRC_Q_MGR_NOT_AVAILABLE"
query="MQ error 2059"

results = bm25.search(
    query,
    k=5
)


# --------------------------------------------------
# 5. Display results
# --------------------------------------------------

print("\n" + "=" * 80)
print("BM25 RESULTS")
print("=" * 80)

for index, doc in enumerate(results, start=1):

    print("\n" + "-" * 80)

    print(f"RESULT {index}")

    print(
        "Source:",
        doc.metadata.get("file_name")
    )

    print(
        "Category:",
        doc.metadata.get("category")
    )

    print("\nContent:")

    print(
        doc.page_content[:1000]
    )
