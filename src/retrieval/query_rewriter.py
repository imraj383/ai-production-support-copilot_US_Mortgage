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


QUERY_REWRITE_INSTRUCTIONS = """
You are a query rewriting component for an enterprise
technical support RAG system.

Your job is to rewrite the user's question into a concise
search query that is optimized for retrieving technical
documentation.

Rules:
1. Preserve all technical terms.
2. Preserve error codes exactly.
3. Preserve application names exactly.
4. Preserve product names exactly.
5. Preserve configuration/property names exactly.
6. Preserve acronyms such as MQ, EPN, MBSE, Sybase, etc.
7. Do not invent technical terminology.
8. Do not answer the user's question.
9. Do not add explanations.
10. Return ONLY the rewritten search query.
"""


def rewrite_query(query: str) -> str:

    response = requests.post(
        f"{SAIS_APP_URL}/v1/responses",

        headers={
            "Authorization": f"Bearer {SAIS_TOKEN}",
            "Content-Type": "application/json",
            "ApplicationType": "BRProduct",
        },

        json={
            "model": SAIS_MODEL,

            "instructions": QUERY_REWRITE_INSTRUCTIONS,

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
        "Query Rewrite Status:",
        response.status_code
    )

    if response.status_code != 200:
        print(
            "Query Rewrite Error:",
            response.text
        )

        return query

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

        if texts:

            return "\n".join(texts).strip()

        print(
            "No rewritten query found."
        )

        return query

    except (KeyError, TypeError, ValueError) as e:

        print(
            "Unexpected query rewrite response:",
            e
        )

        return query