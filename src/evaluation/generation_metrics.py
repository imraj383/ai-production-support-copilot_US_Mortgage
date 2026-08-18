import requests
import json

from generation.llm import (
    SAIS_APP_URL,
    SAIS_TOKEN,
    SAIS_MODEL,
    PROXY_HOST,
    PROXY_PORT,
    PROXY_ENABLED,
    SSL_VERIFY
)

FAITHFULNESS_PROMPT = """
You are evaluating a RAG system.

Determine whether the answer is fully supported
by the provided context.

Score:

5 = Completely supported
4 = Mostly supported
3 = Partially supported
2 = Mostly unsupported
1 = Completely unsupported

Return ONLY JSON:

{
    "score": 5,
    "reason": "..."
}
"""

def evaluate_faithfulness(
    context,
    answer
):

    prompt = f"""
CONTEXT:

{context}


ANSWER:

{answer}
"""

    response = requests.post(
        f"{SAIS_APP_URL}/v1/responses",

        headers={
            "Authorization":
                f"Bearer {SAIS_TOKEN}",

            "Content-Type":
                "application/json",

            "ApplicationType":
                "BRProduct",
        },

        json={
            "model": SAIS_MODEL,
            "instructions":
                FAITHFULNESS_PROMPT,
            "input": prompt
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
            )
        }
    )

    if response.status_code != 200:
        return None

    try:

        data = response.json()

        outputs = data[
            "body"
        ][
            "output"
        ]

        text = ""

        for item in outputs:

            if item.get(
                "type"
            ) == "message":

                for content in item.get(
                    "content",
                    []
                ):

                    if content.get(
                        "type"
                    ) == "output_text":

                        text += content.get(
                            "text",
                            ""
                        )

        return json.loads(
            text
        )

    except Exception as e:

        print(
            "Evaluation error:",
            e
        )

        return None


ANSWER_RELEVANCE_PROMPT = """
You are evaluating a RAG answer.

Determine how well the answer addresses the user's question.

Score:

5 = Directly and completely answers the question
4 = Mostly answers the question
3 = Partially answers the question
2 = Weakly answers the question
1 = Does not answer the question

Return ONLY valid JSON:

{
    "score": 5,
    "reason": "..."
}
"""

def evaluate_answer_relevance(
    question: str,
    answer: str
):

    prompt = f"""
USER QUESTION:

{question}


GENERATED ANSWER:

{answer}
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
            "instructions": ANSWER_RELEVANCE_PROMPT,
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
            "Answer relevance error:",
            response.text
        )

        return None

    try:

        response_data = response.json()

        outputs = (
            response_data["body"]["output"]
        )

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
            return None

        import json

        result = json.loads(
            "\n".join(texts)
        )

        return result

    except Exception as e:

        print(
            "Answer relevance parsing error:",
            e
        )

        return None

