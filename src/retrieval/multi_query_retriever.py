import requests

from generation.llm import (
    SAIS_APP_URL,
    SAIS_TOKEN,
    SAIS_MODEL,
    PROXY_HOST,
    PROXY_PORT,
    PROXY_ENABLED,
    SSL_VERIFY,
)


MULTI_QUERY_INSTRUCTIONS = """
You are a query expansion component for an enterprise
technical support RAG system.

Generate multiple search queries representing different
ways the user's question could be expressed in technical
documentation.

Rules:

1. Generate exactly 3 queries.
2. Each query must represent a different search perspective.
3. Preserve technical identifiers exactly.
4. Preserve error codes exactly.
5. Preserve application names.
6. Preserve MQRC codes.
7. Preserve configuration properties.
8. Do not invent technical terms.
9. Do not answer the question.
10. Return ONLY the queries.
11. Put one query on each line.
12. Do not number the queries.

Example:

EPN MQ connectivity failure
EPN queue manager connection troubleshooting
EPN MQ channel connection error
"""

def generate_multi_queries(query: str) -> list[str]:

    response = requests.post(
        f"{SAIS_APP_URL}/v1/responses",

        headers={
            "Authorization": f"Bearer {SAIS_TOKEN}",
            "Content-Type": "application/json",
            "ApplicationType": "BRProduct",
        },

        json={
            "model": SAIS_MODEL,
            "instructions": MULTI_QUERY_INSTRUCTIONS,
            "input": query,
        },

        verify=SSL_VERIFY,

        proxies={
            "http": (
                f"http://{PROXY_HOST}:{PROXY_PORT}"
                if PROXY_ENABLED
                else None
            ),
            "https": (
                f"http://{PROXY_HOST}:{PROXY_PORT}"
                if PROXY_ENABLED
                else None
            ),
        }
    )

    print(
        "Multi-query status:",
        response.status_code
    )

    if response.status_code != 200:
        print(
            "Multi-query error:",
            response.text
        )

        return [query]

    try:

        response_data = response.json()

        outputs = response_data["body"]["output"]

        texts = []

        for item in outputs:

            if item.get("type") == "message":

                for content in item.get(
                    "content",
                    []
                ):

                    if content.get(
                        "type"
                    ) == "output_text":

                        texts.append(
                            content.get(
                                "text",
                                ""
                            )
                        )

        if not texts:
            return [query]

        generated_text = "\n".join(
            texts
        ).strip()

        queries = [
            q.strip()
            for q in generated_text.splitlines()
            if q.strip()
        ]

        # Remove duplicates
        unique_queries = []

        for q in queries:

            if q not in unique_queries:
                unique_queries.append(q)

        return unique_queries[:3]

    except (
        KeyError,
        TypeError,
        ValueError
    ) as e:

        print(
            "Unexpected multi-query response:",
            e
        )

        return [query]