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

RERANK_INSTRUCTIONS = """
You are a document relevance ranking system for an
enterprise technical support RAG application.

You will receive:
1. A user query.
2. Multiple candidate documents.

Your task is to score each document based on how relevant
it is to answering the user's query.

Scoring:

5 = Directly answers the question
4 = Highly relevant and contains useful supporting information
3 = Relevant but incomplete
2 = Weakly related
1 = Mostly irrelevant
0 = Not relevant

Important rules:

- Do not answer the user's question.
- Do not modify document content.
- Do not invent information.
- Consider exact technical identifiers important.
- Error codes and exception names are highly significant.
- Configuration names and application names are highly significant.

Return ONLY valid JSON in this format:

[
  {
    "index": 1,
    "score": 5
  },
  {
    "index": 2,
    "score": 3
  }
]
"""

def rerank_documents(
    query: str,
    documents: list,
    top_k: int = 5
):

    if not documents:
        return []

    document_text = ""

    for index, doc in enumerate(
        documents,
        start=1
    ):

        document_text += (
            f"\n\nDOCUMENT {index}\n"
        )

        document_text += (
            doc.page_content
        )

    prompt = f"""
USER QUERY:

{query}


CANDIDATE DOCUMENTS:

{document_text}
"""

    response = requests.post(
        f"{SAIS_APP_URL}/v1/responses",

        headers={
            "Authorization": f"Bearer {SAIS_TOKEN}",
            "Content-Type": "application/json",
            "ApplicationType": "BRProduct",
        },

        json={
            "model": SAIS_MODEL,
            "instructions": RERANK_INSTRUCTIONS,
            "input": prompt,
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

    if response.status_code != 200:

        print(
            "Reranker error:",
            response.text
        )

        return documents[:top_k]

    try:

        response_data = response.json()

        outputs = response_data[
            "body"
        ][
            "output"
        ]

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

            return documents[:top_k]

        ranking_text = "\n".join(
            texts
        ).strip()

        import json

        rankings = json.loads(
            ranking_text
        )

        ranked_documents = []

        for item in rankings:

            index = item["index"]
            score = item["score"]

            if (
                index >= 1
                and index <= len(documents)
            ):

                doc = documents[
                    index - 1
                ]

                doc.metadata[
                    "rerank_score"
                ] = score

                ranked_documents.append(
                    doc
                )

        ranked_documents.sort(
            key=lambda doc:
                doc.metadata[
                    "rerank_score"
                ],
            reverse=True
        )

        return ranked_documents[
            :top_k
        ]

    except Exception as e:

        print(
            "Reranking failed:",
            e
        )

        return documents[:top_k]