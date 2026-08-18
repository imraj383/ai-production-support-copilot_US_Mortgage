import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root / "src" / "retrieval"))

from retrieval.query_rewriter import rewrite_query


queries = [
    "Why isn't EPN connecting?",
    "What does MQ 2059 mean?",
    "Why is the application not able to connect to MQ?",
    "What is causing the Sybase ResultSet error?",
    "Why is the API gateway failing?",
    "What does MQRC_Q_MGR_NOT_AVAILABLE mean?",
]


for query in queries:

    rewritten_query = rewrite_query(
        query
    )

    print("\n" + "=" * 80)

    print(
        "Original Query:"
    )

    print(query)

    print(
        "\nRewritten Query:"
    )

    print(rewritten_query)