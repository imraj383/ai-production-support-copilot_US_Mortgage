from pathlib import Path
import sys

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

from ingestion.build_vector_db import vector_db


def vector_search(query, k=10):
    """
    Perform semantic/vector search using ChromaDB.

    Args:
        query: User's search query.
        k: Number of documents to retrieve.

    Returns:
        List of LangChain Document objects.
    """

    results = vector_db.similarity_search(
        query,
        k=k
    )

    return results
